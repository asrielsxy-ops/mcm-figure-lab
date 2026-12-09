"""Redraw the original angular-day/radial-level chart from digitized coordinates."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle
import numpy as np


ROOT = Path(__file__).resolve().parent
FONT = next((name for name in ("Times New Roman", "Liberation Serif", "DejaVu Serif")
             if name in font_manager.get_font_names()), "serif")
CENTER_X, CENTER_Y, PX_PER_M = 297, 445, 1.85


def polar_xy(day, height):
    angle = np.deg2rad(day)
    radius = np.asarray(height) * PX_PER_M
    return CENTER_X + radius * np.cos(angle), CENTER_Y - radius * np.sin(angle)


def series(ax, x, y, lake, marker_mask):
    is_mead = lake == "Mead"
    color = "#515151" if is_mead else "#ff0000"
    ax.plot(x, y, color=color, lw=0.95, zorder=3)
    # Both symbols in the source are half-filled from the right.
    marker_color = "#0000ff" if is_mead else "#ff0000"
    ax.plot(x[marker_mask], y[marker_mask], ls="none", marker="D" if is_mead else "*",
            ms=7.4 if is_mead else 10.4, fillstyle="right", markerfacecolor=marker_color,
            markerfacecoloralt="white", markeredgecolor=marker_color,
            markeredgewidth=0.8, zorder=4)


def main():
    with (ROOT / "polar_trace.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    width, height = 750, 616
    fig = plt.figure(figsize=(width / 72, height / 72), dpi=72)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
    ax.set_axis_off()

    def label(x, y, text, size=26, ha="center", **kwargs):
        ax.text(x, y, text, fontsize=size, family=FONT, ha=ha, va="center", **kwargs)

    angles = np.linspace(-10, 105, 580)
    for level in range(10, 191, 10):
        outer = level == 190
        major = level % 20 == 0
        shade = "#000000" if outer else "#808080" if major else "#aaaaaa"
        style = "-" if outer or major else (0, (3, 3))
        ax.plot(*polar_xy(angles, level), color=shade, linestyle=style,
                lw=0.70 if outer or major else 0.53)
    for angle in range(-10, 106, 5):
        edge = angle == -10
        major = angle % 10 == 0
        ax.plot(*polar_xy(angle, [10, 190]), lw=0.66 if major or edge else 0.46,
                color="#333333" if edge else "#808080" if major else "#a2a2a2",
                ls="-" if major or edge else (0, (3, 3)))
    for angle, x, y in [(-10, 675, 508), (0, 670, 445), (10, 672, 381),
                         (20, 655, 321), (30, 627, 245), (40, 591, 193),
                         (50, 547, 149), (60, 494, 112), (70, 421, 85),
                         (80, 360, 67), (90, 297, 62), (100, 234, 67)]:
        label(x, y + 2, str(angle), size=28)
    label(600, 160, "time/day", size=36, ha="left")
    ax.plot([127.5, 127.5], [93.5, 445.3], color="black", lw=0.9)
    for level in range(0, 191, 10):
        y = CENTER_Y - level * PX_PER_M
        major = level % 20 == 0
        ax.plot([114 if major else 121, 127.5], [y, y], color="black", lw=0.85)
        if major:
            # The source's tick-label column clips the hundreds digit.
            visible_text = str(level)[-2:] if level >= 100 else str(level)
            label(104, y + 2, visible_text, size=28, ha="right")
    label(49, 273, "water level of two lakes/m", size=31, rotation=90)
    for lake in ("Mead", "Powell"):
        selected = [r for r in rows if r["lake"] == lake]
        days = [float(r["angular_day_digitized"]) for r in selected]
        levels = [float(r["radial_m_digitized"]) for r in selected]
        markers = np.array([r["visible_marker"] == "1" for r in selected])
        series(ax, *polar_xy(days, levels), lake, markers)
    cyan = "#00b0f0"
    ax.plot([289.7, 300.2], [93.8, 426], color=cyan, lw=1.55, ls=(0, (5, 4, 1.6, 4)),
            zorder=5)
    # The arrow-like cyan burst is drawn where it appears in the reference.
    # The text retains the authors' reported threshold.
    ax.scatter([295], [331], marker=(13, 1, 5), s=280, c=cyan, lw=0.6, zorder=6)
    ax.scatter([290], [333], marker=(8, 1, 14), s=145, c=cyan, lw=0.5, zorder=6)
    label(211, 319.5, "Time=91,", size=26)
    label(211, 349.5, "height=69m", size=26)
    ax.add_patch(Rectangle((256.5, 526.5), 381, 76, fill=False, edgecolor="black", lw=1))
    for lake, y in (("Mead", 546.6), ("Powell", 582.3)):
        series(ax, np.array([260, 292, 325]), np.array([y] * 3), lake,
               np.array([False, True, False]))
        label(332, y + 2, f"height of Lake {lake} / m", size=29, ha="left")
    fig.savefig(ROOT / "redraw.pdf", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
