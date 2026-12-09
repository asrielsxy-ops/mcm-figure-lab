"""Compare the three wind scenarios while preserving the source's compass geometry."""
import csv
from pathlib import Path
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge


ROOT = Path(__file__).resolve().parent
DIRECTIONS = ["north","northeast","east","southeast","south","southwest","west","northwest"]
RINGS = ["inner","middle","outer"]
CENTER = (318,265)
BOUNDS = [40,100,163,223]
RADII = [70,130,192]
# Coordinates are in a native-aspect chart design space; y grows downward here.
DIRECTION_LABELS = [
    (318,24), (530,94), (575,265), (540,432),
    (319,503), (103,431), (54,266), (101,91),
]


def read_values():
    with (ROOT/"data.csv").open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    data = {(r["direction"],r["ring"]):(int(r["time_s"]),r["source_fill"]) for r in rows}
    assert len(rows) == len(data) == 25
    outer = {d:data[d,"outer"][0] for d in DIRECTIONS}
    assert max(outer,key=outer.get) == "north" and min(outer,key=outer.get) == "southeast"
    assert max(outer.values()) - min(outer.values()) == 974
    return data


def render(data, *, short_legend):
    with plt.rc_context({
        "font.family":"sans-serif", "font.sans-serif":["Calibri Light","Calibri","DejaVu Sans"],
        "pdf.fonttype":42, "figure.facecolor":"white", "axes.facecolor":"white",
        "text.color":"#18191a"
    }):
        fig = plt.figure(figsize=(8.34,5.27))
        ax = fig.add_axes([0,0,1,1], aspect="equal")
        ax.set(xlim=(0,834), ylim=(0,527))
        ax.set_axis_off()
        cx,cy = CENTER[0],527-CENTER[1]
        for i,(direction,label_xy) in enumerate(zip(DIRECTIONS,DIRECTION_LABELS)):
            angle = 90-i*45
            for j,(ring,rad) in enumerate(zip(RINGS,RADII)):
                seconds,shade = data[direction,ring]
                ax.add_patch(Wedge((cx,cy), BOUNDS[j+1], angle-22.5, angle+22.5,
                                   width=BOUNDS[j+1]-BOUNDS[j], facecolor=shade,
                                   edgecolor="white", linewidth=.78))
                x = cx + rad*math.cos(math.radians(angle))
                y = cy + rad*math.sin(math.radians(angle))
                strong = short_legend and ring == "outer" and direction in {"north","southeast"}
                # The regular Calibri face has a bold variant; Calibri Light has none.
                props = {"fontfamily":["Calibri","DejaVu Sans"],"fontweight":"bold"} if strong else {}
                ax.text(x,y,str(seconds), ha="center",va="center",fontsize=13.7, **props)
            ax.text(label_xy[0],527-label_xy[1],direction, ha="center",va="center",fontsize=21.5)
        sec,shade = data["none","center"]
        ax.add_patch(Circle((cx,cy),BOUNDS[0], facecolor=shade,edgecolor="white",linewidth=.8))
        ax.text(cx,cy,str(sec),ha="center",va="center",fontsize=13.7)

        if short_legend:
            # The text confirms the set of input speeds; it does not uniquely map them to rings.
            entries = [(93,"Centre: no wind"), (184,"Wind trials:\n1, 2, 3 m/s"), (289,"Finish time (s)")]
        else:
            # Preserve the author’s three identical printed labels in the faithful version.
            entries = [(74,"center of circle:\nno wind"),(155,"inner circle: speed\nof wind is 1m/s"),
                       (239,"middle circle: speed\nof wind is 1m/s"),(320,"outer circle: speed\nof wind is 1m/s"),
                       (412,"unit of numbers:\nsecond")]
        for y,label in entries:
            ax.add_patch(Circle((628,527-y),7.0,facecolor="#425f93",edgecolor="none"))
            ax.text(645,527-y+10,label,ha="left",va="top",fontsize=14.1,linespacing=1.13)
        fig.savefig(ROOT/("variant.pdf" if short_legend else "faithful.pdf"),
                    metadata={"CreationDate":None,"ModDate":None})
        plt.close(fig)


if __name__ == "__main__":
    values = read_values()
    render(values, short_legend=False)
    render(values, short_legend=True)
