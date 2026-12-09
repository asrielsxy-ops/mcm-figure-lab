"""Rebuild the source's four regional comparisons using native vector marks.

The CSV encodes legible estimates. For the two sparse panels, layout.json also
stores vector outlines of the visible fills and strokes, as the overdrawn parts
cannot be assigned reliable individual data values.
"""
import csv
import json
from pathlib import Path
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as VectorPath
from matplotlib.patches import PathPatch, Polygon, Circle, FancyBboxPatch
import numpy as np

HERE = Path(__file__).resolve().parent
mpl.rcParams.update({"pdf.fonttype": 42, "font.family": "sans-serif",
                     "font.sans-serif": ["Calibri", "Carlito", "DejaVu Sans"]})
GOLD, TURQ = "#f6cf71", "#66c5cc"
with (HERE / "data.csv").open(encoding="utf-8-sig", newline="") as f:
    DATA = list(csv.DictReader(f))
LAYOUT = json.loads((HERE / "layout.json").read_text(encoding="utf-8"))
REGIONS = ["Protected land", "Suburban community", "Rural community", "Urban community"]
# Axis boxes occupy the same page-area fractions as the four embedded PDF artworks.
SPLIT = 777 - 605.65
WIDTH, HEIGHT = 441, SPLIT + 226 - 57.8
BOXES = [(91.55-75,622.158-605.65,181.58,138.60),
         (321.6-75,623.208-605.65,172.79,136.10),
         (89.3-75,SPLIT+58.73-57.8,186.09,150.15),
         (305.75-75,SPLIT+56.93-57.8,204.50,153.73)]
DIRECTIONS = np.c_[np.sin(np.arange(9)*2*np.pi/9),-np.cos(np.arange(9)*2*np.pi/9)]

def draw_traced(ax, polygons, color, opacity=1):
    shapes = []
    for points in polygons:
        verts = np.asarray(points)
        codes = [VectorPath.MOVETO] + [VectorPath.LINETO]*(len(verts)-2) + [VectorPath.CLOSEPOLY]
        shapes.append(VectorPath(verts, codes))
    if shapes:
        path = VectorPath.make_compound_path(*shapes)
        ax.add_patch(PathPatch(path, facecolor=color, edgecolor="none", alpha=opacity, zorder=4))

def draw_panel(fig, panel, variant):
    style = LAYOUT[panel]
    left, top, w, h = BOXES[panel]
    px, py = style["size"]
    scale = w / px
    ax = fig.add_axes([left/WIDTH,1-(top+h)/HEIGHT,w/WIDTH,h/HEIGHT])
    ax.set(xlim=(0,px), ylim=(py,0), aspect="auto")
    ax.set_axis_off()
    center = np.asarray(style["center"])
    step, inc = style["step"], style["increment"]
    data = [r for r in DATA if r["region"] == REGIONS[panel]]
    ticks = range(5 if panel==3 else 4)
    for direction in DIRECTIONS:
        end = center + style["spoke_radius"] * direction
        ax.plot([center[0],end[0]], [center[1],end[1]], c="#cccccc", lw=2.5*scale,
                solid_capstyle="butt", zorder=1)
    for j in list(ticks)[1:]:
        ax.add_patch(Circle(center, j*step, fill=False, lw=2.6*scale,
                            ls=(0,(2.0,1.9)), edgecolor="#cccccc", zorder=1))
    for i, (row, bbox) in enumerate(zip(data,style["labels"])):
        x0,y0,x1,y1 = bbox
        lab = "electricity" if panel==3 and i==8 else row["indicator"]
        # The source uses an opaque white strip behind the direction labels.
        ax.text((x0+x1)/2, (y0+y1)/2, lab, ha="center", va="center",
                fontsize=(22 if panel==3 else 19.7)*scale,
                bbox=dict(facecolor="white",edgecolor="none",pad=0),
                zorder=2, clip_on=False)
    def tick_numbers(layer, white):
        for j in ticks:
            lab = f"{j*inc:.2f}".rstrip("0").rstrip(".") if j else "0"
            ax.text(center[0],center[1]-j*step,lab, ha="center", va="center",
                    fontsize=(23.2 if panel==3 else 23)*scale,
                    bbox=dict(facecolor="white",edgecolor="none",pad=.15 if white else 0),
                    zorder=layer)
    if not variant:
        tick_numbers(3, False)
    if "trace" in style:
        paths=style["trace"]
        draw_traced(ax,paths["expected_fill"],TURQ,.2)
        draw_traced(ax,paths["average_fill"],GOLD,.2)
        # Turquoise is visible through the average-series overlay.
        draw_traced(ax,paths["visible_expected_edge"],"#83c7ba")
        draw_traced(ax,paths["visible_average_edge"],GOLD)
    else:
        for column,color in [("expected_approx",TURQ),("average_approx",GOLD)]:
            radii = np.asarray([float(r[column]) for r in data]) * step/inc
            vertex = center+DIRECTIONS*radii[:,None]
            ax.add_patch(Polygon(vertex,closed=True,edgecolor="none",facecolor=color,alpha=.2,zorder=4))
            ax.add_patch(Polygon(vertex,closed=True,edgecolor=color,facecolor="none",
                                 lw=5*scale,joinstyle="miter",zorder=4))
    if variant:
        tick_numbers(5, True)

def draw(version):
    fig = plt.figure(figsize=(WIDTH/72, HEIGHT/72), facecolor="white")
    page = fig.add_axes([0,0,1,1])
    page.set(xlim=(0, WIDTH), ylim=(HEIGHT,0))
    page.set_axis_off()
    # Original single legend above the two rows.
    for x,label,color in [(3.8,"Expected value",TURQ),(63.2,"Average value",GOLD)]:
        page.add_patch(FancyBboxPatch((x,4.0),5.6,7.5,boxstyle="round,pad=0,rounding_size=1.3",
                                     ec="none",fc=color))
        page.text(x+7.2,7.9,label,fontsize=8,va="center")
    for i, region in enumerate(REGIONS):
        draw_panel(fig,i,version=="variant")
        x = [108.4,332.8,108.4,333.6][i]
        y = 163.65 if i < 2 else SPLIT+218.9-57.8
        page.text(x,y,region,va="center",ha="center",fontsize=10.7,fontfamily="serif",
                  fontname="Times New Roman" if "Times New Roman" in
                  mpl.font_manager.get_font_names() else "DejaVu Serif",fontweight="bold")
    fig.savefig(HERE/(version+".pdf"),facecolor="white")
    plt.close(fig)

if __name__ == "__main__":
    for name in ("faithful", "variant"):
        draw(name)
