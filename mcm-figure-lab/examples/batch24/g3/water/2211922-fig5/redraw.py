"""Rebuild a diagram from its measured nodes, arrow endpoints, and editable labels."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle

ROOT = Path(__file__).resolve().parent


def family(name):
    if name in font_manager.get_font_names():
        return name
    return "DejaVu Sans" if name in ("Arial", "Calibri") else "DejaVu Serif"


def arrow_polygon(item):
    x1, y1 = item["start"]
    x2, y2 = item["end"]
    length = math.hypot(x2-x1, y2-y1)
    ux, uy = (x2-x1)/length, (y2-y1)/length
    nx, ny = -uy, ux
    head = item["head_length"]
    half = item["shaft"] / 2
    wing = item["head_width"] / 2
    def point(along, across):
        return (x1 + ux*along + nx*across, y1 + uy*along + ny*across)
    return [point(0, -half), point(length-head, -half), point(length-head, -wing),
            (x2, y2), point(length-head, wing), point(length-head, half), point(0, half)]


def main():
    spec = json.loads((ROOT / "diagram.json").read_text(encoding="utf-8"))
    width, height = spec["width"], spec["height"]
    fig = plt.figure(figsize=(width / 72, height / 72), dpi=72)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(height, 0))
    ax.set_axis_off()
    for frame in spec["frames"]:
        x, y, w, h = frame["box"]
        sides = ((x,y,1,0,w),(x,y+h,1,0,w),(x,y,0,1,h),(x+w,y,0,1,h))
        for (sx,sy,dx,dy,distance), phase in zip(sides, frame["dash_phases"]):
            for pos in range(phase-44, int(distance)+1, 44):
                start, end = max(pos,-2), min(pos+32, distance+2)
                if end > start:
                    ax.plot([sx+dx*start,sx+dx*end], [sy+dy*start,sy+dy*end],
                            c="#" + frame["color"], lw=frame["width"], solid_capstyle="butt",zorder=0)
    for node in spec["nodes"]:
        x,y,w,h = node["box"]
        ink = "#" + node["stroke"] if node["stroke"] else "none"
        paint = dict(facecolor="#" + node["fill"], edgecolor=ink, lw=node["lw"])
        if node["radius"]:
            shape = FancyBboxPatch((x,y), w,h, boxstyle=f"round,pad=0,rounding_size={node['radius']}", **paint)
        else:
            shape = Rectangle((x,y),w,h,**paint)
        ax.add_patch(shape)
        lines = node["text"].splitlines()
        spacing = node["linegap"] or node["size"]
        for i, line in enumerate(lines):
            baseline = y+h/2+(i-(len(lines)-1)/2)*spacing+node["size"]*0.33
            ax.text(x+w/2,baseline,line,ha="center",va="baseline",fontsize=node["size"],
                    color="#" + node["ink"],family=family(node["font"]),
                    weight="bold" if node["bold"] else "normal")
    for edge in spec["edges"]:
        ax.add_patch(Polygon(arrow_polygon(edge), closed=True, lw=0, fc="#" + edge["color"]))
    for label in spec["math"]:
        for piece in label["pieces"]:
            t = piece["text"]
            ax.text(piece["x"],piece["y"],t,ha="left",va="baseline",fontsize=piece["size"],
                    family=family("Cambria"),style="italic" if t.isalpha() or "j" in t or "t" in t else "normal")
    fig.savefig(ROOT / "redraw.pdf",facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
