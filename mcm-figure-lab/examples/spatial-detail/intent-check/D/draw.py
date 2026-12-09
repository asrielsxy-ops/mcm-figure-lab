"""Draw the annual cooling-water retrofit proposals on a shared monetary scale."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import matplotlib.patheffects as effects
import numpy as np


HERE = Path(__file__).resolve().parent
CAPS = (25, 40)
SERIES = [
    ("capital_outlay", "Capital outlay", "#267AB2"),
    ("first_year_receipts", "Year 1 receipts", "#F19A26"),
    ("first_year_net", "Year 1 net", "#269A71"),
]


def main():
    with (HERE / "data.csv").open(newline="", encoding="utf-8-sig") as file:
        records = list(csv.DictReader(file))
    y = np.arange(len(records))
    values = {key: np.array([float(row[key]) for row in records])
              for key, _, _ in SERIES}
    fig, ax = plt.subplots(figsize=(160 / 25.4, 95 / 25.4))
    fig.subplots_adjust(left=.13, right=.978, bottom=.16, top=.885)
    ax.set(ylim=(len(y)-.48, -.48), yticks=y, yticklabels=[r["plan"] for r in records],
           xlim=(0, 100), xticks=np.arange(0, 101, 10), xlabel="Amount (10,000 yuan)")
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#DFE3E4", linewidth=.45)
    ax.tick_params(axis="y", length=0, pad=5)
    ax.tick_params(axis="x", length=2.5, pad=3)
    for spine in ax.spines.values():
        spine.set(color="black", linewidth=.8, linestyle="-", alpha=1)
    tracks = .23
    for i, (field, label, color) in enumerate(SERIES):
        ax.barh(y + (i-1)*tracks, values[field], height=.173,
                label=label, color=color, zorder=2)
    for row, receipt in enumerate(values["first_year_receipts"]):
        ax.annotate(f"{receipt:g}", (receipt, row), xytext=(3, 0),
                    textcoords="offset points", va="center", fontsize=7.8)
    for cap in CAPS:
        for ypos in y-tracks:
            marker = ax.vlines(cap, ypos-.103, ypos+.103, color="#262626",
                               linewidth=.95, zorder=4)
            marker.set_path_effects([effects.withStroke(linewidth=2.1, foreground="white")])
        valid = np.flatnonzero(values["capital_outlay"] <= cap)
        winner = valid[np.argmax(values["first_year_net"][valid])]
        net = values["first_year_net"][winner]
        ax.annotate(f"{net:g}  (cap {cap})", (net, winner+tracks), xytext=(3, 0),
                    textcoords="offset points", va="center", fontsize=7.8)
    bars, names = ax.get_legend_handles_labels()
    mark = Line2D([], [], color="#262626", marker="|", linestyle="none", markersize=7)
    ax.legend([*bars, mark], [*names, "Capital limits (25, 40)"], ncol=4, frameon=False,
              bbox_to_anchor=(0, 1.022), loc="lower left", borderaxespad=0,
              handlelength=1.35, handletextpad=.45, columnspacing=1.15, fontsize=7.8)
    fig.savefig(HERE / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    with plt.rc_context({"font.family":"DejaVu Sans", "font.size":8.5, "pdf.fonttype":42}):
        main()
