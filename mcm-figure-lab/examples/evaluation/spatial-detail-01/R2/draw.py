"""Draw the battery-runtime figure from the supplied light-load measurements."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator


def load_series(data_dir):
    by_power = defaultdict(list)
    with (data_dir / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            power = float(row["system_power_W"])
            by_power[power].append((
                float(row["ambient_temperature_C"]),
                float(row["time_to_empty_min"]),
            ))
    return {power: sorted(observations) for power, observations in by_power.items()}


def draw(data_dir, destination):
    series = load_series(data_dir)
    styles = {
        1.00: ("#126DB3", "o"),
        1.28: ("#BE560B", "s"),
        1.56: ("#087D69", "D"),
        1.84: ("#7847A5", "^"),
    }
    reading_offsets = {
        (1.00, -10): (1, 12, "left"),
        (1.00, 10): (0, 7, "center"),
        (1.00, 30): (0, 7, "center"),
        (1.84, 10): (0, -11, "center"),
    }
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.3,
        "axes.labelsize": 9.2,
        "axes.linewidth": 0.72,
        "axes.edgecolor": "#000000",
        "axes.unicode_minus": True,
        "pdf.fonttype": 42,
    })
    fig, ax = plt.subplots(figsize=(160 / 25.4, 88 / 25.4))
    fig.subplots_adjust(left=0.113, right=0.835, bottom=0.172, top=0.923)
    ax.set_xlim(-11.4, 36.5)
    ax.set_ylim(235, 548)
    ax.set_xticks(range(-10, 36, 5))
    ax.set_yticks(range(250, 526, 50))
    ax.yaxis.set_minor_locator(MultipleLocator(25))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DFE3E6", linewidth=0.5)
    ax.tick_params(direction="out", width=0.65, length=3, pad=3.5)
    ax.tick_params(axis="y", which="minor", width=0.5, length=1.8)
    ax.set_xlabel("Ambient temperature (°C)", labelpad=6)
    ax.set_ylabel("Time to empty (min)", labelpad=5.5)
    ax.text(1.024, 1.015, "System power", transform=ax.transAxes,
            ha="left", va="bottom", fontsize=8.2, color="#2C3339")

    for power, points in sorted(series.items()):
        color, marker = styles[power]
        temperature, runtime = zip(*points)
        ax.plot(temperature, runtime, color=color, marker=marker,
                lw=1.65, ms=3.4, mec=color, mfc="white", mew=0.85)
        ax.text(1.024, runtime[-1], f"{power:.2f} W",
                transform=ax.get_yaxis_transform(), va="center",
                ha="left", color=color, fontsize=8.5)
        for x, y in points:
            position = reading_offsets.get((power, x))
            if position is None:
                continue
            dx, dy, align = position
            ax.plot(x, y, marker=marker, ms=4.1, mec=color, mfc=color)
            ax.annotate(f"≈{y:.0f}", (x, y), xytext=(dx, dy),
                        textcoords="offset points", va="center", ha=align,
                        color=color, fontsize=8.1)
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, format="pdf", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    draw(args.input, args.output)
