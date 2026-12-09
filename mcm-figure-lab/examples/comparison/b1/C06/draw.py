"""Recover the independent radial lengths in Fig. 14 from the five Table 11 probabilities."""
import csv
import math
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, Rectangle, Wedge

ROOT = Path(__file__).resolve().parent
CX, CY, INNER, SCALE = 397, 294, 119, 435
RAMP = LinearSegmentedColormap.from_list("source_gold",
        ["#957415", "#a17f1a", "#c19926", "#dbb02e", "#e3ba32"])


def point(radius, angle):
    theta = math.radians(angle)
    return CX+radius*math.cos(theta), CY+radius*math.sin(theta)


def draw_wedge(ax, angle, probability):
    # Overlapping nested bands avoid hairline gaps when a PDF is zoomed.
    for step in range(70, 0, -1):
        f = step/70
        radius = INNER + SCALE*probability*f
        ax.add_patch(Wedge((CX, CY), radius, angle-28, angle+28,
                           width=radius-INNER, facecolor=RAMP(f), linewidth=0))


def render(rows, enhanced):
    fig = plt.figure(figsize=(5.36, 4.69))
    ax = fig.add_axes([0,0,1,1])
    ax.set(xlim=(0,672), ylim=(0,588), aspect="equal")
    ax.axis("off")
    top_two = {r["noc"] for r in sorted(rows,key=lambda r:float(r["probability"]),reverse=True)[:2]}
    for row in rows:
        angle, p, noc = float(row["angle_ccw_deg"]), float(row["probability"]), row["noc"]
        draw_wedge(ax,angle,p)
        rotation = (angle+90)%180-90
        ax.text(*point(INNER+SCALE*p+29,angle), noc, ha="center", va="center",
                fontsize=11.4, rotation=rotation, color="#33302a")
        if enhanced:
            ax.text(*point(INNER+.68*SCALE*p,angle), f"{p:.3f}",
                    ha="center",va="center",color="#241c08",fontsize=11.3,
                    weight="bold" if noc in top_two else "normal")
    ax.add_patch(Circle((CX,CY), INNER-1, facecolor="white",edgecolor="#514c40",linewidth=.65))
    # Paired tick runs in the original measure radial extension outward from the inner ring.
    for sign in (-1,1):
        for v in (0,.1,.2,.3):
            y = CY+sign*(INNER+v*SCALE)
            ax.plot([101,110],[y,y],color="#58564d",lw=.65)
            ax.text(94,y, f"{v:.1f}", ha="right",va="center",fontsize=10.4)
    ax.text(37,415,"Predicted_Probability",rotation=90,ha="center",va="center",fontsize=12.2)
    ax.add_patch(Rectangle((283,279),227,28,fill=False,edgecolor="#cac6b8",linewidth=.4))
    for j in range(22):
        ax.add_patch(Rectangle((287,283+j*.96),43,1.04,facecolor=RAMP(j/21),linewidth=0))
    ax.text(336,294,"Predicted_Probability",ha="left",va="center",fontsize=10.6)
    fig.savefig(ROOT/("variant.pdf" if enhanced else "faithful.pdf"),
                metadata={"CreationDate":None, "ModDate":None})
    plt.close(fig)


def main():
    with (ROOT/"data.csv").open(encoding="utf-8-sig",newline="") as file:
        rows = list(csv.DictReader(file))
    values = [float(row["probability"]) for row in rows]
    assert values == [.290,.230,.220,.206,.201]
    assert math.isclose(values[0]-values[1],.060)
    with plt.rc_context({"font.family":"STIXGeneral", "pdf.fonttype":42}):
        for enhanced in (False,True):
            render(rows,enhanced)


if __name__ == "__main__":
    main()
