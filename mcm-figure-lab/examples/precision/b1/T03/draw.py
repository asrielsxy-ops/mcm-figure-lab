"""Render the printed integers and the weights implied by the paper's ratio matrix."""
import argparse
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch, Polygon, Wedge
from matplotlib.transforms import Affine2D


TOP = ("#2C7E8D","#BBDE3F","#443B79")
SIDE = ("#00846D","#83BF64","#FAF76C")
EDGE = "#25282C"


def sectors(basis):
    angle = 128.8
    for amount in basis:
        start = angle
        angle += 360 * float(amount / sum(basis))
        yield start, angle


def faithful(ax, rows, angles):
    depth, sy = .30, .50
    y = lambda a: sy * np.sin(np.radians(a))
    x = lambda a: np.cos(np.radians(a))
    for i,(lo,hi) in enumerate(angles):
        # The front wall is the lower half of the ellipse, between 180 and 360 degrees.
        start, stop = max(180.,lo), min(360.,hi)
        if start < stop:
            a = np.linspace(start,stop,max(2,int(stop-start)+1))
            points = np.column_stack((np.r_[x(a),x(a[::-1])],
                                      np.r_[y(a),y(a[::-1])-depth]))
            ax.add_patch(Polygon(points,fc=SIDE[i],ec=EDGE,lw=.65))
            for t in np.arange(start+3,stop,3.7):
                ax.plot([x(t),x(t)], [y(t)-depth,y(t)], color=EDGE,lw=.48)
    for i,(lo,hi) in enumerate(angles):
        wedge = Wedge((0,0),1.,lo,hi,fc=TOP[i],ec=EDGE,lw=.65)
        wedge.set_transform(Affine2D().scale(1,sy)+ax.transData)
        ax.add_patch(wedge)
    for row,(tx,ty) in zip(rows,[(-1.25,-.06),(.66,-.86),(.53,.57)]):
        ax.text(tx,ty,row["printed_percent"]+"%",ha="center",va="center",size=13)
    keys=[Patch(fc=color,ec=EDGE,lw=.5,label=row["component"]) for color,row in zip(SIDE,rows)]
    legend=ax.legend(handles=keys,title="Legend",loc="upper right",bbox_to_anchor=(.994,.985),
                     framealpha=1,edgecolor=EDGE,fancybox=False,fontsize=11,title_fontsize=11,
                     borderpad=.2,labelspacing=.16,handlelength=1.75,handletextpad=.25)
    legend.get_title().set_weight("bold")
    ax.set(xlim=(-1.48,1.39),ylim=(-1.00,.76))


def improved(ax, rows, basis, angles):
    for i,(lo,hi) in enumerate(angles):
        ax.add_patch(Wedge((0,0),1.,lo,hi,fc=TOP[i],ec="white",lw=1.1))
        middle=np.radians((lo+hi)/2)
        value=(100*basis[i]/sum(basis)).quantize(Decimal(".01"),rounding=ROUND_HALF_UP)
        ax.text(.58*np.cos(middle),.58*np.sin(middle),
                f"{rows[i]['component']}\n{value}%",ha="center",va="center",size=12,
                weight="bold",color=("#FFFFFF","#253015","#FFFFFF")[i],linespacing=1.22)
    ax.set(xlim=(-1.07,1.07),ylim=(-1.07,1.07))


def main(source,out):
    out.mkdir(parents=True,exist_ok=True)
    with (source/"data.csv").open(encoding="utf-8-sig",newline="") as stream:
        rows=list(csv.DictReader(stream))
    basis=[Decimal(r["matrix_basis"]) for r in rows]
    angles=list(sectors(basis))
    plt.rcParams.update({"pdf.fonttype":42,"font.family":"DejaVu Serif"})
    for name in ("faithful","improved"):
        fig,ax=plt.subplots(figsize=(5.3,3.2) if name=="faithful" else (3.7,3.7))
        fig.subplots_adjust(left=.01,right=.99,top=.99,bottom=.01)
        ax.axis("off")
        ax.set_aspect("equal")
        if name=="faithful":
            faithful(ax,rows,angles)
        else:
            improved(ax,rows,basis,angles)
        fig.savefig(out/(name+".pdf"))
        fig.savefig(out/(name+".png"),dpi=260,facecolor="white")
        plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    main(args.input,args.output)
