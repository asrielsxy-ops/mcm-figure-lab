"""Reproduce the tourism cost–benefit illustration from 61 measured positions."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import numpy as np

HERE = Path(__file__).resolve().parent
COLUMNS = ("economic_revenue", "economic_cost", "net_economic_benefit")
SERIES = ("#BDD58F", "#91B4D0", "#DC1C10")
LABELS = (r"$c_t$ (Economic Revenue)", r"$c_c$ (Economic Cost)",
          r"$c_t-c_c$ (Economic Benefit - Cost)")


def draw(data, highlight, output):
    x, revenue, cost, net = data.T
    fig = plt.figure(figsize=(160 / 25.4, (160 / 25.4) * 550 / 870))
    ax = fig.add_axes([74 / 870, 50 / 550, 786 / 870, 470 / 550])
    ax.set(xlim=((74 - 110) / 476, (860 - 110) / 476),
           ylim=((403 - 500) / .834, (403 - 30) / .834))
    ax.fill_between(x, cost, revenue, where=revenue >= cost, interpolate=True,
                    color="#F5F7EB", linewidth=0, zorder=0)
    if highlight:
        ax.axhline(0, color="#A5A5A5", lw=.48, ls=(0, (3, 3)), zorder=1)
    for values, color, label in zip((revenue, cost, net), SERIES, LABELS):
        ax.plot(x, values, color=color, label=label, lw=.95, zorder=2)
    ax.set_xticks(np.arange(0, 1.41, .2))
    ax.xaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    ax.set_yticks(np.arange(-100, 401, 100))
    ax.tick_params(axis="both", labelsize=7, length=2.6, pad=2, width=.6)
    for s in ax.spines.values():
        s.set(linewidth=.65, color="#363636")
    ax.set_xlabel(r"Number of Tourists ($N_t$, in millions)", fontsize=7.1, labelpad=1.5)
    # The odd monetary unit and unmatched parenthesis are printed this way in the source.
    ax.set_ylabel("Economic Value (TenM-million US$", fontsize=7.1, labelpad=2)
    ax.set_title("Economic Benefits - Schematic Cost-Benefit Analysis", fontsize=9.0, pad=3)
    ax.text(.65, 198, "economic viability domain", color="#3B5F21", fontsize=10.8,
            ha="center", va="center")
    ax.annotate("maximum economic benefit", xy=(.755, 161), xytext=(.755, 41),
                ha="center", va="center", color="#C81D31", fontsize=11,
                arrowprops=dict(arrowstyle="->", lw=.85, color="#C81D31", shrinkA=0, shrinkB=0))
    if highlight:
        crossings = np.flatnonzero(np.signbit(net[:-1]) != np.signbit(net[1:]))
        positions = x[crossings] - net[crossings] * np.diff(x)[crossings] / np.diff(net)[crossings]
        ax.scatter(positions, np.zeros_like(positions), s=13, facecolor="white",
                   edgecolor=SERIES[2], lw=.8, zorder=4)
    legend = ax.legend(loc="upper left", fontsize=7.0, frameon=True, borderpad=.35,
                       handlelength=2.1, handletextpad=.72, labelspacing=.35)
    legend.get_frame().set_edgecolor("#CCCCCC")
    legend.get_frame().set_linewidth(.6)
    fig.savefig(output, metadata={"CreationDate":None, "ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (HERE / "data.csv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f))
    data = np.array([[float(row[k]) for k in ("tourists_million", *COLUMNS)] for row in rows])
    if not np.all(np.diff(data[:,0]) > 0):
        raise ValueError("Expected ascending tourist levels.")
    with plt.rc_context({"pdf.fonttype":42, "font.family":"serif", "font.serif":["Times New Roman","DejaVu Serif"],
                         "font.weight":"bold","axes.labelweight":"bold","axes.titleweight":"bold","mathtext.fontset":"stix"}):
        draw(data,False,HERE/"faithful.pdf")
        draw(data,True,HERE/"variant.pdf")
