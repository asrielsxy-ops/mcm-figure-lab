"""Render the six independent first-choice charts from their neutral CSV inputs."""

import csv
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FormatStrFormatter
import numpy as np


OUT = Path(__file__).resolve().parent
INPUT = OUT.parent / "neutral"
INK = "#263540"
GRID = "#d6dde2"
TEAL = "#087f82"
ORANGE = "#b85820"
PURPLE = "#6752a3"
BLUE = "#2c648e"

mpl.rcParams.update({
    "pdf.fonttype": 42, "font.family": "DejaVu Sans", "font.size": 9,
    "axes.labelsize": 9.5, "axes.labelcolor": INK, "axes.edgecolor": "#74838d",
    "axes.linewidth": .65, "xtick.color": INK, "ytick.color": INK,
    "xtick.labelsize": 8.2, "ytick.labelsize": 8.2, "text.color": INK,
    "xtick.major.width": .6, "ytick.major.width": .6, "xtick.major.size": 3,
    "ytick.major.size": 3, "legend.frameon": False, "lines.solid_capstyle": "round",
    "savefig.facecolor": "white", "axes.unicode_minus": True, "path.simplify": False,
})


def rows(task):
    with (INPUT / task / "data.csv").open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def values(records, field):
    return np.array([float(row[field]) for row in records])


def grid(ax):
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, linewidth=.55)


def save(fig, task):
    fig.savefig(OUT / f"{task}.pdf", metadata={"Title": task, "Creator": "Matplotlib"})
    plt.close(fig)


def leader(ax, text, xy, at, *, color=INK, align="left"):
    ax.annotate(text, xy, xytext=at, ha=align, va="center", fontsize=8.3,
                color=color, linespacing=1.28,
                arrowprops={"arrowstyle": "-", "color": color, "lw": .65,
                            "shrinkA": 3, "shrinkB": 2})


def run_time():
    data = rows("T01")
    x = values(data, "iteration")
    y = values(data, "approx_course_time_s")
    fig, ax = plt.subplots(figsize=(5.85, 3.1))
    fig.subplots_adjust(left=.14, right=.965, bottom=.19, top=.95)
    grid(ax)
    ax.plot(x, y, color=TEAL, lw=1.9)
    ax.set(xlim=(-2, 103), ylim=(4160, 6320), xlabel="Iteration",
           ylabel="Course time (s)", xticks=[1, 20, 40, 60, 80, 100],
           yticks=[4400, 4800, 5200, 5600, 6000])
    for k in (0, 19, 39, 99):
        ax.plot(x[k], y[k], "o", ms=4.5, mfc="white", mec=TEAL, mew=1.35)
    for k, pos, label, ha in [
        (0, (7.5, 6146), f"{y[0]:,.0f}", "left"),
        (19, (25, 4990), f"{y[19]:,.0f}", "left"),
        (39, (44, 4530), f"Plateau from {x[39]:.0f}", "left"),
        (99, (97.5, 4530), f"{y[-1]:,.0f}", "right"),
    ]:
        leader(ax, label, (x[k], y[k]), pos, color=TEAL, align=ha)
    save(fig, "T01")


def power():
    data = rows("T02")
    starts = values(data, "approx_start_s")
    ends = values(data, "approx_end_s")
    y = values(data, "power_w_per_kg")
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    fig.subplots_adjust(left=.11, right=.97, top=.95, bottom=.18)
    grid(ax)
    ax.stairs(y, np.r_[starts, ends[-1]], baseline=None, color=BLUE, lw=1.8)
    ax.set(xlim=(-35, 2840), ylim=(2.35, 7.28), yticks=[3, 4, 5, 6, 7],
           xticks=[0, 400, 800, 1200, 1600, 2000, 2400, 2800],
           xlabel="Elapsed time (s)", ylabel="Target power (W/kg)")
    straight = y[0]
    ax.text(72, 6.82, f"Straight {straight:.2f}", color=BLUE, fontsize=8.2)
    for index, text, pos, alignment in [
        (1, f"Uphill {y[1]:.2f}", (470, 5.95), "center"),
        (3, f"D  {y[3]:.2f}", (935, 3.65), "center"),
        (5, f"C  {y[5]:.2f}", (1500, 4.52), "center"),
        (9, f"Downhill {y[9]:.2f}", (2540, 4.64), "center"),
    ]:
        leader(ax, text, ((starts[index]+ends[index])/2, y[index]), pos,
               color=BLUE, align=alignment)
    k = 7
    leader(ax, f"A  {y[k]:.2f} · {starts[k]:.0f}–{ends[k]:.0f} s\n"
               f"{straight-y[k]:.2f} below straight", ((starts[k]+ends[k])/2, y[k]),
           (2055, 3.36), color=BLUE)
    save(fig, "T02")


def genetic():
    data = rows("T03")
    x = values(data, "generation")
    y = values(data, "best_value_estimate_1e10_USD")
    fig, ax = plt.subplots(figsize=(5.85, 3.1))
    fig.subplots_adjust(left=.186, right=.965, top=.95, bottom=.19)
    grid(ax)
    ax.step(x, y, where="post", color=PURPLE, lw=1.8)
    ax.set(xlim=(-3, 248), ylim=(4.61129, 4.61357), xlabel="Generation",
           ylabel="Best value found (10¹⁰ USD)", xticks=[1, 40, 80, 120, 160, 200, 244],
           yticks=[4.6115, 4.6120, 4.6125, 4.6130, 4.6135])
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.4f"))
    leader(ax, "26–29", (27, y[26]), (8, 4.61194), color=PURPLE)
    leader(ax, "36–46", (41, y[40]), (60, 4.61226), color=PURPLE)
    leader(ax, f"≈{y[-1]:.5f}", (225, y[-1]), (225, 4.61343),
           color=PURPLE, align="right")
    save(fig, "T03")


def forestry():
    data = rows("T04")
    percentages = sorted({int(row["cutting_percent"]) for row in data})
    years = sorted({int(row["rotation_years"]) for row in data})
    scores = {(int(row["cutting_percent"]), int(row["rotation_years"])):
              row["evaluation_score"] for row in data}
    positions = sorted(scores, key=lambda key: float(scores[key]), reverse=True)
    high, second = positions[:2]
    fig, ax = plt.subplots(figsize=(5.05, 3.52))
    fig.subplots_adjust(left=.21, right=.9, bottom=.18, top=.87)
    cmap = LinearSegmentedColormap.from_list("scores", ["#f2f6ec", "#b5dac9", "#489681", "#175a50"])
    norm = Normalize(0, 100)
    for i, pct in enumerate(percentages):
        for j, yr in enumerate(years):
            raw = scores[(pct, yr)]
            value = float(raw)
            cell = Rectangle((j-.5, i-.5), 1, 1, facecolor=cmap(norm(value)),
                             edgecolor="white", linewidth=.9)
            ax.add_patch(cell)
            if (pct, yr) in (high, second):
                ax.add_patch(Rectangle((j-.474, i-.466), .948, .932, fill=False,
                                       edgecolor="#201d17", linewidth=1.15))
            ax.text(j, i, raw, ha="center", va="center", fontsize=9.3,
                    color="white" if value >= 63 else "#172f2d",
                    weight="bold" if (pct, yr) in (high, second) else "normal")
    ax.set(xlim=(-.5, len(years)-.5), ylim=(len(percentages)-.5, -.5),
           xticks=range(len(years)), xticklabels=years, yticks=range(len(percentages)),
           yticklabels=percentages, xlabel="Rotation period (years)", ylabel="Cutting (%)")
    margin = float(scores[high])-float(scores[second])
    ax.text(.5, 1.06, f"Top scores   {scores[high]} − {scores[second]} = {margin:.2f}",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
    ax.tick_params(length=0, pad=5)
    save(fig, "T04")


def tourism():
    data = rows("T05")
    x = values(data, "tourists_million")
    revenue = values(data, "economic_revenue")
    cost = values(data, "economic_cost")
    net = values(data, "net_economic_benefit")
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(6.1, 4.35), sharex=True)
    fig.subplots_adjust(left=.145, right=.965, top=.955, bottom=.135, hspace=.16)
    grid(ax)
    grid(bx)
    ax.plot(x, revenue, color=TEAL, lw=1.8, label="Revenue")
    ax.plot(x, cost, color=ORANGE, lw=1.8, ls="--", label="Cost")
    ax.legend(loc="upper left", ncol=2, fontsize=8, handlelength=2.4,
              columnspacing=1.5, borderaxespad=.6)
    ax.set(ylim=(-10, 458), yticks=[0, 100, 200, 300, 400], ylabel="Economic amount")
    bx.axhline(0, color="#6c7781", lw=.9, ls="--")
    bx.plot(x, net, color=PURPLE, lw=1.8)
    bx.set(xlim=(-.025, 1.525), ylim=(-113, 207), yticks=[-100, 0, 100, 200],
           xticks=np.arange(0, 1.51, .25), ylabel="Net benefit", xlabel="Tourists (millions)")
    indices = np.flatnonzero(net[:-1]*net[1:] < 0)
    roots = [x[k]-net[k]*(x[k+1]-x[k])/(net[k+1]-net[k]) for k in indices]
    for root, offset in zip(roots, (.06, -.055)):
        bx.plot(root, 0, "o", ms=4, mfc="white", mec=PURPLE, mew=1.3)
        leader(bx, f"≈{root:.2f}", (root, 0), (root+offset, -48),
               color=PURPLE, align="center")
    maxima = np.flatnonzero(net == net.max())
    bx.plot(x[maxima], net[maxima], "o", color=PURPLE, ms=3.1)
    middle = maxima[len(maxima)//2]
    leader(bx, f"{net[middle]:.1f} at\n{x[maxima[0]]:.3f}–{x[maxima[-1]]:.3f}",
           (x[middle], net[middle]), (.75, 87), align="center", color=PURPLE)
    save(fig, "T05")


def allocation():
    data = rows("T06")
    years = values(data, "year").astype(int)
    shares = np.column_stack([values(data, field) for field in
                              ("infrastructure_pct", "conservation_pct", "community_pct")])
    colors = ["#467ea4", "#77b6a0", "#e6aa69"]
    fig, ax = plt.subplots(figsize=(6.12, 5.3))
    fig.subplots_adjust(left=.12, right=.97, top=.902, bottom=.11)
    y = np.arange(len(years))
    baseline = np.zeros(len(years))
    labels = ["Infrastructure", "Conservation", "Community"]
    for j, color in enumerate(colors):
        ax.barh(y, shares[:, j], left=baseline, height=.80, color=color, linewidth=0)
        baseline += shares[:, j]
    ax.axvline(50, color="#283c48", lw=.8, ls=(0, (3, 2)))
    ax.set(xlim=(0, 100), ylim=(len(y)-.4, -.60), xticks=[0, 25, 50, 75, 100],
           yticks=y, yticklabels=years, xlabel="Share of annual additional spending (%)")
    ax.tick_params(axis="y", labelsize=8.1, length=0, pad=5)
    ax.legend(handles=[Patch(facecolor=c, label=s) for c, s in zip(colors, labels)],
              loc="lower center", bbox_to_anchor=(.5, 1.023), ncol=3, fontsize=8.5,
              handlelength=1.2, columnspacing=1.8)
    crossing = np.flatnonzero(shares[:, 0] > 50)[0]
    for i in (crossing-1, crossing):
        ax.text(shares[i, 0]-1.25, i, f"{shares[i, 0]:.1f}%", va="center",
                ha="right", size=8.0, color="white", weight="bold" if i == crossing else "normal")
    for j in range(3):
        center = shares[-1, :j].sum()+shares[-1, j]/2
        ax.text(center, y[-1], f"{shares[-1, j]:.1f}%", ha="center", va="center",
                color="white" if j == 0 else "#19342d", fontsize=8.4, weight="bold")
    save(fig, "T06")


if __name__ == "__main__":
    for plot in (run_time, power, genetic, forestry, tourism, allocation):
        plot()
