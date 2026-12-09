"""Coefficient changes from the two voting-system robustness checks."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import numpy as np

HERE=Path(__file__).resolve().parent
rows=list(csv.DictReader((HERE/"data.csv").open(encoding="utf8")))
def draw(faithful):
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":7.0,
                         "axes.linewidth":.65,"pdf.fonttype":42})
    fig,axes=plt.subplots(1,2,figsize=(160/25.4,(68 if faithful else 75)/25.4),sharey=True)
    fig.subplots_adjust(left=.167 if faithful else .194,right=.979,bottom=.15,top=.925,wspace=.085)
    for i,(ax,field,who,col) in enumerate(zip(axes,["fan_abs_change","judge_abs_change"],
                                             ["Fan","Judge"],["#38a169","#4299e1"])):
        y=np.arange(len(rows))
        ax.barh(y,[float(r[field]) for r in rows],height=.80,color=col)
        ax.set_yticks(y,[r["factor"] for r in rows])
        ax.set_ylim(-.79,len(rows)-.21)
        if faithful:
            ax.set_xlim(0,.1522 if i==0 else .204)
            ax.set_xticks(np.arange(0,.141,.02) if i==0 else np.arange(0,.201,.025))
            ax.xaxis.set_major_formatter(FormatStrFormatter("%.2f" if i==0 else "%.3f"))
            ax.set_title(who+" key effects absolute difference",fontsize=6.8,pad=3)
            ax.set_xlabel("Absolute difference",fontsize=6.4)
        else:
            ax.set_xlim(0,.207);ax.set_xticks([0,.05,.10,.15,.20])
            ax.xaxis.set_major_formatter(FormatStrFormatter("%.2f"))
            ax.set_xlabel(who+" model |Δ coefficient|",fontsize=7.8)
        ax.tick_params(axis="x",labelsize=5.1 if faithful else 6.8,length=2,pad=2)
        ax.tick_params(axis="y",labelsize=5.65 if faithful else 6.4,length=2,pad=2)
    fig.savefig(HERE/("faithful.pdf" if faithful else "variant.pdf"),
                metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)
if __name__=="__main__":
    draw(True);draw(False)

