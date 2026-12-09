"""Reproduce the three pairwise projections of the published candidate locus."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter

HERE = Path(__file__).resolve().parent


def draw(improved):
    with (HERE/"data.csv").open(encoding="utf8",newline="") as source:
        rows = list(csv.reader(source))
    economic, social, environmental = zip(*(map(float,row) for row in rows[1:]))
    variables = {
        "economic": (economic,"Economic Benefit (Million USD)",(-90,2040),range(0,2001,250),range(0,2001,500)),
        "social": (social,"Social Benefit (Index Score)",(-250,5100),range(0,5001,1000),range(0,5001,1000)),
        "environmental": (environmental,"Environmental Benefit (Carbon Units)",(-9100,450),range(-8000,1,2000),range(-8000,1,2000)),
    }
    panels = [
        ("economic","social","environmental","viridis","Economic vs Social Trade-off",range(-8000,0,1000)),
        ("economic","environmental","social","plasma","Economic vs Environmental Trade-off",range(1000,5000,1000)),
        ("social","environmental","economic","inferno","Social vs Environmental Trade-off",range(250,1800,250)),
    ]
    fig = plt.figure(figsize=(160/25.4,160/25.4*350/1254))
    for j,(xkey,ykey,ckey,palette,title,c_ticks) in enumerate(panels):
        left=(56+423*j)/1254
        ax=fig.add_axes([left,41/350,268/1254,281/350])
        xc,xname,xlim,xfine,xcoarse=variables[xkey]
        yc,yname,ylim,yfine,ycoarse=variables[ykey]
        cc=variables[ckey][0]
        if xkey=="social":
            xlim=(-250,5100)
        ax.set(xlim=xlim,ylim=ylim,xlabel=xname,ylabel=yname)
        ax.set_axisbelow(True)
        ax.grid(linestyle="--",linewidth=.38,color="#cccccc")
        ax.xaxis.set_major_locator(FixedLocator(xcoarse if improved else xfine))
        ax.yaxis.set_major_locator(FixedLocator(ycoarse if improved else yfine))
        compact = FuncFormatter(lambda v,_: f"{v/1000:g}k" if abs(v)>=1000 else f"{v:g}")
        if improved:
            ax.xaxis.set_major_formatter(compact)
            ax.yaxis.set_major_formatter(compact)
        ax.tick_params(length=1.35,width=.4,labelsize=5.0 if improved else 3.35,pad=1)
        ax.xaxis.label.set_size(5.15 if improved else 3.9)
        ax.yaxis.label.set_size(5.15 if improved else 3.9)
        ax.xaxis.labelpad=1.3; ax.yaxis.labelpad=1.4
        if not improved:
            ax.set_title(title,fontsize=5.5,pad=1.7)
        for spine in ax.spines.values():
            spine.set(color="black",alpha=1,linestyle="-",linewidth=.55)
        art=ax.scatter(xc,yc,c=cc,cmap=palette,s=9.1,edgecolors="none",alpha=.86)
        cax=fig.add_axes([(341+423*j)/1254,69/350,11.6/1254,225/350])
        bar=fig.colorbar(art,cax=cax)
        # Explicit vector strips keep the colour scale vector-based in PDF.
        bar.solids.set_rasterized(False)
        selected=list(c_ticks)
        if improved:
            selected={"environmental":[-8000,-6000,-4000,-2000,0],
                      "social":[0,2000,4000],"economic":[0,500,1000,1500]}[ckey]
        bar.set_ticks(selected)
        if improved:
            bar.ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v/1000:g}"))
        bar.set_label(ckey.capitalize()+" Benefit"+(" (×10³)" if improved else ""),
                      rotation=270,fontsize=4.55 if improved else 3.4,labelpad=3.5)
        if improved:
            bar.ax.yaxis.set_label_coords(4.9,.5)
        bar.ax.tick_params(length=1.3,width=.35,labelsize=4.75 if improved else 3.4,pad=1.1)
        bar.outline.set(color="black",linewidth=.45,linestyle="-",alpha=1)
    fig.savefig(HERE/("variant.pdf" if improved else "faithful.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with plt.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42,"axes.unicode_minus":True}):
        draw(False);draw(True)
