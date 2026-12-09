"""Redraw the trend, 75% interval, and two source insets from measured.csv."""
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
TEAL, DOT, BAND, GRID = "#026873", "#45c4b0", "#6bb3f2", "#b4bec9"


def main():
    rows = defaultdict(list)
    with (HERE / "measured.csv").open(encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            rows[row["panel"], row["geometry"]].append((float(row["x"]), float(row["y"])))
    mpl.rcParams.update({"font.family":"serif", "font.serif":["Times New Roman","Liberation Serif","DejaVu Serif"],
                         "font.size":8.4, "axes.linewidth":.42, "pdf.fonttype":42})
    left, top, width, height = 120, 553, 345, 194
    fig = plt.figure(figsize=(width/72, height/72))

    def xy(x, y):
        return ((x-left)/width, 1-(y-top)/height)

    def axes(x1, y1, x2, y2, zorder=0):
        return fig.add_axes([*xy(x1,y2), (x2-x1)/width, (y2-y1)/height], zorder=zorder)

    def box(x1, y1, x2, y2, **style):
        fig.add_artist(Rectangle(xy(x1,y2), (x2-x1)/width, (y2-y1)/height,
                                 transform=fig.transFigure, **style))

    def stroke(x1, y1, x2, y2, lw=.56, color="black", ls="-", zorder=1):
        a, b = xy(x1,y1), xy(x2,y2)
        fig.add_artist(plt.Line2D([a[0],b[0]], [a[1],b[1]], color=color, lw=lw,
                                  ls=ls, transform=fig.transFigure, zorder=zorder,
                                  solid_capstyle="butt", dash_capstyle="butt"))

    def label(x, y, text, **style):
        fig.text(*xy(x,y), text, ha=style.pop("ha","center"), va="center", **style)

    def plot_data(ax, name, dot_size, line_width):
        ax.fill(*np.array(rows[name,"interval_polygon"]).T, color=BAND, alpha=.396,
                edgecolor="none", zorder=2)
        ax.scatter(*np.array(rows[name,"observed"]).T, s=dot_size**2, c=DOT,
                   linewidths=0, zorder=3)
        ax.plot(*np.array(rows[name,"trend"]).T, color=TEAL, lw=line_width,
                solid_capstyle="butt", zorder=4)

    base = axes(149.059,565.284,455.281,721.613)
    plot_data(base,"main",2.79,1.426)
    base.set(xlim=(0,450),ylim=(0,400000),xticks=np.arange(0,451,50),
             yticks=np.arange(0,400001,50000))
    base.set_yticklabels([f"{v:g}" for v in np.arange(0,4.01,.5)])
    base.grid(color=GRID, linewidth=.419, ls=(0,(1,3)))
    base.tick_params(direction="in", top=True, right=True, length=3.06, width=.42,
                     colors="#262626", pad=3.4)
    for spine in base.spines.values():
        spine.set_color("#262626")
    label(149.2,560.4,"×10⁵",ha="left",fontsize=8.4)
    label(127.9,643.5,"Report Number",rotation=90,fontweight="bold",fontsize=8.6)
    label(302.1,741.1,"Date",fontweight="bold",fontsize=8.3)

    # The source separately enlarges the early peak and the late tail.
    for rect in [(158.476,586.175,184.959,610.817),(291.867,698.162,308.343,715.119)]:
        box(*rect,facecolor="none",edgecolor="black",lw=.84,zorder=2)
    for line in [(184.959,586.145,209.542,576.050),(184.959,610.695,211.000,639.048),
                 (291.867,696.515,293.515,674.373),(308.343,697.679,360.791,674.861)]:
        stroke(*line,ls=(0,(4,3)))
    for name,rect,grids_x,grids_y,gs,dot,linewidth in [
        ("peak",(211.015,575.988,278.749,639.059),
         [222.690,240.762,258.845,276.917],[581.844,592.244,602.644,613.054,623.454,633.854],
         .20,1.34,.682),
        ("tail",(293.637,611.244,361.371,674.312),
         [315.299,344.925],[622.498,639.506,656.528,673.545],.298,1.98,1.015)]:
        x1,y1,x2,y2=rect
        for shift in np.linspace(.5,2.4,8):
            box(x1+shift,y1+shift,x2+shift,y2+shift,facecolor="black",alpha=.027,
                edgecolor="none",zorder=2)
        inset=axes(*rect,zorder=3)
        plot_data(inset,name,dot,linewidth)
        inset.set(xlim=(0,1),ylim=(0,1),xticks=[(x-x1)/(x2-x1) for x in grids_x],
                  yticks=[(y2-y)/(y2-y1) for y in grids_y])
        inset.grid(color=GRID,linewidth=gs,ls=(0,(1,3)))
        inset.tick_params(length=0,labelleft=False,labelbottom=False)
        for spine in inset.spines.values():
            spine.set_linewidth(1.25)
            spine.set_zorder(6)

    # Legend samples and text follow the original top-right ordering and placement.
    box(342.861,571.984,448.569,601.322,facecolor="white",edgecolor="#262626",lw=.42,zorder=4)
    box(345.383,574.324,370.603,580.878,facecolor=BAND,alpha=.396,edgecolor="none",zorder=5)
    fig.add_artist(plt.Line2D([xy(357.99,586.65)[0]],[xy(357.99,586.65)[1]],marker="o",
                              markersize=5.4,markeredgewidth=0,color=DOT,transform=fig.transFigure,zorder=5))
    stroke(345.383,595.711,370.604,595.711,lw=1.426,color=TEAL,zorder=5)
    for y,t in [(577.8,"75% prediction interval"),(586.9,"observe value"),(596.1,"λ(t)")]:
        label(372.65,y,t,ha="left",fontsize=7.5,zorder=6)
    box(383.643,636.434,427.578,656.807,facecolor="white",edgecolor="black",lw=.42,zorder=4)
    label(405.61,646.65,"Data of\n2023-03-01",fontsize=6.8,fontweight="bold",zorder=5)
    label(406.8,664.15,"[7654, 20154]",fontsize=6.7)
    label(404.2,676.25,"λ (419) = 13904",fontsize=6.7)
    stroke(382.667,669.860,428.51,669.860)
    stroke(428.43,669.860,434.78,706.79)
    stroke(434.78,706.58,434.78,728.06)
    for y in (713.655,718.901):
        stroke(433.07,y,436.45,y,lw=.84)
    for y,direction in [(713.6,-1),(718.84,1)]:
        points=[xy(434.78,y),xy(433.03,y+direction*3.4),xy(436.53,y+direction*3.4)]
        fig.add_artist(plt.Polygon(points, transform=fig.transFigure, facecolor="black",lw=0,zorder=4))
    fig.savefig(HERE / "redraw.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
