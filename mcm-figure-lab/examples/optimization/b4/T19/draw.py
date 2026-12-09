"""Draw both auction comparisons from the neighboring public data table."""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import PathPatch
from matplotlib.path import Path as VectorPath
from matplotlib.ticker import FuncFormatter
import numpy as np

HERE = Path(__file__).resolve().parent
with (HERE / "data.csv").open(encoding="utf-8-sig") as stream:
    records = list(csv.DictReader(stream))
states = list(dict.fromkeys(row["state"] for row in records))
scenarios = [0, 50, 70, 100]
values = {(r["state"], int(r["auction_percent"])): (float(r["flow_m3_s"]), float(r["value_ratio"])) for r in records}
assert len(states) == 5 and len(values) == 20
x = np.arange(len(states))
bar_colors = ["#7cb5ec", "#b7dcb1", "#a881bc", "#f7a35c"]
source_line_colors = ["#8085e9", "#f15c80", "#e4d354"]
markers = ["o", "D", "s"]


def rounded_bar(ax, center, height, fill):
    """Native vector corners with separate radii on the two data scales."""
    left, right = center - .058, center + .058
    rx, ry = .038, 3.4
    points = [(left+rx,0), (right-rx,0), (right,0), (right,ry),
              (right,height-ry), (right,height), (right-rx,height),
              (left+rx,height), (left,height), (left,height-ry),
              (left,ry), (left,0), (left+rx,0), (left+rx,0)]
    M, L, Q, Z = VectorPath.MOVETO, VectorPath.LINETO, VectorPath.CURVE3, VectorPath.CLOSEPOLY
    path = VectorPath(points, [M,L,Q,Q,L,Q,Q,L,Q,Q,L,Q,Q,Z])
    ax.add_patch(PathPatch(path, fc=fill, ec="none", zorder=2))


def draw(mode):
    faithful = mode == "faithful"
    fig, ax = plt.subplots(figsize=(160/25.4, (93 if faithful else 88)/25.4))
    fig.subplots_adjust(left=.12, right=.874, bottom=.12, top=.965 if faithful else .82)
    right = ax.twinx()
    ax.set(xlim=(-.50, 4.50), ylim=(0,300))
    ax.set_yticks(np.arange(0,301,60))
    right.set_ylim(.84,1.44)
    right.set_yticks(np.linspace(.84,1.44,6))
    right.yaxis.set_major_formatter(FuncFormatter(lambda v,pos: f"{v:g}"))
    ax.set_xticks(x, states)
    ax.tick_params(axis="x", length=0, pad=4)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#e4e4e4", lw=.65)
    for spine in right.spines.values():
        spine.set_visible(False)
    if faithful:
        ax.spines["right"].set_color(bar_colors[1])
        ax.spines["left"].set_color(bar_colors[0])
        for side in ("top","bottom"):
            ax.spines[side].set_color("#d8dce1")
        ax.tick_params(axis="y", colors=bar_colors[0], length=0)
        right.tick_params(axis="y", colors=bar_colors[1], length=0)
        ax.set_ylabel("Bar axis(m³/s)", color=bar_colors[0])
        right.set_ylabel("Rate axis", rotation=270, labelpad=11, color=bar_colors[1])
        for frame in (ax,right):
            frame.tick_params(labelsize=10.5)
            frame.yaxis.label.set_fontsize(10.5)
    else:
        ax.set_ylabel("Water allocation (m³/s)")
        right.set_ylabel("Value / control", rotation=270, labelpad=12)
        right.tick_params(axis="y",length=2.5)
        right.axhline(1, color="#484848", ls=(0,(3,3)), lw=.72, zorder=1)
        right.set_yticks(sorted([*np.linspace(.84,1.44,6),1.0]))
        for tick,location in zip(right.get_yticklabels(),right.get_yticks()):
            if location==1:
                tick.set_weight("bold")
        for spine in ax.spines.values():
            spine.set_color("#161616")
    for i, pct in enumerate(scenarios):
        centers = x+(i-1.5)*.152
        flows = [values[state,pct][0] for state in states]
        if faithful:
            for center, flow in zip(centers, flows):
                rounded_bar(ax,center,flow,bar_colors[i])
        else:
            ax.bar(centers, flows, width=.132, color=bar_colors[i], zorder=2)
    # In the revised palette each ratio line is a darker tone of its own bar.
    lines = source_line_colors if faithful else ["#31713f", "#794497", "#ba4f0d"]
    handles = []
    for pct, color, marker in zip(scenarios[1:],lines,markers):
        ratios = [values[state,pct][1] for state in states]
        line, = right.plot(x,ratios, lw=1.45 if faithful else 1.25, color=color,
                           marker=marker, markersize=5.6 if faithful else 4.0)
        handles.append(line)
    if faithful:
        # These point labels and the chart's non-monotonic state order appear in Figure 12.
        for i,j in [(0,50),(1,50),(2,50),(3,50),(4,50),(0,100),(4,100)]:
            right.annotate(f"{values[states[i],j][1]:.4f}", (x[i], values[states[i],j][1]),
                           xytext=(0,6), textcoords="offset points", ha="center",
                           va="bottom", weight="bold", fontsize=9.3)
        symbols = [Line2D([],[],color=c,marker="o",ms=6.5,lw=0) for c in bar_colors]
        labels = ["None for auction"]+[f"{p}% for auction" for p in scenarios[1:]]+[f"rate for {p}%" for p in scenarios[1:]]
        right.legend(symbols+handles,labels, loc="upper left", frameon=False,
                     prop={"size":9.4,"weight":"bold"}, labelspacing=.12, borderpad=.1, handlelength=1.4)
    else:
        from matplotlib.patches import Patch
        bars = [Patch(facecolor=c) for c in bar_colors]
        # Matplotlib fills each legend column downwards.
        blank = Line2D([],[],lw=0)
        legend_handles = [bars[0], blank, bars[1],handles[0],bars[2],handles[1],bars[3],handles[2]]
        labels = ["Control flow", "", "50% flow","50% value", "70% flow","70% value","100% flow","100% value"]
        fig.legend(legend_handles, labels, loc="upper center", bbox_to_anchor=(.50,.995),
                   ncols=4, frameon=False, fontsize=8, columnspacing=1.4, handlelength=1.6)
        winner = max(states, key=lambda s: values[s,100][1])
        px,py = states.index(winner),values[winner,100][1]
        right.annotate(f"{py:.4f}",(px,py),xytext=(6,4),textcoords="offset points",
                       color=lines[-1],weight="bold",va="bottom",fontsize=8)
    fig.savefig(HERE/f"{mode}.pdf", metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with plt.rc_context({"font.family":["Calibri","DejaVu Sans"],"font.size":9,
                         "pdf.fonttype":42,"axes.linewidth":.8,"xtick.color":"#222222"}):
        for version in ["faithful","variant"]:
            draw(version)
