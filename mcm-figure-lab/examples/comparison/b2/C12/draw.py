"""Rebuild the AHP comparison from the 18 printed weights (no source image required)."""
from pathlib import Path
import csv
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
mpl.rcParams.update({"font.family": "sans-serif",
                     "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                     "pdf.fonttype": 42})
with (HERE / "data.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

def draw(version):
    # Image coordinates of the boxed axes, measured from the PDF's native artwork.
    w, h, dpi = 1141, 671, 105
    point = 72 / dpi
    fig = plt.figure(figsize=(w / dpi, h / dpi), facecolor="white")
    ax = fig.add_axes([54/w, (h-547)/h, (1122-54)/w, (547-50)/h])
    ax.set(xlim=(-.48,8.48), ylim=(0,.35))
    # The source typesets the final label without a space between "in" and "the".
    labels = [r["indicator"].replace("in the venues", "inthe venues") for r in rows]
    ax.set_xticks(range(len(rows)), labels, rotation=30,
                  ha="right", rotation_mode="anchor")
    yticks = np.arange(8)*.05
    ax.set_yticks(yticks, [f"{n:.2f}".rstrip("0").rstrip(".") for n in yticks])
    ax.tick_params(axis="both", direction="in", top=True, right=True,
                   labelsize=12*point, width=.65*point, length=10*point,
                   colors="#303030", pad=5*point)
    ax.tick_params(axis="x", pad=11*point)
    for spine in ax.spines.values():
        spine.set_linewidth(.7*point)
        spine.set_color("#333333")
    for column, label, color, offset in [
        ("before_AHP", "Before AHP", "#0072bd", -.144),
        ("after_AHP", "After AHP", "#d95319", .144),
    ]:
        vals = [float(r[column]) for r in rows]
        xs = np.arange(len(rows)) + offset
        ax.bar(xs, vals, width=.23, color=color, edgecolor="black",
               linewidth=.65*point, label=label)
        for x, y, row in zip(xs, vals, rows):
            ax.annotate(row[column], (x,y), xytext=(0,1.5*point), textcoords="offset points",
                        ha="center", va="bottom", fontsize=12*point)
    ax.set_ylabel("Weight", fontsize=16*point, labelpad=3*point, color="#252525")
    if version == "faithful":
        ax.set_title("Weights of nine indicators", fontsize=21*point,
                     fontweight="normal", pad=6*point)
    legend = ax.legend(loc="upper right", borderaxespad=9*point/(11*point),
                       frameon=True, fancybox=False, framealpha=1, edgecolor="black",
                       fontsize=11*point, handlelength=3.3, handletextpad=.22,
                       borderpad=.27, labelspacing=.2)
    legend.get_frame().set_linewidth(.6*point)
    fig.savefig(HERE / (version + ".pdf"), facecolor="white")
    plt.close(fig)

if __name__ == "__main__":
    for name in ("faithful", "variant"):
        draw(name)
