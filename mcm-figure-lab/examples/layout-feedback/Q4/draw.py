"""Plot zone-specific AHP compositions. Use unrounded weights for geometry."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter
import numpy as np


HERE = Path(__file__).resolve().parent
ZONES = ["核心野生动物保护区", "居民聚居区", "牲畜放牧区"]
ZONES_EN = ["Wildlife", "Human", "Livestock"]
OBJECTIVES = ["野生动物保护", "自然资源保护", "当地经济利益", "动物与旅游的互动"]
LEGEND = [
    "Wildlife protection section", "Natural resources conservation section",
    "Local financial interest section", "Animal tourism interactions section"
]
COLORS = ["#0E606B", "#1597A5", "#FFF4F2", "#FEB3AE"]

# The three reciprocal pairwise comparison matrices in the paper directly
# above the plot. Their principal eigenvectors recover the bar boundaries.
PAIRWISE = [
    [[1, 2, 7, 4], [1/2, 1, 3, 2], [1/7, 1/3, 1, 1/5], [1/4, 1/2, 5, 1]],
    [[1, 1, 1/2, 1/3], [1, 1, 1/4, 1/5], [2, 4, 1, 1], [3, 5, 1, 1]],
    [[1, 1/2, 1, 1/2], [2, 1, 3, 1/2], [1, 1/3, 1, 1/4], [2, 2, 4, 1]],
]


def weights():
    with (HERE / "data.csv").open(encoding="utf-8-sig", newline="") as handle:
        labels = {(r["zone"], r["objective"]): int(r["weight_percent"]) for r in csv.DictReader(handle)}
    reported = np.array([[labels[zone, obj] for obj in OBJECTIVES] for zone in ZONES])
    widths = []
    for matrix in PAIRWISE:
        values, vectors = np.linalg.eig(matrix)
        principal = vectors[:, np.argmax(values.real)].real
        widths.append(100 * principal / principal.sum())
    widths = np.array(widths)
    assert np.allclose(widths.sum(axis=1), 100) and np.array_equal(np.rint(widths), reported)
    return reported, widths


def main():
    reported, widths = weights()
    style = {"font.family": "STIXGeneral", "font.weight": "bold",
             "font.size": 9.0, "axes.labelweight": "bold", "pdf.fonttype": 42,
             "axes.linewidth": .55, "xtick.major.width": .55, "ytick.major.width": .55}
    with plt.rc_context(style):
        # Normalised layout follows the landscape aspect ratio of the source.
        fig = plt.figure(figsize=(6.95, 2.40))
        ax = fig.add_axes([.105, .162, .523, .815])
        for y, (numbers, fraction) in enumerate(zip(reported, widths)):
            offset = 0.
            for k, (label, width) in enumerate(zip(numbers, fraction)):
                ax.barh(y, width, left=offset, height=.56, color=COLORS[k],
                        edgecolor="black", linewidth=.48)
                ax.text(offset + width/2, y, f"{label}%", ha="center", va="center",
                        color=("white" if k < 2 else "black"), fontsize=9.0)
                offset += width
        ax.set(xlim=(0, 100), ylim=(2.5, -.5), yticks=range(3), yticklabels=ZONES_EN,
               xticks=range(0, 101, 20), xlabel="Weight of the four sections", ylabel="Land type")
        ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.xaxis.labelpad = 1.2
        ax.yaxis.labelpad = .2
        ax.tick_params(axis="x", pad=2, length=3)
        ax.tick_params(axis="y", pad=2, length=2, direction="inout")
        for k, (text, color) in enumerate(zip(LEGEND, COLORS)):
            # Keep all four legend entries in the upper right, as in Fig. 7.
            y = .946 - k*.068
            fig.add_artist(Rectangle((.648, y-.0285), .0405, .057,
                                     transform=fig.transFigure, linewidth=.46,
                                     edgecolor="black", facecolor=color))
            fig.text(.693, y, text, va="center", fontsize=8.9)
        fig.savefig(HERE / "chart.pdf", metadata={"CreationDate": None})
        plt.close(fig)


if __name__ == "__main__":
    main()
