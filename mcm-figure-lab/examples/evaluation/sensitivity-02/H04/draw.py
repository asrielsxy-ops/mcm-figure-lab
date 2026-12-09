"""Draw first-order Sobol estimates and their reported interval endpoints."""

import argparse
import csv
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def load_factors(input_dir):
    factors = []
    with (input_dir / "data.csv").open(encoding="utf-8-sig", newline="") as src:
        for row in csv.DictReader(src):
            estimate = 100 * float(row["first_order_sobol"])
            lower = 100 * float(row["ci95_lower"])
            upper = 100 * float(row["ci95_upper"])
            if not all(math.isfinite(x) for x in (estimate, lower, upper)):
                raise ValueError("Each factor needs finite values.")
            if not lower <= estimate <= upper:
                raise ValueError(f"Interval does not contain estimate for {row['factor']}.")
            factors.append((row["factor"].strip(), estimate, lower, upper))
    if len(factors) < 2:
        raise ValueError("At least two factors are needed for the top-two total.")
    return sorted(factors, key=lambda factor: factor[1], reverse=True)


def draw(input_dir, output):
    factors = load_factors(input_dir)
    total = factors[0][1] + factors[1][1]
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":8, "pdf.fonttype":42})
    fig, ax = plt.subplots(figsize=(160 / 25.4, 85 / 25.4))
    fig.subplots_adjust(left=.245, right=.975, bottom=.19, top=.98)
    palette = ["#D86962", "#EE914B", "#E9AD36", "#B3CB55", "#79BC71"]
    for y, (factor, color) in enumerate(zip(factors, palette)):
        name, estimate, lower, upper = factor
        ax.barh(y, estimate, height=.57, color=color, edgecolor="#383838", linewidth=.48)
        ax.errorbar(estimate, y, xerr=[[estimate-lower],[upper-estimate]], fmt="none",
                    ecolor="#181818", elinewidth=1.05, capsize=3.2, capthick=.95)
        ax.annotate(f"{estimate:g}%  [{lower:g}–{upper:g}]", (upper,y),
                    xytext=(4,0), textcoords="offset points", va="center", fontsize=7.6)
    ax.set_yticks(range(len(factors)), [row[0] for row in factors])
    ax.set_ylim(len(factors)-.43, -.54)
    ax.set_xlim(0, 85)
    ax.set_xticks(range(0,81,10))
    ax.set_xlabel("First-order Sobol index (% of variance), 95% intervals")
    ax.text(.98,.067,f"Top two: {total:g}%", transform=ax.transAxes, ha="right", fontsize=8)
    ax.grid(axis="x", color="#DFDFDF", lw=.48)
    ax.set_axisbelow(True)
    ax.tick_params(length=2.4, width=.65, pad=3)
    for spine in ax.spines.values():
        spine.set(color="#000000", linewidth=.7)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().with_name("reviewed.pdf"))
    args = parser.parse_args()
    draw(args.input, args.output)
