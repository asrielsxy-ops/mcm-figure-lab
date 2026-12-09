"""Mark the exact bounds of a BIC detail and connect it to a side panel."""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch, Patch, Polygon, Rectangle


ROOT = Path(__file__).resolve().parent
X_DETAIL = (2.7, 10.3)
Y_DETAIL = (-35, 210)
SERIES = [
    ("delta_BIC_one_person","One person","#087AC2","o","-"),
    ("delta_BIC_two_people","Two people","#D05A15","s","--"),
]


def render(callout=False):
    with (ROOT/"data.csv").open(encoding="utf8",newline="") as f:
        rows=list(csv.DictReader(f))
    k=[int(r["k"]) for r in rows]
    fig=plt.figure(figsize=(160/25.4,77/25.4))
    full=fig.add_axes([.107,.194,.438,.653])
    detail=fig.add_axes([.624,.205 if callout else .258,.304,.537])
    full.set(xlim=(.45,16.6),ylim=(-640,4550),xticks=[1,4,8,12,16],
             yticks=[0,1000,2000,3000,4000],ylabel="ΔBIC from scenario minimum")
    detail.set(xlim=X_DETAIL,ylim=Y_DETAIL,xticks=[3,4,5,6,7,8,9,10],yticks=[0,60,120,180])
    detail.yaxis.tick_right()
    for ax in (full,detail):
        ax.set_xlabel("Model order, k")
        ax.grid(axis="y",lw=.5,color="#DEDDDB")
        ax.set_axisbelow(True)
        ax.tick_params(length=2.6,width=.68,pad=2.6)
        for spine in ax.spines.values():
            spine.set(color="#000000",alpha=1,linewidth=.8,linestyle="-")
    full.add_patch(Rectangle((X_DETAIL[0],Y_DETAIL[0]),
                            X_DETAIL[1]-X_DETAIL[0],Y_DETAIL[1]-Y_DETAIL[0],
                            fill=False,edgecolor="#545454",linewidth=.8,zorder=6))
    band="#e8e5de"
    detail.axhspan(0,60,color=band,zorder=0)
    detail.axhline(60,lw=.6,color="#888479",ls=(0,(3,2)),zorder=2)
    handles=[]
    for col,name,color,marker,style in SERIES:
        values=[int(r[col]) for r in rows]
        ix=values.index(min(values))
        for ax in (full,detail):
            line,=ax.plot(k,values,marker=marker,color=color,linestyle=style,
                          lw=1.4,ms=3.1,label=name,zorder=3)
        handles.append(line)
        detail.plot(k[ix],values[ix],marker=marker,color=color,ms=5.9,mew=1.2,mfc="white",zorder=5)
        detail.annotate(f"≈{values[ix+1]}",(k[ix+1],values[ix+1]),
                        xytext=(0,7) if marker=="o" else (6,-2),
                        textcoords="offset points",ha="center" if marker=="o" else "left",
                        fontsize=7.8,color=color)
    source_corner=(X_DETAIL[1],Y_DETAIL[0])
    if callout:
        to_figure=fig.transFigure.inverted()
        tip=to_figure.transform(full.transData.transform(source_corner))
        base=to_figure.transform(detail.transAxes.transform([(0,.04),(0,.13)]))
        tail=Polygon([tip,*base],closed=True,transform=fig.transFigure,
                     facecolor="#e7e7e7",edgecolor="#747474",linewidth=.65)
        fig.add_artist(tail)
    else:
        arrow=ConnectionPatch(source_corner,(0,.19),
                              coordsA=full.transData,coordsB=detail.transAxes,
                              axesA=full,axesB=detail,arrowstyle="-|>",mutation_scale=8.5,
                              connectionstyle="angle,angleA=-9,angleB=47,rad=2",
                              linewidth=.85,color="#505050",clip_on=False)
        fig.add_artist(arrow)
    handles.append(Patch(facecolor=band,edgecolor="#8a867b",lw=.6,label="≈60-unit read-off precision"))
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.51,.985),
               ncol=3,frameon=False,handlelength=2.0,columnspacing=1.6,handletextpad=.5)
    fig.savefig(ROOT/("callout.pdf" if callout else "chart.pdf"),
                metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":8,"pdf.fonttype":42}):
        render()
        render(callout=True)
