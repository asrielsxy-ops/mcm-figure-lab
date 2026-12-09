"""Rebuild the three biomass sweeps using absolute responses recovered from table 13."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

HERE=Path(__file__).resolve().parent
COLORS=["#0072BD","#D95319","#EDB120","#7E2F8E"]

def draw(rows,faithful):
    fig,axes=plt.subplots(1,3,figsize=(160/25.4,(51 if faithful else 62)/25.4))
    fig.subplots_adjust(left=.070,right=.984,bottom=.24 if faithful else .24,top=.89 if faithful else .78,wspace=.32)
    for i,(ax,key,limits,delta) in enumerate(zip(axes,["L","N0","k"],[(6.875,6.92),(6.5,7.2),(6.884,6.896)],[.005,.1,.002])):
        plants=["shared"] if key=="k" else list("ABCD")
        for plant,color in zip(plants,COLORS):
            data=[r for r in rows if r["plant"]==plant and r["parameter"]==key]
            ax.plot([int(r["perturbation_pct"]) for r in data],[int(r["estimated_biomass"])/10000 for r in data],
                    marker=(8,2,0),color=color,lw=.69,ms=3.5,mew=.55,clip_on=False,label=plant)
        ax.set(xlim=(-10,10),ylim=limits,xticks=[-10,-5,0,5,10],yticks=np.arange(limits[0],limits[1]+delta/2,delta))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{x:g}"))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f"{int(x)}%" if x else "0"))
        ax.tick_params(direction="in",length=2.1,top=True,right=True,pad=1.8,labelsize=5.9)
        ax.text(0,1.017,"×10⁴",transform=ax.transAxes,fontsize=6.8,va="bottom")
        ax.set_xlabel([r"(a)  $L_i$",r"(b)  $N_i^0$",r"(c)  $k_i$"][i],fontsize=8.5,labelpad=4)
    if not faithful:
        handles,names=axes[0].get_legend_handles_labels()
        # The last panel is the single common k response, independent of plant identity.
        fig.legend(handles,names,loc="upper left",bbox_to_anchor=(.20,1.0),frameon=False,ncol=4,
                   handlelength=1.35,columnspacing=1.8,fontsize=7)
        axes[2].text(.96,.96,"A–D",ha="right",va="top",transform=axes[2].transAxes,fontsize=6.1)
    fig.savefig(HERE/("faithful.pdf" if faithful else "variant.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf8") as file: rows=list(csv.DictReader(file))
    with plt.rc_context({"pdf.fonttype":42,"font.family":"DejaVu Sans","font.size":7,"axes.linewidth":.55}):
        for faithful in (True,False):draw(rows,faithful)
