"""Reconstruct annual boxes from calibrated display coordinates."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator


def percent(y):
    return 10 + (440.610 - float(y)) * 15 / (440.610 - 365.247)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def draw(input_dir, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    quantiles = {
        "whislo": "regular_lower_y", "q1": "quartile_25_y", "med": "median_y",
        "q3": "quartile_75_y", "whishi": "regular_upper_y",
    }
    boxes, years, plotted = [], [], []
    isolated = defaultdict(list)
    for row in sorted(read_csv(input_dir / "data.csv"), key=lambda r: int(r["year"])):
        year = int(row["year"])
        years.append(year)
        box = {stat: percent(row[field]) for stat, field in quantiles.items()}
        boxes.append(box)
        for stat, field in quantiles.items():
            plotted.append([year, field.removesuffix("_y"), row[field], f"{box[stat]:.1f}", "display reading"])
    for row in read_csv(input_dir / "isolated.csv"):
        year = int(row["year"])
        value = percent(row["isolated_y"])
        isolated[year].append(value)
        plotted.append([year, "isolated", row["isolated_y"], f"{value:.1f}", "display reading"])
    for year, value in [(1, 18), (5, 20)]:
        plotted.append([year, "median_in_caption", "", value, "rounded prose"])
    with (output_dir / "plotted.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["model_year", "statistic", "vertical_coordinate_pt", "turnover_pct", "source"])
        writer.writerows(plotted)

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42,
                         "axes.edgecolor": "black", "axes.linewidth": 0.75})
    fig, ax = plt.subplots(figsize=(170 / 25.4, 102 / 25.4))
    fig.subplots_adjust(left=0.111, right=0.976, bottom=0.155, top=0.958)
    outline = "#006D80"
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DFE5E8", linewidth=0.52)
    ax.bxp(boxes, positions=years, widths=0.48, showfliers=False, patch_artist=True,
           boxprops={"facecolor": "#67CABB", "edgecolor": outline, "linewidth": 1.05},
           whiskerprops={"color": outline, "linewidth": 1.15},
           capprops={"color": outline, "linewidth": 1.15},
           medianprops={"color": "#173C52", "linewidth": 1.75})
    for year, box in zip(years, boxes):
        ax.annotate(f"{box['med']:.1f}", (year + 0.24, box["med"]), xytext=(4, 0),
                    textcoords="offset points", ha="left", va="center", color="#173C52",
                    fontsize=8.2, bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.4})
    for year, values in isolated.items():
        # Separate nearby glyphs horizontally. Their vertical coordinates retain the readings.
        offsets = [0.11 * (i - (len(values) - 1) / 2) for i in range(len(values))]
        ax.scatter([year + dx for dx in offsets], values, s=23, facecolor="white",
                   edgecolor="#963B0E", linewidth=1.05, zorder=4)
    ax.set_xlim(0.46, 5.62)
    ax.set_ylim(10, 31.4)
    ax.set_xticks(years, labels=[str(year) for year in years])
    ax.yaxis.set_major_locator(MultipleLocator(5))
    ax.set_xlabel("Model year", labelpad=6)
    ax.set_ylabel("Employee turnover rate (%)", labelpad=7)
    ax.tick_params(direction="out", length=3, width=0.7, pad=4)
    fig.savefig(output_dir / "chart.pdf", metadata={"Title": "Modeled employee turnover by year"})
    fig.savefig(output_dir / "chart.png", dpi=300, facecolor="white")
    plt.close(fig)

    fourth, fifth = boxes[years.index(4)], boxes[years.index(5)]
    iqrs = [box["q3"] - box["q1"] for box in boxes]
    overlap_lo, overlap_hi = max(fourth["q1"], fifth["q1"]), min(fourth["q3"], fifth["q3"])
    caption = (
        "**Modeled employee turnover over five years.** Boxes show the middle 50%, dark bars give "
        "medians, whiskers end at the published non-isolated bounds, and open circles mark isolated "
        "readings. The three circles in year 1 are offset horizontally for visibility. "
        f"From year 4 to 5 the median rises by about {fifth['med'] - fourth['med']:.1f} percentage "
        f"points. Their middle halves overlap from about {overlap_lo:.1f}% to {overlap_hi:.1f}%. "
        f"Estimated interquartile ranges are {', '.join(f'{v:.1f}' for v in iqrs)} percentage points "
        "in year order. Year 4 has the widest central estimate, narrowly ahead of year 3. "
        "There are three high isolated readings in year 1 and one in year 5. "
        "Calibration of the display gives about ±0.05 percentage points per reading and up to "
        "±0.10 for a difference. The study rounds the first and final medians to 18% and 20% in prose. "
        "The underlying simulation samples and whisker rule are unavailable.\n")
    (output_dir / "caption.md").write_text(caption, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    draw(args.input_dir, args.output_dir)
