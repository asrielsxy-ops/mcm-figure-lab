"""重绘 2024 MCM C 题 2401445 队第 6 页图 3。

运行 python redraw.py 可从包内的汇总表重绘。传入 --points 原始逐点 CSV
则从逐分记录重算两个汇总表的数据。说明与来源见 README.txt。
"""

import argparse
import csv
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

HERE = Path(__file__).resolve().parent
FIELDS = ["serve_width", "serve_depth", "speed_mph", "return_depth"]
COLORS = ["#CEE1F0", "#76B5D7", "#2878B4", "#0A3064"]
MISSING = {"NA", ""}


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def from_points(path):
    rows = table(path)
    counts = Counter()
    points = Counter()
    speeds_missing = Counter()
    players = {}
    for row in rows:
        match = row["match_id"]
        points[match] += 1
        players[match] = (row["player1"], row["player2"])
        for field in FIELDS:
            if row[field].strip().upper() in MISSING:
                counts[field] += 1
        if row["speed_mph"].strip().upper() in MISSING:
            speeds_missing[match] += 1
    counts_table = [
        dict(field=field, missing_points=counts[field], points=len(rows), matches=len(points))
        for field in FIELDS
    ]
    matches_table = [
        dict(match_id=match, player1=players[match][0], player2=players[match][1],
             speed_missing=speeds_missing[match], points=points[match])
        for match in sorted(points) if speeds_missing[match] == points[match]
    ]
    return counts_table, matches_table


def write_table(path, rows, names):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=names)
        writer.writeheader()
        writer.writerows(rows)


def draw(counts, matches, output, preview):
    by_field = {row["field"]: row for row in counts}
    values = [int(by_field[field]["missing_points"]) for field in FIELDS]
    n_points = int(counts[0]["points"])
    n_matches = int(counts[0]["matches"])
    style = {"font.family":"DejaVu Sans", "font.size":9,
             "pdf.fonttype":42, "axes.linewidth":0.65,
             "text.color":"#182838", "axes.labelcolor":"#182838",
             "xtick.color":"#263846", "ytick.color":"#263846"}
    with plt.rc_context(style):
        fig, ax = plt.subplots(figsize=(7.35, 4.70))
        fig.subplots_adjust(left=.125, right=.977, bottom=.263, top=.866)
        ax.set_axisbelow(True)
        ax.yaxis.grid(True, color="#D7DEE3", linewidth=.50, alpha=.6)
        bars = ax.bar(range(4), values, color=COLORS, width=.75, zorder=3)
        ax.bar_label(bars, labels=[f"{v:,}" for v in values], padding=4,
                     fontsize=9, color="#22394D", fontweight="semibold")
        ax.set_xticks(range(4), FIELDS, rotation=28, ha="right", rotation_mode="anchor")
        ax.set_xlim(-.60, 3.60)
        ax.set_ylim(0, max(values)*1.13)
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        ax.tick_params(length=3, width=.65)
        ax.set_ylabel("Number of missing values", labelpad=9)
        ax.set_title("Columns with missing values", loc="left", fontsize=14,
                     fontweight="semibold", pad=12)
        for spine in ax.spines.values():
            spine.set_color("#8D9BA5")
        if matches:
            lines = ["Matches with no recorded serve speeds"]
            for row in matches:
                names = f"{row['player1']} vs. {row['player2']}"
                lines.append(f"{names}  ·  {row['speed_missing']}/{row['points']} points")
            ax.text(.034, .898, "\n".join(lines), transform=ax.transAxes,
                    ha="left", va="top", fontsize=8.4, linespacing=1.56,
                    color="#25455B", zorder=4,
                    bbox=dict(boxstyle="round,pad=.57", facecolor="white",
                              edgecolor="#387FB0", linewidth=.85, linestyle="--"))
        fig.text(.125, .093,
                 f"2023 Wimbledon featured matches  ·  {n_points:,} points across {n_matches} matches",
                 color="#354957", fontsize=9)
        fig.text(.125, .047,
                 "Reproduction of 2024 MCM Problem C, Team 2401445, Fig. 3. Counts recomputed from point-level data.",
                 color="#526673", fontsize=7.1)
        fig.savefig(output, facecolor="white", metadata={
            "Title":"Wimbledon point data: columns with missing values",
            "Subject":"Reproduction of 2024 MCM C, Team 2401445, p. 6, Fig. 3"})
        if preview:
            fig.savefig(preview, facecolor="white", dpi=165)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--points", type=Path, help="Wimbledon_featured_matches.csv")
    parser.add_argument("--output", type=Path, default=HERE/"网球缺失值.pdf")
    parser.add_argument("--preview", type=Path, help="另存 PNG 预览")
    parser.add_argument("--save-tables", action="store_true",
                        help="从原始数据重算后将汇总表写至脚本目录")
    args = parser.parse_args()
    if args.points:
        counts, matches = from_points(args.points)
        if args.save_tables:
            write_table(HERE/"plot_data.csv", counts, ["field","missing_points","points","matches"])
            write_table(HERE/"match_context.csv", matches,
                        ["match_id","player1","player2","speed_missing","points"])
    else:
        counts, matches = table(HERE/"plot_data.csv"), table(HERE/"match_context.csv")
    draw(counts, matches, args.output, args.preview)


if __name__ == "__main__":
    main()
