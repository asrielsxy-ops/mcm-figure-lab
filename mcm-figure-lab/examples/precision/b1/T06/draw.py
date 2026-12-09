"""Render nine calibrated trajectories under the graph's own legend. Usage: draw.py INPUT_DIR OUTPUT_DIR."""
import csv
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def draw(src,dst):
    rows=list(csv.DictReader((src/"data.csv").open(encoding="utf8")))
    info=json.loads((src/"evidence.json").read_text(encoding="utf8"))
    plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42,"font.size":8})
    for version in ("faithful","improved"):
        faithful=version=="faithful"
        fig,axes=plt.subplots(1,3,figsize=(8.05,2.72 if faithful else 3.2))
        fig.subplots_adjust(left=.06,right=.993,top=.978 if faithful else .855,
                            bottom=.285 if faithful else .265,wspace=.30 if faithful else .23)
        for j,(ax,panel) in enumerate(zip(axes,info["panels"])):
            letter=panel["panel"]
            ((x0,_),(x10,_)),((y0,_),(y2,_))=panel["x_anchors"],panel["y_anchors"]
            for beta,color in ((.5,"#ff0000"),(1,"#0000ff"),(1.5,"#008000")):
                series=[r for r in rows if r["panel"]==letter and float(r["beta_legend_printed"])==beta]
                t=[10*(float(r["x_pdf_pt"])-x0)/(x10-x0) for r in series]
                values=[2*(y0-float(r["y_pdf_pt"]))/(y0-y2) for r in series]
                ax.plot(t,values,color=color,lw=1.5,label=rf"$\beta={beta:g}$")
            ax.set(xlim=(-.48,10.48),ylim=(0,2.2),xticks=range(0,11,2),xlabel="$t$")
            if faithful:
                ax.set_yticks([i/4 for i in range(9)],[f"{i/4:.2f}" for i in range(9)])
            else:
                ax.set_yticks([0,.5,1,1.5,2])
            ax.tick_params(labelsize=6.5 if faithful else 7.5,length=2,width=.55,pad=2)
            if faithful or not j:
                ax.set_ylabel("$R$",fontsize=10,labelpad=1.5)
            if faithful:
                ax.legend(loc="upper right" if j<2 else "upper left",fontsize=6.7,framealpha=1,
                          borderpad=.22,handlelength=1.5,labelspacing=.24)
            ax.text(.5,-.29,rf"({letter})  $\alpha = {1+.5*j:.1f}$",transform=ax.transAxes,
                    ha="center",fontsize=10,family="DejaVu Serif",va="top")
            for spine in ax.spines.values():
                spine.set_color("black")
                spine.set_linewidth(.65)
        if not faithful:
            fig.legend(*axes[0].get_legend_handles_labels(),loc="upper center",ncol=3,
                       handlelength=2.5,columnspacing=2.4,frameon=False,fontsize=8.5,
                       bbox_to_anchor=(.52,1.02))
        fig.savefig(dst/(version+".pdf"))
        fig.savefig(dst/(version+".png"),dpi=230)
        plt.close(fig)


if __name__=="__main__":
    dest=Path(sys.argv[2])
    dest.mkdir(parents=True,exist_ok=True)
    draw(Path(sys.argv[1]),dest)
