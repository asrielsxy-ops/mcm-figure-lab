"""Rebuild the two tennis forecast validation charts from digitised data."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


BASE = Path(__file__).resolve().parent
BLUE = "#1f77b4"
ORANGE = "#ff7f0e"


def read_series():
    with (BASE / "data.csv").open(encoding="utf-8", newline="") as fp:
        rows = list(csv.DictReader(fp))
    points = np.array([int(row["point"]) for row in rows])
    truth = np.array([int(row["truth_thirds"]) for row in rows]) / 3
    prediction = np.array([int(row["prediction_thirds"]) for row in rows]) / 3
    return points, truth, prediction


def draw(points, truth, prediction, variant, out):
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 10,
                         "pdf.fonttype": 42, "axes.linewidth": 0.8,
                         "axes.unicode_minus": True, "savefig.bbox": None}):
        fig = plt.figure(figsize=(15.39, 5), dpi=100, facecolor="white")
        ax = fig.add_axes((0.125, 0.11, 0.775, 0.77))
        for values, colour, label in ((truth, BLUE, "Truth"), (prediction, ORANGE, "Prediction")):
            ax.fill_between(points, values, 0, color=colour, alpha=0.2, linewidth=0)
            ax.plot(points, values, color=colour, marker="o", linewidth=1.5,
                    markersize=6, label=label)
        ax.set(xlim=(-15.5, 347.5), ylim=(-1.1, 1.1), xlabel="points", ylabel="Value of K_relative",
               xticks=np.arange(0, 301, 50), yticks=np.arange(-1, 1.01, 0.25))
        ax.legend(loc="upper left")
        if variant:
            gap = np.abs(truth - prediction)
            indices = np.flatnonzero(np.isclose(gap, gap.max()))
            assert indices.size == 1
            i = indices[0]
            ax.plot([points[i], points[i]], [truth[i], prediction[i]], color=ORANGE,
                    linestyle=(0, (3.5, 2.5)), linewidth=1.4, zorder=1.8)
            for value, colour in ((truth[i], BLUE), (prediction[i], ORANGE)):
                ax.plot(points[i], value, marker="o", markersize=8.8, fillstyle="none",
                        markeredgecolor=colour, markeredgewidth=0.85, zorder=2.2)
        fig.savefig(out, metadata={"CreationDate": None, "ModDate": None,
                                   "Title": "Model validation on a held-out tennis match"})
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=BASE)
    out = parser.parse_args().output_dir
    out.mkdir(parents=True, exist_ok=True)
    data = read_series()
    for variant, filename in ((False, "redraw.pdf"), (True, "variant.pdf")):
        draw(*data, variant, out / filename)


if __name__ == "__main__":
    main()
