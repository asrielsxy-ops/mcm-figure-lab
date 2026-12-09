"""Plot both expected outputs for the observed freight failure configurations."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.colors as colors
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter


def load_grid(folder):
    with (folder / "data.csv").open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    p = sorted({float(row["carrier_failure_probability"]) for row in rows})
    rate = sorted({float(row["elevator_failures_per_year"]) for row in rows})
    values = {}
    for row in rows:
        key = float(row["elevator_failures_per_year"]), float(row["carrier_failure_probability"])
        if key in values:
            raise ValueError(f"Multiple results for {key}")
        values[key] = float(row["expected_completion_years"]), float(row["expected_cost_billion_usd"])
    # Missing grid points must not be silently treated as measured values.
    results = np.array([[values[r, probability] for probability in p] for r in rate])
    return np.array(p) * 100, np.array(rate), results


def edges(samples):
    midpoints = (samples[:-1] + samples[1:]) / 2
    return np.r_[2 * samples[0] - midpoints[0], midpoints, 2 * samples[-1] - midpoints[-1]]


def draw_panel(fig, ax, bar, p, rate, values, palette, title, ticks):
    cmap = colors.LinearSegmentedColormap.from_list("output", palette)
    norm = colors.Normalize(values.min(), values.max())
    mesh = ax.pcolormesh(edges(p), edges(rate), values, cmap=cmap, norm=norm,
                         shading="flat", edgecolors="white", linewidths=.6, rasterized=False)
    for row, y in enumerate(rate):
        for col, x in enumerate(p):
            value = values[row, col]
            ax.text(x, y, f"{value:.1f}", ha="center", va="center", fontsize=6.1,
                    color="black")
    ax.set_title(title, fontsize=10, pad=6)
    ax.set_xticks(p, [f"{x:g}" for x in p])
    ax.set_yticks(rate, [f"{y:.1f}" for y in rate])
    ax.tick_params(length=2.8, width=.7, pad=3)
    cbar = fig.colorbar(mesh, cax=bar, ticks=ticks, format=FuncFormatter(lambda v, _: f"{v:g}"))
    cbar.solids.set_rasterized(False)
    cbar.solids.set_edgecolor("face")
    cbar.outline.set_edgecolor("black")
    cbar.outline.set_linewidth(.65)
    cbar.ax.tick_params(labelsize=7.2, length=2.1, width=.65, pad=2.5)


def draw(folder, output):
    p, rate, results = load_grid(folder)
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans"],
        "font.size": 8.5, "axes.labelsize": 9, "axes.edgecolor": "#000000",
        "axes.linewidth": .8, "axes.unicode_minus": False, "pdf.fonttype": 42,
    })
    fig = plt.figure(figsize=(160 / 25.4, 75 / 25.4))
    y0, height = .191, .695
    left = fig.add_axes([.092, y0, .327, height])
    left_bar = fig.add_axes([.431, y0, .012, height])
    right = fig.add_axes([.518, y0, .366, height], sharey=left)
    right_bar = fig.add_axes([.896, y0, .012, height])
    left.set_ylabel("Elevator failures per year", labelpad=4)
    right.tick_params(axis="y", left=False, labelleft=False)
    draw_panel(fig, left, left_bar, p, rate, results[:, :, 0],
               ["#F5FCFF", "#8DE1FF", "#2BC3FF", "#168FF3", "#3577E8"],
               "Expected completion time (yr)", [165, 167, 169])
    draw_panel(fig, right, right_bar, p, rate, results[:, :, 1],
               ["#FFFAF0", "#FFDE83", "#FFB43E", "#F78A1A", "#D45515"],
               "Expected total cost (billion USD)", [50000, 50500, 51000, 51500])
    fig.text(.487, .040, "Rocket failure probability per flight (%)", ha="center", fontsize=9)
    fig.savefig(output, format="pdf", metadata={"CreationDate": None, "ModDate": None,
                                                "Title": "Expected completion time and total cost under transport failures"})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default=Path(__file__).resolve().parent, type=Path)
    parser.add_argument("--output", default=Path(__file__).resolve().with_name("reviewed.pdf"), type=Path)
    args = parser.parse_args()
    draw(args.input, args.output)

