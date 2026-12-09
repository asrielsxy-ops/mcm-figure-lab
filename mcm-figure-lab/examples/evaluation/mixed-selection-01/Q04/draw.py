"""Render the observed Q04 matrix: python draw.py input.csv output_folder

Dependencies: matplotlib, numpy, Pillow, PyMuPDF.
"""
import argparse
import csv
import hashlib
import json
from decimal import Decimal
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects
import numpy as np
from PIL import Image
import pymupdf


RATIOS = tuple(Decimal(x) / 100 for x in range(5, 31, 5))
CAPACITIES = tuple(range(50, 176, 25))
WIDTH, HEIGHT = 6.12, 4.96  # inches at intended print size
DPI = 600


def read_matrix(path):
    table = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for record in csv.DictReader(handle):
            coordinate = (int(record["capacity_per_species"]),
                          Decimal(record["growth_to_extension_ratio"]))
            if coordinate in table:
                raise ValueError(f"Duplicate coordinate {coordinate}")
            literal = record["decomposition_122d"].strip()
            if not Decimal(literal).is_finite() or format(Decimal(literal), ".3f") != literal:
                raise ValueError(f"Expected finite response to three decimal places: {literal}")
            table[coordinate] = literal
    if set(table) != {(capacity, ratio) for capacity in CAPACITIES for ratio in RATIOS}:
        raise ValueError("Expected one entry at every coordinate of the original 6 × 6 grid.")
    return [[table[capacity, ratio] for ratio in RATIOS] for capacity in CAPACITIES]


def srgb_luminance(rgb):
    channels = np.array(rgb[:3])
    linear = np.where(channels <= 0.04045, channels / 12.92,
                      ((channels + 0.055) / 1.055) ** 2.4)
    return float(linear @ [0.2126, 0.7152, 0.0722])


def axes_in_inches(fig, x, y, width, height):
    return fig.add_axes([x / WIDTH, y / HEIGHT, width / WIDTH, height / HEIGHT])


def render(csv_path, output):
    labels = read_matrix(csv_path)
    values = np.array(labels, dtype=float)
    normalization = mpl.colors.Normalize(values.min(), values.max())
    palette = mpl.colormaps["YlGn"]
    output.mkdir(parents=True, exist_ok=True)
    style = {"font.family": "DejaVu Sans", "font.size": 10, "axes.labelsize": 11,
             "text.color": "black", "pdf.fonttype": 42, "axes.labelcolor": "black",
             "axes.unicode_minus": False, "xtick.color": "black", "ytick.color": "black"}
    with mpl.rc_context(style):
        figure = plt.figure(figsize=(WIDTH, HEIGHT), facecolor="white")
        left, bottom, side = 0.72, 0.59, 4.23
        matrix = axes_in_inches(figure, left, bottom, side, side)
        scale = axes_in_inches(figure, left + side + 0.22, bottom, 0.15, side)
        edges = np.arange(7)
        mesh = matrix.pcolormesh(edges, edges, values, cmap=palette, norm=normalization,
                                 shading="flat", edgecolors="white", linewidth=1.0,
                                 antialiased=True, rasterized=False)
        matrix.set(xlim=(0, 6), ylim=(6, 0), aspect="equal",
                   xlabel="Ratio of growth to hyphal extension",
                   ylabel="Environmental capacity per species")
        centers = np.arange(6) + 0.5
        matrix.set_xticks(centers, [f"{x:.2f}" for x in RATIOS])
        matrix.set_yticks(centers, [str(x) for x in CAPACITIES])
        matrix.tick_params(length=0, pad=4, labelsize=10)
        matrix.xaxis.labelpad = 6
        matrix.yaxis.labelpad = 6
        for spine in matrix.spines.values():
            spine.set_visible(False)

        halo_cells = []
        for row, capacity in enumerate(CAPACITIES):
            for col, ratio in enumerate(RATIOS):
                value = values[row, col]
                fill = palette(normalization(value))
                typography = dict(ha="center", va="center", color="black", fontsize=10.8)
                # Stroke only beneath the searchable text in the darkest cells.
                if (srgb_luminance(fill) + 0.05) / 0.05 < 4.5:
                    ink_backing = matrix.text(col + 0.5, row + 0.5,
                                              labels[row][col], **typography)
                    ink_backing.set_path_effects([
                        patheffects.Stroke(linewidth=1.45, foreground="#f1f6e8")
                    ])
                    halo_cells.append([capacity, f"{ratio:.2f}"])
                matrix.text(col + 0.5, row + 0.5, labels[row][col], **typography)

        colorbar = figure.colorbar(mesh, cax=scale, ticks=np.arange(12.25, 14.26, 0.25),
                                   format="%.2f")
        # Vectorize the scale as contiguous strips, including its PDF export.
        colorbar.solids.set_rasterized(False)
        colorbar.solids.set_edgecolor("face")
        colorbar.outline.set_visible(False)
        scale.tick_params(length=2.5, width=0.6, pad=3.5, labelsize=9)
        colorbar.set_label("Decomposition at day 122", fontsize=10.5, labelpad=6)
        figure.savefig(output / "revised.png", dpi=DPI, facecolor="white")
        figure.savefig(output / "revised.pdf", facecolor="white")
        plt.close(figure)

    # Verify the exported words by their position, including cells with equal responses.
    with pymupdf.open(output / "revised.pdf") as document:
        page = document[0]
        assert not page.get_images(full=True), "PDF contains a raster image"
        words = page.get_text("words")
        pdf_cells = []
        for row in range(6):
            for col in range(6):
                x = (left + (col + 0.5) * side / 6) * 72
                y = (HEIGHT - bottom - side + (row + 0.5) * side / 6) * 72
                candidates = [item[4] for item in words if
                              abs((item[0] + item[2]) / 2 - x) < 3 and
                              abs((item[1] + item[3]) / 2 - y) < 3]
                if candidates != [labels[row][col]]:
                    raise ValueError(f"Cell ({row + 1}, {col + 1}) exported as {candidates}")
                pdf_cells.append(candidates[0])
        pdf_size = [round(page.rect.width, 2), round(page.rect.height, 2)]
    with Image.open(output / "revised.png") as image:
        size = image.size
        if min(size) < 2000:
            raise ValueError(f"Insufficient raster resolution: {size}")
    notes = {
        "source_file": csv_path.name,
        "source_sha256": hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        "reference": "2021 MCM A, team 2100454, Figure 26",
        "geometry": "6 × 6 flat, constant-fill vector quadrilaterals",
        "spatial_interpolation": False,
        "contours": False,
        "baseline_marker": False,
        "row_capacity_top_to_bottom": CAPACITIES,
        "column_growth_ratio_left_to_right": [f"{r:.2f}" for r in RATIOS],
        "response_as_printed_by_row": labels,
        "normalization": {"type": "linear", "minimum": values.min(), "maximum": values.max(),
                          "colormap": "YlGn"},
        "physical_unit": "Not specified in source",
        "numeric_text": {"color": "black", "pale_stroke_on_dark_fill": halo_cells},
        "validation": {"distinct_csv_coordinates": 36, "matched_pdf_words_at_expected_cells":
                       len(pdf_cells), "embedded_raster_images_in_pdf": 0,
                       "pdf_page_size_pt": pdf_size, "png_size_px": size, "png_dpi": DPI},
    }
    (output / "notes.json").write_text(json.dumps(notes, indent=2, ensure_ascii=False) + "\n",
                                      encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("output_dir", type=Path)
    arguments = parser.parse_args()
    render(arguments.csv_path, arguments.output_dir)
