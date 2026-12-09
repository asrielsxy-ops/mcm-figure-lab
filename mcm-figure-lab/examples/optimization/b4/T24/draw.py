"""Generate both convergence views from the adjacent generation score table."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
METADATA = {"CreationDate": None, "ModDate": None}


def plot_scores(ax, turns, means, best, faithful, stride=1):
    # The paper's average series uses an unfilled eight-spoke asterisk.
    blue = "#0000CC" if faithful else "#1719BA"
    red = "#F32227" if faithful else "#DF292E"
    mean_line, = ax.plot(turns, means, color=blue, lw=.48 if faithful else .80,
                          marker=(8,2,0), markersize=4.0 if faithful else 3.6,
                          markeredgewidth=.42, markevery=stride, label="average")
    best_line, = ax.plot(turns, best, color=red, lw=.55 if faithful else .79,
                          marker="o", markersize=4.1 if faithful else 3.5, fillstyle="none",
                          markeredgewidth=.49 if faithful else .66,
                          markevery=stride, label="best")
    return mean_line, best_line


def decorate(ax, exact):
    for spine in ax.spines.values():
        spine.set_color("#202020")
        spine.set_linewidth(.55 if exact else .73)
    ax.tick_params(labelsize=7.5, direction="in", width=.46, length=3.7, top=True, right=True)


def faithful(turns, means, best):
    fig = plt.figure(figsize=(160/25.4, 76.9/25.4))
    ax = fig.add_axes([.059,.108,.919,.859])
    mean_line,best_line = plot_scores(ax, turns, means, best, True)
    ax.set(xlim=(0,100), ylim=(16,22), xticks=range(0,101,10), yticks=range(16,23),
           xlabel="turns", ylabel="score")
    ax.set_xlabel("turns", size=8.2, labelpad=1.15)
    ax.set_ylabel("score", size=8.2, labelpad=1.4)
    decorate(ax, True)
    for series in [mean_line,best_line]:
        series.set_clip_on(False)
    ax.legend(loc="lower right", bbox_to_anchor=(.942,.014), frameon=True, fancybox=False,
              edgecolor="#303030", framealpha=1, borderpad=.23, handlelength=2.85,
              labelspacing=.18, handletextpad=.31, fontsize=6.8).get_frame().set_linewidth(.55)
    fig.savefig(HERE/"faithful.pdf", metadata=METADATA)
    plt.close(fig)


def variant(turns, means, best):
    fig = plt.figure(figsize=(160/25.4, 84/25.4))
    ax = fig.add_axes([.078,.14,.89,.817])
    mean_line, best_line = plot_scores(ax, turns, means, best, False, stride=5)
    ax.set(xlim=(0,101), ylim=(16,22), xticks=range(0,101,10), yticks=range(16,23),
           xlabel="Generation", ylabel="Score")
    decorate(ax, False)
    ax.legend(handles=[mean_line,best_line], labels=["Population average","Generation best"],
              loc="lower left", bbox_to_anchor=(.137,.085), borderaxespad=0,
              handlelength=2.3, fontsize=7.7, labelspacing=.5, frameon=False)
    fig.savefig(HERE/"variant.pdf", metadata=METADATA)
    plt.close(fig)


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    turns = [int(row["generation"]) for row in rows]
    means = [float(row["population_mean_approx"]) for row in rows]
    best = [float(row["generation_best_approx"]) for row in rows]
    with plt.rc_context({"pdf.fonttype":42,"font.family":"Arial","font.size":8}):
        faithful(turns, means, best)
        variant(turns, means, best)
