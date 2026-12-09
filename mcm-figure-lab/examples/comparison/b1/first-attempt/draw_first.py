"""Render the six independent first drafts from the neutral inputs."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parent
INK = "#213039"
MUTED = "#53616a"
GRID = "#d4dce0"
TEAL = "#17685e"
PALE = "#dfefe9"
BLUE = "#285e87"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": MUTED,
    "ytick.color": INK,
    "axes.edgecolor": "#6b777d",
    "axes.linewidth": 0.6,
    "pdf.fonttype": 42,
    "axes.unicode_minus": True,
    "savefig.facecolor": "white",
})


def load(case):
    with (ROOT / f"{case}.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def export(fig, case):
    fig.savefig(ROOT / f"{case}.pdf")
    plt.close(fig)


def note(ax, x, y, label, **options):
    defaults = dict(ha="center", va="center", fontsize=10, color=INK)
    ax.text(x, y, label, **(defaults | options))


def table_figure(width, height, xlim, ylim):
    fig = plt.figure(figsize=(width, height))
    ax = fig.add_axes([0.025, 0.045, 0.95, 0.91])
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def cell(ax, x, y, width=1, height=1, fill="white", edge=GRID):
    ax.add_patch(Rectangle((x-width/2, y-height/2), width, height,
                           facecolor=fill, edgecolor=edge, linewidth=0.65))


def round_scores():
    rows = sorted(load("C01"), key=lambda r: -float(r["run_1_approx"]))
    values = np.array([[float(row[f"run_{j}_approx"]) for j in (1, 2, 3)] for row in rows])
    ranks = 1 + np.argsort(np.argsort(-values, axis=0), axis=0)
    cmap = LinearSegmentedColormap.from_list("score", ["#f7faf9", "#83bdab"])
    norm = Normalize(0, np.max(values))
    fig, ax = table_figure(6.35, 3.45, (-2.45, 4.20), (6.85, -2.28))
    note(ax, 1, -1.88, "Approximate importance score (rank)", fontweight="bold")
    for j in range(3):
        note(ax, j, -0.94, f"Round {j+1}", color=MUTED)
    note(ax, 3.44, -0.94, "Range", color=MUTED)
    for i, row in enumerate(rows):
        note(ax, -0.64, i, row["short_label"], ha="right")
        for j, score in enumerate(values[i]):
            cell(ax, j, i, fill=cmap(norm(score)), edge="white")
            note(ax, j, i, f"{score:.2f} ({ranks[i,j]})")
        note(ax, 3.44, i, f"{np.ptp(values[i]):.2f}", fontweight="bold")
    ax.plot([2.82, 2.82], [-0.48, 6.48], lw=0.65, color=GRID)
    export(fig, "C01")


def draw_reported_weights():
    rows = sorted(load("C02"), key=lambda r: -float(r["reported_weight"]))
    fig, (ax, numbers) = plt.subplots(1, 2, figsize=(6.35, 3.50),
                                       gridspec_kw={"width_ratios":[3.15, 1.48]})
    fig.subplots_adjust(left=0.278, right=0.98, bottom=0.19, top=0.885, wspace=0.12)
    n = len(rows)
    ax.set_ylim(n-0.55, -0.55)
    ax.set_xlim(0, 4.6)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=0.65, linestyle=":")
    ax.set_yticks(range(n), [r["short_label"] for r in rows])
    ax.tick_params(axis="y", length=0, pad=7)
    ax.set_xticks(range(5))
    ax.set_xlabel("Reported score", labelpad=6)
    numbers.set_ylim(n-0.55, -0.55)
    numbers.set_xlim(0, 1)
    numbers.axis("off")
    note(numbers, 0.5, -0.93, "Score ± value", fontsize=9.4, fontweight="bold")
    for i, row in enumerate(rows):
        score = float(row["reported_weight"])
        pm = float(row["reported_plus_minus"])
        ax.scatter(score, i, s=55 if i < 2 else 37, color=TEAL if i < 2 else "#7e9297",
                   edgecolor="white", linewidth=0.65, zorder=3)
        note(numbers, 0.5, i, f"{score:.3f} ± {pm:.3f}",
             fontweight="bold" if i < 2 else "normal")
    export(fig, "C02")


def course_times():
    rows = load("C03")
    courses = list(dict.fromkeys(r["course"] for r in rows))
    riders = list(dict.fromkeys(r["rider_condition"] for r in rows))
    data = {(r["rider_condition"],r["course"]): int(r["minimum_time_s"]) for r in rows}
    fig, ax = table_figure(6.2, 2.7, (-2.45, 2.68), (4.18, -2.16))
    note(ax, 1, -1.72, "Minimum finish time (s)", fontweight="bold")
    for j, course in enumerate(courses):
        note(ax, j, -0.93, course, color=MUTED)
    for i, rider in enumerate(riders):
        note(ax, -0.64, i, rider, ha="right")
        largest = max(data[rider, course] for course in courses)
        for j, course in enumerate(courses):
            val = data[rider,course]
            highlighted = val == largest
            cell(ax, j, i, fill=PALE if highlighted else "white")
            note(ax, j, i, f"{val:,}", fontweight="bold" if highlighted else "normal")
    cell(ax, -0.23, 3.87, width=0.16, height=0.23, fill=PALE)
    note(ax, -0.09, 3.87, "Longest for this rider condition", fontsize=9, ha="left")
    export(fig, "C03")


def wind_times():
    rows = load("C04")
    compass = ["north","northeast","east","southeast","south","southwest","west","northwest"]
    dirs = ["N","NE","E","SE","S","SW","W","NW"]
    times = {(r["direction"],r["test_setting"]): int(r["time_s"]) for r in rows}
    fig, ax = plt.subplots(figsize=(6.35, 3.45))
    fig.subplots_adjust(left=0.14, right=0.98, bottom=0.19, top=0.845)
    settings = {"A":(BLUE, "o"), "B":("#b55f14", "s"), "C":("#764488", "^")}
    for setting, (color, marker) in settings.items():
        ys = [times[d,setting] for d in compass]
        ax.plot(range(8), ys, color=color, marker=marker, ms=4.6, lw=1.55,
                label=setting, zorder=3)
    base = times["none","no wind"]
    ax.axhline(base, color="#586268", linestyle=(0,(4,3)), linewidth=1.1,
               label=f"No wind ({base:,} s)", zorder=1.8)
    ax.set_xlim(-0.36, 8.7)
    ax.set_xticks(range(8), dirs)
    ax.set_ylim(2050, 3325)
    ax.set_yticks([2200, 2400, 2600, 2800, 3000, 3200],
                  ["2,200","2,400","2,600","2,800","3,000","3,200"])
    ax.set_axisbelow(True)
    ax.grid(axis="y", color=GRID, lw=0.6, linestyle=":")
    ax.set_ylabel("Finish time (s)")
    ax.set_xlabel("Wind direction", labelpad=5)
    ys = [times[d,"C"] for d in compass]
    minx, maxx = int(np.argmin(ys)), int(np.argmax(ys))
    for x, dy, va in [(maxx, 3, "bottom"), (minx, -3, "top")]:
        ax.annotate(f"{ys[x]:,}", (x, ys[x]), xytext=(7,dy),
                    textcoords="offset points", ha="left", va=va, color=settings["C"][0],
                    fontsize=9, fontweight="bold")
    bx = 7.74
    lo, hi = ys[minx], ys[maxx]
    ax.plot([bx-0.1,bx,bx,bx-0.1], [hi,hi,lo,lo], color=settings["C"][0], lw=1.05)
    note(ax, bx+0.14, (hi+lo)/2, f"{hi-lo} s", fontsize=9, ha="left", color=settings["C"][0])
    ax.legend(loc="lower left", bbox_to_anchor=(0,1.025), ncol=4, borderaxespad=0,
              frameon=False, handlelength=1.7, columnspacing=1.8, fontsize=9.4)
    export(fig, "C04")


def binary_pairs():
    rows = load("C05")
    pairs = {(int(float(r["row_class"])), int(float(r["column_class"]))): int(r["count"])
             for r in rows}
    fig, ax = table_figure(4.23, 2.69, (-1.90, 1.70), (2.12, -2.05))
    note(ax, 0.5, -1.72, "Second record", fontweight="bold")
    note(ax, -1.00, 0.5, "First record", ha="right", fontweight="bold")
    for j, value in enumerate((1,0)):
        note(ax, j, -0.91, str(value), color=MUTED)
    for i, first in enumerate((1,0)):
        note(ax, -0.73, i, str(first), color=MUTED)
        for j, second in enumerate((1,0)):
            match = first == second
            cell(ax, j, i, fill=PALE if match else "white")
            note(ax, j, i, f"{pairs[first,second]:,}", fontsize=12,
                 fontweight="bold" if match else "normal")
    cell(ax, -0.1, 1.84, width=0.14, height=0.18, fill=PALE)
    note(ax, 0.03, 1.84, "Agreement", fontsize=9, ha="left")
    export(fig, "C05")


def medal_chances():
    rows = sorted(load("C06"), key=lambda r: -float(r["probability"]))
    p = [100*float(r["probability"]) for r in rows]
    fig, ax = plt.subplots(figsize=(5.78,3.27))
    fig.subplots_adjust(left=0.16, right=0.94, top=0.955, bottom=0.20)
    ax.set_ylim(len(p)-0.43, -1.06)
    ax.set_xlim(0, 35)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color=GRID, lw=0.6, linestyle=":")
    ax.barh(range(len(p)), p, height=0.54, color=[TEAL,TEAL]+["#94b6ad"]*(len(p)-2))
    ax.set_yticks(range(len(p)), [r["noc"] for r in rows])
    ax.tick_params(axis="y", length=0, pad=6)
    ax.set_xticks([0,5,10,15,20,25,30,35])
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.set_xlabel("Estimated probability of winning a medal", labelpad=5)
    for i, value in enumerate(p):
        note(ax, value+0.42, i, f"{value:.1f}%", ha="left", fontsize=9.5)
    lo, hi = p[1], p[0]
    ax.plot([lo,lo,hi,hi], [-0.43,-0.55,-0.55,-0.43], lw=1, color=TEAL)
    note(ax, (hi+lo)/2, -0.79, f"{hi-lo:.1f} pp", fontsize=9, color=TEAL)
    export(fig, "C06")


if __name__ == "__main__":
    round_scores()
    draw_reported_weights()
    course_times()
    wind_times()
    binary_pairs()
    medal_chances()

