"""Plot an orthographic response surface at the supplied sampling resolution."""

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.lines import Line2D
import numpy as np
from mpl_toolkits.mplot3d import proj3d


TEMP_COLOR = "#B64915"
POWER_COLOR = "#00699D"


def load_grid(csv_path):
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        samples = {(float(r["ambient_temperature_C"]), float(r["system_power_W"])):
                   float(r["time_to_empty_min"])
                   for r in csv.DictReader(stream)}
    temperatures = np.array(sorted({t for t, _ in samples}))
    powers = np.array(sorted({p for _, p in samples}))
    life = np.array([[samples.get((t, p), np.nan) for t in temperatures]
                     for p in powers])
    return temperatures, powers, life


def draw(input_dir, output):
    temperatures, powers, life = load_grid(input_dir / "data.csv")
    tmesh, pmesh = np.meshgrid(temperatures, powers)
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8, "axes.labelsize": 9,
        "xtick.labelsize": 7.6, "ytick.labelsize": 7.6, "pdf.fonttype": 42,
    })
    fig = plt.figure(figsize=(160 / 25.4, 108 / 25.4), facecolor="white")
    ax = fig.add_axes([-0.04, 0.105, 1.12, 0.865], projection="3d",
                      proj_type="ortho", computed_zorder=False)
    ax.set_box_aspect((2.05, 0.95, 1.1), zoom=1.19)
    ax.view_init(elev=24, azim=-105)
    ax.set_xlim(temperatures[0], temperatures[-1])
    ax.set_ylim(powers[-1], powers[0])
    bottom = 50 * np.floor(np.nanmin(life) / 50)
    top = 50 * np.ceil(np.nanmax(life) / 50)
    ax.set_zlim(bottom, top + 0.055 * (top - bottom))
    ax.set_xticks([-10, 0, 10, 20, 30, 35])
    ax.set_yticks(powers, labels=[f"{p:.2f}" for p in powers])
    ax.set_zticks(np.arange(bottom, top + 1, 50))
    ax.set_xlabel("Ambient temperature (°C)", labelpad=5)
    ax.set_ylabel("Power (W)", labelpad=4)
    ax.set_zlabel("Time to empty (min)", labelpad=4)
    ax.tick_params(axis="x", pad=1.6, labelsize=7.6)
    ax.tick_params(axis="y", pad=3, labelsize=7.6)
    ax.tick_params(axis="z", pad=0, labelsize=7.6)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor("white")
        axis.pane.set_edgecolor("#000000")
        axis.pane.set_linewidth(0.5)
        axis.pane.set_alpha(1)
        axis.line.set(color="black", linewidth=0.75)
        axis._axinfo["grid"].update(color="#DBDFE1", linewidth=0.45,
                                     linestyle="-")

    cmap = LinearSegmentedColormap.from_list("sheet", ["#DAECED", "#A3CCD8"])
    scale = Normalize(vmin=np.nanmin(life), vmax=np.nanmax(life))
    cell_levels = (life[:-1, :-1] + life[1:, :-1] +
                   life[:-1, 1:] + life[1:, 1:]) / 4
    facecolors = cmap(scale(cell_levels))
    facecolors[~np.isfinite(cell_levels), 3] = 0
    ax.plot_surface(tmesh, pmesh, life, rstride=1, cstride=1, shade=False,
                    facecolors=facecolors, edgecolor="none", linewidth=0,
                    antialiased=False, zorder=2)
    for index in range(len(powers)):
        ax.plot(temperatures, pmesh[index], life[index], color="#48717D",
                linewidth=0.85, zorder=3)
    for index in range(len(temperatures)):
        ax.plot(tmesh[:, index], powers, life[:, index], color="#6A9099",
                linewidth=0.55, zorder=3)
    ax.scatter(tmesh, pmesh, life, s=8, c="#456571", edgecolors="white",
               linewidths=0.25, depthshade=False, zorder=4)
    t_index = list(temperatures).index(10)
    p_index = list(powers).index(1)
    ax.plot(temperatures, pmesh[p_index], life[p_index], color=TEMP_COLOR,
            linewidth=1.85, marker="o", markersize=2.1, zorder=5)
    ax.plot(tmesh[:, t_index], powers, life[:, t_index], color=POWER_COLOR,
            linewidth=1.75, marker="o", markersize=2.1, zorder=5)

    anchors = [
        (-10, 1, TEMP_COLOR, (5, 7), "left", "bottom"),
        (10, 1, TEMP_COLOR, (-1, 7), "center", "bottom"),
        (30, 1, TEMP_COLOR, (0, 7), "center", "bottom"),
        (10, 1.84, POWER_COLOR, (6, 3), "left", "bottom"),
    ]
    for t, p, color, offset, h_align, v_align in anchors:
        z = life[list(powers).index(p), list(temperatures).index(t)]
        ax.scatter(t, p, z, s=19, facecolor="white", edgecolor=color,
                   linewidth=1.2, depthshade=False, zorder=6)
        x2, y2, _ = proj3d.proj_transform(t, p, z, ax.get_proj())
        ax.annotate(f"{z:.0f}", (x2, y2), xytext=offset,
                    textcoords="offset points", ha=h_align, va=v_align,
                    color=color, weight="bold", fontsize=8.8, zorder=8,
                    annotation_clip=False)
    for artist in [*ax.lines, *ax.collections]:
        artist.set_clip_on(False)
    fig.legend(handles=[Line2D([], [], color=TEMP_COLOR, linewidth=1.85, label="1.00 W"),
                       Line2D([], [], color=POWER_COLOR, linewidth=1.75, label="10 °C")],
              loc="upper center", bbox_to_anchor=(0.50, 0.99), ncol=2,
              handlelength=2.4, columnspacing=2.4, frameon=False, fontsize=8.5)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    draw(args.input, args.output)
