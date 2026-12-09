"""Render the Q01 country profiles. Usage: python draw.py input.csv output_dir"""

import argparse
import csv
import math
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.offsetbox import AnnotationBbox, HPacker, TextArea


COUNTRIES = ("Greece", "Kenya")
COMPONENTS = ("Food", "Economy", "Emergency", "Society", "Efficiency")
SYSTEMS = ("Baseline", "Re-optimized")
RINGS = (0.25, 0.50, 0.75, 1.00)
NAVY = "#173956"
RED = "#CD3B20"
INK = "#172B38"
GRID = "#CDD3D5"


def read_scores(path):
    scores = {}
    expected = {(c, k, s) for c in COUNTRIES for k in COMPONENTS for s in SYSTEMS}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = (row["country"], row["component"], row["system"])
            value = Decimal(row["component_score"])
            if key in scores or key not in expected:
                raise ValueError(f"Duplicate or unexpected observation: {key}")
            if not value.is_finite() or not Decimal(0) <= value <= Decimal(1):
                raise ValueError(f"Score outside the common 0–1 scale: {key}, {value}")
            scores[key] = value
    if scores.keys() != expected:
        raise ValueError(f"Missing observations: {expected - scores.keys()}")
    return scores


def vertices(center, radius, values):
    coords = []
    for i, value in enumerate(values):
        angle = math.tau * i / len(COMPONENTS)
        distance = float(value) * radius
        coords.append((center[0] + distance * math.sin(angle),
                       center[1] + distance * math.cos(angle)))
    return coords


def closed_coordinates(points):
    return list(zip(*(points + points[:1])))


def emergency_values(ax, position, scores, country):
    def text_area(text, color):
        return TextArea(text, textprops={"color": color, "fontsize": 8.2})

    baseline, optimized = [scores[country, "Emergency", s] for s in SYSTEMS]
    pair = HPacker(children=[
        text_area(f"{baseline:.3f}", NAVY),
        text_area("→", "#535F66"),
        text_area(f"{optimized:.3f}", RED),
    ], pad=0, sep=2, align="baseline")
    annotation = AnnotationBbox(pair, position, frameon=False,
                                box_alignment=(0.5, 1), pad=0)
    ax.add_artist(annotation)


def draw_country(ax, scores, country, cx):
    cy, radius = 1.72, 1.25
    center = (cx, cy)
    edge = vertices(center, radius, [1] * 5)

    for ring in RINGS:
        xy = closed_coordinates(vertices(center, radius, [ring] * 5))
        ax.plot(*xy, color=GRID if ring < 1 else "#B0BABC",
                linewidth=0.55 if ring < 1 else 0.8, zorder=1)
    for x, y in edge:
        ax.plot([cx, x], [cy, y], color=GRID, linewidth=0.55, zorder=1)

    for name, color, style, marker in [
        ("Baseline", NAVY, (0, (3.3, 2)), "o"),
        ("Re-optimized", RED, "-", "D"),
    ]:
        values = [scores[country, component, name] for component in COMPONENTS]
        xs, ys = closed_coordinates(vertices(center, radius, values))
        ax.fill(xs, ys, facecolor=color, alpha=0.055, edgecolor="none", zorder=2)
        ax.plot(xs, ys, color=color, linewidth=1.5, linestyle=style,
                solid_joinstyle="round", dash_joinstyle="round", zorder=3)
        ax.plot(xs[:-1], ys[:-1], linestyle="none", marker=marker,
                markersize=4.4 if name == "Baseline" else 3.35,
                markeredgecolor=color, markeredgewidth=0.9,
                markerfacecolor="white" if name == "Baseline" else color, zorder=4)

    # The two lower spokes leave a clear sector for labels on the grid rings.
    box = {"facecolor": "white", "edgecolor": "none", "pad": 0.55}
    for ring in RINGS:
        y = cy - ring * radius * math.cos(math.pi / 5)
        ax.text(cx, y, f"{ring:.2f}", ha="center", va="center",
                fontsize=7.1, color="#505D64", bbox=box, zorder=5)
    ax.annotate("0", center, xytext=(4.5, -2.6), textcoords="offset points",
                ha="left", va="top", fontsize=7.1, color="#505D64", zorder=5)

    ax.text(cx, 3.45, country, ha="center", va="center",
            fontsize=13, fontweight="bold", color=INK)
    for name, (x, y) in zip(COMPONENTS, edge):
        if name == "Food":
            label_x, label_y = x, y + 0.095
        elif name in ("Economy", "Efficiency"):
            label_x = x + (0.10 if name == "Economy" else -0.10)
            label_y = y + 0.155
        else:
            label_x = x + (0.05 if name == "Emergency" else -0.05)
            label_y = y - 0.145
        ax.text(label_x, label_y, name, ha="center", va="center",
                fontsize=9.0, color=INK)
        if name == "Emergency":
            emergency_values(ax, (label_x, label_y - 0.10), scores, country)


def render(scores, outdir):
    width, height = 7.10, 3.69
    with plt.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "savefig.facecolor": "white", "figure.facecolor": "white"}):
        fig = plt.figure(figsize=(width, height))
        ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(0, height),
                          aspect="equal", frameon=False)
        ax.set_axis_off()
        for country, cx in zip(COUNTRIES, [width * 0.25, width * 0.75]):
            draw_country(ax, scores, country, cx)
        handles = [
            Line2D([], [], color=NAVY, lw=1.5, ls=(0, (3.3, 2)), marker="o",
                   markerfacecolor="white", markeredgewidth=0.9, markersize=4.4),
            Line2D([], [], color=RED, lw=1.5, marker="D", markeredgewidth=0.9,
                   markersize=3.35),
        ]
        fig.legend(handles, SYSTEMS, loc="lower center", bbox_to_anchor=(0.5, 0.015),
                   ncol=2, frameon=False, fontsize=9, labelcolor=INK,
                   handlelength=2.7, columnspacing=2.4, borderaxespad=0)
        outdir.mkdir(parents=True, exist_ok=True)
        fig.savefig(outdir / "revised.pdf", metadata={"Title": "Food system component scores in Greece and Kenya"})
        fig.savefig(outdir / "revised.png", dpi=400)
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("outdir", type=Path)
    args = parser.parse_args()
    render(read_scores(args.input), args.outdir)
