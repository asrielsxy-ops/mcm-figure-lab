"""Rebuild Figure 2 from the same page's Table 2. Run: python redraw.py"""
import csv
from decimal import Decimal
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
INK = "#1F3440"
SECONDARY = "#455B65"
# The same water-sector key occurs in the companion two-level chart.
SECTORS = [("Residential", "#448FBE"), ("Industrial", "#C28640"), ("Agricultural", "#36835F")]
D = Decimal
with (HERE / "table2.csv").open(encoding="utf-8-sig", newline="") as source:
    rows = list(csv.DictReader(source))
columns = [[D(r[name.lower()+"_tons_per_day"]) for r in rows] for name, _ in SECTORS]
columns = [values + [sum(values)] for values in columns]
totals = [sum(col) for col in zip(*columns)]
assert totals[-1] == D("194098737.17")
assert totals[0] == D("105276093.13")
assert all(sum(values[:-1]) == values[-1] for values in columns)

with mpl.rc_context({"font.family":"DejaVu Sans", "font.size":10, "text.color":INK,
                     "axes.labelcolor":SECONDARY, "xtick.color":INK, "ytick.color":SECONDARY,
                     "pdf.fonttype":42, "axes.unicode_minus":False}):
    fig, ax = plt.subplots(figsize=(7.45, 4.40), facecolor="white")
    fig.subplots_adjust(left=.095, right=.982, top=.79, bottom=.14)
    fig.text(.057, .95, "Daily water use in five states, 2020", fontsize=17,
             weight="bold", va="top")
    fig.text(.057, .867, "Million tons per day", fontsize=10.2, color=SECONDARY, va="center")
    marks = [Patch(facecolor=color, label=sector) for sector, color in SECTORS]
    fig.legend(handles=marks, loc="center right", bbox_to_anchor=(.981,.867), ncol=3,
               frameon=False, handlelength=.86, handletextpad=.41, columnspacing=1.0, fontsize=9.5)
    x = np.array([0,1,2,3,4,5.45])
    baseline = np.zeros(len(x))
    for (_, color), values in zip(SECTORS, columns):
        heights = np.array([float(v/1_000_000) for v in values])
        ax.bar(x, heights, bottom=baseline, color=color, width=.51,
               edgecolor="none", zorder=3)
        baseline += heights
    ax.axvline(4.73, color="#C4D2D4", linestyle=(0,(2,3)), lw=.7)
    for x_i, total in zip(x, totals):
        h=float(total/1_000_000)
        ax.text(x_i, h+3.1, f"{h:.2f}", ha="center", va="bottom",
                fontsize=10.5, weight="bold", color=INK)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DCE5E5", linewidth=.68)
    ax.set_xlim(-.52,5.97)
    ax.set_ylim(0,214)
    ax.set_yticks([0,50,100,150,200])
    ax.set_xticks(x, [r["code"] for r in rows]+["Five-state\ntotal"])
    ax.tick_params(axis="both",length=0,pad=6)
    for side in ["top","right","left"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#9AAEAF")
    fig.savefig(HERE/"redraw.pdf", metadata={"Title":"Daily water use in five states, 2020"})
    plt.close(fig)


