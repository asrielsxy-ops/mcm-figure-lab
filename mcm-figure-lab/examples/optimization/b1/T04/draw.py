"""Reconstruct the 24 published management-plan scores in Figure 6.2 of team 2220714."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import colormaps
from matplotlib.colors import Normalize
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
W, H = 600, 619
LEFT, RIGHT, TOP, BOTTOM = 74.15, 455.3, 9.25, 582.25
P = 100 / 25.4 * 72 / W


def draw(rows, variant):
    data = {(int(row["cutting_percent"]), int(row["rotation_years"])): row["evaluation_score"]
            for row in rows}
    rates, years = range(0,101,20), (5,10,15,20)
    assert len(data) == len(rows) == 24
    values = [float(v) for v in data.values()]
    norm = Normalize(min(values), max(values))
    color = colormaps["YlGn"]
    dx, dy = (RIGHT-LEFT)/4, (BOTTOM-TOP)/6
    with plt.rc_context({"font.family":"DejaVu Sans", "pdf.fonttype":42}):
        fig = plt.figure(figsize=(100/25.4,100/25.4*H/W))
        ax = fig.add_axes([0,0,1,1], xlim=(0,W), ylim=(H,0))
        ax.axis("off")
        for i, rate in enumerate(rates):
            for j, year in enumerate(years):
                label = data[rate,year]
                score = float(label)
                x,y = LEFT+j*dx, TOP+i*dy
                ax.add_patch(Rectangle((x,y), dx+.35, dy+.35, fc=color(norm(score)), ec="none"))
                winner = score == max(values)
                ink = "white" if winner or (variant and score>=70) else "black"
                ax.text(x+dx/2, y+dy/2, label, ha="center", va="center",
                        fontsize=19.0*P, color=ink, weight="bold" if variant and winner else "normal")
        for j,year in enumerate(years):
            x = LEFT+(j+.5)*dx
            ax.plot([x,x],[BOTTOM,BOTTOM+3.3], color="black", lw=.85*P)
            ax.text(x, 600, f"{year} years", ha="center", va="center", fontsize=19*P)
        for i,rate in enumerate(rates):
            y=TOP+(i+.5)*dy
            ax.plot([LEFT-3.5,LEFT],[y,y],color="black",lw=.85*P)
            ax.text(LEFT-9,y,f"{rate}%",ha="right",va="center",fontsize=19*P)
        # The original uses this sequential scale between the lowest and highest scores.
        # Render the colour key as filled vectors to keep even narrow-band exports editable.
        left, right = 514.1, 542.35
        h = (BOTTOM-TOP)/256
        for i in range(256):
            ax.add_patch(Rectangle((left,TOP+i*h),right-left,min(h+1.5,BOTTOM-TOP-i*h),
                                   fc=color(255-i),ec="none"))
        for v in range(10,91,10):
            y=BOTTOM-norm(v)*(BOTTOM-TOP)
            ax.plot([right,right+3.5],[y,y],color="black",lw=.8*P)
            ax.text(right+7,y,str(v),ha="left",va="center",fontsize=10*P)
        for a,b in ((LEFT,RIGHT),(left,right)):
            ax.add_patch(Rectangle((a,TOP),b-a,BOTTOM-TOP,fc="none",ec="black",lw=1.0*P))
        fig.savefig(HERE/("variant.pdf" if variant else "faithful.pdf"),
                    metadata={"CreationDate":None, "ModDate":None})
        plt.close(fig)


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf8",newline="") as src:
        rows=list(csv.DictReader(src))
    for variant in (False,True):
        draw(rows,variant)
