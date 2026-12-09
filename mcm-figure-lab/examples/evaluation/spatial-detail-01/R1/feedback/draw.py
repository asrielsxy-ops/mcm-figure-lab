"""Quarterly indicators as three categorical depth layers sharing a zero plane."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import to_rgb
from mpl_toolkits.mplot3d import proj3d

SERIES = (
    ("accommodation_revenue_billion", "Accommodation revenue\n(billion)", "#50AC39"),
    ("overnight_tourists_million", "Overnight tourists\n(million)", "#E34A69"),
    ("tourism_revenue_billion", "Tourism revenue\n(billion)", "#008CA6"),
)


def draw(input_dir, output):
    with (input_dir / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    periods = [r["quarter"].split("-") for r in rows]
    years = list(dict.fromkeys(year for year, _ in periods))
    mm = 1/25.4
    fig = plt.figure(figsize=(160*mm, 98*mm))
    ax = fig.add_axes([-.015, -.155, 1.015, 1.23], projection="3d", computed_zorder=False)
    ax.set_proj_type("ortho")
    ax.view_init(elev=28, azim=-78)
    ax.set_xlim(-.65, len(rows)-.32)
    ax.set_ylim(-.5, 2.54)
    ax.set_zlim(0, 630)
    ax.set_box_aspect((3.18, 1.08, 1.10), zoom=1.12)
    ax.set_axis_off()

    def projected(x, y, z):
        xp, yp, _ = proj3d.proj_transform(x, y, z, ax.get_proj())
        return xp, yp

    def caption(x, y, z, label, offset=(0, 0), **style):
        return ax.annotate(label, xy=projected(x, y, z), xycoords=ax.transData,
                           xytext=offset, textcoords="offset points", annotation_clip=False,
                           va=style.pop("va", "center"), ha=style.pop("ha", "center"), **style)

    edge_left, edge_right = -.57, len(rows)-.42
    front, back = -.36, 2.33
    for z in range(0, 601, 100):
        ax.plot([edge_left, edge_right], [back, back], [z, z], color="#D0D5D5",
                lw=.52, zorder=0)
        ax.plot([edge_left, edge_left], [front, back], [z, z], color="#D7DBDB",
                lw=.48, zorder=0)
        caption(edge_left, front, z, str(z), (-3, 0), ha="right", fontsize=6.7)
    ax.plot([edge_left]*2, [front]*2, [0,600], color="black", lw=.72, zorder=1)
    ax.plot([edge_left, edge_right], [front,front], [0,0], color="black", lw=.72, zorder=1)
    ax.plot([edge_right]*2, [front,back], [0,0], color="black", lw=.68, zorder=1)

    for year in years:
        indices = [i for i,(y,q) in enumerate(periods) if y==year]
        if indices[0]:
            x = indices[0]-.5
            ax.plot([x,x],[front,back],[0,0], color="#929C9F", lw=.65, zorder=0)
        centre = (indices[0]+indices[-1])/2
        caption(centre, front, 0, year, (0,-18), fontsize=7.7, va="top")
    for idx, (_, quarter) in enumerate(periods):
        ax.plot([idx,idx],[front-.06,front],[0,0], color="black", lw=.5, zorder=1)
        caption(idx,front,0,quarter,(0,-4),fontsize=6.0,va="top")

    # Draw the furthest (and tallest) series first. A shorter foreground row
    # leaves the tops of both rear rows visible for within-quarter comparisons.
    for depth in reversed(range(len(SERIES))):
        key, _, color = SERIES[depth]
        base = to_rgb(color)
        light = [c + .22 * (1-c) for c in base]
        side = [c * .8 for c in base]
        faces = [side, light, base, side, side, side]
        for i in range(len(rows)):
            ax.bar3d(i-.29, depth-.175, 0, .58, .35, float(rows[i][key]), color=faces,
                     edgecolor=side, linewidth=.14, shade=False, zorder=4-depth)

    for artist in [*ax.lines, *ax.collections]:
        artist.set_clip_on(False)

    selected = {0: [16,18], 1: [0,2,16,18], 2: [16,18]}
    for depth, indices in selected.items():
        for i in indices:
            value=float(rows[i][SERIES[depth][0]])
            caption(i, depth, value, f"{value:g}", (0,4), va="bottom", fontsize=6.6,
                    zorder=12, bbox=dict(boxstyle="round,pad=.12",facecolor="white",
                                         edgecolor="none",alpha=.92))
    handles=[Patch(facecolor=color,edgecolor="none",label=label) for _,label,color in SERIES]
    fig.legend(handles=handles,loc="upper center",bbox_to_anchor=(.52,.98),
               ncol=3,frameon=False,fontsize=7.5,handlelength=1.15,
               columnspacing=1.75,handletextpad=.46,borderaxespad=0)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output,metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    with plt.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42}):
        draw(args.input,args.output)
