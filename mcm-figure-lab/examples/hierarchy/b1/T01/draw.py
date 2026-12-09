"""Render the 2020 F culture-indicator example from its published global weights."""
import argparse
import csv
from decimal import Decimal
from math import cos, radians, sin
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Wedge


ROSE = "#BF585F"
INK = "#4D2830"
WRAPS = {"Historical buildings": "Historical\nbuildings", "Knowledge and practice": "Knowledge\nand practice",
         "Performing arts": "Performing\narts", "Custom activities": "Custom\nactivities",
         "Handicraft skills": "Handicraft\nskills", "Cultural space": "Cultural\nspace",
         "Oral language": "Oral\nlanguage", "Written language": "Written\nlanguage"}


def xy(radius, angle):
    angle = radians(angle)
    return radius*cos(angle), radius*sin(angle)


def save(fig, output, name):
    fig.savefig(output/(name+".png"), dpi=300, facecolor="white")
    fig.savefig(output/(name+".pdf"), facecolor="white")
    plt.close(fig)


def faithful(records, output):
    fig = plt.figure(figsize=(7.4, 3.72))
    wheel = fig.add_axes([0.01,0.025,0.51,0.95], aspect="equal")
    wheel.set(xlim=(-1.02,1.02), ylim=(-1.02,1.02))
    wheel.axis("off")
    # Sector widths trace the paper's categorical sketch. Only the list reports weights.
    boundaries = [180, 16] + [16-196*i/7 for i in range(1,8)]
    for row, start, end in zip(records, boundaries, boundaries[1:]):
        wedge = Wedge((0,0),1,end,start,width=.48,facecolor="white",edgecolor=ROSE,linewidth=1.1)
        wheel.add_patch(wedge)
        theta = (start+end)/2
        rotation = theta if -90 <= theta <= 90 else theta-180
        wheel.text(*xy(.76,theta), WRAPS[row["indicator"]], ha="center", va="center", rotation=rotation,
                   rotation_mode="anchor", linespacing=.98, fontsize=7.9, color=INK)
    for domain, start, end in [("Material culture",180,16),("Intangible culture",16,-180)]:
        wheel.add_patch(Wedge((0,0),.49,end,start,width=.145,facecolor="#F3D8D8",edgecolor=ROSE,linewidth=1))
        wheel.text(*xy(.415,(start+end)/2),domain,ha="center",va="center",fontsize=7.1,weight="bold",color=INK)
    wheel.add_patch(Circle((0,0),.32,facecolor="#D87577",edgecolor=ROSE))
    wheel.text(0,0,"Cultural\nvalues",ha="center",va="center",weight="bold",fontsize=13,color="white")
    listing = fig.add_axes([.545,.08,.44,.84])
    listing.set(xlim=(0,1),ylim=(-.5,7.5))
    listing.axis("off")
    for index,row in enumerate(sorted(records, key=lambda r:r["weight"])):
        y=7-index
        listing.add_patch(Rectangle((.77,y-.40),.23,.78,facecolor="#F7E9E9",edgecolor="none"))
        listing.plot([.02,.735],[y-.37,y-.37],color="#CE7679",lw=.95)
        listing.text(.725,y,row["indicator"],ha="right",va="center",color=INK,fontsize=9.55)
        listing.text(.885,y,f"{row['weight']}%",ha="center",va="center",color=INK,fontsize=12,weight="bold")
    save(fig,output,"faithful")


def improved(records, output):
    groups = {}
    for row in records:
        groups.setdefault(row["domain"],[]).append(row)
    colors = {"Material culture":"#E58B60","Intangible culture":"#9F354C"}
    leaf_colors = ["#FAC5AA","#F0B2B8","#E99EA7","#E58B98","#DD7A87","#D66E7C","#C45368","#A63A53"]
    fig = plt.figure(figsize=(5.92,3.65))
    ax = fig.add_axes([0,0,1,1],aspect="equal")
    ax.set(xlim=(-1.72,1.72),ylim=(-1.15,1.23))
    ax.axis("off")
    start = 90+1.8*float(sum(r["weight"] for r in groups["Material culture"]))
    color_index = 0
    for name, rows in groups.items():
        total = sum(r["weight"] for r in rows)
        group_end = start-3.6*float(total)
        ax.add_patch(Wedge((0,0),.70,group_end,start,width=.36,facecolor=colors[name],edgecolor="white",lw=1.05))
        group_text = ("Material\nculture" if name=="Material culture" else name)+f"\n{total}%"
        ax.text(*xy(.515,(start+group_end)/2),group_text,ha="center",va="center",linespacing=.98,fontsize=8.6,
                color="white" if name=="Intangible culture" else "#42241D",weight="bold")
        for row in rows:
            value = row["weight"]
            end = start-3.6*float(value)
            middle = (start+end)/2
            ax.add_patch(Wedge((0,0),1,end,start,width=.295,facecolor=leaf_colors[color_index],edgecolor="white",lw=1.05))
            ax.text(*xy(.855,middle),f"{value}%",ha="center",va="center",fontsize=10,weight="bold",
                    color="white" if color_index>=6 else INK)
            x,y=xy(1.005,middle)
            x1,y1=xy(1.065,middle)
            if abs(x)<.025:
                ax.plot([x,x1],[y,y1],color=INK,lw=.55)
                ax.text(x1,y1+.02,row["indicator"],ha="center",va="bottom",fontsize=9)
            else:
                side=1 if x>0 else -1
                x2=x1+.052*side
                ax.plot([x,x1,x2],[y,y1,y1],color=INK,lw=.55)
                ax.text(x2+.018*side,y1,WRAPS[row["indicator"]],ha="left" if side>0 else "right",
                        va="center",fontsize=9,linespacing=1)
            color_index+=1
            start=end
    ax.text(0,0,"Full\nassessment",ha="center",va="center",color=INK,fontsize=9)
    save(fig,output,"improved")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_directory",type=Path)
    parser.add_argument("outdir",type=Path)
    args=parser.parse_args()
    with (args.task_directory/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        records=list(csv.DictReader(f))
    for r in records:
        r["weight"]=Decimal(r["weight_of_full_assessment_percent"])
    if sum(r["weight"] for r in records)!=100 or len(records)!=8:
        raise ValueError("Eight global indicator weights totaling 100% are required.")
    args.outdir.mkdir(parents=True,exist_ok=True)
    with plt.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42,"text.color":INK}):
        faithful(records,args.outdir)
        improved(records,args.outdir)


if __name__=="__main__":
    main()
