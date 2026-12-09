"""Draw the published one-at-a-time random-forest sweeps from adjacent data."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE=Path(__file__).resolve().parent
with (HERE/"data.csv").open(encoding="utf-8-sig") as stream:
    rows=list(csv.DictReader(stream))
settings=[
    ("n_estimators","Number of trees",(1.9,11.48),[2,4,6,8,10],[1,20,50,80,110,150]),
    ("max_features","Maximum features",(2.1,8.05),[3,4,5,6,7,8],[1,10,25,40,55,70,80]),
    ("max_samples","Maximum samples",(2.3,7.74),[3,4,5,6,7],[80,110,150,190,230,270]),
    ("max_depth","Maximum depth",(2.11,8.24),[3,4,5,6,7,8],[1,3,6,9,12,14])]
roles=[("train","RandomForestTrain","#151515"),("test","RandomForestTest","#f41513")]


def draw(mode):
    faithful=mode=="faithful"
    fig,axes=plt.subplots(2,2,figsize=(160/25.4,(138 if faithful else 146)/25.4))
    fig.subplots_adjust(left=.050 if faithful else .085,right=.989,
                        bottom=.055 if faithful else .074,top=.952 if faithful else .922,
                        wspace=.15 if faithful else .16,hspace=.36 if faithful else .35)
    for idx,(ax,(key,label,ylim,yticks,reduced)) in enumerate(zip(axes.flat,settings)):
        for split,role,color in roles:
            selected=sorted((r for r in rows if r["parameter"]==key and r["split"]==split),
                            key=lambda r:int(r["value"]))
            x=np.array([int(r["value"]) for r in selected])
            for edge in ("reported_low","reported_high"):
                ax.plot(x,[float(r[edge]) for r in selected],color=color,
                        lw=.7 if faithful else .68,ls=(0,(.8,1.6)))
            ax.plot(x,[float(r["rmse"]) for r in selected],color=color,
                    lw=.84 if faithful else 1.12,label=role)
        span=max(x)-min(x)
        ax.set_xlim(min(x)-.05*span,max(x)+.05*span)
        if faithful:
            ax.set(ylim=ylim,yticks=yticks)
            ax.set_title(key+" learning curve",fontsize=9.1,pad=2.5)
            ax.set_xticks(x)
            visible=x
            if key=="max_features":
                visible=[1,6,10,*range(15,81,5)]
            if key=="max_samples":
                visible=x[::2].tolist()+[int(x[-1])]
            ax.set_xticklabels([str(t) if t in visible else "" for t in x],
                               fontsize=5.6 if key!="max_depth" else 7)
            ax.legend(loc="upper right",fontsize=6.4,framealpha=.77,
                      borderpad=.29,labelspacing=.25,handlelength=1.8)
            ax.grid(True,color="#a9a9a9",lw=.42)
        else:
            ax.set(ylim=ylim,yticks=yticks,xticks=reduced)
            ax.set_xlabel(label,labelpad=2)
            if idx%2==0:
                ax.set_ylabel("RMSE",labelpad=2)
            ax.grid(axis="y",color="#d0d0d0",ls=(0,(2.5,2.5)),lw=.48)
        ax.tick_params(axis="both",length=2.5,width=.6,pad=2)
        ax.set_axisbelow(True)
    if not faithful:
        handles=[Line2D([],[],c=c,lw=1.2) for _,__,c in roles]
        fig.legend(handles,["Training","Test"],frameon=False,ncols=2,loc="upper center",
                   bbox_to_anchor=(.53,.985),columnspacing=1.8,fontsize=9)
    fig.savefig(HERE/f"{mode}.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":7.4,"pdf.fonttype":42,
                         "axes.linewidth":.65,"axes.edgecolor":"#111111"}):
        for version in ["faithful","variant"]:draw(version)
