"""Replot the two sensitivity sweeps from color-trace samples of paper figure 14."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE=Path(__file__).resolve().parent
FAMILIES=[["#152AD1","#2D8BFD","#6C9AE7","#A8E0FB"],["#9ED182","#41BF2F","#56B151","#196E09"]]

def draw(rows,faithful):
    fig,axes=plt.subplots(1,2,figsize=(160/25.4,(59 if faithful else 69)/25.4))
    fig.subplots_adjust(left=.048,right=.935,bottom=.105 if faithful else .125,top=.974,wspace=.28)
    for j,(ax,key,letter) in enumerate(zip(axes,["lambda","eta"],["λ","η"])):
        for magnitude,color in zip([1.5,1.1,1.,.9],FAMILIES[j]):
            series=[r for r in rows if r["parameter"]==key and float(r["multiplier"])==magnitude]
            x=[float(r["year"]) for r in series]
            y=[float(r["total_output"] or np.nan) for r in series]
            ax.plot(x,y,lw=.87 if faithful else 1.04,color=color)
            ax.annotate((f"{magnitude:g}" if magnitude!=1 else "")+letter,(1.01,y[-1]),
                        xycoords=("axes fraction","data"),va="center",fontsize=7.1,color="black",
                        annotation_clip=False)
        lo,hi=[(50,95),(55,92)][j]
        ax.set(xlim=(2020.55,2033.58),ylim=(lo,hi),
               xticks=range(2021,2034,1 if faithful else 2),yticks=range(lo,hi+1,5))
        for name,spine in ax.spines.items(): spine.set_visible(name=="bottom" if faithful else True)
        ax.set_axisbelow(True);ax.grid(axis="y",lw=.55,color="#D9D9D9")
        ax.tick_params(axis="y",length=0,pad=2,labelsize=6.5)
        ax.tick_params(axis="x",length=2,pad=2,labelsize=5.45 if faithful else 6.7)
    fig.savefig(HERE/("faithful.pdf" if faithful else "variant.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf8") as file: rows=list(csv.DictReader(file))
    with plt.rc_context({"pdf.fonttype":42,"font.family":"DejaVu Sans","font.size":7,"axes.linewidth":.55}):
        for faithful in (True,False):draw(rows,faithful)
