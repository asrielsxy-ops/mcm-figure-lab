"""Rebuild team 2515324's Figure 14 from nine digitized yield estimates."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
SCENARIOS = (
    ("Both", "Insecticides & Herbicides"),
    ("Insecticides only", "Only Insecticides"),
    ("Neither", "Neither"),
)
SERIES = (
    (Decimal("0.005"), Decimal("0.002"), "#33AE7D"),
    (Decimal("0.003"), Decimal("0.003"), "#C3D788"),
    (Decimal("0.002"), Decimal("0.005"), "#F7E89B"),
)
TITLE = "Sensitivity Analysis of Competition Coefficients under Different Chemical Usage Scenarios"
WIDTH_IN = 160 / 25.4
SOURCE_WIDTH, SOURCE_HEIGHT = 989, 590
POINTS_PER_PIXEL = WIDTH_IN * 72 / SOURCE_WIDTH


def read_yields(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    values = {
        (r["management"], Decimal(r["r_w_c"]), Decimal(r["r_c_w"])): int(r["approx_yield"])
        for r in rows
    }
    required = {(scenario, a, b) for scenario, _ in SCENARIOS for a, b, _ in SERIES}
    if len(values) != len(rows) or set(values) != required:
        raise ValueError("Expected one yield estimate for each scenario and coefficient pair.")
    return values


def draw(values, output):
    # At 100 dpi in the source bitmap, a Matplotlib point spans 100/72 pixels.
    scale = 100 / 72 * POINTS_PER_PIXEL
    style = {
        "font.family": "DejaVu Sans",
        "mathtext.fontset": "dejavusans",
        "font.size": 10 * scale,
        "axes.titlesize": 11.8 * scale,
        "axes.titlepad": 5 * scale,
        "axes.labelsize": 10 * scale,
        "axes.labelpad": 4 * scale,
        "axes.linewidth": .8 * scale,
        "xtick.major.size": 3.5 * scale,
        "ytick.major.size": 3.5 * scale,
        "xtick.major.width": .8 * scale,
        "ytick.major.width": .8 * scale,
        "xtick.major.pad": 3.5 * scale,
        "ytick.major.pad": 3.5 * scale,
        "pdf.fonttype": 42,
    }
    output.mkdir(parents=True, exist_ok=True)
    with plt.rc_context(style):
        figure = plt.figure(figsize=(WIDTH_IN, WIDTH_IN * SOURCE_HEIGHT / SOURCE_WIDTH))
        # Exact fractional axes box of the embedded image, measured between spine centres.
        ax = figure.add_axes([70 / SOURCE_WIDTH, 53 / SOURCE_HEIGHT,
                              910 / SOURCE_WIDTH, 505 / SOURCE_HEIGHT])
        for index, (a, b, color) in enumerate(SERIES):
            centres = [group + (index - 1) * .25 for group in range(len(SCENARIOS))]
            heights = [values[(scenario, a, b)] for scenario, _ in SCENARIOS]
            label = rf"$r_{{w,c}} = {a:.3f}, r_{{c,w}} = {b:.3f}$"
            ax.bar(centres, heights, width=.25, color=color, linewidth=0, label=label)
        ax.set_xlim(-.5125, 2.5125)
        ax.set_ylim(0, 505 * 300 / 485)
        ax.set_yticks(range(0, 301, 50))
        ax.set_xticks(range(len(SCENARIOS)), labels=[label for _, label in SCENARIOS])
        ax.set_ylabel(r"Organic Nitrogen Yield of Crops $H(t)$", labelpad=5.5 * scale)
        ax.set_xlabel("Chemical Usage Scenarios")
        ax.set_title(TITLE)
        ax.set_axisbelow(False)
        ax.grid(visible=True, axis="both", which="major", color="#B0B0B0",
                linewidth=.8 * scale, alpha=.3)
        legend = ax.legend(loc="upper center", frameon=True, fontsize=10 * scale,
                           labelspacing=.68)
        legend.get_frame().set_linewidth(1.0 * scale)
        figure.savefig(output / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
        figure.savefig(output / "preview.png", dpi=SOURCE_WIDTH / WIDTH_IN)
        plt.close(figure)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE.parent / "input" / "data.csv")
    parser.add_argument("--output-dir", type=Path, default=HERE)
    args = parser.parse_args()
    draw(read_yields(args.data), args.output_dir)
