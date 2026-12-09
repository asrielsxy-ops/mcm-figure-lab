"""Rebuild Figure 9 of MCM team 2218897 with the printed radial ticks.

By default, all three profiles, return points, ring radii and tick numbers
come from the original drawing. --scale table instead uses Table 5 scores and
consistent scales for analysis. Optional score labels use table mode.
"""
import argparse
import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Polygon


HERE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 452, 136
RADIUS, CENTER_Y = 44.928, 74
AXIS_LINE, PROFILE_LINE = .32, .80
AXIS_GRAY = (0.68992, 0.69004, 0.68991)
def installed_font(families):
    installed = font_manager.get_font_names()
    return next(family for family in families if family in installed)


FONTS = installed_font(("Times New Roman", "Liberation Serif", "DejaVu Serif"))
PANEL_FONTS = installed_font(("Palatino Linotype", "TeX Gyre Pagella", FONTS))
SERIES = {
    "People": {"center": 72, "color": (1, 0, 0), "floor": 60, "ticks": [60,70,80,90,100]},
    "Technology": {"center": 216.523, "color": (0,.5,0), "floor": 30, "ticks": [30,50,70,90,100]},
    "Process": {"center": 361.047, "color": (0,0,1), "floor": 30, "ticks": [30,50,70,90,100]},
}
# Values are positioned relative to their own vertices, in native PDF points.
# Offsets leave the projected vertex, line and radial scale visible.
VALUE_OFFSETS = {
    "People": [(-10.9, .6), (2, -8.1), (11, 4.5), (0, 5.8), (-7.5, 6.5), (-11.5,-5.0)],
    "Technology": [(0,-6.1), (-.8,5.8), (-1.4,-6.2), (4.2,-5.9), (3.3,-5.7)],
    "Process": [(0,-6.4), (8.6,-7.2), (.2,-6.4), (3,-6.5), (-11.5,-5.5)],
}


def load_data(path):
    groups = {name: [] for name in SERIES}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            groups[row["dimension"]].append(row)
    for name, rows in groups.items():
        rows.sort(key=lambda row: int(row["indicator_order"]))
        expected = len(VALUE_OFFSETS[name])
        if [int(row["indicator_order"]) for row in rows] != list(range(1, expected+1)):
            raise ValueError(f"Missing or repeated indicator in {name}")
        if any(not SERIES[name]["floor"] <= float(row["maturity_score"]) <= 100 for row in rows):
            raise ValueError(f"Score outside the source panel's scale in {name}")
    return groups


def polar_point(cx, angle, radius):
    return cx + radius*math.cos(angle), CENTER_Y + radius*math.sin(angle)


def panel_id(ax, index, cx):
    # Draw the subscript as native PDF text. The original uses a Palatino face.
    common = {"family":PANEL_FONTS, "color":"black", "va":"baseline"}
    ax.text(cx-.5, 6, f"({chr(97+index)})", ha="right", fontsize=9.96, **common)
    ax.text(cx+2.3, 6, "V", ha="left", fontsize=9.96, style="italic", **common)
    ax.text(cx+8.8, 4.25, str(index+1), ha="left", fontsize=7.57, **common)


def put_axis_name(ax,cx,angle,label):
    # Keep long italic names outside the circle near their original spoke.
    label = {"Education level":"Education\nlevel", "Number of products":"Number of\nproducts",
             "Data masking level":"Data masking\nlevel"}.get(label,label)
    direction=round(math.degrees(angle)) % 360
    if direction in (0,180):
        side=1 if direction==0 else -1
        x,y=cx+side*(RADIUS+2.3),CENTER_Y
        ha,va=("left" if side==1 else "right"),"center"
    elif direction in (60,120,240,300):
        dx,dy=math.cos(angle),math.sin(angle)
        x,y=cx+dx*(RADIUS+7.8),CENTER_Y+(46 if dy>0 else -46)
        ha,va="center",("bottom" if dy>0 else "top")
    elif direction in (72,288):
        dy=math.sin(angle)
        x,y=cx+15,CENTER_Y+(46.5 if dy>0 else -46)
        ha,va="center",("bottom" if dy>0 else "top")
    else:
        dy=math.sin(angle)
        x,y=cx-31.5,CENTER_Y+(34.7 if dy>0 else -34.7)
        ha,va="right",("bottom" if dy>0 else "top")
    ax.text(x,y,label,ha=ha,va=va,fontstyle="italic",fontsize=6.4,
            family=FONTS,linespacing=0.95,color="black")


def render_panel(ax, index, name, rows, labels, printed):
    panel = SERIES[name]
    cx, floor, ink = panel["center"], panel["floor"], panel["color"]
    angles = [2*math.pi*((i+1) % len(rows))/len(rows) for i in range(len(rows))]
    def radius(score):
        return RADIUS*(score-floor)/(100-floor)
    scores = [float(row["maturity_score"]) for row in rows]
    if printed is None:
        points = [polar_point(cx,phi,radius(score)) for phi,score in zip(angles,scores)]
        path = [*points,points[0]]
        rings = [(radius(tick),tick) for tick in panel["ticks"]]
    else:
        original = printed[name]
        points = [(cx+x,CENTER_Y+y) for x,y in original["vertices"]]
        end_x,end_y = original["last_point"]
        path = [*points,(cx+end_x,CENTER_Y+end_y)]
        rings = [(r["radius_pt"],r["printed"]) for r in original["rings"]]
    ax.add_patch(Polygon(path,closed=True,facecolor=ink,edgecolor="none",alpha=.35,zorder=1))
    for phi,row in zip(angles,rows):
        x,y=polar_point(cx,phi,RADIUS)
        ax.plot((cx,x),(CENTER_Y,y),color=AXIS_GRAY,linewidth=AXIS_LINE,zorder=2)
        put_axis_name(ax,cx,phi,row["indicator"])
    for ring_radius,tick in rings[1:]:
        ax.add_patch(Circle((cx,CENTER_Y),ring_radius,fill=False,
                            edgecolor="black" if tick==100 else AXIS_GRAY,
                            linewidth=AXIS_LINE,zorder=2))
    # For the source's third panel, the final marker is 1.437 pt beyond the
    # initial one. The fill closes; the actual colored edge stops at that mark.
    ax.plot(*zip(*path),color=ink,linewidth=PROFILE_LINE,solid_joinstyle="round",zorder=3)
    for x,y in path:
        ax.add_patch(Circle((x,y),1.2,facecolor=ink,edgecolor=ink,linewidth=.4,zorder=4))
    for ring_radius,tick in rings:
        x,y=polar_point(cx,math.pi/8,ring_radius)
        # The two outer ticks in (b) and (c) are very close. A small outward
        # shift leaves a visible gap between 90 and 100 at manuscript width.
        outer_shift=2.0 if tick==100 and floor==30 else 0
        ax.text(x+outer_shift,y+1.37,str(tick),ha="left",va="baseline",fontsize=6.4,
                family=FONTS,fontstyle="italic",color="black",zorder=5)
    for (x,y),(dx,dy),row,score in zip(points,VALUE_OFFSETS[name],rows,scores):
        if labels=="all" or (labels=="key" and score==min(scores)):
            ax.text(x+dx,y+dy,row["maturity_score"],ha="center",va="center",fontsize=5.7,
                    family=FONTS,color="#151515",zorder=6,
                    bbox={"boxstyle":"square,pad=.035","facecolor":"white",
                          "alpha":.61,"edgecolor":"none"})
    panel_id(ax,index,cx)


def build_figure(data, labels, printed):
    fig=plt.figure(figsize=(WIDTH/72,HEIGHT/72),facecolor="white")
    ax=fig.add_axes((0,0,1,1),xlim=(0,WIDTH),ylim=(0,HEIGHT),aspect="equal")
    ax.set_axis_off()
    for index,(name,rows) in enumerate(data.items()):
        render_panel(ax,index,name,rows,labels,printed)
    return fig


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data",type=Path,help="Use a table with the same indicator definitions.")
    cli.add_argument("--scale",choices=("source","table"),
                     help="Printed Figure 9 or a quantitative rendering from Table 5.")
    cli.add_argument("--labels",choices=("all","key","none"),default="none",
                     help="Vertex values; the source and default use radial ticks only.")
    cli.add_argument("--output-dir",type=Path,default=HERE)
    args=cli.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    scale=args.scale or ("table" if args.labels!="none" or args.data else "source")
    if scale=="source" and (args.labels!="none" or args.data):
        cli.error("Source mode reproduces the original drawing; use table mode for other data or vertex labels.")
    printed=None
    if scale=="source":
        printed=json.loads((HERE/"printed_geometry.json").read_text(encoding="utf-8"))["panels"]
    stem="table-ticks" if scale=="table" and args.labels=="none" else args.labels
    with plt.rc_context({"pdf.fonttype":42,"ps.fonttype":42}):
        figure=build_figure(load_data(args.data or HERE/"data.csv"),args.labels,printed)
        figure.savefig(args.output_dir/(stem+".pdf"),
                       metadata={"CreationDate":None,"ModDate":None})
        figure.savefig(args.output_dir/(stem+".png"),dpi=320)
        plt.close(figure)


if __name__=="__main__":
    main()
