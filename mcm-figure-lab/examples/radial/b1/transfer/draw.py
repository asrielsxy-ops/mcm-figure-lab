"""Rebuild the six figures from their associated CSVs. Run with Python 3."""
import csv
import math
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf
from matplotlib.colors import to_rgb
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[3] / "scripts"))
from radial_charts import configure_radar, draw_composition, draw_hierarchy, plot_profile

INK = "#24333E"
MUTED = "#475E6A"
GRID = "#CCD5D8"
COLORS = ["#44778A", "#BB673B", "#65805A", "#95739D"]
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
    "axes.labelcolor": INK, "axes.edgecolor": MUTED, "xtick.color": INK,
    "ytick.color": INK, "pdf.fonttype": 42, "axes.linewidth": 0.7,
})


def rows(task):
    with (ROOT / task / "data.csv").open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def pc(value, total):
    return f"{100 * value / total:.1f}".rstrip("0").rstrip(".") + "%"


def finish(fig, task):
    path = ROOT / f"{task}.pdf"
    fig.savefig(path, facecolor="white", metadata={"Title": task})
    plt.close(fig)
    with pymupdf.open(path) as doc:
        assert len(doc) == 1
        page = doc[0]
        assert page.get_fonts() and all(doc.extract_font(font[0])[3] for font in page.get_fonts())
        for word in page.get_text("words"):
            assert page.rect.contains(pymupdf.Rect(word[:4])), (task, word)


def midangle(wedge):
    return math.radians((wedge.theta1 + wedge.theta2) / 2)


def xy(angle, radius):
    return (math.cos(angle) * radius, math.sin(angle) * radius)


def check_angles(wedges, values, total):
    widths = [w.theta2 - w.theta1 for w in wedges]
    np.testing.assert_allclose(widths, 360 * np.asarray(values) / total, atol=5e-5)
    np.testing.assert_allclose(sum(widths), 360, atol=5e-5)


def labels_outside(ax, wedges, names, details):
    """Connect each direct label to its sector and place the two text lines around its leader."""
    for wedge, name, detail in zip(wedges, names, details, strict=True):
        theta = midangle(wedge)
        x, y = xy(theta, 1.12)
        direction = 1 if x >= 0 else -1
        end = x + direction * 0.11
        anchor = xy(theta, 0.99)
        ax.plot([anchor[0], x, end], [anchor[1], y, y],
                color=MUTED, linewidth=0.7, solid_capstyle="round")
        ha = "left" if direction == 1 else "right"
        ax.annotate(name, (end, y), xytext=(3*direction, 2), textcoords="offset points",
                    ha=ha, va="bottom", fontsize=10.5, fontweight="bold")
        ax.annotate(detail, (end, y), xytext=(3*direction, -2), textcoords="offset points",
                    ha=ha, va="top", fontsize=9.2, color=MUTED)


def composition(task, category, amount, hole, unit):
    records = rows(task)
    values = [int(r[amount]) for r in records]
    names = [r[category] for r in records]
    total = sum(values)
    fig, ax = plt.subplots(figsize=(6.0, 3.55))
    fig.subplots_adjust(left=0.025, right=0.975, top=0.97, bottom=0.03)
    wedges = draw_composition(ax, values, total=total, colors=COLORS, hole=hole)
    check_angles(wedges, values, total)
    details = ([f"{value:,} ({pc(value, total)})" for value in values] if hole
               else [f"{value} {unit} · {pc(value, total)}" for value in values])
    labels_outside(ax, wedges, names, details)
    if hole:
        ax.text(0, 0.055, f"{total:,}", ha="center", va="center", fontsize=22, fontweight="bold")
        ax.text(0, -0.14, unit, ha="center", va="center", fontsize=9, color=MUTED)
    ax.set(xlim=(-1.95, 1.95), ylim=(-1.34, 1.34))
    ax.set_axis_off()
    finish(fig, task)


def radar():
    records = rows("T2")
    labels = [r["dimension"] for r in records]
    names = [k for k in records[0] if k != "dimension"]
    fig, ax = plt.subplots(figsize=(5.6, 4.25), subplot_kw={"projection": "polar"})
    fig.subplots_adjust(left=0.14, bottom=0.18, right=0.86, top=0.88)
    angles = configure_radar(ax, labels, maximum=100)
    np.testing.assert_allclose(ax.get_ylim(), (0, 100))
    ax.set_facecolor("#F9FBFA")
    ax.set_yticks([25, 50, 75, 100])
    ax.set_yticklabels([])
    ax.tick_params(axis="x", pad=9, labelsize=10)
    # Horizontal labels near the left/right axes are anchored beyond the rim.
    for label, angle in zip(ax.get_xticklabels(), angles):
        direction = math.sin(angle)
        label.set_ha("left" if direction > .2 else "right" if direction < -.2 else "center")
    ax.grid(color=GRID, linewidth=0.65)
    ax.spines["polar"].set(color="#8FA2A8", linewidth=.75)
    for name, color, marker, style in zip(names, ["#236881","#AA542E","#577646"],
                                          ["o","s","D"], ["-","--",":"], strict=True):
        values = [float(r[name]) for r in records]
        line = plot_profile(ax, angles, values, color=color, label=name, alpha=0,
                            marker=marker, markersize=4.5, markeredgewidth=0.8,
                            markerfacecolor="white", linewidth=1.75, linestyle=style)
        np.testing.assert_allclose(line.get_xdata(), np.r_[angles, angles[0]])
        np.testing.assert_allclose(line.get_ydata(), np.r_[values, values[0]])
    for radius in (0, 25, 50, 75, 100):
        ax.text(math.radians(163), radius, str(radius), fontsize=8, color=MUTED,
                va="center", ha="center", clip_on=False, zorder=5,
                bbox=dict(facecolor="#F9FBFA", edgecolor="none", pad=0.55))
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25), ncol=3,
              handlelength=2.3, frameon=False, columnspacing=1.5, fontsize=9.5)
    finish(fig, "T2")


def lighter(color, fraction):
    return np.asarray(to_rgb(color)) * (1-fraction) + fraction


def hierarchy():
    groups = defaultdict(list)
    for row in rows("T3"):
        groups[row["account"]].append((row["item"], float(row["amount"])))
    values = [[v for _, v in group] for group in groups.values()]
    parents = [sum(group) for group in values]
    flat = [v for group in values for v in group]
    total = sum(parents)
    hues = ["#28687C","#955039","#4F7050"]
    shades = [[lighter(hue, t) for t in np.linspace(0.25, 0.53, len(group))]
              for hue, group in zip(hues, values, strict=True)]
    fig, ax = plt.subplots(figsize=(6.05, 3.9))
    fig.subplots_adjust(left=0.02,right=0.98,bottom=0.03,top=0.97)
    pw, cw = draw_hierarchy(ax, parents, values, total=total, parent_colors=hues,
                            child_colors=shades, hole=.22, split=.66)
    check_angles(pw, parents, total)
    check_angles(cw, flat, total)
    cursor = 0
    for name, wedge, parts, value in zip(groups, pw, values, parents, strict=True):
        kids = cw[cursor:cursor + len(parts)]
        np.testing.assert_allclose((kids[0].theta2, kids[-1].theta1), (wedge.theta2, wedge.theta1))
        xp, yp = xy(midangle(wedge), 0.455)
        ax.text(xp, yp, f"{name}\n{pc(value, total)}", ha="center", va="center",
                fontsize=9.5, fontweight="bold", color="white", linespacing=1.12)
        cursor += len(parts)
    labels_outside(ax, cw, [n for group in groups.values() for n, _ in group],
                   [pc(v, total) for v in flat])
    ax.set(xlim=(-1.85,1.85),ylim=(-1.38,1.38))
    finish(fig, "T3")


def probabilities():
    records = sorted(rows("T4"), key=lambda r: float(r["alarm_probability"]), reverse=True)
    names = [r["sensor"] for r in records]
    values = np.array([float(r["alarm_probability"]) for r in records])
    assert np.all((values >= 0) & (values <= 1))
    # Pairwise search verifies that the highlighted adjacent pair is globally closest.
    i, j = min(combinations(range(len(values)), 2), key=lambda p: abs(values[p[0]]-values[p[1]]))
    gap = abs(values[i]-values[j])
    assert math.isclose(gap, min(abs(np.diff(values))))
    fig, ax = plt.subplots(figsize=(5.9, 3.25))
    fig.subplots_adjust(left=.135,right=.965,bottom=.23,top=.96)
    ax.set_facecolor("#FAFBFB")
    for idx, (name, value) in enumerate(zip(names, values, strict=True)):
        hue = "#236881" if idx in (i,j) else "#697981"
        ax.hlines(idx, 0, value, color="#CCD8DB", lw=1)
        ax.scatter(value, idx, s=46, c=hue, edgecolors="white", linewidth=.7, zorder=3)
        ax.annotate(pc(value, 1), (value, idx), xytext=(7,0), textcoords="offset points",
                    ha="left", va="center", color=hue, fontsize=10, fontweight="bold")
    x = max(values[i], values[j]) + .065
    ax.plot([x-.004,x,x,x-.004],[i,i,j,j], lw=.85, color="#236881")
    ax.annotate(f"{100*gap:g} pp", (x,(i+j)/2), xytext=(4,0), textcoords="offset points",
                va="center", ha="left", color="#236881", fontsize=9.5)
    ax.set_yticks(range(len(names)), names)
    ax.set(ylabel="Sensor", xlabel="Alarm probability", ylim=(len(names)-.55,-.45),
           xlim=(0,max(.5,x+.065)))
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.grid(axis="x", color=GRID, lw=.65, ls=(0,(2,3)))
    ax.set_axisbelow(True)
    finish(fig, "T4")


def membership():
    records = rows("T5")
    sites = list(dict.fromkeys(r["site"] for r in records))
    indicators = list(dict.fromkeys(r["indicator"] for r in records))
    scores = {(r["site"],r["indicator"]):int(r["score"]) for r in records}
    assert len(scores) == len(records)
    common = {indicator for indicator in indicators if all((s,indicator) in scores for s in sites)}
    fig, ax = plt.subplots(figsize=(6.0, 2.75))
    fig.subplots_adjust(left=.035,right=.97,bottom=.02,top=.98)
    ax.set(xlim=(-1.58,len(indicators)-.48), ylim=(len(sites)+.58,-1.17))
    for y, site in enumerate(sites):
        ax.text(-.63, y, site, ha="right", va="center", fontweight="bold")
    for x, indicator in enumerate(indicators):
        if indicator in common:
            ax.add_patch(Rectangle((x-.48,-.48),.96,len(sites)-.04,
                                   color="#DFEBE6", ec="none", zorder=0))
        ax.text(x,-.80,indicator,ha="center",va="center",fontweight="bold",
                color="#245841" if indicator in common else INK)
        for y, site in enumerate(sites):
            val = scores.get((site,indicator))
            ax.text(x,y,"—" if val is None else str(val), ha="center", va="center",
                    fontsize=11, color="#70828B" if val is None else INK,
                    fontweight="bold" if indicator in common else "normal")
    for y in np.arange(-.5,len(sites),1):
        ax.plot([-1.47,len(indicators)-.5],[y,y], lw=.65, color=GRID)
    ax.text(-1.47,len(sites)+.13,"—  Score not published", fontsize=8.7,
            va="center",ha="left",color=MUTED)
    ax.set_axis_off()
    finish(fig, "T5")


if __name__ == "__main__":
    composition("T1","work_type","hours",0,"h")
    radar()
    hierarchy()
    probabilities()
    membership()
    composition("T6","channel","placements",0.54,"placements")
