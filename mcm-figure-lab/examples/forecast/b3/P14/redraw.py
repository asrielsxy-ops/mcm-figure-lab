"""Plot the two season-blocked validation series from the digitised table."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 225., 133.5  # printed points in the cropped figure
SERIES = (("Judges", "#2c7fb8", "o"), ("Fans", "#7fcdbb", "s"))
STYLE = {"font.family": "DejaVu Serif", "pdf.fonttype": 42, "axes.linewidth": .4224,
         "xtick.major.width": .4224, "ytick.major.width": .4224}


def draw(rows, highlight=False):
    fig = plt.figure(figsize=(WIDTH / 72, HEIGHT / 72), facecolor="white")
    left, top, width, height = 22.717, 11.415, 198.485, 102.785
    ax = fig.add_axes((left/WIDTH, (HEIGHT-top-height)/HEIGHT, width/WIDTH, height/HEIGHT))
    seasons = [int(r["season"]) for r in rows]
    levels = {name: [float(r[name.lower()+"_consistency_approx"]) for r in rows] for name, _, _ in SERIES}
    ax.set_xlim(-.65, 35.65)
    ax.set_ylim(-1/28, .75)
    ax.set_xticks(range(0, 36, 5))
    ax.set_yticks([i/10 for i in range(8)])
    ax.tick_params(labelsize=4.752, pad=1.848, length=1.848)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#b0b0b0", alpha=.3, linewidth=.4224)
    for name, color, marker in SERIES:
        ax.plot(seasons, levels[name], color=color, marker=marker, markersize=2.112,
                linewidth=.8448, markeredgewidth=.528, solid_capstyle="projecting")
    ax.set_xlabel("Season", fontsize=5.28, labelpad=1.96)
    ax.set_ylabel("Elimination consistency", fontsize=5.28, labelpad=2.03)
    ax.set_title("Elimination consistency by season", fontsize=5.808, pad=3.17)

    def position(x, top_y):
        return x/WIDTH, 1-top_y/HEIGHT

    for (name, color, marker), y in zip(SERIES, (16.272, 24.093)):
        first, middle, last = [position(x, y) for x in (31.438, 36.718, 41.997)]
        fig.add_artist(Line2D((first[0],middle[0],last[0]), (first[1],middle[1],last[1]),
                              transform=fig.transFigure, color=color, lw=.8448, marker=marker,
                              markevery=[1], markersize=2.112, markeredgewidth=.528))
        fig.text(*position(46.221, y+1.848), name, fontsize=5.28, va="baseline")
    if highlight:
        index = max(range(len(rows)), key=lambda i: abs(levels["Judges"][i]-levels["Fans"][i]))
        x = seasons[index]
        ax.plot([x, x], [levels["Judges"][index], levels["Fans"][index]], linestyle=(0, (2., 2.)),
                linewidth=.45, color=SERIES[0][1], zorder=3)
        for name, color, marker in SERIES:
            ax.plot(x, levels[name][index], marker=marker, markersize=4.15, markeredgewidth=.49,
                    fillstyle="none", linestyle="none", color=color, zorder=4)
    fig.savefig(ROOT / ("variant.pdf" if highlight else "redraw.pdf"), metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    with (ROOT / "data.csv").open(encoding="utf-8", newline="") as stream:
        data = list(csv.DictReader(stream))
    with plt.rc_context(STYLE):
        draw(data)
        draw(data, highlight=True)
