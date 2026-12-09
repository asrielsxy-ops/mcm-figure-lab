"""Draw the cost and regret trade-off for the feasible integer durations."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, Rectangle
from matplotlib.path import Path as FigurePath
import matplotlib.patheffects as effects
from matplotlib.ticker import FormatStrFormatter, MaxNLocator, MultipleLocator
import numpy as np


COST = "#C6520A"
TIME = "#006DAD"
GUIDE = "#565C62"
MM = 1 / 25.4


def load_candidates(folder: Path):
    with (folder / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = sorted(csv.DictReader(stream), key=lambda row: int(row["duration_years"]))
    years = np.array([int(row["duration_years"]) for row in rows])
    if len(np.unique(years)) != len(years):
        raise ValueError("Each candidate duration needs one estimate.")
    return (years, *(np.array([float(row[key]) for row in rows])
                    for key in ["total_cost_trillion_usd", "time_regret", "cost_regret"]))


def series(axis, years, values, color, dashed=False):
    axis.plot(years, values, color=color, lw=.95, linestyle="--" if dashed else "-",
              marker="o", markersize=2.1, markerfacecolor=color,
              markeredgewidth=0, zorder=3)


def selected(axis, year, value, color):
    axis.plot(year, value, ls="none", marker="o", color=color, ms=3.8, mew=0, zorder=5)


def link_detail(fig, overview, detail):
    xmin, xmax = detail.get_xlim()
    ymin, ymax = detail.get_ylim()
    ink = "#54485E"
    overview.add_patch(Rectangle((xmin,ymin), xmax-xmin, ymax-ymin,
                                 fill=False, edgecolor=ink, linewidth=1.05, zorder=6))
    # Lead from the selected data window to the corresponding detail frame.
    to_fig = fig.transFigure.inverted().transform
    start = to_fig(overview.transData.transform((xmax,ymax)))
    end = to_fig(detail.transAxes.transform((.08,1)))
    rail = end[1]+.015
    path = FigurePath([start,(start[0],rail),(end[0],rail),end])
    arrow = FancyArrowPatch(path=path, transform=fig.transFigure, arrowstyle="-|>",
                            mutation_scale=8, linewidth=.95, color=ink, zorder=7)
    arrow.set_path_effects([effects.Stroke(linewidth=2.3,foreground="white"),effects.Normal()])
    fig.add_artist(arrow)


def point_label(axis, x, y, color, above=True):
    axis.annotate(f"{y:.3f}", (x, y), xytext=(0, 5 if above else -5),
                  textcoords="offset points", ha="center", va="bottom" if above else "top",
                  fontsize=8, color=color, zorder=6,
                  bbox=dict(facecolor="white", edgecolor="none", pad=.18))


def create(input_dir, output):
    years, cost, time_regret, cost_regret = load_candidates(input_dir)
    objective = np.maximum(time_regret, cost_regret)
    best = int(np.argmin(objective))
    year = years[best]
    local = np.abs(years - year) <= 1
    ly = years[local]

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans"],
        "font.size": 8.5, "axes.labelsize": 9, "axes.unicode_minus": False,
        "pdf.fonttype": 42, "ps.fonttype": 42,
        "axes.edgecolor": "black", "axes.linewidth": 0.75,
        "xtick.labelsize": 8, "ytick.labelsize": 8,
        "xtick.major.size": 2.4, "ytick.major.size": 2.4,
        "xtick.major.width": .65, "ytick.major.width": .65,
    })
    fig = plt.figure(figsize=(160 * MM, 105 * MM))
    # Each column has one shared duration axis. The right column enlarges the three candidates.
    grid = fig.add_gridspec(2, 2, left=.116, right=.979, bottom=.12, top=.906,
                            width_ratios=[1.65, 1], wspace=.235, hspace=.22)
    cost_all = fig.add_subplot(grid[0, 0])
    cost_near = fig.add_subplot(grid[0, 1])
    regret_all = fig.add_subplot(grid[1, 0], sharex=cost_all)
    regret_near = fig.add_subplot(grid[1, 1], sharex=cost_near)

    for ax in (cost_all, cost_near, regret_all, regret_near):
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#DFE2E4", lw=.53)
        ax.axvline(year, lw=.85, linestyle=(0, (2.6, 3)), color=GUIDE, zorder=2)
        ax.tick_params(pad=3)
    for ax in (cost_all, cost_near):
        ax.tick_params(labelbottom=False)
    for ax in (regret_all, regret_near):
        ax.set_xlabel("Duration (years)", labelpad=4)

    cost_all.set_title(f"Feasible durations ({years.min()}–{years.max()} years)", loc="left", fontsize=9, pad=9)
    cost_near.set_title(f"Detail around {year} years", loc="left", fontsize=9, pad=9)
    cost_all.set_ylabel("Total cost (trillion USD)", labelpad=5)
    regret_all.set_ylabel("Normalized regret", labelpad=5)

    series(cost_all, years, cost, COST)
    series(cost_near, ly, cost[local], COST)
    for ax in (cost_all, cost_near):
        selected(ax, year, cost[best], COST)
    cost_all.set_xlim(years.min() - .75, years.max() + .75)
    cost_all.set_xticks([years.min(), year - 10, year, year + 10, years.max()])
    cost_all.set_ylim(cost.min()-.13, cost.max()+.09)
    cost_all.yaxis.set_major_locator(MaxNLocator(nbins=5, steps=[1, 2, 2.5, 5, 10]))
    cost_all.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    i_min = int(np.argmin(cost))
    cost_all.annotate(f"{years[i_min]} yr, {cost[i_min]:.3f}",
                      (years[i_min], cost[i_min]), xytext=(-24, 5),
                      textcoords="offset points", ha="right", va="bottom", fontsize=7.5,
                      color=COST, arrowprops=dict(arrowstyle="-", color=COST, lw=.55))
    cost_near.set_xlim(ly.min()-.50, ly.max()+.50)
    cost_near.set_xticks(ly)
    cost_span = np.ptp(cost[local])
    cost_near.set_ylim(cost[local].min()-.26*cost_span, cost[local].max()+.33*cost_span)
    cost_near.yaxis.set_major_locator(MultipleLocator(.02))
    cost_near.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    for x, value in zip(ly, cost[local]):
        point_label(cost_near, x, value, COST)

    for ax, mask in [(regret_all, slice(None)), (regret_near, local)]:
        series(ax, years[mask], time_regret[mask], TIME, dashed=True)
        series(ax, years[mask], cost_regret[mask], COST)
        selected(ax, year, cost_regret[best], COST)
        selected(ax, year, time_regret[best], TIME)
    regret_all.set_ylim(-.075, 1.095)
    regret_all.set_yticks([0, .25, .50, .75, 1])
    regret_all.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    both = np.r_[time_regret[local], cost_regret[local]]
    extent = np.ptp(both)
    regret_near.set_ylim(both.min()-.29*extent, both.max()+.30*extent)
    regret_near.yaxis.set_major_locator(MultipleLocator(.04))
    regret_near.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    for x, t, c in zip(ly, time_regret[local], cost_regret[local]):
        point_label(regret_near, x, t, TIME, above=t >= c)
        point_label(regret_near, x, c, COST, above=c > t)

    handles = [Line2D([], [], color=TIME, lw=.95, ls="--", marker="o", ms=2.1),
               Line2D([], [], color=COST, lw=.95, marker="o", ms=2.1)]
    regret_all.legend(handles, ["Time regret", "Cost regret"], loc="lower center", fontsize=8,
                      frameon=False, ncol=2, columnspacing=1.0, borderpad=.25,
                      handlelength=1.65, handletextpad=.4)
    link_detail(fig, cost_all, cost_near)
    link_detail(fig, regret_all, regret_near)
    fig.savefig(output, format="pdf", metadata={"Title": "Cost and normalized regret for integer durations",
                                               "CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    create(args.input, args.output)

