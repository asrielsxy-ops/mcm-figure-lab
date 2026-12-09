"""Rebuild the county locator and the enlarged area from digitized common geometry."""
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch, Rectangle
from matplotlib.patheffects import withStroke

ROOT=Path(__file__).resolve().parent

def draw_regions(ax,g,detail):
    for layer in g["bands"]:
        for ring in layer["rings"]:
            x,y=zip(*ring)
            ax.fill(x,y,color=layer["color"],edgecolor="none")
    for vertices in g["seams"]:
        x,y=zip(*vertices);ax.plot(x,y,color="#9b63df",lw=1.45 if detail else .52)
    for vertices in g["boundaries"]:
        x,y=zip(*vertices);ax.plot(x,y,color="black",lw=1.75 if detail else .68,
                                   solid_joinstyle="round",solid_capstyle="round")
    if detail:
        for item in g["area_labels"]:
            ax.text(item["x"],item["y"],str(item["rainfall_mm_per_year"]),color="white",
                    ha="center",va="center",fontsize=8,
                    path_effects=[withStroke(linewidth=.95,foreground="#263e45")])

def main():
    g=json.loads((ROOT/"geometry.json").read_text(encoding="utf8"))
    fig=plt.figure(figsize=(160/25.4,72/25.4))
    base=fig.add_axes([.015,.075,.40,.885]);zoom=fig.add_axes([.485,.075,.502,.885])
    for ax,detail,bounds in [(base,False,g["overview_bounds"]),(zoom,True,g["detail_window"])]:
        draw_regions(ax,g,detail)
        left,right,top,bottom=bounds
        ax.set(aspect="equal",xlim=(left,right),ylim=(bottom,top),xticks=[],yticks=[])
        for spine in ax.spines.values():
            spine.set(visible=detail,color="black",linewidth=.65,linestyle="-",alpha=1)
    x1,x2,y1,y2=g["detail_window"]
    base.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,fill=False,edgecolor="#222222",lw=.66))
    for y in y1,y2:
        fig.add_artist(ConnectionPatch((x2,y),(x1,y),coordsA=base.transData,coordsB=zoom.transData,
                                      color="#939393",lw=.64,zorder=.1))
    zoom.text(.985,.018,"mm/year",transform=zoom.transAxes,ha="right",va="bottom",fontsize=7.2,
              bbox=dict(facecolor="white",linewidth=0,pad=1.8,alpha=.91))
    fig.savefig(ROOT/"chart.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

if __name__=="__main__":
    with plt.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42}):
        main()
