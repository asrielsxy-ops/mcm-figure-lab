"""Draw annual energy-use intensity against horizontal overhang length."""

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


# City names, colours and symbols stay consistent across the figure.
STYLES = {
    "Shanghai": ("#B74802", "D", "-"),
    "Singapore": ("#005FA8", "o", "--"),
    "Miami": ("#E38931", ">", "-"),
    "Cairo": ("#00856E", "s", "-"),
    "Los Angeles": ("#6956B4", "v", "-"),
    "Tokyo": ("#AD4C99", "o", "-"),
    "Beijing": ("#5A962D", "^", "-"),
    "Madrid": ("#258C9F", "<", "-"),
    "London": ("#967148", "h", "-"),
    "Tromsø": ("#647A90", "X", "-"),
}
FOCUS = ("Shanghai", "Singapore")


def draw(data_dir, output):
    with (data_dir / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    lengths = sorted({float(row["overhang_m"]) for row in rows})
    data = {city: {} for city in STYLES}
    for row in rows:
        cell = row["annual_EUI_kWh_per_m2_yr"].strip()
        data[row["city"]][float(row["overhang_m"])] = float(cell) if cell else np.nan

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.4,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.edgecolor": "#000000",
        "axes.linewidth": 0.7,
        "xtick.direction": "out",
        "ytick.direction": "out",
    })
    fig = plt.figure(figsize=(160 / 25.4, 113 / 25.4))
    ax = fig.add_axes([0.132, 0.141, 0.842, 0.696])
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DEE2E4", linewidth=0.45)

    # Highlight the two tested lengths bracketing the change in ordering.
    diffs = [data[FOCUS[0]].get(x, np.nan) - data[FOCUS[1]].get(x, np.nan)
             for x in lengths]
    for left, right, left_diff, right_diff in zip(lengths, lengths[1:], diffs, diffs[1:]):
        if left_diff * right_diff < 0:
            ax.axvspan(left, right, facecolor="#F3F1E9", zorder=0)

    handles = {}
    for city, (color, marker, line_style) in STYLES.items():
        values = [data[city].get(x, np.nan) for x in lengths]
        focus = city in FOCUS
        line, = ax.plot(lengths, values, color=color, label=city,
                        linewidth=1.85 if focus else 1.0, linestyle=line_style,
                        marker=marker, markersize=4.6 if focus or city == "Tokyo" else 3.0,
                        markerfacecolor=("none" if city == "Tokyo" else
                                         "white" if city == "Singapore" else color),
                        markeredgecolor=color, markeredgewidth=0.95 if focus else 0.45,
                        zorder=4 if focus else 3 if city == "Tokyo" else 2)
        handles[city] = line

    # Separate nearby numeric labels in display points, preserving each point's location.
    right_x = lengths[-1]
    endpoints = sorted((values[right_x], city) for city, values in data.items()
                       if np.isfinite(values.get(right_x, np.nan)))
    numeric_values = [value for record in data.values() for value in record.values()
                      if np.isfinite(value)]
    ax.set_ylim(np.floor(min(numeric_values) / 5) * 5 - 5,
                np.ceil(max(numeric_values) / 5) * 5 + 4)
    ax.set_xlim(lengths[0] - 0.15, right_x + 0.18)
    fig.canvas.draw()
    y_scale = ax.bbox.height / np.diff(ax.get_ylim())[0] * 72 / fig.dpi
    for i, (value, city) in enumerate(endpoints):
        offset_y = 0
        if i and (value - endpoints[i - 1][0]) * y_scale < 10:
            offset_y = 2.6
        if i + 1 < len(endpoints) and (endpoints[i + 1][0] - value) * y_scale < 10:
            offset_y = -2.6
        ax.annotate(f"{value:.0f}", (right_x, value), (6, offset_y),
                    textcoords="offset points", ha="left", va="center", color="#171717",
                    fontsize=8.2)
    for city in FOCUS:
        value = data[city][lengths[0]]
        ax.annotate(f"{value:.0f}", (lengths[0], value), (-4, 2),
                    textcoords="offset points", ha="right", va="center",
                    color=STYLES[city][0], fontsize=8.2)

    ax.set_xticks(lengths, [f"{x:g}" for x in lengths])
    ax.set_yticks(np.arange(np.ceil(ax.get_ylim()[0] / 10) * 10, ax.get_ylim()[1], 10))
    ax.tick_params(length=3.1, width=0.65, pad=3)
    ax.set_xlabel("Horizontal overhang length (m)", labelpad=6.0)
    ax.set_ylabel("Annual energy use intensity (kWh/m²/yr)", labelpad=5.3)
    for spine in ax.spines.values():
        spine.set_color("#000000")
        spine.set_alpha(1)
        spine.set_linestyle("-")
    legend_order = ["Shanghai", "Singapore", "Miami", "Cairo", "Los Angeles",
                    "Tokyo", "Beijing", "Madrid", "London", "Tromsø"]
    fig.legend(handles=[handles[city] for city in legend_order],
               loc="center", bbox_to_anchor=(0.52, 0.923), ncol=5,
               fontsize=8.3, frameon=False, columnspacing=1.25, handlelength=2.1,
               handletextpad=0.43, labelspacing=0.52)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, format="pdf", metadata={"Title": "Overhang length and annual energy use intensity",
                                               "CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().with_name("reviewed.pdf"))
    args = parser.parse_args()
    draw(args.input, args.output)
