"""Draw the published industry shares. Usage: python draw.py INPUT_DIR OUTPUT_DIR."""
from pathlib import Path
import argparse
import csv
from math import cos, radians, sin

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge


# Clockwise order starts at twelve o'clock, following the paper's category order.
PALETTE = {
    "Public": "#28B8BC", "Transportation": "#AE8DCE", "Consumer": "#50A3E1",
    "Energy": "#F8AE71", "Hospitality": "#D07888", "Life science": "#8A97AE",
    "Communications": "#EFCE27", "Media": "#9AB653", "Health": "#A7877C",
    "Education": "#D767AA", "Displayed-label gap": "#F5F4F0", "Financial": "#3371B7",
    "Industrial": "#F3983F", "Services": "#B94B53", "Technology": "#565F87",
    "Retail": "#D7B225",
}


def draw(data_dir, output):
    with (data_dir / "data.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = {r["industry"]: r["published_label"] for r in csv.DictReader(f)}
    bounds = [industry for industry, value in rows.items() if value == "<1%"]
    fixed = {industry: int(value.removesuffix("%")) for industry, value in rows.items()
             if industry not in bounds}
    assert set(bounds) == {"Entertainment", "Research"}
    gap = 100 - sum(fixed.values())
    assert len(fixed) == 15 and gap == 1
    assert set(PALETTE) == set(fixed) | {"Displayed-label gap"}
    values = {**fixed, "Displayed-label gap": gap}
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "font.size": 8.2, "hatch.linewidth": .55})
    fig, ax = plt.subplots(figsize=(170 / 25.4, 115 / 25.4))
    fig.subplots_adjust(left=.015, right=.99, bottom=.03, top=.985)
    ax.set(xlim=(-1.06, 2.03), ylim=(-1.06, 1.06), aspect="equal")
    ax.axis("off")
    records, exterior = [], []
    angle = 90
    for industry, color in PALETTE.items():
        value = values[industry]
        end = angle - 3.6 * value
        mid = radians((angle + end) / 2)
        x, y = cos(mid), sin(mid)
        is_gap = industry == "Displayed-label gap"
        sector = Wedge((0, 0), 1, end, angle, width=.575, facecolor=color,
                       edgecolor="white", linewidth=1)
        ax.add_patch(sector)
        if is_gap:
            ax.add_patch(Wedge((0, 0), .995, end+.12, angle-.12, width=.565,
                               facecolor="none", edgecolor="#545452", hatch="////",
                               linewidth=0))
        if value >= 7 or industry in {"Consumer", "Energy"}:
            dark = industry in {"Financial", "Services", "Technology"}
            radius = .81 if value == 5 else .72
            ax.text(radius*x, radius*y, f"{industry}\n{value}%", ha="center", va="center",
                    color="white" if dark else "#201D1B", linespacing=1.18,
                    fontsize=8.0 if value == 5 else 8.7,
                    fontweight="bold" if value == 15 else "normal")
        else:
            name = "Display gap" if is_gap else industry
            exterior.append((x, y, f"{name}  {value}%", color if not is_gap else "#73736C"))
        records.append([industry, rows.get(industry, ""), value * 3.6,
                        "unassigned geometry" if is_gap else "printed integer percentage"])
        angle = end
    assert abs(angle + 270) < 1e-9
    # Distribute labels vertically in source order and keep leaders from crossing.
    for i, (x, y, label, color) in enumerate(exterior):
        level = .89 - i * 1.66 / (len(exterior) - 1)
        ax.plot([1.006*x, 1.04*x, 1.17, 1.23],
                [1.006*y, 1.04*y, level, level], color=color, linewidth=.85)
        ax.text(1.265, level, label, ha="left", va="center", color="#252522",
                fontsize=8.5)
    ax.text(0, .12, "Upper bounds", ha="center", va="center",
            color="#4A4846", fontsize=8.2, fontweight="bold")
    for industry, y_text in zip(sorted(bounds), [-.003, -.115]):
        ax.text(0, y_text, f"{industry} <1%", ha="center", va="center",
                color="#252522", fontsize=8)
        records.append([industry, rows[industry], "", "published upper bound only"])
    fig.savefig(output / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(output / "chart.png", dpi=220)
    plt.close(fig)
    with (output / "plotted.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["item", "published_label", "angle_degrees", "source_or_role"])
        for name, label, deg, source in records:
            writer.writerow([name, label, f"{deg:.1f}" if deg != "" else "", source])
    (output / "caption.md").write_text(
        "Shares of reported breach costs by industry. Financial and industrial each account "
        "for a reported 15%. The 15 printed integer percentages add to 99%. Each percentage "
        "point spans 3.6 degrees. The hatched display gap closes the circle and has no industry "
        "assignment. Entertainment and research were each reported only as <1%; their exact "
        "shares and combined share are unknown. Their labels in the centre have no angular "
        "encoding. The original exhibit used radial lengths for its industry labels.\n",
        encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    draw(args.input_dir, args.output_dir)
