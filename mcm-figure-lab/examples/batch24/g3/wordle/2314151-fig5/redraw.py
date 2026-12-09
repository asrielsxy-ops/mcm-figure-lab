"""Rebuild team 2314151, Figure 5, from the published coefficients."""
from pathlib import Path
import csv
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle
import numpy as np

HERE = Path(__file__).resolve().parent
with (HERE / "coefficients.csv").open(encoding="utf8") as fp:
    rows = list(csv.DictReader(fp))
with (HERE / "colour_scale.csv").open(encoding="utf8") as fp:
    scale = list(csv.DictReader(fp))

def paper_serif():
    for family in ("Times New Roman", "Liberation Serif", "STIXGeneral"):
        try:
            font_manager.findfont(family, fallback_to_default=False)
        except ValueError:
            continue
        if family != "Times New Roman":
            warnings.warn(f"Using {family} for this heatmap; reference measurements use Times New Roman.")
        return family
    raise RuntimeError("Install Times New Roman, Liberation Serif, or STIXGeneral.")


plt.rcParams.update({"font.family": paper_serif(), "font.size": 10, "pdf.fonttype": 42})
fig = plt.figure(figsize=(10.9, 2.25), facecolor="white")
ax = fig.add_axes([0, 0, 1, 1])
ax.set(xlim=(-0.77, 6.08), ylim=(0, 1))
ax.axis("off")

headings = [
    "Number of vowels", "Number of vowels\n(non-repetition)", "Number of\nconsonants",
    "Number of consonants\n(non-repetition)", "Word commonness",
    "The sum of\nthe frequencies of",
]
for i, (row, heading) in enumerate(zip(rows, headings)):
    ax.add_patch(Rectangle((i, .36), 1, .385, facecolor=row["original_cell_rgb_hex"],
                           edgecolor="none"))
    ax.text(i + .5, .524, row["high_order_partial_r"], ha="center", va="baseline", fontsize=12.75)
    for line_number, line in enumerate(heading.splitlines()):
        baseline = .871 - .098 * line_number
        ax.text(i + .5, baseline, line, ha="center", va="baseline", fontsize=12.7)
ax.text(-.051, .524, "percent_hard", ha="right", va="baseline", fontsize=12.9)

# Smoothly interpolate the colour key with a vector Gouraud-shaded mesh.
palette = LinearSegmentedColormap.from_list("source", [r["colour_rgb_hex"] for r in scale])
left, width = 1.0, 3.0
x, y = np.meshgrid(np.linspace(left, left+width, len(scale)), [.065, .165])
z = np.tile(np.linspace(-1, 1, len(scale)), (2, 1))
ax.pcolormesh(x, y, z, cmap=palette, vmin=-1, vmax=1, shading="gouraud", rasterized=False)
for value, offset in ((-1, .038), (0, 0), (1, -.018)):
    ax.text(left + width*(value+1)/2 + offset, .214, str(value),
            ha="center", va="baseline", fontsize=10.1)
for line, baseline in (("High-order", .135), ("partial correlation coefficient", .065)):
    ax.text(left-.515, baseline, line, ha="center", va="baseline", fontsize=8.9)
fig.savefig(HERE / "redraw.pdf")
plt.close(fig)
