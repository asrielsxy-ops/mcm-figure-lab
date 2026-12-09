"""Rebuild fitted price vs residual for the held-out monohull listings, Figure 8."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import fontManager

HERE = Path(__file__).resolve().parent
POINT = (0.0, .651, .427)
ZERO = (0.0, .624, .914)
INK = (.149, .149, .149)
WIDTH, HEIGHT = 200., 163.
LEFT, TOP, RIGHT, BOTTOM = 22.4101, 12.6896, 191.6357, 142.6310


def render(pairs, trial):
    faces = {font.name for font in fontManager.ttflist}
    font = next(name for name in ("Arial", "Liberation Sans", "DejaVu Sans") if name in faces)
    with plt.rc_context({"font.family": font, "pdf.fonttype": 42, "axes.unicode_minus": False}):
        fig = plt.figure(figsize=(WIDTH / 72, HEIGHT / 72))
        ax = fig.add_axes([LEFT / WIDTH, 1 - BOTTOM / HEIGHT, (RIGHT-LEFT) / WIDTH, (BOTTOM-TOP) / HEIGHT])
        ax.set_xlim(0, 350000)
        ax.set_ylim(-80000, 120000)
        ax.set_xticks(range(0, 350001, 50000), labels=[f"{v / 2:g}" for v in range(8)])
        ax.set_yticks(range(-80000, 120001, 20000), labels=[str(i) for i in range(-8,13,2)])
        ax.tick_params(which="major", colors=INK, direction="in", top=True, right=True,
                       width=1.03, length=2.18, labelsize=6.0, pad=2.5, zorder=2)
        ax.tick_params(axis='x', pad=3.5)
        ax.grid(True, color=INK, alpha=.149, lw=1.03)
        for spine in ax.spines.values():
            spine.set_color(INK)
            spine.set_linewidth(1.03)
            spine.set_zorder(2)
        fitted, residual = zip(*pairs)
        ax.plot(fitted, residual, linestyle="none", marker="o", markersize=2.31,
                markerfacecolor=POINT, markeredgewidth=0, clip_on=False, zorder=4)
        ax.axhline(0, color=ZERO, lw=.617, solid_capstyle="butt", zorder=5)
        if trial:
            extreme = max(pairs, key=lambda point: abs(point[1]))
            ax.plot(*extreme, linestyle="none", marker="o", markersize=5.8,
                    markeredgewidth=.7, markerfacecolor="none", markeredgecolor=POINT, zorder=6)

        def label(x, y, text, size, *, align="center", angle=0, color=INK, face=None):
            fig.text(x / WIDTH, 1 - y / HEIGHT, text, fontsize=size, ha=align, va="baseline",
                     rotation=angle, rotation_mode="anchor", color=color, family=face or font)

        # Source axis powers and heading are preserved as printed.
        label(106.05, 10.10, "Monohulled Sailboats", 6.84, color="black")
        label(106.75, 158.94, "fitted values", 6.82)
        label(9.66, 77.76, "residuals", 6.68, angle=90)
        for x, y, exponent in ((22.49, 11.26, "4"), (177.22, 159.56, "5")):
            label(x + .47, y + .46, "×", 6.5, align="left", face="STIXGeneral")
            label(x + 4.55, y, "10", 6.02, align="left")
            label(x + 11.87, y - 2.8, exponent, 4.66, align="left")
        fig.savefig(HERE / ("variant.pdf" if trial else "redraw.pdf"),
                    metadata={"CreationDate": None, "ModDate": None})
        plt.close(fig)


if __name__ == "__main__":
    with (HERE / "data.csv").open(encoding="utf-8", newline="") as stream:
        values = [(float(row["fitted_price_approx"]), float(row["residual_approx"]))
                  for row in csv.DictReader(stream)]
    render(values, False)
    render(values, True)
