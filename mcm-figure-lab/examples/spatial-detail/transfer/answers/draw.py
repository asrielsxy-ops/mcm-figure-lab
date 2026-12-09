"""Build the three 160 mm MCM figures from ../input/{A,B,C}/data.csv.

Requires Python, NumPy and Matplotlib. Run from any working directory.
"""

import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import ConnectionPatch, Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


OUTPUT = Path(__file__).resolve().parent
INPUT = OUTPUT.parent / "input"
WIDTH = 160 / 25.4
BLACK = "#000000"
GRID = "#dce0e3"
mpl.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.labelsize": 9,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 8,
    "pdf.fonttype": 42,
    "axes.axisbelow": True,
    "xtick.major.size": 3,
    "ytick.major.size": 3,
    "axes.unicode_minus": True,
})


def read_rows(case):
    with (INPUT / case / "data.csv").open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def frame(ax):
    for spine in ax.spines.values():
        spine.set(visible=True, color=BLACK, alpha=1, linestyle="-", linewidth=.7)
    ax.tick_params(width=.65, color=BLACK)


def save(fig, case):
    fig.savefig(OUTPUT / f"{case}.pdf", metadata={"Title": f"MCM exercise {case}"})
    plt.close(fig)


def finance():
    rows = read_rows("A")
    fig, ax = plt.subplots(figsize=(WIDTH, 77 / 25.4))
    fig.subplots_adjust(left=.12, right=.98, bottom=.18, top=.86)
    pos = np.arange(len(rows))
    series = [
        ("investment", "Investment", "#467dba"),
        ("income", "Income", "#e59b33"),
        ("surplus", "Surplus", "#148773"),
    ]
    for j, (column, label, color) in enumerate(series):
        amount = [float(r[column]) for r in rows]
        ax.barh(pos + (j - 1) * .225, amount, height=.19, color=color,
                edgecolor="none", label=label, zorder=2)

    for cap in (55, 80):
        feasible = [i for i, r in enumerate(rows) if float(r["investment"]) <= cap]
        winner = max(feasible, key=lambda i: float(rows[i]["surplus"]))
        surplus = float(rows[winner]["surplus"])
        ax.annotate(f"{surplus:g}  (budget {cap})", xy=(surplus, winner + .225),
                    xytext=(4, 0), textcoords="offset points", va="center",
                    fontsize=7.5, color="#125b4b")
    ax.set(yticks=pos, yticklabels=[r["plan"] for r in rows],
           xlabel="Annual amount (10,000 yuan)", ylabel="Plan",
           xlim=(0, 165), ylim=(len(rows) - .47, -.47))
    ax.set_xticks(np.arange(0, 161, 20))
    ax.grid(axis="x", color=GRID, linewidth=.45)
    ax.tick_params(axis="y", length=0, pad=7)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.015), ncol=3,
              handlelength=1.45, columnspacing=1.9, frameon=False, borderaxespad=0)
    frame(ax)
    save(fig, "A")


def loaded_grid(rows):
    x = np.unique([float(r["x"]) for r in rows])
    y = np.unique([float(r["y"]) for r in rows])
    grid = np.full((len(y), len(x)), np.nan)
    for r in rows:
        v = r["response"].strip()
        if v:
            grid[np.searchsorted(y, float(r["y"])),
                 np.searchsorted(x, float(r["x"]))] = float(v)
    return x, y, grid


def measured_faces(x, y, grid):
    faces, means = [], []
    for j in range(len(y) - 1):
        for i in range(len(x) - 1):
            cell = grid[j:j+2, i:i+2]
            if not np.isfinite(cell).all():
                continue
            faces.append([(x[i], y[j], cell[0, 0]), (x[i+1], y[j], cell[0, 1]),
                          (x[i+1], y[j+1], cell[1, 1]), (x[i], y[j+1], cell[1, 0])])
            means.append(cell.mean())
    return faces, np.asarray(means)


def response():
    x, y, grid = loaded_grid(read_rows("B"))
    xx, yy = np.meshgrid(x, y)
    good = np.isfinite(grid)
    peak = np.unravel_index(np.nanargmax(grid), grid.shape)
    px, py, pz = xx[peak], yy[peak], grid[peak]
    faces, means = measured_faces(x, y, grid)
    fig = plt.figure(figsize=(WIDTH, 86 / 25.4))
    ax = fig.add_axes([.01, .075, .60, .90], projection="3d", computed_zorder=False)
    ax.set_proj_type("ortho")
    ax.view_init(elev=47, azim=-107)
    ax.set_box_aspect((1, 1, .73), zoom=1.04)
    norm = mpl.colors.Normalize(np.nanmin(grid), np.nanmax(grid))
    mesh = Poly3DCollection(faces, facecolors=mpl.colormaps["viridis"](norm(means)),
                            edgecolors="#31554d", linewidths=.43)
    ax.add_collection3d(mesh)
    ax.scatter([px], [py], [pz], marker="*", s=95, c="#d52b42", edgecolors="white",
               linewidths=.55, depthshade=False, zorder=4)
    ax.text(px, py, pz + 1.5, f"{pz:g}", ha="center", va="bottom",
            fontsize=8, color="#98152e", zorder=5)
    ax.set(xlim=(x.min(), x.max()), ylim=(y.min(), y.max()), zlim=(-2, 14),
           xticks=(-2, -1, 0, 1, 2), yticks=(-2, -1, 0, 1, 2),
           zticks=(0, 4, 8, 12))
    ax.set_xlabel("Control x", labelpad=-3)
    ax.set_ylabel("Control y", labelpad=-3)
    ax.set_zlabel("Response", labelpad=-2)
    ax.tick_params(labelsize=7, pad=-2)
    ax.tick_params(axis="y", pad=1.2)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.line.set(color=BLACK, alpha=1, linestyle="-", linewidth=.7)
        axis.pane.set(facecolor=(1, 1, 1, 1), edgecolor=BLACK, alpha=1, linewidth=.6)
        axis._axinfo["grid"].update(color=GRID, linewidth=.45, linestyle="-")
    # The footprint reports actual observed / missing coordinates. It does not
    # color in the nine excluded faces around the four unmeasured nodes.
    loc = fig.add_axes([.68, .32, .272, .51])
    loc.set_aspect("equal", adjustable="box")
    loc.scatter(xx[good], yy[good], s=9, color="#768480", label="Measured", zorder=2)
    loc.scatter(xx[~good], yy[~good], s=28, marker="x", linewidth=1.3,
                color="#b35108", label="Unmeasured", zorder=3)
    loc.scatter([px], [py], s=85, marker="*", facecolor="#d52b42", edgecolor="white",
                linewidth=.45, label="Measured peak", zorder=4)
    loc.set(xlim=(x.min()-.22, x.max()+.22), ylim=(y.min()-.22, y.max()+.22),
            xticks=(-2, -1, 0, 1, 2), yticks=(-2, -1, 0, 1, 2),
            xlabel="Control x", ylabel="Control y")
    loc.set_title("Sampling grid", fontsize=9, pad=7)
    loc.grid(color=GRID, linewidth=.42)
    loc.legend(loc="upper center", bbox_to_anchor=(.5, -.29), frameon=False,
               labelspacing=.4, handletextpad=.55, borderaxespad=0, fontsize=7.3)
    frame(loc)
    save(fig, "B")


def recovery():
    rows = read_rows("C")
    minute = np.asarray([float(r["minute"]) for r in rows])
    series = [
        ("A_percent", "Strategy A", "#c55213", "-", "o"),
        ("B_percent", "Strategy B", "#0976b0", (0, (4, 2)), "s"),
    ]
    fig, ax = plt.subplots(figsize=(WIDTH, 89 / 25.4))
    fig.subplots_adjust(left=.12, right=.97, bottom=.16, top=.95)
    zoom = ax.inset_axes([.50, .17, .45, .37], zorder=6)
    main_artists = []
    for col, label, color, style, marker in series:
        pct = np.asarray([float(r[col]) for r in rows])
        line, = ax.plot(minute, pct, color=color, linestyle=style, linewidth=1.7, label=label)
        main_artists.append(line)
        zoom.plot(minute, pct, linewidth=1.3, color=color, linestyle=style,
                  marker=marker, markersize=3.5, markeredgewidth=.65,
                  markerfacecolor="white", markeredgecolor=color)
    ax.set(xlim=(0, 80), ylim=(12, 90), xlabel="Time (min)", ylabel="Recovery rate (%)",
           xticks=np.arange(0, 81, 10), yticks=np.arange(20, 91, 10))
    ax.grid(axis="y", color=GRID, linewidth=.45)
    ax.legend(handles=main_artists, loc="upper left", frameon=True, facecolor="white",
              edgecolor="none", framealpha=1, handlelength=2.2,
              labelspacing=.55, borderaxespad=.6)
    zx, zy = (53.7, 62.3), (80.12, 81.02)
    zoom.set(xlim=zx, ylim=zy, xticks=(54, 56, 58, 60, 62),
             yticks=(80.2, 80.4, 80.6, 80.8, 81.0))
    zoom.tick_params(labelsize=7, pad=2)
    zoom.grid(axis="y", linewidth=.4, color=GRID)
    outline = "#61696e"
    ax.add_patch(Rectangle((zx[0], zy[0]), zx[1] - zx[0], zy[1] - zy[0],
                           fill=False, edgecolor=outline, linewidth=.8, zorder=5))
    for x, corner in ((zx[0], 0), (zx[1], 1)):
        link = ConnectionPatch((x, zy[0]), (corner, 1), coordsA=ax.transData,
                               coordsB=zoom.transAxes, color=outline, lw=.65, zorder=3)
        ax.add_artist(link)
    frame(ax)
    frame(zoom)
    save(fig, "C")


if __name__ == "__main__":
    finance()
    response()
    recovery()
