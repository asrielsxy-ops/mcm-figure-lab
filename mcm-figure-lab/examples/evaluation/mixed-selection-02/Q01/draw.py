"""Redraw the distribution of the modeled relative severity index from its printed shares."""

import argparse
import csv
import hashlib
import json
import math
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge


CORE = ("0-50", "50-100", "100-150", "150-200")
TAIL = ("200-300", "400-500", "500+")
COLORS = {
    "0-50": "#7FB9E8",
    "50-100": "#FAA378",
    "100-150": "#C3C6C9",
    "150-200": "#FFD064",
    "reported 200+": "#BD8878",
    "unallocated": "#F3F3F1",
    "200-300": "#91A7E8",
    "400-500": "#A4CE88",
    "500+": "#7599BE",
}
INK = "#17232D"
LINE = "#606970"
HUNDRED = Decimal(100)
WHOLE_CENTER = (0.0, 0.0)
DETAIL_CENTER = (2.19, 0.0)
DETAIL_RADIUS = 0.73


def load_shares(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    values = {row["severity_index_band"]: Decimal(row["reported_share_percent"]) for row in rows}
    if len(values) != len(rows) or set(values) != set(CORE + TAIL):
        raise ValueError("Expected one reported percentage per printed severity interval.")
    if any(value <= 0 for value in values.values()) or sum(values.values()) >= HUNDRED:
        raise ValueError("Expected positive printed percentages and a positive unresolved remainder.")
    return values


def point(center, radius, angle):
    radians = math.radians(angle)
    return center[0] + radius * math.cos(radians), center[1] + radius * math.sin(radians)


def add_pie(ax, center, radius, order, shares, total, first_angle):
    pieces = {}
    angle = first_angle
    for band in order:
        next_angle = angle - 360 * float(shares[band] / total)
        wedge = Wedge(center, radius, next_angle, angle, facecolor=COLORS[band],
                      edgecolor="white", linewidth=1.15, zorder=2)
        ax.add_patch(wedge)
        if band == "unallocated":
            ax.add_patch(Wedge(center, radius, next_angle, angle, facecolor="none",
                               edgecolor="#909699", linewidth=0, hatch="////", zorder=2.2))
        pieces[band] = wedge
        angle = next_angle
    assert math.isclose(first_angle - angle, 360, abs_tol=1e-9)
    return pieces


def tangent_point(start, center, radius, side):
    dx, dy = start[0] - center[0], start[1] - center[1]
    bearing = math.degrees(math.atan2(dy, dx))
    offset = math.degrees(math.acos(radius / math.hypot(dx, dy)))
    return point(center, radius, bearing - side * offset)


def label(ax, x, y, name, value, *, align="center", denominator=False, size=14):
    percent = f"{value:.2f}%" + (" of all" if denominator else "")
    top = ax.annotate(name, (x, y), xytext=(0, 2), textcoords="offset points",
                      ha=align, va="bottom", fontsize=size - 1.5, color=INK, zorder=5)
    bottom = ax.annotate(percent, (x, y), xytext=(0, -1), textcoords="offset points",
                         ha=align, va="top", fontsize=size, fontweight="bold",
                         color=INK, zorder=5)
    return top, bottom


def middle(wedge):
    return (wedge.theta1 + wedge.theta2) / 2


def line(ax, points):
    ax.plot(*zip(*points), color=LINE, linewidth=0.85, zorder=1,
            solid_capstyle="round", solid_joinstyle="round")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("outdir", type=Path)
    args = parser.parse_args()
    values = load_shares(args.csv)
    reported = sum(values.values())
    subtotal = sum(values[band] for band in TAIL)
    shares = {**values, "reported 200+": subtotal, "unallocated": HUNDRED - reported}
    args.outdir.mkdir(parents=True, exist_ok=True)

    with plt.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "hatch.linewidth": 0.65}):
        fig = plt.figure(figsize=(9.7, 4.52), dpi=120, facecolor="white")
        ax = fig.add_axes([0.012, 0.025, 0.976, 0.95], aspect="equal")
        ax.set(xlim=(-1.055, 3.58), ylim=(-1.045, 1.045))
        ax.set_axis_off()

        # Center the aggregate on the horizontal diameter, facing the magnified pie.
        whole = add_pie(ax, WHOLE_CENTER, 1.0, ("reported 200+", "unallocated") + CORE,
                        shares, HUNDRED, 180 * float(subtotal / HUNDRED))
        detail = add_pie(ax, DETAIL_CENTER, DETAIL_RADIUS, ("500+", "200-300", "400-500"),
                         values, subtotal, 4 + 180 * float(values["500+"] / subtotal))
        group = whole["reported 200+"]
        connectors = []
        for side, angle in ((1, group.theta2), (-1, group.theta1)):
            start = point(WHOLE_CENTER, 1.0, angle)
            end = tangent_point(start, DETAIL_CENTER, DETAIL_RADIUS, side)
            line(ax, [start, end])
            connectors.append((start, end))

        inside = []
        for band, radius in zip(CORE, (0.55, 0.64, 0.62, 0.63)):
            wedge = whole[band]
            xy = point(WHOLE_CENTER, radius, middle(wedge))
            inside.append((wedge, label(ax, *xy, band.replace("-", "–"), values[band])))

        inside.append((group, label(ax, 0.74, 0.0, "Listed 200+", subtotal, size=11.5)))
        gap = whole["unallocated"]
        gap_anchor = point(WHOLE_CENTER, 1.0, middle(gap))
        line(ax, [gap_anchor, (1.065, -0.72), (1.120, -0.72)])
        gap_labels = label(ax, 1.145, -0.72, "Unallocated", shares["unallocated"], size=12.5, align="left")

        for band, angle_radius in (("200-300", 0.36), ("400-500", 0.35)):
            wedge = detail[band]
            xy = point(DETAIL_CENTER, angle_radius, middle(wedge))
            inside.append((wedge, label(ax, *xy, band.replace("-", "–"), values[band],
                                         denominator=True, size=13.5)))

        small_anchor = point(DETAIL_CENTER, DETAIL_RADIUS, middle(detail["500+"]))
        line(ax, [small_anchor, (2.977, 0.10), (3.005, 0.10)])
        label(ax, 3.03, 0.10, "500+", values["500+"], denominator=True, size=12, align="left")

        # Check label blocks in display coordinates after final layout and font selection.
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        for wedge, labels in inside:
            for text in labels:
                box = text.get_window_extent(renderer)
                assert all(wedge.contains_point(corner) for corner in box.corners()), text.get_text()
        (sx, sy), (ex, ey) = connectors[1]
        for text in gap_labels:
            points = ax.transData.inverted().transform(text.get_window_extent(renderer).corners())
            assert all(y < sy + (ey - sy) * (x - sx) / (ex - sx) - 0.03 for x, y in points)
        for text in ax.texts:
            assert all(fig.bbox.contains(*corner) for corner in text.get_window_extent(renderer).corners())

        fig.savefig(args.outdir / "revised.pdf", facecolor="white", metadata={"Title": "Predicted relative fire severity"})
        fig.savefig(args.outdir / "revised.png", dpi=320, facecolor="white")
        plt.close(fig)

    def angles(wedges):
        return {name: round(wedge.theta2 - wedge.theta1, 8) for name, wedge in wedges.items()}

    record = {
        "source": "2021 MCM Problem B, team 2105363, Figure 8, PDF page 16",
        "csv_sha256": hashlib.sha256(args.csv.read_bytes()).hexdigest(),
        "units": "Percentage of all modeled outcomes, conditional on an extreme fire occurring",
        "reported_total_percent": str(reported),
        "reported_200plus_total_percent": str(subtotal),
        "unallocated_percent": str(HUNDRED - reported),
        "missing_band": {"interval": "300–400", "reported_value": None},
        "primary_wedge_angles_deg": angles(whole),
        "detail_wedge_angles_deg": angles(detail),
        "connectors": [{"source_on_group": start, "tangent_to_detail": end} for start, end in connectors],
        "alt_zh": "左饼表示全部模拟结果。0–50 占 40.60%，50–100 占 12.52%，100–150 占 22.09%，150–200 占 14.81%。斜线扇区表示归属未知的 4.59%。棕色扇区占 5.39%，右饼将其展开，三个标签分别写出它们占全部结果的比例：200–300 为 2.20%，400–500 为 2.73%，500+ 为 0.46%。原文未给出 300–400 的单独数值。",
        "matplotlib": matplotlib.__version__,
    }
    (args.outdir / "notes.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n",
                                            encoding="utf-8")


if __name__ == "__main__":
    main()
