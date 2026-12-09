"""Redraw the Wordle ARIMA–LSTM forecast using measurements in adjacent CSVs."""
import csv
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import ConnectionPatch, Rectangle

HERE = Path(__file__).resolve().parent


def read_csv(name):
    with (HERE / name).open(encoding="utf-8") as data:
        return list(csv.DictReader(data))


def main():
    trace = read_csv("traces.csv")
    bounds = read_csv("bounds.csv")
    mpl.rcParams.update({"font.family": "DejaVu Sans", "font.size": 4.15,
                         "axes.linewidth": .36, "pdf.fonttype": 42})
    left, top, width, height = 77, 76, 469, 188
    fig = plt.figure(figsize=(width / 72, height / 72))

    def axes(x1, y1, x2, y2):
        return fig.add_axes([(x1-left)/width, 1-(y2-top)/height,
                             (x2-x1)/width, (y2-y1)/height])

    primary = axes(96.816, 80.538, 543.524, 255.070)
    zoom = axes(399.471, 133.728, 531.981, 191.500)
    for ax, panel in [(primary, "main"), (zoom, "zoom")]:
        band = [row for row in bounds if row["panel"] == panel]
        ax.fill_between([float(row["day"]) for row in band],
                        [float(row["lower_approx"]) for row in band],
                        [float(row["upper_approx"]) for row in band],
                        facecolor="#d1cfff", edgecolor="#b5b2ff", linewidth=.36, label="bound")
        for series, label, color in [("observed", "value_true", "#1f77b4"),
                                     ("predicted", "value_predict", "#1111ff")]:
            data = [row for row in trace if row["panel"] == panel and row["series"] == series]
            ax.plot([float(row["day"]) for row in data],
                    [float(row["reports_approx"]) for row in data],
                    color=color, lw=.60, label=label)
        ax.tick_params(length=1.45, width=.36, pad=1.4)
    primary.set(xlim=(-21.025, 441.035), ylim=(-20454, 434593),
                xticks=range(0,401,100), yticks=range(0,400001,100000))
    zoom.set(xlim=(330,420), ylim=(0,50000), xticks=np.arange(330,421,10),
             yticks=np.arange(0,50001,10000))
    legend = primary.legend(loc="upper right", fontsize=4.0, handlelength=2,
                            handletextpad=.7, borderpad=.4, labelspacing=.4,
                            borderaxespad=.45, framealpha=1, edgecolor="#d2d2d2")
    legend.get_frame().set_linewidth(.36)
    primary.add_patch(Rectangle((330, 0), 90, 50000, fill=False, edgecolor="black", lw=.48))
    for x, corner in [(330, 0), (420, 1)]:
        link = ConnectionPatch((x,50000), (corner,0), coordsA=primary.transData,
                               coordsB=zoom.transAxes, lw=.48, color="black", zorder=1)
        fig.add_artist(link)
    fig.savefig(HERE / "redraw.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
