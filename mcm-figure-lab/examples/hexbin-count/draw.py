"""Generate and check a synthetic classroom hexbin at a paper width of 160 mm."""

import json
from pathlib import Path

import pymupdf as fitz
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection
from scipy.spatial import cKDTree


OUT = Path(__file__).resolve().parent
SEED = 20261202
SIZE_MM = (160, 88)
EXTENT = (15, 32, 26, 75)
GRID = (32, 12)


def synthetic_data():
    rng = np.random.default_rng(SEED)
    cooler = rng.multivariate_normal([22.2, 57], [[1.65**2, -4], [-4, 5.1**2]], 6000)
    warmer = rng.multivariate_normal([26.5, 44.7], [[1.45**2, -2.4], [-2.4, 4**2]], 3600)
    return np.vstack([cooler, warmer])


def pdf_xy(fig, axis, point, page):
    x, y = fig.transFigure.inverted().transform(axis.transData.transform(point))
    return fitz.Point(float(x) * page.rect.width, float(1 - y) * page.rect.height)


def read_rgb(image, point, zoom):
    x, y = np.rint(np.array([point.x, point.y]) * zoom).astype(int)
    return np.median(image[y - 1:y + 2, x - 1:x + 2], axis=(0, 1)).astype(int)


def main():
    data = synthetic_data()
    mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42})
    fig = plt.figure(figsize=np.array(SIZE_MM) / 25.4)
    ax = fig.add_axes([0.307, 0.16, 0.675, 0.80])
    cax = fig.add_axes([0.132, 0.205, 0.030, 0.70])
    # Keep sparse cells distinct from the white background.
    colors = mpl.colormaps["YlOrRd"](np.linspace(0.29, 0.99, 256))
    cmap = mpl.colors.ListedColormap(colors)
    bins = ax.hexbin(*data.T, gridsize=GRID, extent=EXTENT, mincnt=1,
                     cmap=cmap, linewidths=0.22, edgecolors="face")
    counts = bins.get_array().astype(int)
    centers = bins.get_offsets()
    maximum = int(counts.max())
    # Explicit page geometry keeps translated boundary cells visible in PDF readers.
    polygons = centers[:, None, :] + bins.get_paths()[0].vertices[None, :, :]
    bins.remove()
    bins = PolyCollection(polygons, array=counts, cmap=cmap,
                          norm=mpl.colors.Normalize(1, maximum), edgecolors="face", linewidths=0.22)
    ax.add_collection(bins)
    ax.set(xlim=(14.6, 32.4), ylim=(24.5, 76.5),
           xlabel="Air temperature (°C)", ylabel="Relative humidity (%)")
    ax.set_xticks(np.arange(16, 33, 2))
    ax.set_yticks(np.arange(30, 71, 10))
    for spine in ax.spines.values():
        spine.set(visible=True, color="#000000", alpha=1, linewidth=0.8, linestyle="-")
    ax.tick_params(direction="out", width=0.7, length=3)
    rounded_ticks = [v for v in range(25, maximum, 25) if maximum - v >= 10]
    bar = fig.colorbar(bins, cax=cax, orientation="vertical", ticks=[1, *rounded_ticks, maximum])
    bar.solids.set_rasterized(False)
    bar.solids.set_edgecolor("face")
    bar.set_label("Observations per hexagon", labelpad=3)
    cax.yaxis.set_ticks_position("left")
    cax.yaxis.set_label_position("left")
    cax.tick_params(direction="out", width=0.7, length=2.5, pad=2.5)
    bar.outline.set(edgecolor="black", linewidth=0.8)
    fig.savefig(OUT / "chart.pdf")
    fig.canvas.draw()

    # A second assignment to the nearest hex center checks the count of every occupied cell.
    dx = (EXTENT[1] - EXTENT[0]) / GRID[0]
    dy = (EXTENT[3] - EXTENT[2]) / GRID[1]
    distance_scale = [1 / dx, 3**0.5 / dy]
    nearest = cKDTree(centers * distance_scale).query(data * distance_scale)[1]
    assert np.array_equal(np.bincount(nearest, minlength=len(centers)), counts)
    assert int(counts.sum()) == len(data)
    linear_rgb = ((colors[:, :3] + 0.055) / 1.055) ** 2.4
    linear_rgb = np.where(colors[:, :3] <= 0.04045, colors[:, :3] / 12.92, linear_rgb)
    assert np.all(np.diff(linear_rgb @ [0.2126, 0.7152, 0.0722]) <= 1e-7)

    with fitz.open(OUT / "chart.pdf") as doc:
        page = doc[0]
        mm = np.array([page.rect.width, page.rect.height]) * 25.4 / 72
        assert len(doc) == 1 and np.allclose(mm, SIZE_MM, atol=0.01)
        assert not page.get_images()
        fonts = page.get_fonts()
        assert fonts and all(doc.extract_font(font[0])[3] for font in fonts)
        for label in [ax.get_xlabel(), ax.get_ylabel(), cax.get_ylabel()]:
            assert label in page.get_text()
        zoom = 4
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
        image = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
        page.get_pixmap(dpi=160, alpha=False).save(OUT / "preview.png")
        for center, count in zip(centers, counts):
            cell = read_rgb(image, pdf_xy(fig, ax, center, page), zoom)
            expected = np.rint(np.array(cmap(bins.norm(count))[:3]) * 255).astype(int)
            assert max(abs(expected - cell)) <= 4
        samples = []
        for requested in [maximum * 0.08, maximum * 0.5, maximum * 0.93]:
            idx = int(np.argmin(abs(counts - requested)))
            value = int(counts[idx])
            cell = read_rgb(image, pdf_xy(fig, ax, centers[idx], page), zoom)
            bar_rgb = read_rgb(image, pdf_xy(fig, cax, (0.5, value), page), zoom)
            expected = np.rint(np.array(cmap(bins.norm(value))[:3]) * 255).astype(int)
            assert max(abs(expected - cell)) <= 4 and max(abs(expected - bar_rgb)) <= 4
            samples.append({"count": value, "hex_center": centers[idx].round(4).tolist(),
                            "pdf_hex_rgb": cell.tolist(), "pdf_colorbar_rgb": bar_rgb.tolist()})

        topleft = pdf_xy(fig, ax, (ax.get_xlim()[0], ax.get_ylim()[1]), page)
        bottomright = pdf_xy(fig, ax, (ax.get_xlim()[1], ax.get_ylim()[0]), page)
        # Inspect a small raster patch on each axis edge, away from any tick or corner.
        mid_x = (topleft.x + bottomright.x) / 2
        mid_y = (topleft.y + bottomright.y) / 2
        for x, y in [(topleft.x, mid_y), (bottomright.x, mid_y),
                     (mid_x, topleft.y), (mid_x, bottomright.y)]:
            col, row = np.rint([x * zoom, y * zoom]).astype(int)
            patch = image[row - 2:row + 3, col - 2:col + 3]
            assert np.any(np.all(patch == 0, axis=2))
        report = {
            "purpose": "Self-authored functional check using synthetic data, outside the paper holdout.",
            "seed": SEED, "observations": len(data), "occupied_hexagons": len(counts),
            "sum_of_counts": int(counts.sum()), "all_counts_verified_by_nearest_center": True,
            "pdf_hex_center_colors_verified": len(counts),
            "count_range": [int(counts.min()), maximum], "pdf_page_mm": mm.round(3).tolist(),
            "pdf_only_vector_art": True, "embedded_fonts": [font[3] for font in fonts],
            "count_scale": "linear, left vertical, darkest at highest count, empty bins white",
            "colorbar_ticks": cax.get_yticks().astype(int).tolist(),
            "low_mid_high_color_probes": samples, "exported_black_frame_edges_verified": 4,
            "hex_plot_table_columns": ["temperature_center_C", "relative_humidity_center_pct", "count"],
            "hex_plot_table": [[round(float(x), 6), round(float(y), 6), int(c)]
                               for (x, y), c in zip(centers, counts)],
        }
        (OUT / "check.json").write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
    plt.close(fig)


if __name__ == "__main__":
    main()
