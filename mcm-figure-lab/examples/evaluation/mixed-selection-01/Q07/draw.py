"""Render three validation-fold confusion matrices from a four-column CSV.

Usage: python draw.py input.csv outdir
Requires Python 3 and Matplotlib.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator, StrMethodFormatter


CLASSES = ("negative", "positive")
FOLDS = (1, 2, 3)
TEXT = "#26333B"
# Samples of Seaborn's sequential rocket palette keep the script Matplotlib-only.
COUNT_PALETTE = LinearSegmentedColormap.from_list("count_rocket", [
    "#03051a", "#20122e", "#3f1b43", "#611f53", "#841e5a", "#a8185a",
    "#cb1b4f", "#e43841", "#f06043", "#f58860", "#f6ab83", "#f7ccaf", "#faebdd",
])


def read_counts(path):
    counts = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            fold = int(row["fold"])
            actual = row["verified_status"]
            predicted = row["assigned_status"]
            count = int(row["number_of_images"])
            cell = (fold, actual, predicted)
            if cell in counts or count < 0:
                raise ValueError(f"Duplicate cell or negative count at {cell}")
            counts[cell] = count

    expected = {(fold, actual, predicted)
                for fold in FOLDS for actual in CLASSES for predicted in CLASSES}
    if counts.keys() != expected:
        raise ValueError(f"Unexpected or missing matrix cells: {counts.keys() ^ expected}")
    return counts


def compute_matrices(counts):
    matrices = []
    for fold in FOLDS:
        cells = []
        totals = {}
        for actual in CLASSES:
            total = sum(counts[fold, actual, label] for label in CLASSES)
            if total == 0:
                raise ValueError(f"Cannot calculate a row percentage for empty {actual} fold {fold}")
            totals[actual] = total
            for predicted in CLASSES:
                count = counts[fold, actual, predicted]
                cells.append({"actual": actual, "predicted": predicted,
                              "outcome": f"{'True' if actual == predicted else 'False'} {predicted}",
                              "images": count, "actual_class_total": total,
                              "row_percent": 100 * count / total})
        matrices.append({"fold": fold, "actual_class_totals": totals,
                         "images": sum(totals.values()), "cells": cells})
    return matrices


def text_color(fill):
    linear = [channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
              for channel in fill[:3]]
    luminance = sum(c * w for c, w in zip(linear, (0.2126, 0.7152, 0.0722)))
    return "#FFFFFF" if luminance < 0.179 else "#13161B"


def draw_matrix(ax, matrix, left, bottom, cell_size, scale):
    center = left + cell_size
    ax.text(center, bottom + 2 * cell_size + 0.125, f"Fold {matrix['fold']}",
            ha="center", va="bottom", size=11.2, weight="bold", color=TEXT)
    for i, label in enumerate(CLASSES):
        ax.text(left + (i + 0.5) * cell_size, bottom - 0.09, label.title(),
                ha="center", va="top", size=8.4, color=TEXT)

    for cell in matrix["cells"]:
        col = CLASSES.index(cell["predicted"])
        row = CLASSES.index(cell["actual"])
        x = left + col * cell_size
        y = bottom + (1 - row) * cell_size
        fill = COUNT_PALETTE(scale(cell["images"]))
        ax.add_patch(Rectangle((x, y), cell_size, cell_size,
                               facecolor=fill, edgecolor="white", linewidth=0.45))
        cx, cy = x + cell_size / 2, y + cell_size / 2
        ink = text_color(fill)
        ax.text(cx, cy + 0.086, f"{cell['images']:,}", ha="center", va="center",
                size=11.1, color=ink, weight="bold")
        ax.text(cx, cy - 0.105, f"{cell['row_percent']:.2f}%",
                ha="center", va="center", size=8.3, color=ink)


def render(matrices, outdir):
    cell_size = 0.93
    gap = 0.19
    left = 0.98
    bottom = 0.62
    matrix_right = left + 3 * 2 * cell_size + 2 * gap
    bar_left = matrix_right + 0.22
    bar_width = 0.105
    width = bar_left + bar_width + 0.53
    height = bottom + 2 * cell_size + 0.45
    maximum = max(cell["images"] for matrix in matrices for cell in matrix["cells"])
    scale = Normalize(vmin=0, vmax=maximum)
    with plt.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "savefig.facecolor": "white", "figure.facecolor": "white"}):
        fig = plt.figure(figsize=(width, height))
        ax = fig.add_axes((0, 0, 1, 1), xlim=(0, width), ylim=(0, height),
                          aspect="equal", frameon=False)
        ax.set_axis_off()
        for i, matrix in enumerate(matrices):
            draw_matrix(ax, matrix, left + i * (2 * cell_size + gap), bottom, cell_size, scale)

        for i, label in enumerate(CLASSES):
            ax.text(left - 0.07, bottom + (1.5 - i) * cell_size, label.title(),
                    ha="right", va="center", size=8.4, color=TEXT)
        ax.text(0.13, bottom + cell_size, "Actual class (% by row)", ha="center", va="center",
                rotation="vertical", size=9.0, color=TEXT, weight="bold")
        ax.text((left + matrix_right) / 2, 0.14,
                "Predicted class (positive if score ≥ 0.50)",
                ha="center", va="bottom", size=9.0, color=TEXT, weight="bold")

        bar_ax = fig.add_axes((bar_left / width, bottom / height, bar_width / width,
                               2 * cell_size / height))
        steps = MaxNLocator(nbins=5, steps=(1, 2, 2.5, 5, 10), integer=True)
        ticks = [t for t in steps.tick_values(0, maximum) if 0 <= t <= maximum]
        bar = fig.colorbar(matplotlib.cm.ScalarMappable(norm=scale, cmap=COUNT_PALETTE),
                           cax=bar_ax, ticks=ticks, format=StrMethodFormatter("{x:,.0f}"))
        bar.solids.set_rasterized(False)
        bar.solids.set_edgecolor("face")
        bar.outline.set_visible(False)
        bar_ax.tick_params(labelsize=7.7, colors=TEXT, width=0.5, length=2.5, pad=3)
        ax.text(bar_left - 0.012, bottom + 2 * cell_size + 0.125, "Images",
                ha="left", va="bottom", size=8.5, color=TEXT)

        fig.savefig(outdir / "revised.png", dpi=400)
        fig.savefig(outdir / "revised.pdf",
                    metadata={"Title": "Confusion matrices at a classification threshold of 0.50"})
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("outdir", type=Path)
    args = parser.parse_args()
    matrices = compute_matrices(read_counts(args.input))
    args.outdir.mkdir(parents=True, exist_ok=True)
    render(matrices, args.outdir)
    notes = {
        "source": "2021 MCM C, team 2107870, figure 14, PDF page 20",
        "input_sha256": hashlib.sha256(args.input.read_bytes()).hexdigest(),
        "positive_threshold": 0.50,
        "rule": "Classify an image as positive if its score is at least 0.50.",
        "rows": "Actual class, negative above positive",
        "columns": "Predicted class, negative on the left",
        "cell_values": "Each cell shows an image count above its percentage within the actual class.",
        "color": "All three matrices share a linear count scale from 0 to the largest cell count. The narrow bar is labeled Images.",
        "color_limits_images": [0, max(cell["images"] for matrix in matrices for cell in matrix["cells"])],
        "folds": matrices,
    }
    (args.outdir / "notes.json").write_text(json.dumps(notes, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
