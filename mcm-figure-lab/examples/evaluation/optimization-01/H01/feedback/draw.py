"""Compare road-condition shares before and after the route change."""

import csv
from decimal import Decimal
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


HERE = Path(__file__).resolve().parent
SERIES = (("before_percent", "Before", "#4e659b"),
          ("after_percent", "After", "#b8a8cf"))


def draw(input_path, output_path):
    with input_path.open(encoding="utf-8-sig", newline="") as source:
        records = list(csv.DictReader(source))
    positions = np.arange(len(records))
    differences = [Decimal(r["after_percent"]) - Decimal(r["before_percent"])
                   for r in records]
    changes = [Decimal(r["reported_relative_change_percent"]) for r in records]
    absolute_leader = differences.index(max(differences))
    relative_leader = changes.index(max(changes))
    bar_width = 0.32

    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 8,
                         "pdf.fonttype": 42, "axes.unicode_minus": True}):
        fig, ax = plt.subplots(figsize=(160 / 25.4, 76 / 25.4))
        fig.subplots_adjust(left=0.095, right=0.985, bottom=0.143, top=0.977)
        ax.set_facecolor("#eeeef2")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="white", linewidth=0.75)
        ax.set(ylim=(0, 100), yticks=range(0, 101, 20),
               ylabel="Share (%)", xlim=(-0.53, len(records) - 0.47))
        ax.set_xticks(positions, [r["category"] for r in records])
        ax.tick_params(axis="x", length=0, pad=5, labelsize=8)
        ax.tick_params(axis="y", width=0.65, length=2.6, pad=3)
        for spine in ax.spines.values():
            spine.set(visible=True, color="#000000", linewidth=0.85,
                      linestyle="-", alpha=1.0, zorder=4)

        for index, (field, label, color) in enumerate(SERIES):
            centers = positions + (index - 0.5) * bar_width
            values = [float(r[field]) for r in records]
            ax.bar(centers, values, width=bar_width, color=color, label=label)
            for row in {absolute_leader, relative_leader}:
                ax.annotate(f"{values[row]:.1f}", (centers[row], values[row]),
                            xytext=(0, 3), textcoords="offset points",
                            ha="center", va="bottom", fontsize=7.4)

        ax.legend(loc="upper left", bbox_to_anchor=(0.015, 0.987), ncols=2,
                  frameon=False, borderaxespad=0.2, handlelength=1.4,
                  handletextpad=0.42, columnspacing=1.2)

        def mark_pair(row, label):
            top = max(float(records[row][field]) for field, _, _ in SERIES)
            level = top + 7
            left, right = positions[row] - bar_width, positions[row] + bar_width
            ax.plot([left, left, right, right],
                    [level - 1.2, level, level, level - 1.2],
                    color="#45414b", lw=0.6)
            ax.annotate(label, (positions[row], level), xytext=(0, 2.4),
                        textcoords="offset points", ha="center", va="bottom",
                        fontsize=8.0, fontweight="bold")

        if relative_leader == absolute_leader:
            mark_pair(absolute_leader,
                      f"{differences[absolute_leader]:+.1f} pp, "
                      f"{changes[relative_leader]:+.1f}% relative")
        else:
            mark_pair(relative_leader, f"{changes[relative_leader]:+.1f}% relative")
            mark_pair(absolute_leader, f"{differences[absolute_leader]:+.1f} pp")
        fig.savefig(output_path, metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)


if __name__ == "__main__":
    draw(HERE.parent / "input" / "data.csv", HERE / "chart.pdf")
