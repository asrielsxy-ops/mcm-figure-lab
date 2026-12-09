"""Rebuild the two concentric circles and their original callouts as vectors."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Wedge
from matplotlib.textpath import TextPath


HERE = Path(__file__).resolve().parent
CANVAS = (1170, 788)  # source-image pixels, x right, y down
CENTER = (609.7, 417.3)
INNER_RADIUS, OUTER_RADIUS = 201.6, 308.3
SOURCE_PPI = 160
POINTS_PER_PIXEL = 72 / SOURCE_PPI
# Labels are transcribed as printed in the chart. The paper uses "residential"
# in its discussion; the embedded figure spells it "Residental".
SECTOR_TEXT = {"residential": "Residental", "agricultural": "Agriculture",
               "industrial": "Industry"}


def load_rows(name):
    with (HERE / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def place_text(ax, item, label, weight):
    # Position the visual centre of each word at the original ink centre.
    # Use one size for the perimeter text and another for the bold state names.
    size = 25.0 if weight == "normal" else 24.4
    font = FontProperties(family="DejaVu Sans", weight=weight)
    ink = TextPath((0, 0), label, size=size, prop=font).get_extents()
    cx = (float(item["ink_left"]) + float(item["ink_right"])) / 2
    cy = (float(item["ink_top"]) + float(item["ink_bottom"])) / 2
    ax.text(cx - (ink.x0 + ink.x1)/2, cy + (ink.y0 + ink.y1)/2, label,
            fontproperties=font, fontsize=size * POINTS_PER_PIXEL, ha="left",
            va="baseline", color="#404040")


def main():
    labels = {row["code"]: row for row in load_rows("labels.csv")}
    layout = {(r["state"], r["sector"]): r for r in load_rows("source_layout.csv")}
    geometry = load_rows("angle_estimates.csv")
    source_keys = {(r["state"], r["sector"]) for r in geometry}
    assert len(source_keys) == len(geometry) == len(layout) == 20
    assert source_keys == layout.keys()
    assert sum(float(labels["NM"][name+"_pct_printed"]) for name in SECTOR_TEXT) == 99.0
    with mpl.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}):
        fig = plt.figure(figsize=(CANVAS[0]/SOURCE_PPI, CANVAS[1]/SOURCE_PPI),
                         facecolor="white")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, CANVAS[0]); ax.set_ylim(CANVAS[1], 0)
        ax.set_aspect("equal"); ax.axis("off")
        for row in geometry:
            key = (row["state"], row["sector"])
            is_inner = key[1] == "all"
            start = float(row["start_deg_clockwise"]) - 90
            end = float(row["end_deg_clockwise"]) - 90
            outer = INNER_RADIUS if is_inner else OUTER_RADIUS
            width = None if is_inner else OUTER_RADIUS - INNER_RADIUS
            ax.add_patch(Wedge(CENTER, outer, start, end, width=width,
                               facecolor=layout[key]["color_hex"], edgecolor="none"))
        for (code, sector), item in layout.items():
            if sector == "all":
                place_text(ax, item, labels[code]["state"], "bold")
            else:
                coords = [(float(item[pos+"_x"]), float(item[pos+"_y"]))
                          for pos in ("edge", "bend", "tip")]
                ax.plot(*zip(*coords), lw=1.75*POINTS_PER_PIXEL,
                        color="#a6a6a6", solid_capstyle="round")
                label = f"{SECTOR_TEXT[sector]} {labels[code][sector+'_pct_printed']}%"
                place_text(ax, item, label, "normal")
        fig.savefig(HERE / "redraw.pdf", metadata={"Title": "Overview of State Water Usage Allocation"})
        plt.close(fig)


if __name__ == "__main__":
    main()
