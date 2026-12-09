"""Draw the Q06 ranking from the supplied score table."""

import argparse
import csv
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator, StrMethodFormatter


def draw(input_dir, output_dir):
    with (input_dir / "data.csv").open(encoding="utf-8-sig", newline="") as src:
        ranking = sorted(
            ((row["coach"], Decimal(row["reported_score"])) for row in csv.DictReader(src)),
            key=lambda entry: entry[1],
            reverse=True,
        )
    gaps = [a[1] - b[1] for a, b in zip(ranking, ranking[1:])]
    closest = gaps.index(min(gaps))
    output_dir.mkdir(parents=True, exist_ok=True)

    with (output_dir / "plotted.csv").open("w", encoding="utf-8", newline="") as dest:
        writer = csv.writer(dest)
        writer.writerow(["rank", "coach", "reported_score", "gap_to_next_rank"])
        for index, (name, score) in enumerate(ranking):
            writer.writerow([index + 1, name, f"{score:.3f}",
                             f"{gaps[index]:.3f}" if index < len(gaps) else ""])

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.5,
        "pdf.fonttype": 42,
        "axes.linewidth": 0.75,
        "axes.edgecolor": "black",
        "xtick.labelsize": 8,
    })
    fig, ax = plt.subplots(figsize=(170 / 25.4, 126 / 25.4))
    fig.subplots_adjust(left=0.238, right=0.980, bottom=0.118, top=0.979)
    base_color, lead_color, close_color = "#198BC2", "#155BB0", "#CA5D10"
    scores = [float(score) for _, score in ranking]
    colors = [base_color] * len(ranking)
    for index, color in [(0, lead_color), (closest, close_color)]:
        colors[index:index + 2] = [color, color]

    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#D9DFE4", linewidth=0.48)
    ax.barh(range(len(scores)), scores, height=0.61, color=colors, linewidth=0)
    ax.set_ylim(len(ranking) - 0.36, -0.64)
    ax.set_xlim(0, scores[0] + 0.233)
    ax.xaxis.set_major_locator(MultipleLocator(0.2))
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:.1f}"))
    ax.set_xlabel("Model score (unitless)", labelpad=6)
    names = [f"{index + 1}.  {name}" for index, (name, _) in enumerate(ranking)]
    ax.set_yticks(range(len(names)), labels=names)
    ax.tick_params(axis="y", length=0, pad=5)
    ax.tick_params(axis="x", direction="out", length=3, width=0.65, pad=4)
    for spine in ax.spines.values():
        spine.set(color="#000000", linewidth=0.75, linestyle="-", alpha=1)
    for index, (_, score) in enumerate(ranking):
        weight = "bold" if index in (0, 1, closest, closest + 1) else "normal"
        ax.annotate(f"{score:.3f}", (float(score), index), xytext=(3, 0),
                    textcoords="offset points", ha="left", va="center",
                    fontsize=8, fontweight=weight, color="#172532",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.3})

    for upper, color in [(0, lead_color), (closest, close_color)]:
        x = scores[upper] + 0.110
        ax.plot([x - 0.011, x, x, x - 0.011],
                [upper, upper, upper + 1, upper + 1], color=color, linewidth=0.85)
        ax.annotate(f"Δ {gaps[upper]:.3f}", (x, upper + 0.5),
                    xytext=(3, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=7.6, color="#172532",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.3})

    fig.savefig(output_dir / "chart.pdf", metadata={"Title": "College basketball coaching model scores"})
    fig.savefig(output_dir / "chart.png", dpi=300, facecolor="white")
    plt.close(fig)
    first, second = ranking[:2]
    close_first, close_second = ranking[closest:closest + 2]
    caption = (
        f"**College basketball coaches ranked by model score.** "
        f"{first[0]} ({first[1]:.3f}) leads {second[0]} ({second[1]:.3f}) "
        f"by {gaps[0]:.3f}. Of the {len(gaps)} adjacent pairs, the smallest gap "
        f"is {gaps[closest]:.3f}, between {close_first[0]} ({close_first[1]:.3f}) "
        f"and {close_second[0]} ({close_second[1]:.3f}). Brackets mark both "
        f"differences. Scores are unitless and come from the study’s published "
        f"table. Differences are calculated from its three-decimal entries.\n"
    )
    (output_dir / "caption.md").write_text(caption, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    draw(args.input_dir, args.output_dir)
