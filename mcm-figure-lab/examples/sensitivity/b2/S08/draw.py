"""Compare the three error series at the ten tested integer AR orders."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
HERE=Path(__file__).resolve().parent
SERIES=[("Below poverty line","Proportion of the population living below the international poverty line","#88bc2a","-"),("Undernourishment","Prevalence of undernourishment","#c4cf31","-"),("Life expectancy","World Life Expectancy","#509f2e",":")]
def draw(data,faithful):
    fig,ax=plt.subplots(figsize=(160/25.4,(78 if faithful else 89)/25.4))
    fig.subplots_adjust(left=.115,right=.97,bottom=.18,top=.73 if faithful else .84)
    for key,label,color,style in SERIES:
        rows=[r for r in data if r["indicator"]==key]
        x=[int(r["ar_order"]) for r in rows];y=[float(r["error_pct"]) for r in rows]
        if not faithful and key=="Undernourishment":style="--"
        ax.plot(x,y,label=label if faithful else key,color=color,lw=1.6,ls=style,marker="o",ms=5.3 if faithful else 4,mec="white",mew=.6)
    ax.set(xlim=(.5,10.5),ylim=(0,4),xticks=range(1,11),yticks=np.arange(0,4.1,.5),
           xlabel="p value" if faithful else "Autoregressive order, p",ylabel="error measurement (%)" if faithful else "Prediction error (%)")
    ax.grid(axis="x",lw=.5,color="#dedede")
    if faithful:
        ax.legend(loc="upper left",bbox_to_anchor=(.02,1.33),frameon=False,fontsize=7.3)
        for spine in ax.spines.values():spine.set_color("#cccccc")
    else:
        ax.axvline(4,color="#868686",ls="--",lw=.65,zorder=0)
        ax.legend(loc="lower center",bbox_to_anchor=(.5,1.01),ncol=3,frameon=False,fontsize=8)
    fig.savefig(HERE/("faithful.pdf" if faithful else "variant.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)
if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf8") as stream:rows=list(csv.DictReader(stream))
    with plt.rc_context({"pdf.fonttype":42,"font.family":"DejaVu Sans","font.size":9}):
        for faithful in (True,False):draw(rows,faithful)
