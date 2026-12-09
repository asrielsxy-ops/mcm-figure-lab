"""Rebuild the paired forest composition measures shown in Fig. 12, team 2203489."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Ellipse, Polygon, Rectangle


HERE=Path(__file__).resolve().parent
COLORS={"Coniferous forest":"#3074B5","Broadleaf forest":"#F98E98","Mixed forest":"#FED967"}
FONTS=font_manager.get_font_names()
SERIF=next(f for f in ("Times New Roman","Liberation Serif","DejaVu Serif") if f in FONTS)
SANS=next(f for f in ("Calibri","Carlito","DejaVu Sans") if f in FONTS)


def icon(ax,kind,x,y):
    if kind=="Broadleaf forest":
        ax.add_patch(Polygon([(x-1.1,y+6),(x-1.5,y+13),(x+1.5,y+13),(x+1,y+6)],
                             facecolor="#906133",edgecolor="none"))
        ax.add_patch(Polygon([(x,y-15),(x-5,y-6),(x-3,y-6),(x-8,y+2),(x-4,y+1),
                              (x-10,y+9),(x,y+6.5),(x+10,y+9),(x+4,y+1),(x+7,y+2),
                              (x+3,y-6),(x+5,y-6)],facecolor="#72B98A",edgecolor="#4E8F6F",lw=.43))
        ax.plot([x,x],[y-10,y+9],color="#548D68",lw=.40)
        return
    crown="#91CD55" if kind=="Coniferous forest" else "#00AE54"
    ax.add_patch(Rectangle((x-1.6,y-2),3.2,17 if kind=="Mixed forest" else 19,
                            facecolor="#C28B29",edgecolor="none"))
    lobes=[(-7,-4,6),(-3,-8,7),(2,-8,7),(7,-4,6),(5,-.5,5),(-1,-1,7)]
    for dx,dy,r in lobes:
        ax.add_patch(Circle((x+dx,y+dy),r,facecolor=crown,edgecolor="none"))
    if kind=="Coniferous forest":
        ax.plot([x-6,x,x+7],[y-4,y+2,y-5],color="#AB922C",lw=.6)
        ax.plot([x,x],[y-6,y+16],color="#AB922C",lw=.75)


def draw(rows, dark_small_labels, target):
    fig=plt.figure(figsize=(5.05,3.044),facecolor="white")
    ax=fig.add_axes((0,0,1,1),xlim=(0,687),ylim=(414,0),aspect="equal")
    ax.axis("off")
    left,right=113.5,641.5
    ax.add_patch(Rectangle((2,2),681,408.5,fc="white",ec="#C9C9C9",lw=.60))
    for pct in range(0,101,20):
        x=left+(right-left)*pct/100
        ax.plot([x,x],[24,322],color="#CDCDCD",lw=.75,zorder=1)
        ax.text(x,346,f"{pct}%",ha="center",va="center",family=SERIF,
                fontsize=9.3,color="#5C5C5C")
    for measure,y,total_y in [("Acreage",68,145),("Wood stock",218,296)]:
        group=[r for r in rows if r["measure"]==measure]
        if sum(float(r["share_percent"]) for r in group)!=100:
            raise ValueError(f"Incomplete within-measure denominator: {measure}")
        ax.text(98,y+30,measure,ha="right",va="center",family=SANS,fontsize=8.5,color="#5B5B5B")
        start=left
        for row in group:
            name=row["forest_type"]
            width=(right-left)*float(row["share_percent"])/100
            ax.add_patch(Rectangle((start,y),width,60,facecolor=COLORS[name],edgecolor="none",zorder=2))
            center=start+width/2
            # Original icons and their text form one horizontally centred label.
            first_patch=len(ax.patches)
            first_line=len(ax.lines)
            icon(ax,name,center-29 if width<130 else center-34,y+31)
            for part in ax.patches[first_patch:]:
                part.set_zorder(3)
            for line in ax.lines[first_line:]:
                line.set_zorder(4)
            tx=center
            ink="#33282C" if dark_small_labels and name!="Coniferous forest" else "white"
            ax.text(tx,y+31,f'{row["share_percent"]}%',ha="center",va="center",
                    family=SERIF,fontsize=10.2,color=ink,zorder=5)
            start+=width
        total=group[0]["total"]
        unit="million hectare" if measure=="Acreage" else "billion cubic meters"
        ax.text(128,total_y,f"Total number: {total} {unit}",ha="left",va="center",
                family=SERIF,fontsize=9.3,color="#151515")
    for x,name in zip((143,300,451),COLORS):
        ax.add_patch(Rectangle((x,381),9,9,fc=COLORS[name],ec="none"))
        ax.text(x+13,385,name,ha="left",va="center",family=SANS,fontsize=7.9,color="#686868")
    fig.savefig(target,metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output-dir",type=Path,default=HERE)
    args=parser.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    with plt.rc_context({"pdf.fonttype":42}):
        draw(rows,False,args.output_dir/"faithful.pdf")
        draw(rows,True,args.output_dir/"variant.pdf")
