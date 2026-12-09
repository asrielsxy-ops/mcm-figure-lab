"""Plot the supplied annual population estimates and reported recovery times."""

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator, StrMethodFormatter


SPECIES = {
    "lamprey": "Lamprey",
    "larval_competitor": "Larval competitor",
    "plankton": "Plankton",
    "adult_competitor": "Adult competitor",
    "fish": "Fish",
}
REGIMES = {
    "variable": ("#0072B2", "-"),
    "fixed": ("#D55E00", (0, (4, 2.2))),
}
WINDOW = (72, 95)


def read_populations(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    populations = {}
    for regime in REGIMES:
        selected = sorted((r for r in rows if r["regime"] == regime),
                          key=lambda r: int(r["year"]))
        years = np.arange(int(selected[0]["year"]), int(selected[-1]["year"]) + 1)
        by_year = {int(r["year"]): r for r in selected}
        values = {}
        for field in SPECIES:
            values[field] = np.array([
                float(by_year.get(year, {}).get(field, "").strip() or "nan")
                for year in years
            ])
        populations[regime] = (years, values)
    return populations


def draw_trajectories(ax, populations, field, limits, detail=False):
    observed = []
    for regime, (color, linestyle) in REGIMES.items():
        years, values = populations[regime]
        within = (years >= limits[0]) & (years <= limits[1])
        x, y = years[within], values[field][within]
        ax.plot(x, y, color=color, linestyle=linestyle,
                linewidth=1.25 if detail else 1.0, zorder=3)
        if np.isfinite(y).any():
            observed.extend(y[np.isfinite(y)])
            if detail and field == "lamprey":
                idx = np.nanargmin(y)
                ax.plot(x[idx], y[idx], "o", markersize=3.7, color=color,
                        markeredgecolor="white", markeredgewidth=0.55, zorder=4)
                left_half = x[idx] <= sum(limits) / 2
                ax.annotate(f"Yr {x[idx]} · ≈{y[idx]:.2f}", (x[idx], y[idx]),
                            xytext=(6 if left_half else -6, -6),
                            textcoords="offset points", color=color, fontsize=7.8,
                            ha="left" if left_half else "right", va="top", zorder=5)
    ax.set_xlim(*limits)
    if observed:
        low, high = min(observed), max(observed)
        span = max(high - low, 0.01)
        bottom_margin = 0.24 if detail and field == "lamprey" else 0.11
        ax.set_ylim(low - bottom_margin * span, high + 0.12 * span)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4 if detail else 3,
                                           steps=[1, 2, 2.5, 5, 10]))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:g}"))
    ax.grid(axis="y", color="#D8DDE0", linewidth=0.45, zorder=0)
    ax.tick_params(length=2.5, width=0.65, pad=3)


def draw(input_dir, output):
    populations = read_populations(input_dir / "data.csv")
    with (input_dir / "recovery.csv").open(encoding="utf-8-sig", newline="") as stream:
        recovery = {r["regime"]: float(r["recovery_years"]) for r in csv.DictReader(stream)}
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8,
        "axes.labelsize": 8.4, "axes.linewidth": 0.7,
        "axes.edgecolor": "#000000", "axes.axisbelow": True,
        "xtick.labelsize": 7.2, "ytick.labelsize": 7.2,
        "pdf.fonttype": 42, "savefig.facecolor": "white",
    })
    fig = plt.figure(figsize=(160 / 25.4, 141 / 25.4), facecolor="white")
    handles = [Line2D([], [], color=color, linestyle=linestyle, linewidth=1.5,
                      label=f"{regime.capitalize()} sex ratio")
               for regime, (color, linestyle) in REGIMES.items()]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.996),
               ncol=2, frameon=False, handlelength=2.8, columnspacing=2.6,
               borderaxespad=0.2, fontsize=8.4)
    years_all = np.concatenate([years for years, _ in populations.values()])
    full_limits = (years_all.min(), years_all.max())
    left_x, left_width = 0.113, 0.408
    right_x, right_width = 0.637, 0.341
    for idx, (field, label) in enumerate(SPECIES.items()):
        ax = fig.add_axes([left_x, 0.772 - idx * 0.171, left_width, 0.112])
        if field in ("lamprey", "larval_competitor"):
            ax.axvspan(*WINDOW, facecolor="#E9EBEB", edgecolor="none", zorder=0)
            for edge in WINDOW:
                ax.axvline(edge, color="#92999B", linestyle=":", linewidth=0.65)
        draw_trajectories(ax, populations, field, full_limits)
        ax.set_title(label, loc="left", fontsize=8.6, weight="bold", pad=3.5)
        ax.set_xticks([1, 25, 50, 75, 100, 125, 150])
        ax.tick_params(labelbottom=idx == len(SPECIES) - 1)
        if idx == len(SPECIES) - 1:
            ax.set_xlabel("Year", labelpad=2)
    fig.text(0.020, 0.491, "Population (model units)", rotation=90,
             va="center", ha="center", fontsize=8.4)

    for bottom, height, field in [(0.616, 0.268, "lamprey"),
                                  (0.331, 0.177, "larval_competitor")]:
        ax = fig.add_axes([right_x, bottom, right_width, height])
        draw_trajectories(ax, populations, field, WINDOW, detail=True)
        ax.set_title(f"{SPECIES[field]}, years {WINDOW[0]}–{WINDOW[1]}",
                     loc="left", fontsize=8.6, weight="bold", pad=3.5)
        ax.set_xticks([72, 75, 80, 85, 90, 95])
        ax.set_xlabel("Year", labelpad=2)

    ax = fig.add_axes([right_x, 0.088, right_width, 0.135])
    durations = [recovery[regime] for regime in REGIMES]
    ax.barh([1, 0], durations, height=0.44,
            color=[color for color, _ in REGIMES.values()], zorder=2)
    for y_pos, value in zip((1, 0), durations):
        ax.annotate(f"{value:g}", (value, y_pos), xytext=(4, 0),
                    textcoords="offset points", ha="left", va="center", fontsize=8.3)
    ax.set_title("Recovery time", loc="left", fontsize=8.6, weight="bold", pad=3.5)
    ax.set_yticks([1, 0], labels=[regime.capitalize() for regime in REGIMES])
    ax.set_ylim(-0.54, 1.54)
    ax.set_xlim(0, max(durations) * 1.22)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=6, integer=True, steps=[1, 2, 5, 10]))
    ax.grid(axis="x", color="#D8DDE0", linewidth=0.45)
    ax.tick_params(length=2.5, width=0.65, pad=3)
    ax.set_xlabel("Years", labelpad=2)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    draw(args.input, args.output)
