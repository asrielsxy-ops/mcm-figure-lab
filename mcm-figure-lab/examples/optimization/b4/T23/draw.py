"""Model delay before and after port process optimization, in minutes."""
import csv
from shutil import copyfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
COLORS = ["#8DBBFF", "#FDCDA2"]
METADATA = {"CreationDate": None, "ModDate": None}


def faithful(labels, values):
    fig = plt.figure(figsize=(160/25.4, 65/25.4))
    ax = fig.add_axes([.083,.09,.395,.80])
    ax.bar([.60,1.53], values, width=.67, color=COLORS, edgecolor="black", linewidth=.8)
    ax.set(xlim=(-.08,1.99), ylim=(0,166), xticks=[], yticks=range(0,161,20),
           ylabel="Illustrative enterprise system delay (min)")
    ax.yaxis.label.set_fontsize(7.8)
    ax.yaxis.set_label_coords(-.108,.50)
    ax.tick_params(axis="y", length=2.5, width=.6, labelsize=7, pad=2)
    for side in ["top","right"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_linewidth(.8)
    ax.spines["left"].set_linewidth(.8)
    ax.plot(-.08, 166, marker="^", ms=3.2, color="black", clip_on=False)
    ax.plot(1.07, 0, marker=3, ms=2.5, color="black", clip_on=False)
    for x, val in zip([.60,1.53], values):
        ax.text(x, val+2, f"{val:.3f}".rstrip("0").rstrip("."), ha="center", va="bottom", size=8)
    ax.legend([Patch(facecolor=c,edgecolor="#171717", linewidth=.65) for c in COLORS],labels,
              loc="upper right", bbox_to_anchor=(1.005,1.118), frameon=True, fancybox=False,
              edgecolor="#888888", framealpha=1, borderpad=.15, labelspacing=.12,
              handlelength=1.65, handletextpad=.20, fontsize=7.4)
    pie = fig.add_axes([.592,.194,.32,.681])
    pie.pie(values, colors=COLORS, startangle=90, counterclock=False,
            wedgeprops={"edgecolor":"#434343","linewidth":.45})
    pie.set(aspect="equal")
    fig.text(.745,.947,"Illustrative enterprise system performance", ha="center",
             va="top", fontsize=10.2, weight="bold", color="#555555")
    total = sum(values)
    for label, val, anchor, xy, align in [
        (labels[1], values[1], (.586,.628),(-.91,.40),"center"),
        (labels[0], values[0], (.920,.345),(.96,-.16),"center")]:
        pie.annotate(label.replace(" ","\n")+f"\n{val/total:.0%}", xy=xy, xycoords="data",
                     xytext=anchor, textcoords=fig.transFigure, ha=align, va="center",
                     fontsize=8.1, weight="bold", color="#525252", linespacing=1,
                     bbox={"boxstyle":"square,pad=.22", "fc":"white","ec":"#B6B6B6","lw":.55},
                     arrowprops={"arrowstyle":"-","lw":.6,"color":"#AAAAAA","shrinkA":0,"shrinkB":0})
    fig.legend([Patch(facecolor=c,edgecolor="black", linewidth=.4) for c in COLORS],labels,
               bbox_to_anchor=(.745,.039), loc="lower center", frameon=False, ncol=2,
               handlelength=.8, handletextpad=.3, columnspacing=1.2, fontsize=7.5)
    fig.savefig(HERE/"faithful.pdf", metadata=METADATA)
    plt.close(fig)


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf-8-sig") as stream:
        data = list(csv.DictReader(stream))
    labels = [row["condition"] for row in data]
    values = [float(row["mean_delay_min"]) for row in data]
    with plt.rc_context({"pdf.fonttype":42, "font.family":"Times New Roman", "font.size":8}):
        faithful(labels, values)
        copyfile(HERE/"faithful.pdf", HERE/"variant.pdf")
