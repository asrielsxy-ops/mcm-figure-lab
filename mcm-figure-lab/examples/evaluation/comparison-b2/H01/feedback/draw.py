"""Draw both H01 regional compositions at 160 mm width using the tested rank palette."""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
import numpy as np


HERE = Path(__file__).resolve().parent
RANK_COLORS = ("#006B70", "#DC7C35", "#8DB8D0", "#A69CBD",
               "#ABC698", "#E8CA83", "#97ACB8", "#CED1D3")
INK = "#172D32"
WIDTH = 160 / 25.4 * 72
HEIGHT = 229
RADIUS, HOLE = 98, 33
CENTERS = {"Australia": (102.5, 109), "Southeast Asia": (WIDTH - 102.5, 109)}


def load(path):
    regions = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            share = Decimal(row["share_of_region_percent"])
            regions[row["region"]].append((row["location"], share))
    if set(regions) != set(CENTERS):
        raise ValueError("Expected the two H01 regions")
    for region, rows in regions.items():
        if (len(rows) != len(RANK_COLORS) or len({key for key, _ in rows}) != len(rows)
                or any(not v.is_finite() or v <= 0 for _, v in rows)
                or sum(v for _, v in rows) != 100):
            raise ValueError(f"Invalid category shares for {region}")
        rows.sort(key=lambda item: item[1], reverse=True)
    return regions


def percent(value):
    digits = max(1, -value.normalize().as_tuple().exponent)
    return f"{value:.{digits}f}%"


def radial(angle):
    return np.array([np.cos(np.deg2rad(angle)), np.sin(np.deg2rad(angle))])


def slim_label_radius(text, span_deg, fontsize):
    """Try radial positions and retain the greatest clearance around the printed label."""
    extent = TextPath((0, 0), text, size=fontsize,
                      prop=FontProperties(family="DejaVu Sans")).get_extents()
    half_width, half_height = extent.width / 2, extent.height / 2
    half_angle = np.deg2rad(span_deg / 2)
    candidates = np.arange(HOLE, RADIUS, .25)
    near, far = candidates - half_width, candidates + half_width
    margins = np.minimum.reduce([
        near - HOLE,
        RADIUS - np.hypot(far, half_height),
        near * np.sin(half_angle) - half_height * np.cos(half_angle),
    ])
    best = int(np.argmax(margins))
    return float(candidates[best]) if margins[best] >= .85 else None


def draw_panel(ax, region, rows):
    center = np.array(CENTERS[region])
    start = 0.0
    for rank, (name, share) in enumerate(rows):
        stop = start - float(share) * 3.6
        mid = (start + stop) / 2
        direction = radial(mid)
        ax.add_patch(Wedge(center, RADIUS, stop, start, width=RADIUS - HOLE,
                           facecolor=RANK_COLORS[rank], edgecolor="white", linewidth=.55))
        slim = share < 7
        label = name + (" " if slim else "\n") + percent(share)
        point_size = 7.7 if slim else 9.0
        text_r = slim_label_radius(label, start - stop, point_size) if slim else 68.0
        if text_r is None:
            tip = center + (RADIUS - 1.2) * direction
            side = 1 if direction[0] >= 0 else -1
            label_start = center + (RADIUS + 7.5) * direction + [side * 2, 0]
            ax.plot([tip[0], label_start[0] - side * 2], [tip[1], label_start[1]],
                    color="#52646A", linewidth=.65, solid_capstyle="round")
            ax.text(*label_start, label, va="center",
                    ha="left" if side == 1 else "right", fontsize=point_size, color=INK)
        else:
            location = center + text_r * direction
            rotation = (mid + 90) % 180 - 90 if slim else 0
            ax.text(*location, label, ha="center", va="center",
                    fontsize=point_size, linespacing=1.10,
                    rotation=rotation, rotation_mode="anchor",
                    fontweight="bold" if rank < 2 else "normal",
                    color="white" if rank == 0 else INK)
        start = stop

    (a, first), (b, second) = rows[:2]
    ax.text(*center + [0, 4.0], percent(first + second), fontsize=13.7, fontweight="bold",
            ha="center", va="center", color=INK)
    ax.text(*center + [0, -7.6], f"{a} + {b}", fontsize=7.0, ha="center", va="center", color=INK)
    ax.text(center[0], 219, region, fontsize=10.8, fontweight="bold",
            ha="center", va="center", color=INK)


def draw(data, out):
    regions = load(data)
    out.mkdir(parents=True, exist_ok=True)
    with plt.rc_context({"pdf.fonttype": 42, "font.family": "DejaVu Sans"}):
        fig = plt.figure(figsize=(WIDTH / 72, HEIGHT / 72), facecolor="white")
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, WIDTH), ylim=(0, HEIGHT), aspect="equal")
        ax.set_axis_off()
        for region in CENTERS:
            draw_panel(ax, region, regions[region])
        fig.savefig(out / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
        fig.savefig(out / "preview.png", dpi=180)
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE.parent / "input" / "data.csv")
    parser.add_argument("--output-dir", type=Path, default=HERE)
    args = parser.parse_args()
    draw(args.data, args.output_dir)
