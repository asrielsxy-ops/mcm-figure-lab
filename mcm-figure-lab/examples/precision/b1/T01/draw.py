"""Redraw the seven printed Wordle percentages; CLI: python draw.py INPUT OUT."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle


def render(rows, out, faithful):
    fig, ax = plt.subplots(figsize=(6.6, 2.67))
    fig.subplots_adjust(left=.015, right=.99, bottom=.03, top=.98)
    ax.set(xlim=(-4.4, 38), ylim=(6.5, -.5))
    ax.axis("off")
    for i, row in enumerate(rows):
        name = row["outcome"]
        value = int(row["printed_percent"])
        # In the source the 22% row is shown as 3 full six-point tiles and a half tile.
        length = float(row["observed_tile_units"]) * 6 if faithful else value
        fill = "#C5DFB3" if faithful or value != 33 else "#8EBD71"
        for left in range(0, int(length + .999), 6):
            width = min(6, length - left)
            ax.add_patch(Rectangle((left, i-.45), width, .9, fc=fill, ec="none"))
            if left:
                ax.plot([left, left], [i-.45, i+.45], color="white", lw=1.8,
                        solid_capstyle="butt")
        common = dict(ha="left", va="center", family="DejaVu Serif",
                      size=14 if faithful else 13, color="#171913")
        ax.text(-3.6, i, name + (":" if faithful else ""), weight="bold", **common)
        offset = 1.7 if faithful else .65
        ax.text(length + offset, i, f"{value}%", weight="bold" if faithful or value==33 else "normal", **common)
    name = "faithful" if faithful else "improved"
    fig.savefig(out / (name + ".pdf"))
    fig.savefig(out / (name + ".png"), dpi=260, facecolor="white")
    plt.close(fig)


def main(src, out):
    with (src/"data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert sum(int(r["printed_percent"]) for r in rows) == 100
    plt.rcParams.update({"pdf.fonttype": 42})
    out.mkdir(parents=True, exist_ok=True)
    for faithful in (True, False):
        render(rows, out, faithful)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    main(args.input,args.output)
