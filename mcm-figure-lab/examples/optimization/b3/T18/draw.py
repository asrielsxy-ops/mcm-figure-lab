"""Rebuild three sector-wise views of the selected land-use allocation."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch, Wedge
import numpy as np


HERE=Path(__file__).resolve().parent
COLORS=["#5171C8","#8ECC76","#F8C760","#F56363","#6EC1DF","#36A572","#FF824B","#9D5FB5","#EB7BCF"]
SECTORS=[("Agriculture","agriculture_pct"),("Animal husbandry","husbandry_pct"),("Tourism","tourism_pct")]
# Measured on the original 1135 × 417 artwork along the centre of each rounded wedge.
SOURCE_RADII=[
    [52,42,64,22,80,22,76,133,134],
    [33,52,33,21,60,132,26,23,19],
    [97,90,88,137,47,20,85,39,42],
]


def ray(angle):
    radians=np.deg2rad(angle)
    return np.array([np.cos(radians),np.sin(radians)])


def views(records, refined):
    regions=[r["region"] for r in records]
    fig,axes=plt.subplots(1,3,figsize=(160/25.4,(62 if refined else 60)/25.4))
    fig.subplots_adjust(left=.016,right=.984,bottom=.171,top=.89,wspace=.035)
    for col, ((name, field),ax) in enumerate(zip(SECTORS,axes)):
        shares=np.array([float(r[field]) for r in records])
        winner=int(np.argmax(shares))
        ax.set(xlim=(-1.36,1.36),ylim=(-1.15,1.17),aspect="equal")
        ax.axis("off")
        ax.text(0,1.16,name,ha="center",va="bottom",fontsize=8.5 if refined else 9,
                fontfamily="DejaVu Sans" if refined else "DejaVu Serif",
                fontstyle="normal" if refined else "italic")
        for j,(reg,percent,color) in enumerate(zip(regions,shares,COLORS)):
            theta=90-j*40
            direction=ray(theta-20)
            radius = percent/90 if refined else SOURCE_RADII[col][j]/146
            inner = 0 if refined else .071
            wedge = Wedge((0,0),radius,theta-39.4,theta-.6,width=radius-inner,
                          facecolor=color,edgecolor=color if not refined else "white",
                          linewidth=1.0 if not refined else .4,joinstyle="round")
            ax.add_patch(wedge)
            if not refined:
                start,mid=direction*(radius+.008),direction*1.095
                side=1 if mid[0]>=0 else -1
                end=mid+np.array([side*.060,0])
                ax.plot([start[0],mid[0],end[0]],[start[1],mid[1],end[1]],
                        color=color,alpha=.7,lw=.44,zorder=0)
                ax.text(end[0]+side*.013,end[1],reg,ha="left" if side>0 else "right",
                        va="center",fontsize=4.6,color="#414141")
            elif j==winner:
                # Leave the neighbouring winner's near-tie visible in the first panel.
                mid=direction*(radius+.067)
                ax.text(mid[0],mid[1],f"{reg}  {percent:.2f}%",ha="center",
                        va="bottom" if mid[1]>0 else "top",fontsize=7.25,weight="bold")
        if refined:
            for level in (25,50,75):
                radius=level/90
                ax.add_patch(Circle((0,0),radius,fill=False,edgecolor="#64676A",
                                    lw=.48,linestyle=(0,(1.4,2.3)),alpha=.72,zorder=3))
                if col==0:
                    ax.text(radius,-.027,f"{level}",ha="center",va="center",fontsize=5.75,
                            bbox={"facecolor":"white","edgecolor":"none","pad":.20},zorder=4)
            if col==0:
                ax.text(1.015,-.025,"%",ha="left",va="center",fontsize=6.4)
    if not refined:
        for x in [1/3,2/3]:
            fig.add_artist(Line2D([x,x],[.166,.963],transform=fig.transFigure,
                                  lw=.48,color="#626262"))
    handles=[Patch(facecolor=color,edgecolor="none",label=reg) for color,reg in zip(COLORS,regions)]
    fig.legend(handles=handles,loc="lower center",bbox_to_anchor=(.5,.03),ncols=9,
               frameon=False,fontsize=7.1,handlelength=1.03,handletextpad=.32,
               columnspacing=.87,borderpad=0)
    return fig


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf8",newline="") as src:
        rows=list(csv.DictReader(src))
    assert len(rows)==len(COLORS) and len({r["region"] for r in rows})==len(rows)
    with plt.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42,"font.size":8}):
        for name,refined in [("faithful",False),("variant",True)]:
            fig=views(rows,refined)
            fig.savefig(HERE/f"{name}.pdf",metadata={"CreationDate":None,"ModDate":None})
            plt.close(fig)
