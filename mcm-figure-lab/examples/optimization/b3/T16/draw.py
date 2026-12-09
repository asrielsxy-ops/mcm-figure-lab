"""Rebuild the twenty-year paths of the sixteen management programmes."""
import csv
import subprocess
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator


HERE = Path(__file__).resolve().parent
COLORS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b",
          "#e377c2", "#7f7f7f", "#bcbd22", "#17becf", "#0166b2", "#de8f05",
          "#349966", "#993466", "#666699", "#996633"]


def read_data():
    tracks = {}
    with (HERE/"data.csv").open(encoding="utf8", newline="") as source:
        for r in csv.DictReader(source):
            x, y = tracks.setdefault(r["program"], ([], []))
            x.append(int(r["year"]))
            y.append(float(r["index_approx"]))
    assert len(tracks) == 16 and all(len(x) == 20 for x, y in tracks.values())
    return tracks


def faithful(tracks):
    fig, ax = plt.subplots(figsize=(160/25.4, 112/25.4))
    fig.subplots_adjust(left=.12, right=.97, bottom=.15, top=.91)
    for i, (code, (years, values)) in enumerate(tracks.items()):
        ax.plot(years, values, color=COLORS[i], lw=.68)
        ax.text(2044.02, values[-1], code, color=COLORS[i], size=6.3, va="center")
    ax.set(xlim=(2025,2045.1), ylim=(.495,.895), xlabel="Year", ylabel="Index",
           title="Measure Index Trend from Year 2025", xticks=range(2026,2045,2))
    ax.yaxis.set_major_locator(MultipleLocator(.05))
    ax.grid(color="#E6E6E6", lw=.53)
    ax.spines[["right", "top"]].set_visible(False)
    for edge in ["left", "bottom"]:
        ax.spines[edge].set(color="#515151", linewidth=.6)
    ax.tick_params(direction="in", length=2.5, width=.5, color="#515151")
    return fig


if __name__ == "__main__":
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":8,"axes.titlesize":9,
                         "pdf.fonttype":42}):
        figure = faithful(read_data())
        figure.savefig(HERE / "faithful.pdf", metadata={"CreationDate": None, "ModDate": None})
        plt.close(figure)
    subprocess.run([sys.executable, "-B", HERE / "feedback/draw.py",
                    "--input", HERE, "--output", HERE / "variant.pdf"], check=True)
