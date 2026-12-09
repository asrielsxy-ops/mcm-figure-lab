"""Draw the six portfolio snapshots. All widths are percentages of total assets."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import Patch, Polygon, Rectangle
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent
PALETTE = ("#ED7E30", "#FFC100", "#70AD46")
METADATA = {"CreationDate": None, "ModDate": None}


def shade(color, factor):
    return tuple(channel*factor for channel in to_rgb(color))


def snapshots():
    with (HERE/"data.csv").open(encoding="utf-8-sig", newline="") as stream:
        return [(row["stage"], [float(row[key]) for key in
                 ("cash_pct_approx", "gold_pct_approx", "bitcoin_pct_approx")])
                for row in csv.DictReader(stream)]


def faithful(rows):
    fig = plt.figure(figsize=(160/25.4, 97.5/25.4))
    ax = fig.add_axes([.222, .155, .735, .729])
    ax.set(xlim=(-.8, 102), ylim=(-.55, 5.65))
    ax.axis("off")
    fig.add_artist(Rectangle((.001,.001), .998,.998, transform=fig.transFigure,
                             facecolor="none", edgecolor="#BBBBBB", lw=.55))
    fig.text(.5, .957, "weights of different assets at some special times",
             ha="center", va="center", family="DejaVu Sans Mono", color="#28529D",
             size=11.5, weight="bold")
    dx, dy, h = 1.37, .111, .40
    # The vertical grid lies on the back plane, the numerals on the front plane.
    for tick in range(0, 101, 10):
        ax.plot([tick-1.25, tick+2.30, tick+2.30], [-.63,-.36,5.62],
                color="#D3D3D3", lw=.65, zorder=0, clip_on=False)
        ax.text(tick-1.25, -.84, f"{tick}%", va="center", ha="center", size=6.2)
    for y, (stage, percentages) in enumerate(rows):
        ax.text(-3.1, y-.03, stage, family="Arial", stretch="condensed", size=7.4,
                va="center", ha="right", weight="bold", color="#24509B")
        left = 0
        # The source uses dark top faces, offset to the upper right.
        for width, color in zip(percentages, PALETTE):
            if width:
                ax.add_patch(Rectangle((left,y-h/2), width, h, lw=0, facecolor=color))
                ax.add_patch(Polygon([(left,y+h/2),(left+dx,y+h/2+dy),
                                      (left+width+dx,y+h/2+dy),(left+width,y+h/2)],
                                     closed=True, lw=0, facecolor=shade(color,.759)))
            left += width
        ax.add_patch(Polygon([(left,y-h/2),(left+dx,y-h/2+dy),(left+dx,y+h/2+dy),
                              (left,y+h/2)], closed=True, lw=0, facecolor="#4B7035"))
    fig.legend([Patch(facecolor=c) for c in PALETTE], ["Cash","Gold","Gitcoin"],
               loc="lower center", bbox_to_anchor=(.5,.005), ncol=3, frameon=False,
               fontsize=6.5, columnspacing=.9, handlelength=.7, handletextpad=.33)
    fig.savefig(HERE/"faithful.pdf", metadata=METADATA)
    plt.close(fig)


def variant(rows):
    fig = plt.figure(figsize=(160/25.4, 85/25.4))
    ax = fig.add_axes([.245,.175,.705,.755])
    ax.set(xlim=(0,102), ylim=(len(rows)-.48,-.55), yticks=range(len(rows)))
    ax.set_yticklabels([label.capitalize() for label, _ in rows])
    ax.set_xticks(range(0,101,20))
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.xaxis.grid(True, ls=(0,(2,3)), lw=.5, color="#B7B7B7")
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, pad=6, labelsize=7.1)
    ax.tick_params(axis="x", length=2.8, pad=3, labelsize=7.5)
    threshold_seen = False
    for y, (_, percentages) in enumerate(rows):
        left = 0.
        # Every front face uses the percentage scale. The shallow depth is fixed.
        dx, dy, half_height = 1.35, -.12, .25
        for width, color in zip(percentages, PALETTE):
            if width <= 0:
                continue
            right = left + width
            top = y - half_height
            ax.add_patch(Rectangle((left, top), width, 2*half_height,
                                   facecolor=color, edgecolor="none", zorder=3))
            ax.add_patch(Polygon([(left,top), (left+dx,top+dy),
                                  (right+dx,top+dy), (right,top)],
                                 facecolor=shade(color,.83), edgecolor="none", zorder=3))
            end_color = color
            left += width
        assert abs(left-100) < .01
        ax.add_patch(Polygon([(left,top), (left+dx,top+dy),
                              (left+dx,y+half_height+dy), (left,y+half_height)],
                             facecolor=shade(end_color,.72), edgecolor="none", zorder=3))
        bitcoin = percentages[-1]
        if (bitcoin >= 75 and not threshold_seen) or y == len(rows)-1:
            ax.text(100-bitcoin/2, y, f"{bitcoin:.1f}%", color="#15230F",
                    ha="center", va="center", fontsize=8, weight="bold")
            threshold_seen = True
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.legend([Patch(facecolor=c) for c in PALETTE], ["Cash","Gold","Bitcoin"],
               loc="lower center", bbox_to_anchor=(.58,.005), ncol=3, fontsize=7.6,
               frameon=False, handlelength=1.2, handletextpad=.4, columnspacing=1.8)
    fig.savefig(HERE/"variant.pdf", metadata=METADATA)
    plt.close(fig)


if __name__ == "__main__":
    with plt.rc_context({"pdf.fonttype": 42, "font.family":"Arial", "font.size":8}):
        snapshot_rows = snapshots()
        faithful(snapshot_rows)
        variant(snapshot_rows)
