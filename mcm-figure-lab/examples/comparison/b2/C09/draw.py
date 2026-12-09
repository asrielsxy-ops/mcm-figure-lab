"""Render the paired tennis accuracy comparison from the digitized table."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon

ROOT = Path(__file__).resolve().parent
plt.rcParams.update({"pdf.fonttype": 42, "font.family": ["Arial", "DejaVu Sans"]})
W, H = 2162, 1322
FACTOR = 72 / 400
BLUE, GREEN = "#5470C6", "#91CC75"
INK, GRID = "#6E7079", "#E0E6F1"


def height(value):
    return 1264.5 - value * 1144


def draw(rows, variant):
    fig = plt.figure(figsize=(W / 400, H / 400))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, W), ylim=(H, 0))
    ax.axis("off")

    def label(x, y, value, size=25, color=INK, **opts):
        ax.text(x, y, value, fontsize=size * FACTOR, color=color, va="center",
                clip_on=False, **opts)

    for n in range(6):
        value = n / 5
        y = height(value)
        ax.plot([75, 2079], [y, y], color=GRID if n else INK,
                lw=FACTOR * (2 if n else 2.1), solid_capstyle="butt", zorder=0)
        label(60, y, f"{value:g}", ha="right")
    for i in range(11):
        x = 75 + 200.4 * i
        ax.plot([x, x], [1264.5, 1273.5], color=INK, lw=2 * FACTOR)
    for i, row in enumerate(rows):
        x = 103 + i * 200.35
        for shift, key, color in [(0, "momentum_based_accuracy_estimate", BLUE),
                                  (79.8, "stochastic_accuracy_estimate", GREEN)]:
            y = height(float(row[key]))
            ax.add_patch(Rectangle((x + shift, y), 66, 1264.5 - y, fc=color, ec="none"))
        label(x + 73, 1290, row["match_id"], ha="center",
              fontweight="bold" if variant and row["match_id"] == "1701" else "normal")
    # The paper labels each reference line to two decimals.
    for rounded_mean, color in [(0.94, BLUE), (0.68, GREEN)]:
        y = height(rounded_mean)
        ax.plot([75, 2064], [y, y], lw=2 * FACTOR, color=color,
                dashes=(3.9, 2.7), dash_capstyle="butt")
        ax.plot(75, y, marker="o", ms=15 * FACTOR, color=color, markeredgewidth=0)
        ax.add_patch(Polygon([(2046,y-11),(2079,y),(2046,y+11),(2054,y)],
                             closed=True, fc=color, ec="none"))
        label(2089, y, f"{rounded_mean:.2f}", size=25, color="#333333", ha="left")
    for x, color, title in [(695, BLUE, "Momentum-Based Model"),
                            (1072, GREEN, "Stochastic Probability Model")]:
        ax.add_patch(FancyBboxPatch((x, 10), 50, 28,
                    boxstyle="round,pad=0,rounding_size=7", ec="none", fc=color))
        label(x+61, 24, title, size=26, color="#333333", ha="left")
    if variant:
        # A single paired-difference glyph, inside the 1701 group.
        last = rows[-1]
        a, b = (float(last[c]) for c in ["momentum_based_accuracy_estimate",
                                         "stochastic_accuracy_estimate"])
        y1, y2 = height(a), height(b)
        x = 1980
        ax.plot([x-7,x,x,x+7], [y1,y1,y2,y2], lw=1.8 * FACTOR, color=INK)
        # Place the value in the open area directly above its pair.
        label(1978, 144, f"≈{100 * (a-b):.1f} pp", size=21, color="#40434A", ha="center")
    fig.savefig(ROOT / ("variant.pdf" if variant else "faithful.pdf"),
                metadata={"CreationDate":None, "ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (ROOT / "data.csv").open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    for variant in (False, True):
        draw(rows, variant)
