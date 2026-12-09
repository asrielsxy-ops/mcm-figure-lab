"""Redraw each Wordle prediction class with its own denominator and source colors."""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Wedge
import numpy as np

HERE=Path(__file__).resolve().parent
META={"CreationDate":None,"ModDate":None}
SERIF=["Times New Roman","STIXGeneral"]


def read_table():
    groups=defaultdict(list)
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            groups[int(r["level"])].append((int(r["distinct_letters"]),int(r["published_pct"]),
                                            float(r["measured_span_deg"]),r["source_color"]))
    for rows in groups.values():
        assert sum(row[1] for row in rows)==100
        assert np.isclose(sum(row[2] for row in rows),360,atol=.001)
        assert all(round(span/3.6)==val for _,val,span,_ in rows)
    return groups


def faithful(groups):
    fig,axes=plt.subplots(1,3,figsize=(9,2.13))
    fig.subplots_adjust(0,0,1,1,wspace=0)
    for level,ax in enumerate(axes,1):
        rows=groups[level]
        ax.set(xlim=(0,750),ylim=(-75,456),aspect="equal")
        ax.set_axis_off()
        center=(342,191)
        # Soft source shadows, kept as concentric vector shapes.
        for radius in np.arange(198,166,-2):
            tint=np.interp(radius,[166,184,198],[.87,.963,.999])
            ax.add_patch(Circle((center[0]+1,center[1]-3),radius,fc=(tint,tint,tint),ec="none"))
        start=90
        for letters,pct,span,color in rows:
            end=start-span
            ax.add_patch(Wedge(center,167.5,end,start,fc=color,ec="none"))
            start=end
        locations={1:[(346,275),(339,107)],2:[(347,275),(337,107)],
                   3:[(347,275),(399,130),(282,249)]}[level]
        for (_,pct,_,_), (x,y) in zip(rows,locations):
            width=51 if pct<10 else 63
            ax.add_patch(Rectangle((x-width/2+3,y-22),width,37,fc=".48",ec="none",alpha=.35))
            ax.add_patch(Rectangle((x-width/2,y-18.5),width,37,fc="#404040",ec="none"))
            ax.text(x,y,f"{pct}%",fontsize=7.2,ha="center",va="center",color="white",weight="bold")
        first_y={1:216,2:211,3:244}[level]
        ax.add_patch(Rectangle((587,first_y-42*(len(rows)-1)-15),65,42*len(rows),
                               fc="#FAFAFA",ec="none"))
        for idx,(letters,_,_,color) in enumerate(rows):
            y=first_y-42*idx
            ax.add_patch(Rectangle((602,y-7.8),16,16,fc=color,ec="none"))
            ax.text(624,y,str(letters),fontsize=8.6,ha="left",va="center",color="#3E3E3E")
        ax.text(375,409,f"Pred.Level{level}",fontsize=11.9,weight="bold",ha="center",va="center",color="#404040")
        ax.text(375,-51,f"(({chr(96+level)})) {level}",fontsize=9.3,ha="center",va="center")
    fig.savefig(HERE/"faithful.pdf",metadata=META)
    plt.close(fig)


def variant(groups):
    fig,axes=plt.subplots(1,3,figsize=(7.03,2.88))
    fig.subplots_adjust(.015,.055,.985,.92,wspace=.05)
    for level,ax in enumerate(axes,1):
        ax.set(xlim=(-1.16,1.16),ylim=(-1.12,1.58),aspect="equal")
        ax.set_axis_off()
        ax.text(0,1.50,f"Pred. level {level}",ha="center",va="center",fontsize=11.1,weight="bold")
        start=90
        for letters,pct,_,color in groups[level]:
            end=start-3.6*pct
            ax.add_patch(Wedge((0,0),1,end,start,fc=color,ec="white",lw=.72))
            angle=np.deg2rad((start+end)/2)
            if pct<4:
                ax.annotate(f"{letters} letters · {pct}%",xy=(.98*np.cos(angle),.98*np.sin(angle)),
                            xytext=(.31,1.19),ha="center",va="center",fontsize=9.2,
                            arrowprops={"arrowstyle":"-","lw":.68,"color":"#51463E","shrinkA":1.1,"shrinkB":.8})
            else:
                dist=.62 if level==3 else .26
                ax.text(dist*np.cos(angle),dist*np.sin(angle),f"{letters} letters\n{pct}%",ha="center",va="center",
                        linespacing=1.05,fontsize=10.35,color="white" if level==3 and letters==5 else "#2F2A26")
            start=end
        assert np.isclose(start,-270)
    fig.savefig(HERE/"variant.pdf",metadata=META)
    plt.close(fig)


if __name__=="__main__":
    with mpl.rc_context({"pdf.fonttype":42,"font.family":SERIF}):
        data=read_table()
        faithful(data)
        variant(data)
