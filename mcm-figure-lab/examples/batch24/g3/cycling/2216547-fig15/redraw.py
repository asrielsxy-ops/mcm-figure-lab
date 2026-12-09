"""Redraw the three shared-distance profiles in team 2216547, Fig. 15.

traces.csv contains digitized vertices, not the source simulation data.
The caption/body identify the profiles. The original has no axis titles,
panel titles or legend, so the descriptions and units stay outside the plot.
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt

BASE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 851, 411
LEFT, RIGHT = 106, 766


def draw():
    matplotlib.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans"})
    curves = {key: ([], []) for key in ("power", "velocity", "altitude")}
    with (BASE / "traces.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            distances, values = curves[row["series"]]
            distances.append(float(row["distance_m"]))
            values.append(float(row["value"]))

    fig = plt.figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=100, facecolor="white")
    meters_per_pixel = 20000 / 569
    x_limits = ((LEFT - 136) * meters_per_pixel, (RIGHT - 136) * meters_per_pixel)
    panels = (
        ("power", "red", 49, 142, (200, 400), lambda y: 400 + (50 - y) * 200 / 47),
        ("velocity", "green", 161, 254, (15.0, 17.5), lambda y: 17.5 + (190 - y) * 2.5 / 32),
        ("altitude", "blue", 273, 366, (500, 600), lambda y: 600 + (304 - y) * 100 / 38),
    )
    for name, color, top, bottom, yticks, scale in panels:
        # Source coordinates are pixel-center indices.
        axis = fig.add_axes([(LEFT + 0.5) / WIDTH, 1 - (bottom + 0.5) / HEIGHT,
                             (RIGHT - LEFT) / WIDTH, (bottom - top) / HEIGHT])
        axis.plot(*curves[name], color=color, linewidth=1.32,
                  solid_capstyle="round", solid_joinstyle="round")
        axis.set(xlim=x_limits, ylim=(scale(bottom), scale(top)), yticks=yticks)
        for spine in axis.spines.values():
            spine.set_linewidth(0.74)
        axis.tick_params(axis="both", width=0.72, length=3.6, pad=3.7, labelsize=9.8)
        if name == "velocity":
            axis.set_yticklabels(["15.0", "17.5"])
        if name == "altitude":
            axis.set_xticks([0, 5000, 10000, 15000, 20000])
        else:
            axis.set_xticks([])
    fig.savefig(BASE / "redraw.pdf", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    draw()
