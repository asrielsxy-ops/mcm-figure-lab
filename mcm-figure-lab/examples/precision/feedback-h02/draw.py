"""Draw the archived EV-adoption traces. Usage: python draw.py INPUT_DIR OUTPUT_DIR"""

import argparse
import csv
from math import ceil, floor
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


NETWORKS = {"Growing network": "#17658a", "Current network": "#a44820"}
DARK = "#343c40"
SHARED = "#62656a"
PIXEL_TOLERANCE = 2


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def axis_map(calibration, coordinate):
    axis = [r for r in calibration if r["coordinate"] == coordinate]
    first, last = sorted(axis, key=lambda r: float(r["reference_value"]))
    p0, p1 = map(float, (first["page_pixel"], last["page_pixel"]))
    v0, v1 = map(float, (first["reference_value"], last["reference_value"]))
    step = (v1 - v0) / (p1 - p0)
    return lambda pixel: v0 + (float(pixel) - p0) * step, abs(step)

def local_interval(rows, nominal_t, dx, dy):
    """Bound a locally linear, individually visible trace over a picking window."""
    t = np.array([r["t"] for r in rows])
    i = np.array([r["i"] for r in rows])
    if not np.all(np.diff(t) > 0):
        raise ValueError("Visible samples must be ordered by increasing time")
    left, right = nominal_t - dx, nominal_t + dx
    if left < t[0] or right > t[-1]:
        return None
    knots = np.r_[left, t[(left < t) & (t < right)], right]
    trace = np.interp(knots, t, i)
    return dict(nominal_t=nominal_t, interpolated_i=float(np.interp(nominal_t,t,i)),
                t_low=left, t_high=right, trace_min=float(trace.min()), trace_max=float(trace.max()),
                i_low=max(0.,float(trace.min())-dy), i_high=min(1.,float(trace.max())+dy))

def rounded_range(record):
    # Round outwards so the printed interval still covers the calculated envelope.
    return f"{floor(100*record['i_low'])/100:.2f}–{ceil(100*record['i_high'])/100:.2f}"


def main(source, output):
    output.mkdir(parents=True, exist_ok=True)
    calibration = read_rows(source / "calibration.csv")
    xmap, x_step = axis_map(calibration, "x")
    ymap, y_step = axis_map(calibration, "y")
    points = read_rows(source / "data.csv")
    for row in points:
        row.update(source="data.csv", t=xmap(row["page_x_px"]), i=ymap(row["page_y_px"]))
    dx, dy = PIXEL_TOLERANCE*x_step, PIXEL_TOLERANCE*y_step
    by_network = {name: [r for r in points if r["source_series"] == name
                         and r["visibility"] == "individually_visible"] for name in NETWORKS}
    intervals = {}
    estimates = []
    for network, rows in by_network.items():
        for row in rows:
            nominal = float(row["requested_t"])
            estimate = local_interval(rows, nominal, dx, dy)
            if estimate is None:
                continue  # No two-sided support beyond the first/last visible column.
            record = dict(series=network, picked_x_px=row["page_x_px"], picked_t=row["t"],
                          picked_i=row["i"], tolerance_x_px=PIXEL_TOLERANCE,
                          tolerance_y_px=PIXEL_TOLERANCE, **estimate)
            estimates.append(record)
            if nominal == 20:
                intervals[network] = record
    if set(intervals) != set(NETWORKS):
        raise ValueError("Both comparison points require neighboring visible samples")
    with (output / "reading_bounds.csv").open("w", encoding="utf8", newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=list(estimates[0]))
        writer.writeheader()
        writer.writerows(estimates)
    milestones = read_rows(source / "printed.csv")
    for row in milestones:
        row.update(source="printed.csv", visibility="printed_marker",
                   t=row["printed_t"], i=row["printed_i"])
    fields = ["source_series", "source", "visibility", "requested_t", "page_x_px",
              "page_y_px", "printed_t", "printed_i", "t", "i"]
    with (output / "plotted.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(points + milestones)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                         "text.color": DARK, "axes.labelcolor": DARK,
                         "xtick.color": DARK, "ytick.color": DARK,
                         "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(170 / 25.4, 93 / 25.4))
    fig.subplots_adjust(left=.100, right=.973, bottom=.160, top=.845)
    ax.set(xlim=(0, 350), ylim=(-.025, 1.14), xlabel="Simulation time, $t$",
           ylabel="EV adoption proportion, $i$", xticks=[0, 20, 50, 100, 150, 200, 250, 300, 350],
           yticks=[0, .25, .5, .75, 1], yticklabels=["0", "0.25", "0.50", "0.75", "1"])
    ax.set_axisbelow(True)
    ax.hlines([0, .25, .50, .75], 0, 350, color="#e4e7e7", linewidth=.65, zorder=0)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set(color="#000000",linewidth=.9,linestyle="-",alpha=1)
    ax.tick_params(length=3, width=.75, color="#000000")

    for network, color in NETWORKS.items():
        visible = by_network[network]
        ax.plot([r["t"] for r in visible], [r["i"] for r in visible],
                color=color, linewidth=1.5, marker="o", markersize=2.6, zorder=3)
    target_x = 20.
    ax.vlines(target_x, intervals["Current network"]["interpolated_i"], intervals["Growing network"]["interpolated_i"],
              color="#b1b8ba", linewidth=.7, linestyle=(0, (2, 3)), zorder=1)
    for (network, r), label_xy in zip(intervals.items(), [(65, .80), (76, .11)]):
        color = NETWORKS[network]
        center = r["interpolated_i"]
        ax.errorbar(target_x, center, yerr=[[center-r["i_low"]],[r["i_high"]-center]],
                    fmt="o", mfc="white", mec=color, ecolor=color, mew=1.05, ms=3.4,
                    capsize=3.8, elinewidth=1, zorder=5)
        ax.annotate(rounded_range(r), (target_x, center), xytext=label_xy,
                    color=color, va="center", fontsize=9, fontweight="bold",
                    bbox=dict(facecolor="white", edgecolor="none", pad=1),
                    arrowprops=dict(arrowstyle="-", lw=.75, color=color, shrinkB=3))

    for r in milestones:
        color = NETWORKS[r["source_series"]]
        t, i = float(r["t"]), float(r["i"])
        ax.scatter(t, i, marker="D", color=color, s=24, zorder=4)
        ax.annotate(f"({r['printed_t']}, {r['printed_i']})", (t, i),
                    xytext=(0, 6), textcoords="offset points", va="bottom",
                    ha="center", color=color, fontweight="bold", fontsize=8.5)
    shared = [r for r in points if r["visibility"] == "shared_visible"]
    ax.scatter([r["t"] for r in shared], [r["i"] for r in shared],
               marker="s", facecolors="white", edgecolors=SHARED,
               linewidths=1.2, s=24, zorder=4)
    handles = [Line2D([], [], color=c, marker="o", lw=1.5, markersize=3, label=n)
               for n, c in NETWORKS.items()]
    handles.extend([Line2D([], [], linestyle="none", marker="D", color=DARK,
                           markersize=4.5, label="Printed milestone"),
                    Line2D([], [], linestyle="none", marker="s", color=SHARED,
                           markerfacecolor="white", markersize=4.7, label="Unresolved trace")])
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(.53, .977),
               frameon=False, ncol=4, handlelength=1.5, handletextpad=.45,
               columnspacing=1.2, fontsize=8.3)
    fig.savefig(output / "revised.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(output / "revised.png", dpi=300)
    plt.close(fig)

    printed = {r["source_series"]: r for r in milestones}
    grow, current = [printed[n]["printed_t"] for n in NETWORKS]
    difference = float(current) - float(grow)
    late_times = ", ".join(str(round(r["t"])) for r in shared)
    growing, existing = (intervals[n] for n in NETWORKS)
    caption = (
        "**Electric-vehicle adoption under two charging networks.** "
        f"The selected column maps to $t≈{growing['picked_t']:.2f}$, with displayed readings "
        f"of approximately {growing['picked_i']:.2f} and {existing['picked_i']:.2f}. "
        f"At nominal $t=20$, interpolating adjacent visible readings gives about "
        f"{growing['interpolated_i']:.2f} and {existing['interpolated_i']:.2f}. The whiskers and ranges "
        f"({rounded_range(growing)} and {rounded_range(existing)}) show the digitization envelope under a "
        f"±{PIXEL_TOLERANCE}-pixel tolerance on both coordinates. Lines join visible readings. "
        f"The printed markers place $i=1$ at {grow} and {current}, respectively, "
        f"a difference of {difference:g} simulation time units (unit unspecified). "
        f"The accompanying narrative instead assigns {int(grow)} to the current network and "
        f"describes {int(current)} as a reduction for the growing network. "
        f"At $t≈{late_times}$, only one trace is visible near $i=1$. "
        "Separate late values, their exact difference and the onset of overlap are unrecoverable. "
        f"Linear axis calibration gives {x_step:.2f} time units and {y_step:.4f} proportion per pixel. "
        f"Over $t=20±{dx:.2f}$, both interval edges and all interior trace vertices enter the local "
        f"piecewise-linear minimum and maximum. These are expanded by ±{dy:.4f} vertically, then rounded "
        "outward to hundredths. These deterministic reading ranges assume fixed calibration anchors.\n"
    )
    (output / "caption.md").write_text(caption, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    main(args.input_dir, args.output_dir)
