import argparse
import csv
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import transforms


def load_quarters(folder):
    with (folder / "data.csv").open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    dates = [re.fullmatch(r"(\d{4})-Q([1-4])", row["quarter"]) for row in rows]
    if not all(dates):
        raise ValueError("Quarter names must use YYYY-Q1 through YYYY-Q4")
    quarter_index = [4 * int(date[1]) + int(date[2]) for date in dates]
    if any(b != a + 1 for a, b in zip(quarter_index, quarter_index[1:])):
        raise ValueError("Observations must contain consecutive calendar quarters")
    return rows, [(date[1], "Q" + date[2]) for date in dates]


def draw(folder, output):
    rows, dates = load_quarters(folder)
    x = list(range(len(rows)))
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8,
        "pdf.fonttype": 42,
        "axes.linewidth": 0.68,
        "xtick.direction": "out",
        "ytick.direction": "out",
    })
    figure, axes = plt.subplots(3, 1, figsize=(160 / 25.4, 110 / 25.4), sharex=True)
    figure.subplots_adjust(left=0.075, right=0.985, top=0.94, bottom=0.133, hspace=0.51)
    panels = [
        ("overnight_tourists_million", "Overnight tourists (million)", "#1675BD",
         (85, 336), [100, 150, 200, 250, 300],
         {"2020-Q1": 4, "2020-Q3": -4, "2024-Q1": 4, "2024-Q3": 4}),
        ("tourism_revenue_billion", "Tourism revenue (billion currency units)", "#BE5517",
         (177, 645), [200, 300, 400, 500, 600],
         {"2024-Q1": 4, "2024-Q3": -4}),
        ("accommodation_revenue_billion", "Accommodation revenue (billion currency units)", "#087C70",
         (42, 161), [50, 75, 100, 125, 150],
         {"2024-Q1": 4, "2024-Q3": 4}),
    ]
    year_groups = {}
    for index, (year, _) in enumerate(dates):
        year_groups.setdefault(year, []).append(index)
    for ax, (field, label, color, limits, yticks, marked) in zip(axes, panels):
        y = [float(row[field]) for row in rows]
        ax.set_xlim(-0.5, len(rows) - 0.5)
        ax.set_ylim(*limits)
        ax.set_yticks(yticks)
        ax.set_xticks(x)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#D9DEE1", linewidth=0.45)
        ax.grid(axis="x", color="#E5E8EA", linewidth=0.35, linestyle=(0, (2, 3)))
        for indices in list(year_groups.values())[1:]:
            ax.axvline(indices[0] - 0.5, color="#ABB3B6", linewidth=0.6, zorder=0)
        ax.plot(x, y, color=color, linewidth=1.4, marker="o", markersize=3.1,
                markeredgecolor="white", markeredgewidth=0.45, zorder=3)
        for idx, row in enumerate(rows):
            if row["quarter"] not in marked:
                continue
            shift = marked[row["quarter"]]
            ax.annotate(f"{y[idx]:g}", (idx, y[idx]), xytext=(0, shift),
                        textcoords="offset points", ha="center",
                        va="bottom" if shift > 0 else "top", fontsize=7,
                        color="#101820", zorder=4,
                        bbox=dict(boxstyle="square,pad=0.02", linewidth=0, facecolor="white"))
        ax.set_title(label, loc="left", fontsize=8.5, weight="bold", pad=3.5)
        ax.tick_params(axis="y", labelsize=7, pad=2.5, width=0.55, length=2.3)
        ax.tick_params(axis="x", length=0, labelsize=7.2, pad=3)
        for spine in ax.spines.values():
            spine.set_color("#000000")
            spine.set_linestyle("-")
            spine.set_alpha(1)
    bottom = axes[-1]
    bottom.set_xticks(x, [quarter for _, quarter in dates])
    bottom.tick_params(axis="x", length=2, width=0.55)
    year_transform = transforms.blended_transform_factory(bottom.transData, bottom.transAxes)
    for year, indices in year_groups.items():
        center = (indices[0] + indices[-1]) / 2
        bottom.annotate(year, (center, 0), xycoords=year_transform,
                        xytext=(0, -16), textcoords="offset points",
                        ha="center", va="top", fontsize=8, weight="bold")
    output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, format="pdf", facecolor="white")
    plt.close(figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    draw(args.input, args.output)
