"""Rebuild the side-by-side projections in Fig. 4 from the ten published model weights."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import numpy as np

HERE=Path(__file__).resolve().parent
PANELS={
    "DS":dict(outer=[[186.66,357.64],[248.43,402.54],[224.81,475.07],[148.50,475.07],[124.98,402.54]],
              axis=[(186.9,351.7),(263.7,404.6),(234.9,479.7),(139.9,479.7),(112.7,404.6)],
              number=[(201.11,363.94),(211.18,406.63),(215.71,468.68),(163.46,450.98),(137.15,410.29)],
              ticks=[(175.37,425.48),(169.68,409.24),(169.68,393.01),(169.68,376.77),(169.68,360.55)],
              leaders=[(1,(213.9,410.1)),(2,(218.5,459.4)),(3,(166.2,441.7))],
              legend=(189.52,498.17),color="#950597",opacity=.5882),
    "RS":dict(outer=[[412.81,359.26],[474.55,404.16],[450.88,476.79],[374.64,476.79],[351.07,404.16]],
              axis=[(412.5,353.2),(484.3,405.8),(462.7,481.5),(367.2,481.5),(339.6,405.8)],
              number=[(431.58,375.91),(467.41,429.70),(431.23,457.88),(386.37,451.79),(351.12,428.28)],
              ticks=[(401.48,427.13),(395.80,410.87),(395.80,394.61),(395.80,378.35),(395.80,362.09)],
              leaders=[(0,(413.6,373.1),(417.4,373.1)),(1,(470.1,420.4)),(3,(389.1,442.5)),(4,(353.9,419.0))],
              legend=(412.50,491.78),color="#8E78EF",opacity=.5804)}


def draw_panel(ax,rows,settings,refined):
    outer=np.array(settings["outer"])
    center=outer.mean(axis=0)
    color,opacity=settings["color"],settings["opacity"]
    for ring in [.25,.50,.75,1.]:
        ax.add_patch(Polygon(center+ring*(outer-center),fill=False,edgecolor="#D9D9D9",lw=.63))
    radii=[float(r["radius_outer_fraction"]) for r in rows]
    pts=center+np.asarray(radii)[:,None]*(outer-center)
    ax.add_patch(Polygon(pts,facecolor=color,alpha=opacity,edgecolor="none",lw=0))
    for i,*tail in settings["leaders"]:
        x,y=np.asarray([pts[i],*tail]).T
        ax.plot(x,y,color="#A6A6A6",lw=.63,zorder=2)
    for i,xy in enumerate(settings["ticks"]):
        ax.text(*xy,f"{i/5:g}",fontsize=7.57,color="#595959",weight="bold")
    vals=[float(r["published_value"]) for r in rows]
    extremes={int(np.argmax(vals)),int(np.argmin(vals))}
    for i,row in enumerate(rows):
        ax.text(*settings["axis"][i],row["axis_name"],ha="center",fontsize=8.0,
                family=["Times New Roman","STIXGeneral"],color="#C66ADA",weight="bold")
        x,y=settings["number"][i]
        if not refined:
            ax.add_patch(Rectangle((x-8.7,y-5.1),4.55,4.55,color=color,alpha=opacity,lw=0))
        elif i in extremes:
            ax.plot([x,x+16.4],[y+1.6,y+1.6],color=color,lw=.8)
        ax.text(x,y,row["published_value"],fontsize=7.57,color="#404040",weight="bold")
    x,y=settings["legend"]
    ax.add_patch(Rectangle((x-6.6,y-4.8),4.65,4.65,color=color,lw=0,alpha=opacity))
    ax.text(x,y,rows[0]["series"],fontsize=7.57,color="#595959",weight="bold")


def render(groups,refined):
    fig=plt.figure(figsize=(399/72,162/72))
    ax=fig.add_axes([0,0,1,1],xlim=(99,498),ylim=(503,341),aspect="equal")
    ax.axis("off")
    for key,panel in PANELS.items():
        draw_panel(ax,groups[key],panel,refined)
    fig.savefig(HERE/("variant.pdf" if refined else "faithful.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as fp:
        rows=list(csv.DictReader(fp))
    groups={k:sorted((r for r in rows if r["series"]==k),key=lambda r:int(r["clockwise_axis"])) for k in PANELS}
    assert [r["axis_name"] for r in groups["DS"]]==["NTA","OPNM","GGE","BIO","TCLP"]
    assert [r["axis_name"] for r in groups["RS"]]==["PD","ALI","QPLE","GR","PVPI"]
    with plt.rc_context({"font.family":["Palatino Linotype","STIXGeneral"],"pdf.fonttype":42}):
        render(groups,False)
        render(groups,True)
