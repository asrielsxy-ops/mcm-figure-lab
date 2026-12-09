"""Plot the 2036 STEM employment response to the augmentation coefficient."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("pdf")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter, MultipleLocator


def read_samples(folder):
    with (folder / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        points = sorted((float(row["augmentation_coefficient"]),
                         float(row["jobs_2036_million"])) for row in rows)
    if len(points) < 3 or len({p[0] for p in points}) != len(points):
        raise ValueError("At least three distinct coefficient settings are required.")
    return points


def draw(input_dir, output):
    points = read_samples(input_dir)
    x, y = zip(*points)
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["DejaVu Sans"],
        "axes.unicode_minus": False,
        "pdf.fonttype": 42,
        "font.size": 9,
        "axes.labelsize": 10,
        "axes.edgecolor": "#000000",
        "axes.linewidth": .8,
        "xtick.major.width": .7,
        "ytick.major.width": .7,
    })
    fig, ax = plt.subplots(figsize=(160 / 25.4, 86 / 25.4))
    fig.subplots_adjust(left=.131, right=.979, bottom=.173, top=.953)
    ax.set_xlabel("Augmentation coefficient, β", labelpad=5)
    ax.set_ylabel("2036 STEM jobs (millions)", labelpad=7)
    ax.xaxis.set_major_locator(MultipleLocator(.1))
    ax.yaxis.set_major_locator(MultipleLocator(.1))
    ax.xaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DFE4E7", lw=.55)
    ax.tick_params(direction="out", length=3, pad=3.5)
    ax.margins(x=.032, y=.09)

    blue = "#0077B9"
    ax.plot(x, y, color=blue, lw=1.8, marker="o", ms=4.8, mfc=blue, mec="white",
            mew=.58, solid_capstyle="round", zorder=3)
    fig.savefig(output, format="pdf", metadata={"Title": "2036 STEM employment demand by augmentation coefficient", "CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    draw(arguments.input, arguments.output)
