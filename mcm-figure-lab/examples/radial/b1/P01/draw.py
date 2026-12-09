"""Rebuild Figure 3 from its adjacent consumption table, with projected and flat views."""
import csv
from decimal import Decimal
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import Polygon, Rectangle, Wedge
import numpy as np

HERE = Path(__file__).resolve().parent
STYLE = {"pdf.fonttype":42,"font.family":["Calibri","DejaVu Sans"]}
META = {"CreationDate":None,"ModDate":None}


def read_table():
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        records=list(csv.DictReader(f))
    columns=["residential_t_per_day","industrial_t_per_day","agricultural_t_per_day"]
    amounts=[sum(Decimal(r[k]) for k in columns) for r in records]
    total=sum(amounts)
    assert total==Decimal("194098737.17") and len({r["state"] for r in records})==len(records)
    shares=[float(n/total) for n in amounts]
    assert [round(100*x) for x in shares]==[int(r["published_pct"]) for r in records]
    cuts=np.r_[0,np.cumsum(shares)*360]
    assert np.isclose(cuts[-1],360)
    return records,cuts


def arc(degrees):
    theta=np.deg2rad(degrees)
    return np.column_stack((269.5+194.5*np.sin(theta),151.5-np.where(np.cos(theta)>=0,93,102)*np.cos(theta)))


def side_light(x):
    # Piecewise linear lighting was sampled in the middle of the original front face.
    return np.interp(x,[75,95,120,150,175,210,245,275,300,320,350,380,405,430,449,462,465],
                     [.53,.65,.76,.88,.94,1,1.035,1.01,.97,.94,.87,.75,.64,.47,.29,.13,.08])


def canvas(width,height):
    fig=plt.figure(figsize=(width/80,height/80))
    ax=fig.add_axes([0,0,1,1])
    ax.set(xlim=(0,width),ylim=(height,0),aspect="equal")
    ax.set_axis_off()
    return fig,ax


def projected(records,cuts):
    fig,ax=canvas(545,325)
    for row,start,end in zip(records,cuts,cuts[1:]):
        left,right=max(90,start),min(270,end)
        if left>=right:
            continue
        face=np.array(to_rgb(row["top_color"]))
        steps=np.linspace(left,right,max(3,int(right-left)*2))
        for a,b in zip(steps,steps[1:]):
            pair=arc(np.array([a,min(b+.11,right)]))
            coords=np.vstack((pair,pair[::-1]+[0,60]))
            fill=np.clip(face*side_light(pair[:,0].mean()),0,1)
            ax.add_patch(Polygon(coords,facecolor=fill,edgecolor=fill,lw=.11))
        for angle in (left,right):
            if 90<angle<270:
                x,y=arc(np.array([angle]))[0]
                ax.plot([x,x],[y,y+60],color="white",lw=.95)
    for row,start,end in zip(records,cuts,cuts[1:]):
        border=arc(np.linspace(start,end,max(5,round((end-start)*1.5))))
        path=np.vstack(([269.5,151.5],border))
        ax.add_patch(Polygon(path,closed=True,facecolor=row["top_color"],edgecolor="white",lw=1))
    for row,(x,y) in zip(records,[(366,158),(226,199),(177,169),(182,132),(226,109)]):
        ax.text(x,y,f"{row['published_pct']}%",color="white",weight="bold",ha="center",va="center",
                family=["Times New Roman","STIXGeneral"],fontsize=14)
    for row,x in zip(records,[141,188,236,286,345]):
        ax.add_patch(Rectangle((x,29),8.5,9,facecolor=row["top_color"],edgecolor="none"))
        ax.text(x+14,34.5,row["state"],va="center",fontsize=17.8,color="#555555")
    fig.savefig(HERE/"faithful.pdf",metadata=META)
    plt.close(fig)


def flat(records,cuts):
    fig=plt.figure(figsize=(5.05,3.42))
    ax=fig.add_axes([.15,.035,.70,.79],aspect="equal")
    ax.set(xlim=(-1.06,1.06),ylim=(-1.06,1.06))
    ax.set_axis_off()
    for row,start,end in zip(records,cuts,cuts[1:]):
        ax.add_patch(Wedge((0,0),1,90-end,90-start,facecolor=row["top_color"],ec="white",lw=1))
        phi=np.deg2rad(90-(start+end)/2)
        r=.67 if end-start>45 else .81
        ax.text(r*np.cos(phi),r*np.sin(phi),f"{row['published_pct']}%",ha="center",va="center",
                fontsize=11.5,weight="bold" if row["state"]=="CA" else "normal",
                color="white" if row["state"]=="CO" else "#32282A")
    handles=[Rectangle((0,0),1,1,facecolor=row["top_color"],edgecolor="none") for row in records]
    fig.legend(handles,[r["state"] for r in records],ncol=5,loc="upper center",
               bbox_to_anchor=(.5,.985),frameon=False,fontsize=10,handlelength=.85,handletextpad=.3,
               columnspacing=1.15)
    fig.savefig(HERE/"variant.pdf",metadata=META)
    plt.close(fig)


if __name__=="__main__":
    with mpl.rc_context(STYLE):
        records,cuts=read_table()
        projected(records,cuts)
        flat(records,cuts)
