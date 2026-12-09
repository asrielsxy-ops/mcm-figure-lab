"""Render the six independent figure choices at a 160 mm publication width."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter


HERE = Path(__file__).resolve().parent
NEUTRAL = HERE.parent / "neutral"
WIDTH = 160 / 25.4
BLUE = "#0875C8"
ORANGE = "#D95408"
GREEN = "#188058"
PURPLE = "#7954AC"
GRID = "#DFE3E8"
GRAY = "#666B70"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.labelsize": 9,
    "axes.axisbelow": True,
    "axes.linewidth": 0.7,
    "axes.labelpad": 5,
    "xtick.major.size": 3,
    "ytick.major.size": 3,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "pdf.fonttype": 42,
    "pdf.compression": 8,
    "path.simplify": False,
    "savefig.facecolor": "white",
})


def read(case):
    with (NEUTRAL / case / "data.csv").open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def col(rows, key):
    return np.array([float(row[key]) for row in rows])


def paper_axis(ax, grid="y"):
    ax.grid(axis=grid, color=GRID, linewidth=0.55)
    for spine in ax.spines.values():
        spine.set(visible=True, color="#000000", alpha=1, linestyle="-", linewidth=0.7)


def finish(fig, case):
    fig.savefig(HERE / f"{case}.pdf")
    plt.close(fig)


def harvest():
    rows = read("T07")
    stages = [f"{r['start_year']}–{r['end_year']}" for r in rows]
    fig, axes = plt.subplots(1, 2, sharey=True, figsize=(WIDTH, 2.67))
    fig.subplots_adjust(left=.17, right=.985, top=.965, bottom=.215, wspace=.15)
    for ax, key, label, color, last, ticks, divisor in [
        (axes[0], "harvested_area_m2", "Harvested area (m²)", GREEN, 2950, [0, 1000, 2000], 1),
        (axes[1], "harvested_stock_m3", "Harvested stock (10³ m³)", BLUE, 775, [0, 250, 500, 750], 1000),
    ]:
        values = col(rows, key) / divisor
        y = np.arange(len(values))
        ax.barh(y, values, height=.56, color=color, zorder=2)
        peak = int(values.argmax())
        # A small white value in the longest bar disambiguates the near-tie in stock.
        ax.annotate(f"{values[peak]:,.2f}", (values[peak], peak), xytext=(-4, 0),
                    textcoords="offset points", ha="right", va="center", fontsize=8,
                    color="white", weight="bold")
        ax.set(xlim=(0, last), xticks=ticks, xlabel=label)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:,.0f}"))
        paper_axis(ax, "x")
    axes[0].set_yticks(np.arange(len(stages)), stages)
    axes[0].invert_yaxis()
    axes[1].tick_params(axis="y", left=False)
    finish(fig, "T07")


def forest_carbon():
    rows = read("T08")
    x = col(rows, "species_longevity_years")
    y = col(rows, "modeled_total_carbon_plot_units")
    peak_row, = [i for i, r in enumerate(rows) if r["value_source"] == "printed_peak"]
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    fig.subplots_adjust(left=.116, right=.98, top=.955, bottom=.20)
    ax.plot(x, y, color=ORANGE, lw=1.9)
    ax.plot(x[peak_row], y[peak_row], "o", color=ORANGE, mec="white", mew=.8, ms=6)
    ax.annotate(f"{x[peak_row]:g} yr · {y[peak_row]:g}", (x[peak_row], y[peak_row]),
                xytext=(-9, 11), textcoords="offset points", va="bottom", ha="right",
                arrowprops={"arrowstyle": "-", "lw": .65, "color": GRAY, "shrinkB": 4})
    ax.set(xlabel="Natural lifespan of the species harvested first (years)",
           ylabel="Total carbon sequestration\n(original scale)", xlim=(178, 242),
           ylim=(185, 930), xticks=range(180, 241, 10), yticks=[200, 400, 600, 800])
    paper_axis(ax)
    finish(fig, "T08")


def tourism_tradeoffs():
    rows = read("T09")
    x = col(rows, "economic_benefit_million_usd")
    fig, axes = plt.subplots(2, sharex=True, figsize=(WIDTH, 3.45))
    fig.subplots_adjust(left=.151, right=.96, top=.97, bottom=.17, hspace=.22)
    for ax, key, label, color, bounds, ticks, dy in [
        (axes[0], "social_benefit_index_score", "Social benefit\n(index points)",
         GREEN, (-350, 5700), [0, 2500, 5000], -1),
        (axes[1], "environmental_benefit_carbon_units", "Environmental benefit\n(carbon units)",
         PURPLE, (-9900, 650), [-9000, -6000, -3000, 0], 2),
    ]:
        y = col(rows, key)
        ax.scatter(x, y, color=color, s=13, zorder=3, linewidths=0)
        ax.annotate(f"({x[-1]:,.0f}, {y[-1]:,.0f})".replace("-", "−"), (x[-1], y[-1]),
                    xytext=(-9, dy), textcoords="offset points", ha="right",
                    va="bottom" if dy < 0 else "top", fontsize=8)
        ax.set(ylabel=label, ylim=bounds, yticks=ticks)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:,.0f}".replace("-", "−")))
        paper_axis(ax)
    axes[1].set(xlabel="Economic benefit (million USD)", xlim=(-45, 2010),
                xticks=[0, 500, 1000, 1500, 2000])
    axes[1].xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:,.0f}"))
    finish(fig, "T09")


def annual_policy():
    rows = read("T10")
    x = col(rows, "year")
    fig, axes = plt.subplots(5, sharex=True, figsize=(WIDTH, 4.65))
    fig.subplots_adjust(left=.31, right=.97, top=.983, bottom=.11, hspace=.25)
    metrics = [
        ("tax_rate_pct", "Tax rate\n(%)", BLUE, (2.9, 5.4), [3, 5], ".1f"),
        ("government_revenue_million_usd", "Government revenue\n(million USD)", GREEN,
         (10.8, 17.6), [12, 16], ".1f"),
        ("tourists_ten_thousands", "Tourists\n(10,000 people)", ORANGE,
         (149, 172), [150, 170], ".1f"),
        ("environmental_index", "Environmental\nindex", "#227E83", (0, .21), [.05, .15], ".3f"),
        ("resident_satisfaction", "Resident\nsatisfaction", PURPLE, (.811, .932), [.83, .91], ".3f"),
    ]
    focus = 3
    for ax, (key, label, color, bounds, ticks, digits) in zip(axes, metrics):
        y = col(rows, key)
        target, = np.flatnonzero(x == focus)
        ax.plot(x, y, "-o", lw=1.4, ms=3.5, color=color)
        ax.axvline(focus, color="#AFB4B8", lw=.7, ls=(0, (2, 3)), zorder=0)
        ax.plot(focus, y[target], "o", ms=5, mec="white", mew=.65, color=color)
        # Place the value on the open side of the trajectory.
        dy = -11 if y[target] > (bounds[0] + bounds[1]) / 2 else 9
        ax.annotate(format(y[target], digits), (focus, y[target]),
                xytext=(1, dy), textcoords="offset points", ha="center", va="center", fontsize=8,
                bbox={"facecolor": "white", "edgecolor": "none", "pad": .65})
        ax.text(-.10, .5, label, transform=ax.transAxes, ha="right", va="center", fontsize=8.5)
        ax.set(ylim=bounds, yticks=ticks, xlim=(.82, 5.18), xticks=x)
        paper_axis(ax)
    axes[-1].set_xlabel("Policy year")
    finish(fig, "T10")


def cycling_power():
    rows = read("T11")
    x = col(rows, "displayed_route_percent")
    fig, ax = plt.subplots(figsize=(WIDTH, 3.15))
    fig.subplots_adjust(left=.112, right=.98, top=.85, bottom=.18)
    for key, name, color, style, marker, valley_text, align in [
        ("team_power_w_approx", "Team", BLUE, "-", "o", (2.0, 8), "left"),
        ("individual_power_w_approx", "Individual", ORANGE, "--", "s", (24, 39), "left"),
    ]:
        y = col(rows, key)
        ax.plot(x, y, style, color=color, lw=1.3, label=name)
        early = x <= 25
        low = np.flatnonzero(early & (y == y[early].min()))
        ax.plot(x[low], y[low], marker, ms=4, mfc="white", mec=color, mew=.9, zorder=4)
        low_positions = ", ".join(f"{v:g}%" for v in x[low])
        ax.annotate(f"{low_positions} · {y[low[0]]:g} W", (x[low[-1]], y[low[-1]]),
                    xytext=valley_text, ha=align, va="center", fontsize=7.5,
                    arrowprops={"arrowstyle": "-", "color": color, "lw": .7,
                                "shrinkA": 2, "shrinkB": 4})
        middle, = np.flatnonzero(x == 50)
        ax.plot(x[middle], y[middle], marker, mfc="white", mec=color, ms=5, mew=1.15, zorder=5)
        textpos = (46, 391) if name == "Individual" else (59, 71)
        ax.annotate(f"{y[middle]:g} W", (x[middle], y[middle]), xytext=textpos,
                    ha="center", va="center", fontsize=8,
                    arrowprops={"arrowstyle": "-", "color": color, "lw": .7,
                                "shrinkA": 1.5, "shrinkB": 4})
    ax.axvline(50, lw=.65, color=GRAY, ls=(0, (2, 3)), zorder=0)
    ax.set(xlim=(-1, 101), ylim=(-20, 470), xticks=[0, 25, 50, 75, 100],
           yticks=[0, 100, 200, 300, 400], xlabel="Position along displayed route (%)",
           ylabel="Power (W)")
    ax.legend(loc="lower center", bbox_to_anchor=(.5, 1.01), ncol=2, frameon=False,
              handlelength=2.5, borderaxespad=0)
    paper_axis(ax)
    finish(fig, "T11")


def asset_boundary():
    rows = read("T12")
    edge = [r for r in rows if r["record"] == "boundary"]
    selected, = [r for r in rows if r["record"] == "selected_M"]
    x = col(edge, "risk_on_original_scale")
    y = col(edge, "expected_return_fraction")
    mx = float(selected["risk_on_original_scale"])
    my = float(selected["expected_return_fraction"])
    fig, ax = plt.subplots(figsize=(WIDTH, 2.95))
    fig.subplots_adjust(left=.135, right=.98, top=.95, bottom=.19)
    ax.plot(x, y, color=BLUE, lw=1.75)
    ax.plot(mx, my, marker="o", ms=6.5, color=ORANGE, mec="white", mew=.8, zorder=3)
    ax.annotate(f"M  ({mx:.1f}, {my:.4f})", (mx, my), xytext=(25.8, .0187),
                ha="left", va="center", fontsize=9,
                arrowprops={"arrowstyle": "-", "color": GRAY, "lw": .7, "shrinkB": 4})
    ax.set(xlabel="Risk (original scale)", ylabel="Expected return (fraction)",
           xlim=(9, 75), ylim=(.013, .061), xticks=np.arange(10, 71, 10),
           yticks=np.arange(.02, .061, .01))
    paper_axis(ax)
    finish(fig, "T12")


if __name__ == "__main__":
    harvest()
    forest_carbon()
    tourism_tradeoffs()
    annual_policy()
    cycling_power()
    asset_boundary()
