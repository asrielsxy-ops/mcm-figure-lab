"""Compare the sixteen peer policy candidates on the original common scale."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np


COLORS = dict(zip((format(i, "04b") for i in range(16)), (
    "#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b",
    "#e377c2", "#7f7f7f", "#bcbd22", "#17becf", "#0166b2", "#de8f05",
    "#349966", "#993466", "#666699", "#996633")))
MM_PER_INCH = 25.4


def load_tracks(directory):
    values = {code: {} for code in COLORS}
    with (directory / "data.csv").open(encoding="utf-8-sig", newline="") as inp:
        for row in csv.DictReader(inp):
            code, year = row["program"], int(row["year"])
            if year in values[code]:
                raise ValueError(f"Duplicate observation: {code}, {year}")
            values[code][year] = float(row["index_approx"])
    years = sorted(values["0000"])
    if years != list(range(2025, 2045)) or any(sorted(v) != years for v in values.values()):
        raise ValueError("Expected 2025–2044 for all sixteen policy codes")
    return years, {code: [v[year] for year in years] for code, v in values.items()}


def separated_labels(ordered_values, gap, limits):
    """Spread labels symmetrically while preserving the end-value ranking."""
    steps = np.arange(len(ordered_values)) * gap
    offsets = np.asarray(ordered_values) - steps
    upward = np.maximum.accumulate(offsets)
    downward = np.minimum.accumulate(offsets[::-1])[::-1]
    offsets = np.clip((upward + downward) / 2, limits[0], limits[1] - steps[-1])
    return steps + offsets


def make_chart(years, tracks):
    fig, ax = plt.subplots(figsize=(160 / MM_PER_INCH, 114 / MM_PER_INCH))
    fig.subplots_adjust(left=.122, right=.857, bottom=.13, top=.973)
    ax.set(xlim=(years[0], years[-1]), ylim=(.50, .885),
           xlabel="Year", ylabel="Sustainability index",
           xticks=[2025, 2028, 2032, 2036, 2040, 2044],
           yticks=np.arange(.50, .851, .05))
    ax.set_axisbelow(True)
    ax.grid(axis="y", linewidth=.45, color="#DFDFDF")
    ax.tick_params(length=2.7, width=.7, pad=3.1, labelsize=8)
    for spine in ax.spines.values():
        spine.set(color="black", linewidth=.72)

    leaders = [max(tracks, key=lambda c: tracks[c][i]) for i in range(len(years))]
    for code, series in tracks.items():
        leading = code in leaders
        ax.plot(years, series, color=COLORS[code], label=code,
                linewidth=1.48 if leading else 1.00, zorder=4 if leading else 3)

    # Keep the displaced codes in a margin, away from the observed years.
    ranked = sorted(tracks, key=lambda c: tracks[c][-1])
    end_values = [tracks[c][-1] for c in ranked]
    y_min, y_max = ax.get_ylim()
    height_points = ax.get_position().height * fig.get_figheight() * 72
    gap = 10.6 * (y_max-y_min) / height_points
    positions = separated_labels(end_values, gap, (y_min+.008, y_max-.010))
    x_axis_y_data = ax.get_yaxis_transform()
    leaders_xy = [[(1, y), (1.055, ty), (1.070, ty)] for y, ty in zip(end_values, positions)]
    ax.add_collection(LineCollection(leaders_xy, colors=[COLORS[c] for c in ranked],
                                    linewidths=.78, transform=x_axis_y_data, clip_on=False),
                      autolim=False)
    for code, y in zip(ranked, positions):
        label = ax.text(1.080, y, code, transform=x_axis_y_data, va="center",
                        fontsize=7.85, fontweight="bold" if code in leaders else "normal",
                        color="#222222", clip_on=False)
        label.set_gid(f"code-{code}")

    change_index = next(i for i in range(1, len(years)) if leaders[i] != leaders[i-1])
    first_year = years[change_index]
    new_leader = leaders[change_index]
    value = tracks[new_leader][change_index]
    ax.scatter(first_year, value, s=15, facecolor="white", edgecolor=COLORS[new_leader],
               linewidth=1.03, zorder=5)
    ax.annotate(str(first_year), xy=(first_year, value), xytext=(-4, 12),
                textcoords="offset points", ha="right", va="bottom", size=8,
                arrowprops={"arrowstyle": "-", "linewidth":.61, "color":"#484848",
                            "shrinkA":1.3, "shrinkB":2.2}, zorder=6)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    with plt.rc_context({"font.family":"DejaVu Sans", "font.size":9, "pdf.fonttype":42}):
        fig = make_chart(*load_tracks(args.input))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(args.output, metadata={"CreationDate":None, "ModDate":None})
        plt.close(fig)


if __name__ == "__main__":
    main()
