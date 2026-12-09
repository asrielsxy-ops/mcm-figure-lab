"""Rebuild the independent simulation repeats and the observed benchmark."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


BLUE = "#007DB3"
ORANGE = "#BE5100"


def read_table(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def make_axes(height_mm):
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9,
        "axes.labelsize": 10, "axes.labelpad": 7,
        "axes.linewidth": 0.8, "axes.edgecolor": "#000000",
        "xtick.labelsize": 8.4, "ytick.labelsize": 8.4,
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })
    fig, ax = plt.subplots(figsize=(170 / 25.4, height_mm / 25.4))
    fig.subplots_adjust(left=0.112, right=0.975, bottom=0.185, top=0.86)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DEE3E6", linewidth=0.55)
    ax.tick_params(direction="out", width=0.7, length=3.1)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("black")
        spine.set_alpha(1)
        spine.set_linestyle("-")
    return fig, ax


def save_figure(fig, output):
    fig.savefig(output / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(output / "chart.png", dpi=300)
    plt.close(fig)


def draw(source, output):
    raw = read_table(source / "data.csv")
    summary = read_table(source / "summary.csv")
    printed = {r["quantity"]: float(r["reported_recipients"]) for r in summary}
    observed = printed["observed"]
    mean = printed["simulation mean"]
    scale = 70 / (426 - 36)
    repeats, counts, records = [], [], []
    for row in raw:
        repeat, py = int(row["experiment"]), int(row["read_row_px"])
        calibrated = (426 - py) * scale
        count = round(calibrated)
        repeats.append(repeat)
        counts.append(count)
        records.append({
            "source": "published figure (estimated)", "quantity": "final recipients",
            "repeat": repeat, "read_row_px": py, "calibrated_recipients": f"{calibrated:.3f}",
            "reading_min_recipients": f"{calibrated - 2 * scale:.3f}",
            "reading_max_recipients": f"{calibrated + 2 * scale:.3f}",
            "recipients": count,
        })
    for row in summary:
        records.append({
            "source": "printed summary", "quantity": row["quantity"],
            "repeat": "", "read_row_px": "", "calibrated_recipients": "",
            "reading_min_recipients": "", "reading_max_recipients": "",
            "recipients": row["reported_recipients"],
        })
    write_table(output / "plotted.csv", records)

    fig, ax = make_axes(83)
    dots = ax.scatter(repeats, counts, s=38, color=BLUE,
                      linewidths=0.6, edgecolors="white", zorder=3,
                      label="Independent repeat (approx.)")
    line = ax.axhline(observed, color=ORANGE, lw=1.35, linestyle=(0, (4, 2.4)),
                      zorder=2, label=f"Observed count ({observed:g})")
    ax.set(xlim=(0.35, 20.65), ylim=(32.3, 53.2),
           xlabel="Simulation repeat", ylabel="Final recipients (people)",
           xticks=repeats, yticks=[34, 38, 42, 46, 50])
    ax.legend(handles=[dots, line], loc="lower left", bbox_to_anchor=(0, 1.02),
              frameon=False, ncol=2, borderaxespad=0, columnspacing=1.8,
              handlelength=2.0)
    high, low = max(counts), min(counts)
    high_repeat, low_repeat = repeats[counts.index(high)], repeats[counts.index(low)]
    ax.annotate(str(high), (high_repeat, high), xytext=(6, 4),
                textcoords="offset points", ha="left", va="bottom", size=8.7)
    ax.annotate(str(low), (low_repeat, low), xytext=(7, 0),
                textcoords="offset points", ha="left", va="center", size=8.7)
    save_figure(fig, output)

    above = sum(v > observed for v in counts)
    equal = counts.count(observed)
    below = len(counts) - above - equal
    direction = "below" if mean < observed else "above"
    caption = (
        f"Final recipient counts in {len(repeats)} independent simulations of the same "
        f"information-sharing event. The figure-read counts put {above} repeats above "
        f"the observed {observed:g} people, {equal} at the observation and {below} below. "
        f"Repeat {high_repeat} reached about {high} recipients ({high-observed:g} above "
        f"observed), and repeat {low_repeat} reached about {low} ({observed-low:g} below). "
        f"The published simulation mean was {mean:.2f} recipients, "
        f"{abs(mean-observed):.2f} {direction} the observation. The dots are read to "
        f"the nearest person from plotted positions. A two-pixel vertical tolerance "
        f"corresponds to about ±{2 * scale:.2f} person. The benchmark and mean come "
        "from the printed summary.\n"
    )
    (output / "caption.md").write_text(caption, encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    draw(args.input_dir, args.output_dir)

