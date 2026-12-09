"""Draw absolute and source-reported relative changes in road-condition shares."""

import csv
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.transforms import blended_transform_factory


HERE = Path(__file__).resolve().parent
INK = "#24343D"
MUTED = "#495B65"
RULE = "#BECCD0"


def signed_value(number):
    return f"{number:+.1f}".replace("-", "−")


def draw_panel(ax, rows, field, bounds, ticks, color, light_color, title):
    values = [row[field] for row in rows]
    ax.set_xlim(*bounds)
    ax.set_ylim(len(rows) - 0.5, -0.5)
    ax.set_xticks(ticks)
    ax.set_yticks([])
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#E1E7E8", linewidth=0.55)
    ax.axvline(0, color=MUTED, linewidth=0.8)
    ax.tick_params(axis="x", labelsize=8, length=2.6, pad=3, colors=INK)
    for spine in ax.spines.values():
        spine.set(color=RULE, linewidth=0.6)
    ax.set_title(title, loc="left", fontsize=8.6, linespacing=1.25,
                 pad=7, color=INK, fontweight="bold")
    for y, value in enumerate(values):
        maximum = value == max(values)
        ax.barh(y, float(value), height=0.33,
                color=color if maximum else light_color, zorder=2)
        ax.annotate(signed_value(value), (float(value), y),
                    xytext=(3.1 if value >= 0 else -3.1, 0),
                    textcoords="offset points",
                    ha="left" if value >= 0 else "right", va="center",
                    fontsize=8.1, fontweight="bold" if maximum else "normal",
                    color=color if maximum else INK)


def main():
    with (HERE / "input" / "data.csv").open(encoding="utf-8-sig", newline="") as fp:
        records = list(csv.DictReader(fp))
    rows = []
    for record in records:
        before = Decimal(record["before_percent"])
        after = Decimal(record["after_percent"])
        rows.append(dict(category=record["category"], before=before, after=after,
                         delta=after - before,
                         relative=Decimal(record["reported_relative_change_percent"])))

    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "axes.unicode_minus": True})
    fig = plt.figure(figsize=(16 / 2.54, 7.8 / 2.54), facecolor="white")
    ax_delta = fig.add_axes((0.251, 0.12, 0.335, 0.72))
    ax_relative = fig.add_axes((0.639, 0.12, 0.343, 0.72))
    draw_panel(ax_delta, rows, "delta", (-42, 51), [-20, 0, 20],
               "#006B70", "#78AAA8", "Share change\n(percentage points)")
    draw_panel(ax_relative, rows, "relative", (-145, 165), [-100, -50, 0, 50, 100],
               "#97451B", "#C99772", "Reported relative change\n(%)")
    ax_category = fig.add_axes((0.021, 0.12, 0.213, 0.72), sharey=ax_delta)
    ax_category.set_axis_off()
    ax_category.set_title("Road condition\nBefore → after", loc="left",
                          fontsize=8.6, linespacing=1.25, pad=7,
                          color=INK, fontweight="bold")
    xy = blended_transform_factory(ax_category.transAxes, ax_category.transData)
    for y, row in enumerate(rows):
        ax_category.annotate(row["category"], xy=(0, y), xycoords=xy,
                             xytext=(0, 4.4), textcoords="offset points",
                             ha="left", va="center", fontsize=8.3, color=INK)
        ax_category.annotate(f"{row['before']:.1f}% → {row['after']:.1f}%",
                             xy=(0, y), xycoords=xy, xytext=(0, -5.7),
                             textcoords="offset points", ha="left", va="center",
                             fontsize=7.7, color=MUTED)
    fig.savefig(HERE / "chart.pdf", metadata={
        "Title": "Road-condition shares before and after route optimization",
        "Subject": "Percentage-point changes use rounded input shares. Relative changes are reported values.",
        "CreationDate": datetime(2000, 1, 1, tzinfo=timezone.utc)})
    plt.close(fig)


if __name__ == "__main__":
    main()
