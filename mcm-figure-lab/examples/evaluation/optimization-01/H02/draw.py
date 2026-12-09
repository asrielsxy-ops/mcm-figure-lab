"""Plot the estimated initial-search probabilities at the supplied candidate delays."""

import csv
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
TARGET = 80
INK = "#233741"
CURVE = "#396E83"
TARGET_COLOR = "#985123"


def main():
    with (HERE / "input" / "data.csv").open(encoding="utf-8-sig", newline="") as fp:
        rows = sorted((int(r["delay_min"]),
                       100 * float(r["estimated_initial_success_probability"]))
                      for r in csv.DictReader(fp))
    delays, probabilities = zip(*rows)
    last_pass = max(i for i, p in enumerate(probabilities) if p >= TARGET)
    first_fail = last_pass + 1

    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "axes.unicode_minus": True})
    fig, ax = plt.subplots(figsize=(16 / 2.54, 8.25 / 2.54), facecolor="white")
    fig.subplots_adjust(left=0.125, right=0.975, bottom=0.19, top=0.947)
    ax.set_xlim(-3, 123)
    ax.set_ylim(57, 103)
    ax.set_xticks(delays)
    ax.set_yticks(range(60, 101, 10))
    ax.tick_params(length=3.1, width=0.65, labelsize=8.5, colors=INK)
    for spine in ax.spines.values():
        spine.set(color="#A8BABF", linewidth=0.65)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DFE6E8", linewidth=0.55)
    ax.set_xlabel("Waiting time (min)", color=INK, fontsize=9.3, labelpad=6)
    ax.set_ylabel("Estimated initial success probability (%)",
                  color=INK, fontsize=9.3, labelpad=7)
    ax.axhline(TARGET, color=TARGET_COLOR, linewidth=1.05, linestyle=(0, (4, 2.7)))
    ax.annotate("80% target", (0, TARGET), xytext=(1.5, 3.7), textcoords="offset points",
                color=TARGET_COLOR, fontsize=8.5, va="bottom")
    ax.plot(delays, probabilities, color=CURVE, linewidth=1.2, marker="o",
            markersize=4.4, markerfacecolor="white", markeredgewidth=1.05)
    for index, dx, dy, alignment in [(last_pass, 4, 10.5, "left"),
                                     (first_fail, -3, -15, "right")]:
        delay, probability = rows[index]
        ax.plot(delay, probability, marker="o", markersize=5.4,
                markerfacecolor=CURVE, markeredgecolor="white", markeredgewidth=0.7)
        ax.annotate(f"{delay} min · ≈{probability:.0f}%", (delay, probability),
                    xytext=(dx, dy), textcoords="offset points",
                    ha=alignment, va="center", fontsize=8.8, color=INK,
                    fontweight="bold")
    fig.savefig(HERE / "chart.pdf", metadata={
        "Title": "Initial search success probability at candidate waiting times",
        "Subject": "Approximate readings at 10-minute intervals and an 80% target.",
        "CreationDate": datetime(2000, 1, 1, tzinfo=timezone.utc)})
    plt.close(fig)


if __name__ == "__main__":
    main()
