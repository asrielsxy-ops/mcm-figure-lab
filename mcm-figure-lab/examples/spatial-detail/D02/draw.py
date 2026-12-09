"""Reproject 355 matched vectors from the paper's three paired projections."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE = Path(__file__).resolve().parent
COLORS = {"difficult":"#77378f","middle":"#ed4b4b","easy":"#5fb45b"}

def main():
    with (HERE/"data.csv").open(newline="",encoding="utf8") as f:
        rows=list(csv.DictReader(f))
    xyz=np.array([[float(row[key]) for key in ("factor3","factor2","factor1")] for row in rows])
    fig=plt.figure(figsize=(160/25.4,114/25.4))
    ax=fig.add_axes([.03,.07,.78,.88],projection="3d",proj_type="ortho")
    ax.scatter(*xyz.T, s=10, c=[COLORS[r["difficulty"]] for r in rows],
               edgecolors="none",depthshade=False)
    ax.set(xlim=(-4,4.9),ylim=(2.35,-4.32),zlim=(-3.4,4.4),
           xticks=[-4,-2,0,2,4],yticks=[2,0,-2,-4],zticks=[-2,0,2,4])
    ax.set_xlabel("Factor 3",labelpad=-1)
    ax.set_ylabel("Factor 2",labelpad=-1)
    ax.set_zlabel("Factor 1",labelpad=0)
    ax.tick_params(labelsize=8,pad=0)
    ax.set_box_aspect((1,1,1.05),zoom=1.12)
    ax.view_init(elev=9.9,azim=-55)
    # Keep vertical tick labels on the left, as on the source perspective.
    ax.zaxis.set_ticks_position("upper")
    ax.zaxis.set_label_position("upper")
    for axis in (ax.xaxis,ax.yaxis,ax.zaxis):
        axis.pane.set(facecolor="white",edgecolor="#cccccc",alpha=1)
        axis.line.set(color="black",linestyle="-",linewidth=.75,alpha=1)
        axis._axinfo["grid"].update(color="#bbbbbb",linewidth=.45)
    keys=[Line2D([],[],linestyle="none",marker="o",markerfacecolor=c,markeredgecolor="none",
                 label=label,markersize=5) for label,c in COLORS.items()]
    fig.legend(handles=keys,title="Difficulty level",loc="upper right",bbox_to_anchor=(.992,.89),
               frameon=False,handlelength=.8,handletextpad=.35,borderaxespad=0,
               labelspacing=.35,fontsize=8,title_fontsize=8.5)
    fig.savefig(HERE/"chart.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

if __name__ == "__main__":
    with plt.rc_context({"font.family":"DejaVu Serif","font.size":9,"pdf.fonttype":42}):
        main()
