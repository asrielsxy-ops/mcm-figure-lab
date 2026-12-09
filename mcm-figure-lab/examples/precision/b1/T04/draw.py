"""Rebuild the twelve published signed bars. Usage: draw.py INPUT_DIR OUTPUT_DIR."""
import csv
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

LABELS=(r"$F$",r"$LF_{sum}$",r"$N_{D_2}$",r"$LF_2$",r"$LF_4$",r"$N_{D_1}$",
        r"$LF_3$",r"$LF_1$",r"$LF_5$",r"$N_c$",r"$N_{FI_2}$",r"$N_v$")
COLORS={"Familiarity":"#1f77b4","Composition":"#ff7f0e","Association":"#2ca02c","Confusion":"#d62728"}
NAMES=("Familiarity","Composition Feature","Degree of Association","Degree of Confusion")


def draw(src,dst):
    rows=list(csv.DictReader((src/"data.csv").open(encoding="utf8")))
    ticks=json.loads((src/"evidence.json").read_text(encoding="utf8"))["axis_ticks"]
    zero,top=ticks[2]["y_pt"],ticks[-1]["y_pt"]
    heights=[.3*(zero-float(r["end_y_pdf_pt"]))/(zero-top) for r in rows]
    plt.rcParams.update({"font.family":"DejaVu Sans","pdf.fonttype":42,"font.size":9})
    for version in ("faithful","improved"):
        faithful=version=="faithful"
        fig,ax=plt.subplots(figsize=(6.7,3.55))
        fig.subplots_adjust(left=.12,right=.986,bottom=.18,top=.89 if faithful else .97)
        ax.bar(range(12),heights,color=[COLORS[r["group"]] for r in rows],alpha=.7,width=.8,zorder=2)
        ax.set_xlim(-.99,11.99)
        ax.set_ylim(-.278,.359 if faithful else .37)
        ax.set_xticks(range(12),LABELS,fontsize=10)
        ax.set_yticks([-.2,-.1,0,.1,.2,.3])
        ax.grid(axis="y",color="#c6c6c6",lw=.65)
        ax.set_ylabel("(correlation coefficient)" if faithful else "Correlation coefficient")
        ax.set_xlabel("(attributes)" if faithful else "Word attribute")
        if faithful:
            ax.set_title("attributes correlation with difficulty",fontsize=12)
        else:
            ax.axhline(0,color="#303030",lw=.75,zorder=3)
            for j in (9,10):
                offset=-4 if heights[j]>0 else 4
                ax.annotate(f"≈{float(rows[j]['coefficient_approx']):.2f}".replace("≈-","≈−"),
                            (j,heights[j]),xytext=(0,offset),textcoords="offset points",
                            ha="center",va="top" if offset<0 else "bottom",fontsize=8)
        ax.legend([Patch(facecolor=c,alpha=.7) for c in COLORS.values()],NAMES,loc="upper left",
                  frameon=True,fontsize=8,title="Feature Type" if faithful else None,
                  title_fontsize=8.5,handlelength=1.6,labelspacing=.27,borderpad=.45)
        ax.tick_params(direction="out",length=3)
        for spine in ax.spines.values():
            spine.set_color("black")
            spine.set_linewidth(.8)
        fig.savefig(dst/(version+".pdf"))
        fig.savefig(dst/(version+".png"),dpi=230)
        plt.close(fig)


if __name__=="__main__":
    dest=Path(sys.argv[2])
    dest.mkdir(parents=True,exist_ok=True)
    draw(Path(sys.argv[1]),dest)
