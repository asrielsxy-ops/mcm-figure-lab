"""Render direct cost across the tested employee churn rates."""

import argparse
import csv
from decimal import Decimal
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator


def draw(input_dir, output_dir):
    with (input_dir / "data.csv").open(encoding="utf-8-sig", newline="") as source:
        data = sorted(csv.DictReader(source), key=lambda row: int(row["churn_pct"]))
    costs = {}
    recruitment = {}
    for row in data:
        churn = int(row["churn_pct"])
        costs[churn] = Decimal(row["total_direct_cost_sigma"])
        recruitment[churn] = Decimal(row["recruitment_fraction"]) * 100
        assert costs[churn] == Decimal(row["training_cost_sigma"]) + Decimal(row["recruitment_cost_sigma"])
    peak, low = max(costs, key=costs.get), min(costs, key=costs.get)
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "plotted.csv").open("w", newline="", encoding="utf-8") as dest:
        writer = csv.writer(dest)
        writer.writerow(["churn_pct", "total_direct_cost_sigma", "recruitment_pct"])
        for churn, cost in costs.items():
            writer.writerow([churn, f"{cost:.2f}", f"{recruitment[churn]:.0f}"])

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42,
                         "axes.edgecolor": "black", "axes.linewidth": 0.75})
    fig, ax = plt.subplots(figsize=(170 / 25.4, 100 / 25.4))
    fig.subplots_adjust(left=0.115, bottom=0.16, right=0.974, top=0.96)
    xs = list(costs)
    ax.set_xlim(20.4, 40.6)
    ax.set_ylim(503, 637)
    ax.set_xticks([21, 23, 25, 27, 29, 31, 33, 35, 37, 39, 40])
    ax.xaxis.set_minor_locator(MultipleLocator(1))
    ax.yaxis.set_major_locator(MultipleLocator(20))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DCE3E7", linewidth=0.55)
    ax.plot(xs, [float(costs[x]) for x in xs], color="#007DBA", linewidth=1.7,
            marker="o", markersize=4.4, markeredgecolor="white", markeredgewidth=0.55)
    ax.set_xlabel("Employee churn rate (%)", labelpad=6)
    ax.set_ylabel("Total direct cost (σ)", labelpad=7)
    ax.tick_params(direction="out", length=3, width=0.7, pad=4)
    for x, xytext, ha in [(peak, (26.65, 628.5), "left"),
                           (35, (33.95, 517.3), "right"),
                           (low, (38.0, 511.5), "center")]:
        ax.scatter([x], [float(costs[x])], s=31, color="#007DBA",
                   edgecolors="white", linewidths=0.65, zorder=3)
        label = f"{costs[x]:.2f} σ"
        if x == low:
            label = "Min. " + label
        if x == peak:
            label = "Max. " + label
        if x in (25, 35):
            label += f"\nRecruitment {recruitment[x]:.0f}%"
        ax.annotate(label, xy=(x, float(costs[x])), xytext=xytext, ha=ha, va="center",
                    fontsize=8.2, linespacing=1.24, color="#163D54",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5},
                    arrowprops={"arrowstyle": "-", "color": "#627680",
                                "linewidth": 0.67, "shrinkA": 3, "shrinkB": 4})
    fig.savefig(output_dir / "chart.pdf", metadata={"Title": "Total direct cost by employee churn rate"})
    fig.savefig(output_dir / "chart.png", dpi=300, facecolor="white")
    plt.close(fig)
    loss = costs[25] - costs[35]
    rise = recruitment[35] - recruitment[25]
    (output_dir / "caption.md").write_text(
        f"**Direct cost at 80% position occupancy.** Cost fluctuates across the tested churn rates "
        f"and is lower at the end of the range. Its highest value is {costs[peak]:.2f} σ at "
        f"{peak}% churn and its lowest is {costs[low]:.2f} σ at {low}%. Increasing churn from "
        f"25% to 35% lowers cost by {loss:.2f} σ and raises required recruitment from "
        f"{recruitment[25]:.0f}% to {recruitment[35]:.0f}% (+{rise:.0f} percentage points). "
        "Markers show published model-table entries. Segments guide the eye between tested rates.\n",
        encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    draw(args.input_dir, args.output_dir)
