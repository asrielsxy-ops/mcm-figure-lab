"""Draw all 45 published lower-triangle correlations as editable PDF vectors."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
ORDER = ["Year", "N_A", "N_E", "AAPI", "SP", "HS", "N_G", "N_S", "N_B", "Total"]
S = 1 / 3  # One source-image pixel in PDF points.
plt.rcParams.update({"pdf.fonttype":42, "font.family":["Arial", "DejaVu Sans"]})


def draw(rows, style, variant):
    fig = plt.figure(figsize=(969/216, 807/216))
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0,969), ylim=(807,0))
    ax.axis("off")

    def label(x, y, text, fontsize=12.5, **opts):
        ax.text(x, y, text, va="center", fontsize=fontsize * S, **opts)

    for row, color in zip(rows, style["cell_colors"]):
        i, j = ORDER.index(row["variable_1"]), ORDER.index(row["variable_2"])
        x, y = 52 + j * 74.95, 18 + i * 75
        ax.add_patch(Rectangle((x,y), 74.95, 75, fc=color, ec="white", lw=1.1*S))
        v = float(row["reported_correlation"])
        key = (row["variable_1"], row["variable_2"])
        emphasize = variant and key in {("N_G","N_A"), ("Total","N_A"), ("AAPI","Year")}
        label(x + 37.47, y + 37.5, f"{v:.2f}".replace("-", "−"), ha="center",
              fontsize=14 if emphasize else 12.5, fontweight="bold" if emphasize else "normal")
    for k, name in enumerate(ORDER):
        x, y = 89.47 + k * 74.95, 55.5 + k * 75
        ax.plot([x,x], [768,773], lw=1.2*S, color="black")
        ax.plot([47,52], [y,y], lw=1.2*S, color="black")
        label(x, 784, name, ha="center")
        label(36, y, name, ha="center", rotation=90)
    for top in (486, 708.5):
        ax.add_patch(Rectangle((64, top),429,40, fill=False, edgecolor="#00B050",
                               lw=4.1*S, linestyle=(0,(3,1.2)), joinstyle="miter"))
    steps = len(style["colorbar"])
    for index, color in enumerate(style["colorbar"]):
        overlap = 1.15 if index < steps-1 else 0
        ax.add_patch(Rectangle((849.5,93+600*index/steps), 30, 600/steps+overlap,
                               fc=color, ec="none"))
    for k in range(9):
        y, value = 93 + 75*k, 1-k/4
        ax.plot([879.5,884.5],[y,y], lw=1.2*S, color="black")
        label(889, y, f"{value:.2f}".replace("-", "−"), ha="left")
    fig.savefig(ROOT / ("variant.pdf" if variant else "faithful.pdf"),
                metadata={"CreationDate":None, "ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (ROOT / "data.csv").open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    style = json.loads((ROOT / "style.json").read_text(encoding="utf-8"))
    for variant in (False, True):
        draw(rows, style, variant)
