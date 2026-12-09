"""Reproduce the paper's integer labels and unpack the agricultural sector by state."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import colors, patches, transforms

SECTORS = ("Residential","Industrial","Agricultural")
COLORS = ("#FC987B","#FFD095","#6E79B8")

def save(fig, dest, name):
    fig.savefig(dest/(name+".pdf"))
    fig.savefig(dest/(name+".png"),dpi=320)
    plt.close(fig)

def draw_composition(rows, by_sector, agricultural, dest):
    """Link the agricultural sector to its own five-state distribution."""
    fig, ax = plt.subplots(figsize=(7.1, 3.06))
    fig.subplots_adjust(left=.015, right=.985, bottom=.015, top=.985)
    ax.set_aspect("equal")
    ax.axis("off")
    sector_center = (-1.32, 0)
    state_center = (1.32, 0)
    edge = dict(edgecolor="white", linewidth=.95)
    sectors, _ = ax.pie(by_sector, colors=COLORS, startangle=190, counterclock=False,
                        center=sector_center, radius=1, wedgeprops=edge)
    ink = "#211D29"

    def polar_point(wedge, fraction):
        a = np.deg2rad((wedge.theta1 + wedge.theta2) / 2)
        return np.asarray(wedge.center) + wedge.r * fraction * np.array([np.cos(a), np.sin(a)])

    def percentage(wedge, value, position, color=ink):
        ax.text(*polar_point(wedge, position), f"{value:.2f}%", color=color,
                ha="center", va="center", fontsize=9, fontweight="bold")

    def callout(wedge, text, endpoint, side):
        rim = polar_point(wedge, 1.0)
        elbow = polar_point(wedge, 1.09)
        sign = 1 if side == "right" else -1
        ax.plot([rim[0], elbow[0], endpoint[0] - sign*.04],
                [rim[1], elbow[1], endpoint[1]], lw=.65, color="#5F5765")
        ax.text(*endpoint, text, ha="left" if sign == 1 else "right", va="center",
                fontsize=8.6, color=ink, linespacing=1.12)

    # Leave the two smaller sector percentages inside. Names sit by the rim.
    percentage(sectors[0], by_sector[0], .67)
    percentage(sectors[1], by_sector[1], .72)
    for wedge, name, pos, side in [
        (sectors[0], SECTORS[0], (-2.37, .46), "left"),
        (sectors[1], SECTORS[1], (-1.98, 1.03), "left"),
    ]:
        callout(wedge, name, pos, side)
    ax.text(-1.19, -.33, f"Agricultural\n{by_sector[2]:.2f}%", ha="center", va="center",
            color="#100D18", fontweight="bold", fontsize=10, linespacing=1.22)

    # The source's purple denotes agricultural use. Vary that hue within it.
    order = np.argsort(-agricultural)
    shares = agricultural[order]
    names = [rows[i]["state"] for i in order]
    shades = ["#695389", "#9794C5", "#C3AAD2", "#A78DBB", "#E7DDEC"]
    states, _ = ax.pie(shares, colors=shades, startangle=10, counterclock=False,
                       center=state_center, radius=1, wedgeprops=edge)
    for i in range(3):
        ax.text(*polar_point(states[i], .57), f"{names[i]}\n{shares[i]:.2f}%",
                ha="center", va="center", color="white" if i == 0 else ink,
                fontsize=9, fontweight="bold", linespacing=1.16)
    percentage(states[3], shares[3], .72)
    callout(states[3], names[3], (2.34, .57), "right")
    callout(states[4], f"{names[4]}\n{shares[4]:.2f}%", (2.45, .13), "right")

    ax.annotate("", xy=(.28, 0), xytext=(-.32, 0),
                arrowprops=dict(arrowstyle="-|>", color=COLORS[2], lw=1.0, mutation_scale=9,
                                shrinkA=0, shrinkB=0))
    # Each key states which whole the adjacent pie normalises to.
    for x, label in [(sector_center[0], "100% = total water use"),
                     (state_center[0], "100% = agricultural water use")]:
        ax.text(x, -1.16, label, ha="center", va="center", color=ink, fontsize=9)
    ax.set_xlim(-3.04, 3.03)
    ax.set_ylim(-1.30, 1.15)
    save(fig, dest, "improved")

def main(taskdir, dest):
    with (taskdir/"data.csv").open(encoding="utf-8-sig",newline="") as stream:
        rows=list(csv.DictReader(stream))
    values=np.array([[float(r[s.lower()+"_tons_per_day"]) for s in SECTORS] for r in rows])
    by_sector=100*values.sum(axis=0)/values.sum()
    agricultural=100*values[:,2]/values[:,2].sum()
    assert np.isclose(by_sector.sum(),100) and np.isclose(agricultural.sum(),100)
    dest.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,"pdf.fonttype":42})
    # Figure 4 prints these three integers. The paper gives no rounding rule;
    # Table 2 gives 76.55% agricultural use, which rounds to 77% on its own.
    printed=(15,9,76)
    fig,ax=plt.subplots(figsize=(4.4,3.05))
    fig.subplots_adjust(left=.025,right=.975,bottom=.015,top=.995)
    ax.set_aspect("equal"); ax.axis("off")
    angle=90.
    slices=[]
    for idx in range(3):
        end=angle-3.6*by_sector[idx]
        slices.append((end,angle)); angle=end
    for y in np.linspace(-.16,0,65):
        for i,(lo,hi) in enumerate(slices):
            fac=.75 if y<0 else 1.
            fill=np.array(colors.to_rgb(COLORS[i]))*fac
            wedge=patches.Wedge((0,0),1.,lo,hi,facecolor=fill,edgecolor="white" if y==0 else fill,lw=.9 if y==0 else 0)
            wedge.set_transform(transforms.Affine2D().scale(1,.65).translate(0,y)+ax.transData)
            ax.add_patch(wedge)
    for i,(lo,hi) in enumerate(slices):
        a=np.deg2rad((lo+hi)/2)
        ax.text(.71*np.cos(a),.47*np.sin(a),f"{printed[i]}%",ha="center",va="center",color="#242437",weight="bold",fontsize=12)
    handles=[patches.Patch(facecolor=c,label=s) for c,s in zip(COLORS,SECTORS)]
    ax.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,1.01),frameon=False,ncols=3,
              handlelength=.8,columnspacing=.8,handletextpad=.24,fontsize=9.5)
    ax.set(xlim=(-1.06,1.06),ylim=(-.84,.94))
    save(fig,dest,"faithful")

    draw_composition(rows, by_sector, agricultural, dest)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("taskdir",type=Path);parser.add_argument("dest",type=Path)
    args=parser.parse_args();main(args.taskdir,args.dest)
