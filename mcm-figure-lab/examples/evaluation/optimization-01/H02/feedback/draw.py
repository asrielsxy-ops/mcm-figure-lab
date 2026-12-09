"""Render the 13 digitized points for the best initial search position."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
TARGET = 80
# Most frequent orange among the interior curve pixels in the paper crop.
CURVE = "#EF822F"


def main():
    source = HERE.parent / "input" / "data.csv"
    with source.open(encoding="utf-8-sig", newline="") as table:
        samples = sorted(
            (int(row["delay_min"]), 100 * float(row["estimated_initial_success_probability"]))
            for row in csv.DictReader(table)
        )
    waits, probabilities = zip(*samples)
    last_meeting = max(i for i, p in enumerate(probabilities) if p >= TARGET)
    edge_points = samples[last_meeting:last_meeting + 2]

    with plt.rc_context({"font.family": "sans-serif",
                         "font.sans-serif": ["Calibri", "Carlito", "DejaVu Sans"],
                         "font.size": 10, "pdf.fonttype": 42}):
        fig, ax = plt.subplots(figsize=(160 / 25.4, 85 / 25.4), facecolor="white")
        fig.subplots_adjust(left=0.125, right=0.976, bottom=0.182, top=0.96)
        ax.set_xlim(waits[0] - 2, waits[-1] + 2)
        ax.set_ylim(50, 104)
        ax.set_xticks(waits)
        ax.set_yticks(range(50, 101, 10))
        ax.tick_params(direction="out", length=3, width=0.75, labelsize=9)
        ax.set_xlabel("Waiting time (min)", labelpad=5)
        ax.set_ylabel("Estimated initial search success (%)", labelpad=6)
        for spine in ax.spines.values():
            spine.set(visible=True, color="black", linestyle="-", linewidth=0.85, alpha=1)

        ax.set_axisbelow(True)
        for y in (60, 70, 90, 100):
            ax.axhline(y, linewidth=0.5, color="#DEDEDE", zorder=0)
        ax.axhline(TARGET, linewidth=0.85, color="#797979", linestyle=(0, (5, 3)), zorder=1)
        ax.plot(waits, probabilities, color=CURVE, linewidth=2.2, solid_capstyle="round")
        edge_x, edge_y = zip(*edge_points)
        ax.scatter(edge_x, edge_y, s=30, color=CURVE, edgecolors="white", linewidths=0.55,
                   zorder=3)
        fig.savefig(HERE / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)


if __name__ == "__main__":
    main()
