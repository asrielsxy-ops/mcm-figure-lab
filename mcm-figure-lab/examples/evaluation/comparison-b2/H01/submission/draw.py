from __future__ import annotations

import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Wedge


HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "input" / "data.csv"
PDF = HERE / "chart.pdf"

# The same colors indicate the same within-region ranks in both panels.
RANK_COLORS = (
    "#006B70", "#DC7C35", "#8DB8D0", "#A69CBD",
    "#ABC698", "#E8CA83", "#97ACB8", "#CED1D3",
)
INK = "#172D32"
WIDTH, HEIGHT = 498, 166  # PDF points at intended print size


def read_regions(path):
    regions = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            share = Decimal(row["share_of_region_percent"])
            regions[row["region"]].append((row["location"], share))
    if len(regions) != 2:
        raise ValueError("Expected two regions")
    for region, rows in regions.items():
        if len(set(name for name, _ in rows)) != len(rows):
            raise ValueError(f"Duplicate location in {region}")
        if not 2 <= len(rows) <= len(RANK_COLORS):
            raise ValueError(f"Unsupported number of categories in {region}")
        if any(not value.is_finite() or value < 0 for _, value in rows):
            raise ValueError(f"Invalid shares for {region}")
        if sum(value for _, value in rows) != 100:
            raise ValueError(f"Shares for {region} must add to 100 percent")
        rows.sort(key=lambda item: item[1], reverse=True)
    return regions


def percent(value):
    # Keep every significant decimal digit and a consistent tenths place.
    digits = max(1, -value.normalize().as_tuple().exponent)
    return f"{value:.{digits}f}%"


def draw_panel(ax, left, region, rows):
    center = (left + 74, 75)
    radius, thickness = 62, 24
    ax.text(left + 122, 152, region, ha="center", va="center",
            fontsize=12, fontweight="bold", color=INK)

    start = Decimal(90)
    for rank, (location, share) in enumerate(rows):
        stop = start - share * Decimal("3.6")
        ax.add_patch(Wedge(center, radius, float(stop), float(start),
                           width=thickness, facecolor=RANK_COLORS[rank],
                           edgecolor="white", linewidth=0.65,
                           joinstyle="round"))
        start = stop

        y = 124 - rank * 14.0
        weight = "bold" if rank < 2 else "normal"
        ax.add_patch(Rectangle((left + 150, y - 3.4), 6.8, 6.8,
                               linewidth=0, facecolor=RANK_COLORS[rank]))
        ax.text(left + 162, y, location, va="center", ha="left",
                fontsize=8.9, fontweight=weight, color=INK)
        ax.text(left + 235, y, percent(share), va="center", ha="right",
                fontsize=8.9, fontweight=weight, color=INK)

    (first, first_share), (second, second_share) = rows[:2]
    ax.text(center[0], center[1] + 5.7, percent(first_share + second_share),
            va="center", ha="center", fontsize=16, fontweight="bold", color=INK)
    ax.text(center[0], center[1] - 9.1, f"{first} + {second}",
            va="center", ha="center", fontsize=7.5, color=INK)


def main():
    regions = read_regions(DATA)
    with plt.rc_context({"pdf.fonttype": 42, "font.family": "DejaVu Sans"}):
        fig = plt.figure(figsize=(WIDTH / 72, HEIGHT / 72), facecolor="white")
        ax = fig.add_axes((0, 0, 1, 1), xlim=(0, WIDTH), ylim=(0, HEIGHT))
        ax.set_aspect("equal")
        ax.set_axis_off()
        for index, (region, rows) in enumerate(regions.items()):
            draw_panel(ax, 1 + index * 249, region, rows)
        fig.savefig(PDF, metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)


if __name__ == "__main__":
    main()