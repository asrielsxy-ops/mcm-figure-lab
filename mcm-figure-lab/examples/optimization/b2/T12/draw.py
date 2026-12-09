"""Reconstruct the paper's risk–return locus and its selected portfolio M."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter
import numpy as np


HERE = Path(__file__).resolve().parent
ORIGINAL = (183.5,554.1,411.7,732.0)  # source-page coordinates, in points
LEFT,TOP,RIGHT,BOTTOM = ORIGINAL
DX,DY = RIGHT-LEFT,BOTTOM-TOP
SIZE = 160/25.4
SCALE = SIZE*72/DX
PINK = "#f49fac"
BLUE = "#0072bd"
ROUNDED = ["Arial Rounded MT Bold","Arial","DejaVu Sans"]


def at(x,y):
    return (x-LEFT)/DX,(BOTTOM-y)/DY


def rectangle(fig, box, color):
    x0,y0,x1,y1 = box
    patch = Rectangle(at(x0,y1),(x1-x0)/DX,(y1-y0)/DY,
                      transform=fig.transFigure,facecolor=color,edgecolor="none",zorder=-1)
    fig.add_artist(patch)


def render(risk, returns, marked, percent, filename):
    fig = plt.figure(figsize=(SIZE,SIZE*DY/DX))
    rectangle(fig,(184.0,554.6,411.2,731.6),PINK)
    image_left,image_top,image_w,image_h = 194.9476,561.9571,207.7171,158.3302
    rectangle(fig,(image_left,image_top,image_left+image_w,image_top+image_h),"#f0f0f0")
    x0,x1 = (image_left+px*image_w/853 for px in (74,797.5))
    y0,y1 = (image_top+py*image_h/650 for py in (48,602.5))
    ax = fig.add_axes((*at(x0,y1),(x1-x0)/DX,(y1-y0)/DY))
    ax.plot(risk,returns,color=BLUE,linewidth=6.0,solid_capstyle="butt")
    ax.scatter(*marked,marker="o",s=12.5**2,facecolor=PINK,edgecolor="#446da9",
               linewidth=1,zorder=3)
    ax.set(xlim=(0,(797.5-74)*70/702),ylim=(.015,.060),xticks=range(0,71,10),
           yticks=np.arange(.015,.061,.005))
    ax.yaxis.set_major_formatter(FuncFormatter(
        lambda y,_: f"{y*100:g}%" if percent else f"{y:.3f}".rstrip("0")))
    ax.tick_params(direction="in",top=True,right=True,length=3.1,width=.7,pad=4,labelsize=10.0)
    for spine in ax.spines.values():
        spine.set(visible=True,color="#000000",alpha=1,linestyle="-",linewidth=.8)
    fig.text(*at(225.31,699.32),"M",fontfamily=ROUNDED,fontsize=17.53*SCALE,va="baseline")
    fig.text(*at(191.58,640.6),"Expected return rate" if percent else "Expected return rate/1",
             ha="center",va="baseline",rotation=90,rotation_mode="anchor",
             fontfamily=ROUNDED,fontsize=6.84*SCALE)
    fig.text(*at(296.38,729.0),"Risk(S.D.)/Dollars²",ha="center",va="baseline",
             fontfamily=ROUNDED,fontsize=6.84*SCALE)
    fig.savefig(HERE/filename,metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf8",newline="") as source:
        rows = list(csv.DictReader(source))
    data = [r for r in rows if r["record"]=="boundary"]
    choice = next(r for r in rows if r["record"]=="selected_M")
    risk = [float(r["risk_on_original_scale"]) for r in data]
    ret = [float(r["expected_return_fraction"]) for r in data]
    marked = (float(choice["risk_on_original_scale"]),float(choice["expected_return_fraction"]))
    with plt.rc_context({"pdf.fonttype":42,"font.family":["Arial","DejaVu Sans"]}):
        render(risk,ret,marked,False,"faithful.pdf")
        render(risk,ret,marked,True,"variant.pdf")
