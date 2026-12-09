"""Rebuild the two distance–power profiles of the simulated time trial."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager


HERE = Path(__file__).resolve().parent
COLORS = ("#ff0000", "#008000")
LABELS = ("Team Time Trial", "Individual Time Trial")
MM = 25.4


def frame(ax, width):
    for spine in ax.spines.values():
        spine.set(visible=True, color="black", alpha=1, linewidth=width, linestyle="-")


def faithful(position, team, solo):
    height, width = 292, 1599
    fig = plt.figure(figsize=(160/MM, 160/MM*height/width))
    # The original uses different vertical scales and a shared, unnumbered distance.
    for values, color, label, (top,bottom), yticks, y0, watts_per_px, text_x in zip(
        (team,solo), COLORS, LABELS, ((27,132),(153,258)),
        ([100,200,300],[200,400]), (118.2,218.5),(200/69.7,200/53),(1270,1263),
    ):
        ax = fig.add_axes((40/width,1-bottom/height,1206/width,(bottom-top)/height))
        tick_reference = yticks[0]
        ax.set_ylim(tick_reference+(y0-bottom)*watts_per_px,
                    tick_reference+(y0-top)*watts_per_px)
        ax.set_xlim((40-94)/1097*100,(1246-94)/1097*100)
        ax.set_yticks(yticks)
        ax.set_xticks([])
        ax.tick_params(axis="y", length=1.45, width=.5, labelsize=5.0, pad=1.2)
        ax.plot(position,values,color=color,linewidth=.75,solid_capstyle="round")
        frame(ax,.6)
        fig.text(text_x/width,1-((top+bottom)/2-3)/height,label,
                 va="center",color=color,fontsize=11.0,
                 fontfamily=["Calibri Light","DejaVu Sans"])
    fig.savefig(HERE/"faithful.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


def comparison(position, team, solo):
    fig, ax = plt.subplots(figsize=(160/MM,71/MM))
    fig.subplots_adjust(left=.105,right=.975,bottom=.19,top=.955)
    ax.grid(axis="y",color="#e8e8e8",linewidth=.55)
    ax.set_axisbelow(True)
    ax.plot(position,team,color=COLORS[0],lw=1.4,label=LABELS[0])
    ax.plot(position,solo,color=COLORS[1],lw=1.4,ls=(0,(4,1.5)),label=LABELS[1])
    ax.set(xlim=(0,100),ylim=(0,500),xticks=[0,25,50,75,100],
           yticks=[0,100,200,300,400,500],xlabel="Position along displayed route (%)",ylabel="Power (W)")
    ax.legend(loc="upper center",bbox_to_anchor=(.52,1.007),
              ncols=2,frameon=False,fontsize=8)
    ax.tick_params(labelsize=8,width=.65,length=3)
    frame(ax,.8)
    fig.savefig(HERE/"variant.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf8",newline="") as source:
        rows = list(csv.DictReader(source))
    x,team,solo = ([float(row[field]) for row in rows] for field in
                   ("displayed_route_percent","team_power_w_approx","individual_power_w_approx"))
    with plt.rc_context({"pdf.fonttype":42,"font.family":["Arial","DejaVu Sans"],"font.size":9}):
        faithful(x,team,solo)
        comparison(x,team,solo)
