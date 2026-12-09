"""Draw visible bud-break markers without extrapolation. Usage: draw.py INPUT_DIR OUTPUT_DIR."""
import csv
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.offsetbox import AnchoredOffsetbox, DrawingArea, HPacker, TextArea, VPacker
from matplotlib.lines import Line2D


def paper_legend(ax):
    def item(name,color,marker):
        line=DrawingArea(21,10)
        line.add_artist(Line2D([1,19],[5,5],color=color,lw=1.05,marker=marker,markevery=[0],markersize=0))
        line.add_artist(Line2D([10],[5],color=color,marker=marker,mfc="none",ms=4,mew=1.0))
        return HPacker(children=[line,TextArea(name,textprops={"size":9.2})],align="center",pad=0,sep=2)
    title=TextArea("Legend",textprops={"size":10,"weight":"bold"})
    content=VPacker(children=[title,item("With artificial light at night","#51a9a1","d"),
                          item("Without artificial light at night","#ffcf36","s")],align="center",pad=0,sep=2)
    box=AnchoredOffsetbox(loc="upper right",child=content,frameon=True,pad=.23,borderpad=.55)
    box.patch.set_linewidth(.85)
    ax.add_artist(box)


def draw(src,dst):
    rows=list(csv.DictReader((src/"data.csv").open(encoding="utf8")))
    plt.rcParams.update({"font.family":"DejaVu Serif","pdf.fonttype":42,"font.size":9.5})
    for version in ("faithful","improved"):
        faithful=version=="faithful"
        fig,ax=plt.subplots(figsize=(5.5,3.95))
        fig.subplots_adjust(left=.12,right=.972,top=.972,bottom=.15)
        for series,marker,color in (("With artificial light at night","d","#51a9a1"),
                                     ("Without artificial light at night","s","#ffcf36")):
            sub=[r for r in rows if r["series"]==series]
            x=[30+(float(r["x_crop_px"])-99)*40/509 for r in sub]
            y=[60+(446-float(r["y_crop_px"]))*80/401 for r in sub]
            ax.plot(x,y,color=color,marker=marker,mfc="none",mew=1.1,ms=4.2,lw=1.15,label=series,zorder=3)
        ax.set(xlim=(30,70),ylim=(60,140),xticks=range(30,71,5),yticks=range(60,141,10),
               xlabel="Different temperatures" if faithful else "Temperature",ylabel="Day" if faithful else "Day of year")
        ax.grid(axis="y",color="#cccccc",linestyle=(0,(4,5)),lw=.65)
        ax.tick_params(direction="in",length=3.2)
        if faithful:
            paper_legend(ax)
        else:
            ax.legend(loc="upper right",fontsize=8.1,framealpha=1,edgecolor="#222222",fancybox=False,
                      handlelength=2.05,borderpad=.35,labelspacing=.3)
            # A single bracket compares two markers at the same plotted temperature.
            target=[r for r in rows if r["x_crop_px"]=="491"]
            assert len(target)==2
            lo,hi=sorted(60+(446-float(r["y_crop_px"]))*80/401 for r in target)
            xx=float(target[0]["temperature_approx"])
            ax.plot([xx,xx],[lo+1,hi-1],color="#555555",linestyle=(0,(2,2)),lw=.8,zorder=1)
            ax.annotate("≈20 days",(xx,lo),xytext=(7,-1),textcoords="offset points",
                        ha="left",va="center",fontsize=8,color="#303030")
        for spine in ax.spines.values():
            spine.set_color("black")
            spine.set_linewidth(.9)
        fig.savefig(dst/(version+".pdf"))
        fig.savefig(dst/(version+".png"),dpi=230)
        plt.close(fig)


if __name__=="__main__":
    dest=Path(sys.argv[2])
    dest.mkdir(parents=True,exist_ok=True)
    draw(Path(sys.argv[1]),dest)
