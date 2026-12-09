"""Plot sampled completion times against the two freight-model inputs."""

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize
from matplotlib.ticker import FormatStrFormatter


def read_grid(input_dir):
    samples = {}
    with (input_dir / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = (float(row["elevator_allocation_fraction"]),
                   int(row["bc_accumulation_limit"]))
            if key in samples:
                raise ValueError(f"Duplicate input pair: {key}")
            samples[key] = float(row["completion_years"])
    shares = np.array(sorted({s for s, limit in samples}))
    limits = np.array(sorted({limit for s, limit in samples}))
    if min(len(shares), len(limits)) < 2 or len(samples) != len(shares) * len(limits):
        raise ValueError("A complete two-dimensional sampling grid is required.")
    years = np.array([[samples[s, limit] for limit in limits] for s in shares])
    return shares, limits, years


def draw(input_dir, output):
    shares, limits, times = read_grid(input_dir)
    x = limits / 1000
    # Match the reference palette. The plot and colorbar stop at the sampled values.
    cmap = plt.get_cmap("viridis_r")
    norm = Normalize(90, 910)
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42,
        "axes.labelsize": 10.0, "axes.linewidth": 0.8, "axes.edgecolor": "#000000",
        "xtick.labelsize": 8.4, "ytick.labelsize": 8.4,
    })
    fig = plt.figure(figsize=(160 / 25.4, 107 / 25.4), facecolor="white")
    ax = fig.add_axes([0.125, 0.146, 0.70, 0.820])
    color_ax = fig.add_axes([0.854, 0.146, 0.022, 0.820])
    mesh = ax.contourf(x, shares, times, levels=np.linspace(times.min(), times.max(), 100),
                       cmap=cmap, norm=norm, antialiased=False)
    # Cover subpixel seams between adjacent vector-filled bands in PDF viewers.
    mesh.set_edgecolor("face")
    mesh.set_linewidth(.22)
    ax.set(xlim=(x.min(), x.max()), ylim=(shares.min(), shares.max()),
           xlabel="Cumulative black carbon limit (×10³)", ylabel="Elevator share, α")
    xticks = [v / 1000 for v in limits if v % 20000 == 0]
    yticks = [s for s in shares if s in (shares[0], shares[-1]) or
              np.isclose(10 * s, np.round(10 * s))]
    ax.set_xticks(xticks)
    ax.set_yticks(yticks)
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    ax.tick_params(length=3, width=0.7, pad=3.6)
    ax.xaxis.labelpad = 8
    ax.yaxis.labelpad = 5.7
    for spine in ax.spines.values():
        spine.set(color="#000000", linewidth=0.8, linestyle="-", alpha=1)

    # Label the level sets themselves, including the two separate 200-year branches.
    contour_levels = [100, 200, 300, 400, 500]
    contours = ax.contour(x, shares, times, levels=contour_levels,
                          colors=["#34442b", "#334a35", "#254c48", "#153c3c", "white"],
                          linewidths=.8)
    ax.clabel(contours, fmt="%d", fontsize=8, inline=True, inline_spacing=3,
              manual=[(150,.42), (110,.84), (68,.34), (48,.25), (37,.17), (32,.083)])
    cb = fig.colorbar(mesh, cax=color_ax, ticks=[100,200,300,400,500])
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor("face")
    cb.set_label("Completion time (years)", labelpad=6)
    cb.ax.tick_params(length=3, width=0.7, pad=3)
    cb.outline.set(edgecolor="#000000", linewidth=0.7, linestyle="-", alpha=1)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    draw(options.input, options.output)
