"""Rebuild the six published species shares; keep the paper's rounded labels."""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Ellipse, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as DrawPath
import numpy as np


HERE = Path(__file__).resolve().parent
COLORS = ("#0073BD", "#D9541A", "#78AB30")
SIDE_STROKES = ("#0F5583", "#91411E", "#567F2D")
INK = "#18262A"
YEARS = (1, 20, 40, 60, 80, 100)
# Coordinates measured in the embedded image of the original.
BODIES = [(262,124,148,74,45), (767,121,148,74,46), (1285,128,154,77,47),
          (252,476,155,77,47), (765,475,151,76,46), (1290,468,155,78,46)]
LABELS = [[(7,138),(303,244),(261,40)], [(520,154),(822,234),(783,42)],
          [(1045,227),(1396,202),(1239,35)], [(20,581),(369,471),(156,381)],
          [(534,576),(879,478),(676,382)], [(1058,570),(1412,463),(1186,373)]]
PANEL_FRAMES = [(0,0,458,282),(513,4,458,282),(1028,2,533,284),
                (0,334,531,293),(531,336,507,290),(1038,337,531,291)]
FONT = next(k for k in ("Times New Roman","Liberation Serif","DejaVu Serif")
            if k in font_manager.get_font_names())


def arc(cx, cy, rx, ry, lo, hi):
    theta = np.radians(np.linspace(lo,hi,max(3,math.ceil((hi-lo)/2)+1)))
    return np.column_stack((cx+rx*np.cos(theta),cy-ry*np.sin(theta)))


def tree(ax,x,y,s):
    """A small independently drawn canopy, trunk and branches."""
    def pts(p): return [(x+s*a,y+s*b) for a,b in p]
    ax.add_patch(Polygon(pts([(-3,9),(0,4),(3,8),(4,20),(9,24),(0,22),(-7,24),(-2,19)]),
                         facecolor="#905221",edgecolor="#244B1C",lw=.30))
    centers=[(-12,-2,7),(-9,-8,6),(-5,-10,7),(1,-9,8),(7,-8,7),
             (11,-5,6),(14,-1,6),(9,3,7),(2,4,8),(-6,3,7)]
    for a,b,r in centers:
        ax.add_patch(Circle((x+s*a,y+s*b),r*s,facecolor="#91C66C",edgecolor="#238733",lw=.32))
    for a,b,r in centers:
        ax.add_patch(Circle((x+s*a,y+s*b),(r-.85)*s,facecolor="#91C66C",edgecolor="none"))
    for branches in [[(0,15),(0,6),(-7,0)],[(1,11),(6,5),(9,0)],
                     [(0,9),(-7,6),(-12,2)]]:
        xx,yy=zip(*pts(branches))
        ax.plot(xx,yy,color="#283F20",lw=.44)


def sprout(ax,x,y,s):
    ax.plot([x,x+s*2,x+s],[y+s*17,y,y-s*15],color="#78A735",lw=.55)
    for i,(dx,dy) in enumerate([(-9,4),(8,0),(-7,-7),(7,-11),(4,-17)]):
        ax.add_patch(Ellipse((x+s*dx,y+s*dy),s*(13 if i<3 else 10),s*4,
                             angle=(-15 if dx>0 else 8),facecolor="#95C75C",edgecolor="none"))


def grass(ax,x,y,s):
    for a,b in [(-12,-21),(-9,-27),(-15,-15),(10,-23),(14,-18),(8,-27),(4,-16)]:
        verts=[(x,y+s*10),(x+s*a*.54,y+s*(b*.87)),(x+s*a,y+s*b),
               (x+s*a*.45,y+s*(b*.46)),(x+s*.8,y+s*10)]
        ax.add_patch(PathPatch(DrawPath(verts,[1,3,3,3,3]),fc="#619B22",ec="#4D842D",lw=.15))
    for dx,dy in [(-9,-26),(7,-26),(10,-23)]:
        ax.add_patch(Ellipse((x+s*dx,y+s*dy),s*1.9,s*5.2,angle=dx*1.8,
                             facecolor="#D5DA57",edgecolor="none"))


def render(rows,flat,out):
    fig=plt.figure(figsize=(7.28,3.26),facecolor="white")
    ax=fig.add_axes([0,0,1,1],xlim=(0,1569),ylim=(703,0),aspect="equal")
    ax.axis("off")
    symbols = (tree,sprout,grass)
    for idx,(year,(cx,cy,rx,ry,depth),box) in enumerate(zip(YEARS,BODIES,PANEL_FRAMES)):
        raw=rows[year]
        if [r["species"] for r in raw]!=["Species1","Species2","Species3"]:
            raise ValueError("Expected three named species in paper order")
        values=[float(r["share_percent"]) for r in raw]
        assert abs(sum(values)-100)<=.011
        stops=127.5+np.r_[0,np.cumsum(values)/sum(values)]*360
        ax.add_patch(Rectangle(box[:2],box[2],box[3],facecolor="none",edgecolor="#C6C6C6",lw=.25))
        if flat:
            # Use equal-area circles of the same radius across all six years.
            rx=ry=96
            cy=140 if idx<3 else 471
        else:
            # Only the near half of an oblique cylinder is visible.
            for j,(lo,hi) in enumerate(zip(stops,stops[1:])):
                a=max(180,lo); b=min(360,hi)
                if a>=b: continue
                top=arc(cx,cy,rx,ry,a,b)
                ax.add_patch(Polygon(np.vstack((top,top[::-1]+[0,depth])),
                             fc=COLORS[j],ec=INK,lw=.36))
                for theta in np.arange(math.ceil(a/3.6)*3.6,b,3.6):
                    edge=arc(cx,cy,rx,ry,theta,theta)[0]
                    ax.plot([edge[0],edge[0]],[edge[1],edge[1]+depth],color=SIDE_STROKES[j],lw=.22)
        for j,(lo,hi) in enumerate(zip(stops,stops[1:])):
            outer=arc(cx,cy,rx,ry,lo,hi)
            ax.add_patch(Polygon(np.vstack(([cx,cy],outer)),fc=COLORS[j],ec=INK,lw=.36))
        for j,(lo,hi) in enumerate(zip(stops,stops[1:])):
            mid=math.radians((lo+hi)/2)
            sx=cx+.50*rx*math.cos(mid); sy=cy-.50*ry*math.sin(mid)
            symbols[j](ax,sx,sy,1.11 if flat else 1.4)
            if flat:
                side=math.cos(mid)
                lx=cx+1.17*rx*math.cos(mid);ly=cy-1.22*ry*math.sin(mid)
                align="left" if side>.35 else "right" if side<-.35 else "center"
                if align=="right" and lx<118: lx=118
                if align=="left" and lx>1425: lx=1425
                label=f'{raw[j]["species"]}\n{raw[j]["share_percent"]}%'
            else:
                lx,ly=LABELS[idx][j];align="left"
                label=f'{raw[j]["species"]}: {raw[j]["share_percent"]}%'
            ax.text(lx,ly,label,ha=align,va="center",fontsize=6.6 if flat else 6.8,linespacing=.94,
                    fontfamily=FONT,color="black")
        yr=f"{year}{'st' if year==1 else 'th'}"
        ax.text(cx,297 if idx<3 else 666,f"({chr(97+idx)}) In the {yr} year",
                ha="center",va="center",fontsize=12.6,fontfamily=FONT)
    fig.savefig(out,metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",type=Path,default=HERE)
    args=parser.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    rows=defaultdict(list)
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f): rows[int(row["year"])].append(row)
    with plt.rc_context({"pdf.fonttype":42}):
        render(rows,False,args.output_dir/"faithful.pdf")
        render(rows,True,args.output_dir/"variant.pdf")
