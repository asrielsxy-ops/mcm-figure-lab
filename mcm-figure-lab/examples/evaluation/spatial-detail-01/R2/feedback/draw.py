"""Render a calibrated colour surface for the measured light-load battery grid."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.lines import Line2D
from mpl_toolkits.mplot3d import proj3d
import numpy as np


def load_grid(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    temps = np.unique([float(r["ambient_temperature_C"]) for r in rows])
    powers = np.unique([float(r["system_power_W"]) for r in rows])
    obs = {(float(r["system_power_W"]), float(r["ambient_temperature_C"])):
           float(r["time_to_empty_min"]) for r in rows}
    if len(obs) != len(rows) or len(obs) != len(temps) * len(powers):
        raise ValueError("Expected one observation per temperature and power setting")
    runtime = np.array([[obs[p, t] for t in temps] for p in powers])
    if not np.isfinite(runtime).all():
        raise ValueError("The battery example requires complete, finite cells")
    return temps, powers, runtime


def subdivide(values, steps):
    parts = [np.linspace(lo, hi, steps, endpoint=False)
             for lo, hi in zip(values[:-1], values[1:])]
    return np.concatenate([*parts, values[-1:]])


def make_figure(temperatures, powers, runtime):
    fig = plt.figure(figsize=(160/25.4, 101/25.4), facecolor="white")
    ax = fig.add_axes([.22, .095, .77, .82], projection="3d",
                      proj_type="ortho", computed_zorder=False)
    ax.set_box_aspect((1.9, 1.04, 1.02), zoom=1.23)
    ax.view_init(elev=24, azim=-119)
    ax.set(xlim=(temperatures[0], temperatures[-1]), ylim=(powers[-1], powers[0]),
           zlim=(240, 560), xticks=[-10, 0, 10, 20, 30, 35], yticks=powers,
           zticks=[250, 300, 350, 400, 450, 500])
    ax.set_yticklabels([f"{p:.2f}" for p in powers])
    ax.set_xlabel("Ambient temperature (°C)", labelpad=4)
    ax.set_ylabel("Power (W)", labelpad=5)
    ax.tick_params(axis="x", pad=0)
    ax.tick_params(axis="y", pad=1.5)
    ax.tick_params(axis="z", pad=1)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor("white")
        axis.pane.set_edgecolor("#000000")
        axis.pane.set_alpha(1)
        axis.pane.set_linewidth(.6)
        axis.line.set(color="#000000", linewidth=.75)
        axis._axinfo["grid"].update(color="#d8dadb", linewidth=.42)

    # Bilinear shading inside each measured cell. Only measurements get a grid
    # line or marker; the display mesh adds no new samples or extrapolation.
    row_x = subdivide(temperatures, 3)
    row_y = subdivide(powers, 22)
    along_x = np.array([np.interp(row_x, temperatures, row) for row in runtime])
    fine_z = np.column_stack([np.interp(row_y, powers, col) for col in along_x.T])
    fine_x, fine_y = np.meshgrid(row_x, row_y)
    scale = Normalize(float(runtime.min()), float(runtime.max()))
    surface = ax.plot_surface(fine_x, fine_y, fine_z, rstride=1, cstride=1,
                              cmap="viridis", norm=scale, shade=False,
                              linewidth=0, antialiased=False, zorder=2)
    surface.set_edgecolor("face")
    surface.set_linewidth(.28)  # Overlap same-colour edges to suppress white vector seams.
    markers_x, markers_y = np.meshgrid(temperatures, powers)
    for i, p in enumerate(powers):
        ax.plot(temperatures, np.full_like(temperatures, p), runtime[i],
                color="#263438", linewidth=.55, alpha=.72, zorder=3)
    for j, t in enumerate(temperatures):
        ax.plot(np.full_like(powers, t), powers, runtime[:, j],
                color="#263438", linewidth=.5, alpha=.68, zorder=3)
    ax.scatter(markers_x, markers_y, runtime, c="#263438", edgecolors="white",
               s=7.2, linewidths=.35, depthshade=False, zorder=4)
    at_power = np.flatnonzero(np.isclose(powers, 1.0))[0]
    at_temp = np.flatnonzero(np.isclose(temperatures, 10))[0]
    ax.plot(temperatures, np.full_like(temperatures, powers[at_power]), runtime[at_power],
            color="#202423", lw=1.2, zorder=5)
    ax.plot(np.full_like(powers, temperatures[at_temp]), powers, runtime[:, at_temp],
            color="#202423", lw=1.1, linestyle="--", zorder=5)
    for t, p, dx, dy, align in [(-10,1,2,6,"left"), (10,1,0,6,"center"),
                                (30,1,0,6,"center"), (10,1.84,5,5,"left")]:
        val = runtime[np.where(np.isclose(powers,p))[0][0],
                      np.where(np.isclose(temperatures,t))[0][0]]
        ax.scatter(t, p, val, s=20, facecolor="white", edgecolors="#172726",
                   linewidths=1.0, depthshade=False, zorder=6)
        px, py, _ = proj3d.proj_transform(t, p, val, ax.get_proj())
        ax.annotate(f"≈{val:.0f}", (px,py), xytext=(dx,dy), textcoords="offset points",
                    ha=align, va="bottom", color="#1b2023", fontsize=8.5, weight="bold",
                    bbox=dict(facecolor="white", edgecolor="none", alpha=.88, pad=.35),
                    zorder=8, annotation_clip=False)
    for artist in [*ax.lines, *ax.collections]:
        artist.set_clip_on(False)

    cax = fig.add_axes([.082, .266, .024, .516])
    bar = fig.colorbar(surface, cax=cax, orientation="vertical",
                       ticks=[250, 300, 350, 400, 450, 500, 520])
    bar.ax.yaxis.set_ticks_position("right")
    bar.ax.yaxis.set_label_position("left")
    bar.set_label("Runtime (min)", labelpad=6)
    bar.ax.tick_params(length=2.8, pad=2)
    bar.outline.set(edgecolor="black", linewidth=.65)
    bar.solids.set_rasterized(False)
    bar.solids.set_edgecolor("face")
    fig.legend(handles=[Line2D([], [], color="#202423", lw=1.3, label="1.00 W"),
                        Line2D([], [], color="#202423", lw=1.2, linestyle="--", label="10 °C")],
               loc="upper center", bbox_to_anchor=(.63,.99), ncol=2, frameon=False,
               columnspacing=1.9, handlelength=2.0)
    return fig


def draw(input_dir, output):
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 8.3,
                         "axes.labelsize": 8.8, "xtick.labelsize": 7.7,
                         "ytick.labelsize": 7.7, "pdf.fonttype": 42}):
        fig = make_figure(*load_grid(input_dir/"data.csv"))
        output.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output, metadata={"CreationDate":None, "ModDate":None})
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    draw(args.input, args.output)
