"""Rebuild Fig. 9 from a screen-digitized gage trace, without the source image."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["path.simplify"] = False
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import numpy as np


ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 755, 328
FONT = "DejaVu Serif"


def main():
    data = np.genfromtxt(ROOT / "gage_trace.csv", delimiter=",", names=True)
    x = 181.5 + data["hours_since_2022_02_12_0000"] * 83.17 / 24
    y = 271.88 - (data["gage_height_ft_digitized"] - 40) * (271.88 - 25.82) / 12
    fig = plt.figure(figsize=(WIDTH / 72, HEIGHT / 72), dpi=72)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, WIDTH), ylim=(HEIGHT, 0))
    ax.set_axis_off()
    left, right, top, bottom = 153.7, 727.7, 25.82, 271.88

    def label(x_pos, y_pos, value, size=12.1, align="center", **kwargs):
        ax.text(x_pos, y_pos, value, family=FONT, weight="bold", fontsize=size,
                ha=align, va="center", **kwargs)

    for tick in range(40, 53, 2):
        pos = bottom - (tick - 40) * (bottom - top) / 12
        ax.plot([left, right], [pos, pos], lw=0.8, color="#adadad")
        label(149, pos + 1, str(tick), align="right")
    for day_index in range(7):
        pos = 181.35 + 83.17 * day_index
        ax.plot([pos, pos], [top, bottom], lw=0.8, color="#b1b1b1")
        for row_index, word in enumerate(("0:00", f"Feb-{12 + day_index}", "2022")):
            label(pos, 286.1 + 15 * row_index, word)
    # The original web widget has a thin red time cursor and a subtle line shadow.
    ax.plot([389.6, 389.6], [top, bottom], color="#d37b7b", lw=1)
    for shift, opacity in ((3.0, 0.13), (1.7, 0.20)):
        ax.plot(x + 0.55, y + shift, color="#444444", alpha=opacity, lw=1.35)
    ax.plot(x, y, color="#890303", lw=1.05,
            solid_capstyle="round", solid_joinstyle="round")
    ax.add_patch(Rectangle((left, top), right-left, bottom-top, fill=False,
                           edgecolor="#545454", linewidth=1.9))
    label(10.7, 183.0, "Gage height, feet", size=12.1, align="left")
    label(731.4, 10.0, "Zoom period plot", size=12.3, align="right")
    # The reference crop includes the edge of a faded web control at the far right.
    ax.add_patch(FancyBboxPatch((732, 24), 56, 24, boxstyle="round,pad=0.2,rounding_size=4",
                                fc="#fcfcfc", ec="#ededed", lw=0.7, clip_on=True))
    label(739, 36, "More", size=11.2, align="left", color="#ededed", clip_on=True)
    fig.savefig(ROOT / "redraw.pdf", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
