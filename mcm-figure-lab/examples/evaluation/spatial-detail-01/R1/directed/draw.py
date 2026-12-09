"""Draw five years of quarterly tourism records in three-dimensional coordinates."""
import argparse
from itertools import product
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from mpl_toolkits.mplot3d import proj3d
import numpy as np
import pandas as pd


# Each label carries the source unit. The depth coordinate is categorical.
SERIES = {
    "overnight_tourists_million": ("Overnight tourists (million)", 1, "#14778D", "o"),
    "tourism_revenue_billion": ("Tourism revenue (billion)", 2, "#CB581A", "D"),
    "accommodation_revenue_billion": ("Accommodation revenue (billion)", 0, "#7956A4", "s"),
}


def draw(input_dir, output):
    data = pd.read_csv(input_dir / "data.csv")
    periods = pd.PeriodIndex(data["quarter"].str.replace("-", "", regex=False), freq="Q")
    data.index = periods
    data = data.sort_index()
    periods = data.index
    x_values = np.array([p.ordinal - periods[0].ordinal for p in periods])
    left = x_values.min() - 0.50
    right = x_values.max() + 0.44
    max_value = 100 * np.ceil(data[list(SERIES)].max().max() / 100)
    levels = np.arange(0, max_value + 1, 100)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42})
    fig = plt.figure(figsize=(160 / 25.4, 117 / 25.4))
    ax = fig.add_axes([0, -0.14, 1, 1.48], projection="3d", proj_type="ortho")
    ax.set_axis_off()
    ax.set(xlim=(left, right), ylim=(0, 2), zlim=(0, max_value))
    ax.set_box_aspect((5.6, 1.22, 1.92))
    ax.view_init(elev=16, azim=-85)
    fig.canvas.draw()
    projection = ax.get_proj()

    # Fit the actual 3-D drawing into the upper part of the paper figure.
    corners = np.array(list(product((left, right), (0, 2), (0, max_value)))).T
    raw_x, raw_y, _ = proj3d.proj_transform(*corners, projection)
    lower = fig.transFigure.transform((0.120, 0.44))
    upper = fig.transFigure.transform((0.922, 0.925))
    scale = min((upper[0] - lower[0]) / np.ptp(raw_x),
                (upper[1] - lower[1]) / np.ptp(raw_y))
    target = (lower + upper) / 2
    middle = np.array([(min(raw_x) + max(raw_x)) / 2, (min(raw_y) + max(raw_y)) / 2])
    ax.viewLim.set_points(np.array([middle + (corner - target) / scale
                                    for corner in ax.bbox.get_points()]))

    def to_figure(x, y, z):
        px, py, _ = proj3d.proj_transform(x, y, z, projection)
        return fig.transFigure.inverted().transform(ax.transData.transform((px, py)))

    def label(x, y, z, string, dx=0, dy=0, **kwargs):
        px, py = to_figure(x, y, z)
        fig.text(px + dx, py + dy, string, **kwargs)

    def line(x, y, z, color, width, **kwargs):
        ax.plot(x, y, z, color=color, linewidth=width, clip_on=False, **kwargs)

    # The grid turns across both vertical walls. Its height stays constant.
    for z in levels:
        ink = "#000000" if z == 0 else "#D0D6D8"
        line([left, left], [0, 2], [z, z], ink, 0.55)
        line([left, right], [2, 2], [z, z], ink, 0.55)
        label(left, 0, z, f"{z:.0f}", dx=-0.013, ha="right", va="center", fontsize=7)
    line([left, left], [0, 0], [0, max_value], "#000000", 0.7)
    for depth in [0, 1]:
        line([left, right], [depth, depth], [0, 0], "#000000" if depth == 0 else "#BBC3C6", .6)
    for x, quarter in zip(x_values, periods.quarter):
        line([x, x], [0, 2], [0, 0], "#A6AEB1" if quarter == 1 else "#DFE3E5", .45)
        label(x, 0, 0, str(quarter), dy=-0.013, ha="center", va="top", fontsize=6.7)
    for year in periods.year.unique():
        x = np.mean(x_values[periods.year == year])
        label(x, 0, 0, str(year), dy=-0.049, fontsize=8, ha="center", va="top")
    fig.text(0.052, 0.935, "Value in series units",
          fontsize=7.5, ha="left", va="bottom")
    label(left, 0, 0, "Quarter", dx=-0.017, dy=-0.013,
          fontsize=6.7, ha="right", va="top")

    # Faint, local guides give each closer lane its own horizontal reading level.
    for depth, heights, ink in [(0, [100, 200], "#CFC5DA"), (1, [100, 200, 300], "#B9D4D8")]:
        for height in heights:
            line([left, right], [depth, depth], [height, height], ink, 0.45, linestyle=(0, (2, 4)))
    scale_labels = [
        (0, (100,), "#7956A4"),
        (1, (100, 200), "#146E80"),
        (2, (200, 300, 400, 500, 600), "#B54E16"),
    ]
    for depth, heights, ink in scale_labels:
        for height in heights:
            label(right, depth, height, str(height), dx=0.007, va="center",
                  ha="left", fontsize=6.4, color=ink)

    for key, (_, depth, color, marker) in SERIES.items():
        line(x_values, np.full(len(x_values), depth), data[key], color, 1.45,
             marker=marker, markersize=3.0, markeredgewidth=0.42, markeredgecolor="white")

    # Keep the four requested cross-sections legible at the publication width.
    # The colored keys also identify the three lanes above.
    selected = pd.PeriodIndex(["2020Q1", "2020Q3", "2024Q1", "2024Q3"], freq="Q")
    columns = [0.525, 0.659, 0.820, 0.948]
    x_start, x_end = 0.052, 0.975
    for x, period in zip(columns, selected):
        fig.text(x, 0.301, f"{period.year} Q{period.quarter}", fontsize=7.8,
                 ha="center", va="center", weight="bold")
    fig.text(x_start, 0.301, "Quarterly estimates", fontsize=7.9, weight="bold", va="center")
    for y, ink in [(0.278, "#6A7478"), (0.107, "#AAB2B4")]:
        fig.add_artist(Line2D([x_start, x_end], [y, y], transform=fig.transFigure,
                              color=ink, linewidth=0.55))
    for y, (key, (name, _, color, marker)) in zip([0.245, 0.190, 0.135], SERIES.items()):
        fig.add_artist(Line2D([x_start, x_start + .041], [y, y],
                              transform=fig.transFigure, color=color, linewidth=1.4))
        fig.add_artist(Line2D([x_start + .0205], [y], transform=fig.transFigure,
                              marker=marker, markersize=4, color=color, linestyle="None"))
        fig.text(x_start + 0.052, y, name, va="center", fontsize=7.6)
        for x, period in zip(columns, selected):
            fig.text(x, y, f"{data.loc[period, key]:.0f}", fontsize=8.2, ha="center", va="center")
    fig.text(x_start, 0.056, "Revenues are in billions of currency units. Reading uncertainty is about 10 in each series’ units.",
             fontsize=7.05, color="#41494C", va="center")

    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    draw(args.input, args.output)
