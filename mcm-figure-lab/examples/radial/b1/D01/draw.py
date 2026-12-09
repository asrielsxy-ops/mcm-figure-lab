"""Draw Figure 7 as three independently normalized one-ring compositions."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Wedge, Circle
from matplotlib.colors import to_rgb

HERE = Path(__file__).resolve().parent
CENTRES = {"CS": (206.5, 217.5), "EV": (743.5, 209.5), "EP": (1302, 213.5)}
RADIUS, INNER = 204.8, 122.4
LABEL_X = {"CS": [43, 133, 224, 311], "EV": [579, 676, 762, 857], "EP": [1119, 1229, 1323, 1415]}


def ink(fill):
    rgb = to_rgb(fill)
    linear = [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in rgb]
    luminance = sum(x*w for x, w in zip(linear, (.2126,.7152,.0722)))
    return "#182526" if luminance > .29 else "white"


def render(rows, enhanced):
    fig = plt.figure(figsize=(8.0,8.0*478/1518))
    ax = fig.add_axes([0,0,1,1])
    ax.set(xlim=(0,1518), ylim=(478,0), aspect="equal")
    ax.axis("off")
    for dim, (cx, cy) in CENTRES.items():
        group = [r for r in rows if r["dimension"] == dim]
        weights = [float(r["printed_percent"]) for r in group]
        assert len(group) == 4 and sum(weights) == 100
        best = max(weights)
        for j, (r, weight) in enumerate(zip(group,weights)):
            start, end = float(r["start_deg_clockwise_from_east"]), float(r["end_deg_clockwise_from_east"])
            fill = r["source_fill"]
            assert abs(end - start - 3.6*weight) < .56
            ax.add_patch(Wedge((cx,cy), RADIUS, start,end,width=RADIUS-INNER,fc=fill,ec="none"))
            middle = np.deg2rad((start + end)/2)
            x,y = cx+163*np.cos(middle),cy+163*np.sin(middle)
            label = (r["indicator"]+"\n"+f"{weight:g}%") if enhanced and weight==best else f"{weight:g}%"
            ax.text(x,y,label,ha="center",va="center",weight="bold",fontsize=9.2,
                    color=ink(fill) if enhanced else "white")
            lx = LABEL_X[dim][j]
            ly = {"CS":442,"EV":434,"EP":438}[dim]
            ax.add_patch(Circle((lx,ly),10,fc=fill,ec="none"))
            ax.text(lx+25,ly,r["indicator"],va="center",ha="left",
                    fontsize=9.9,weight="bold",color="#181818")
        ax.text(cx,cy+4,dim,ha="center",va="center",fontsize=24,
                weight="bold",color="#1b1b1b")
    target = HERE/("variant.pdf" if enhanced else "faithful.pdf")
    fig.savefig(target, metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        data=list(csv.DictReader(f))
    with plt.rc_context({"font.family":["Calibri","DejaVu Sans"],"pdf.fonttype":42}):
        render(data,False)
        render(data,True)
