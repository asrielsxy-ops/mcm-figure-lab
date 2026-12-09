"""Draw the Bhutan instability profile from printed baselines and display readings."""

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def draw(input_dir, output_dir):
    rows = read_csv(input_dir / "data.csv")
    printed = {r["component"]: float(r["baseline_index_printed"])
               for r in read_csv(input_dir / "reported.csv")}
    labels, baseline, projection = [], [], []
    output_dir.mkdir(parents=True, exist_ok=True)
    with (output_dir / "plotted.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["component", "full_scale_distance_pt", "baseline_distance_pt",
                         "baseline_index", "baseline_source", "projected_2035_distance_pt",
                         "projected_2035_index", "projected_2035_source"])
        for row in rows:
            name = row["component"]
            units_per_point = 10 / float(row["full_scale_distance_pt"])
            base = printed.get(name, float(row["baseline_distance_pt"]) * units_per_point)
            plan = float(row["projected_2035_distance_pt"]) * units_per_point
            labels.append(name)
            baseline.append(base)
            projection.append(plan)
            writer.writerow([name, row["full_scale_distance_pt"], row["baseline_distance_pt"],
                             f"{base:.1f}", "printed baseline" if name in printed else "display reading",
                             row["projected_2035_distance_pt"], f"{plan:.1f}", "display reading"])

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(170 / 25.4, 128 / 25.4))
    fig.subplots_adjust(left=0.03, right=0.97, bottom=0.09, top=0.98)
    ax.set_aspect("equal")
    ax.set_axis_off()
    theta = np.pi / 2 - np.arange(len(labels)) * 2 * np.pi / len(labels)
    spokes = np.stack([np.cos(theta), np.sin(theta)], axis=1)

    def polygon(values):
        points = np.asarray(values).reshape(-1, 1) * spokes
        return np.vstack([points, points[0]]).T

    for level in [2, 4, 6, 8, 10]:
        is_outer = level == 10
        ax.plot(*polygon([level] * len(labels)), color="#52646C" if is_outer else "#BFCBD0",
                linewidth=0.86 if is_outer else 0.58, zorder=1)
    for i, (x, y) in enumerate(spokes):
        ax.plot([0, 10*x], [0, 10*y], color="#B5C0C6", linewidth=0.56, zorder=1)
        name = labels[i].replace("Disaster susceptibility", "Disaster\nsusceptibility")
        ha = "center" if abs(x) < 0.1 else ("left" if x > 0 else "right")
        va = "bottom" if y > 0.9 else ("top" if y < -0.9 else "center")
        ax.text(10.53*x, 10.53*y, name, ha=ha, va=va, fontsize=9.2, color="#182A34")
    base_color, plan_color = "#007BB2", "#C95613"
    for values, color, style, marker, label in [
        (baseline, base_color, "-", "o", "Baseline"),
        (projection, plan_color, "--", "D", "2035 projection")
    ]:
        coords = polygon(values)
        ax.fill(*coords, color=color, alpha=0.075, linewidth=0, zorder=2)
        ax.plot(*coords, color=color, linestyle=style, linewidth=1.45, marker=marker,
                markerfacecolor="white" if marker == "o" else color, markeredgewidth=0.85,
                markersize=4.3 if marker == "o" else 3.4, label=label, zorder=3)

    for level in [0, 2, 4, 6, 8, 10]:
        # Place tick labels on the upper right spoke, clear of the top-axis data.
        x, y = level * spokes[1]
        ax.annotate(str(level), (x, y), xytext=(-1, 4), textcoords="offset points",
                    ha="right", va="bottom", fontsize=7.3, color="#42515B",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.2})
    annotation_offsets = {
        "Social": [(-6, -3, "right"), (3, 5, "left")],
        "Environmental": [(-6, -4, "right"), (6, -4, "left")],
    }
    for name, pairs in annotation_offsets.items():
        axis = labels.index(name)
        for series, color, (dx, dy, ha) in zip([baseline, projection], [base_color, plan_color], pairs):
            val = series[axis]
            ax.annotate(f"{val:.1f}", val * spokes[axis], xytext=(dx, dy),
                        textcoords="offset points", ha=ha, va="center", fontsize=8,
                        color=color, fontweight="bold",
                        bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.4})
    ax.set_xlim(-15.2, 15.2)
    ax.set_ylim(-11.8, 11.7)
    fig.legend(*ax.get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.5, 0.015),
               ncol=2, frameon=False, fontsize=9, handlelength=2.5, columnspacing=2)
    fig.savefig(output_dir / "chart.pdf", metadata={"Title": "Bhutan instability profile"})
    fig.savefig(output_dir / "chart.png", dpi=300, facecolor="white")
    plt.close(fig)
    social, env = labels.index("Social"), labels.index("Environmental")
    caption = (
        "**Bhutan’s instability indices at baseline and under the 2035 plan projection.** "
        "Each spoke uses the same 0–10 scale, with larger values indicating greater instability. "
        f"Five components improve. Social instability shows the largest decline, from "
        f"{baseline[social]:.1f} to approximately {projection[social]:.1f} "
        f"(about {baseline[social] - projection[social]:.1f} index points). The environmental "
        f"index is the only one to rise, from about {baseline[env]:.1f} to {projection[env]:.1f}. "
        "Institutional and social baseline indices come from the printed text. All other baseline "
        "indices and all 2035 projections were estimated from calibrated radial distances. "
        "A ±0.5-point reading tolerance corresponds to approximately ±0.045 index points per "
        "measured vertex, or up to ±0.09 for a difference between two measured vertices.\n")
    (output_dir / "caption.md").write_text(caption, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    draw(args.input_dir, args.output_dir)
