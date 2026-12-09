"""Vector redraw of team 2210307, Fig. 13, using the digitized traces.csv.

Distance is in miles. The plotted speed axis reads mi/h; the paper caption
instead says km/h. The CSV follows the plotted ticks. Rows describe the
visible curves, not the original team's simulator output.
"""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D

BASE = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1280, 380
LEFT, RIGHT, TOP, BOTTOM = 104.5, 1128, 22, 282.7
MILES_PER_PIXEL = 1 / 73.95
COLORS = {"power": "#42e3e1", "speed": "#ee823b", "elevation": "#0071bc"}

def text_face(candidates, weight):
    """Select an installed face explicitly; Matplotlib bundles the final fallback."""
    for family in candidates:
        try:
            name = font_manager.findfont(font_manager.FontProperties(
                family=family, weight=weight), fallback_to_default=False)
        except ValueError:
            continue
        return font_manager.FontProperties(fname=name)
    raise RuntimeError("The Matplotlib installation is missing its bundled DejaVu Sans.")


def draw():
    matplotlib.rcParams["pdf.fonttype"] = 42
    axis_face = text_face(("Segoe UI", "Ebrima", "DejaVu Sans"), "bold")
    tick_face = text_face(("Trebuchet MS", "Calibri", "DejaVu Sans"), "bold")
    legend_face = text_face(("Segoe UI", "Ebrima", "DejaVu Sans"), "normal")
    fig = plt.figure(figsize=(WIDTH / 100, HEIGHT / 100), dpi=100, facecolor="white")
    panel = [(LEFT + 0.5) / WIDTH, 1 - (BOTTOM + 0.5) / HEIGHT,
             (RIGHT - LEFT) / WIDTH, (BOTTOM - TOP) / HEIGHT]
    scales = {
        "power": lambda y: (282.7 - y) / 0.838,
        "speed": lambda y: (283.0 - y) / 4.15,
        "elevation": lambda y: 1800 + (199.9 - y) * 600 / 82.9,
    }
    axes = {}
    for name, scale in scales.items():
        axis = fig.add_axes(panel, label=name)
        axis.set(xlim=(0, (RIGHT - LEFT) * MILES_PER_PIXEL),
                 ylim=(scale(BOTTOM), scale(TOP)))
        axis.set_axis_off()
        axes[name] = axis

    curves = {name: ([], []) for name in scales}
    with (BASE / "traces.csv").open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            x, y = curves[row["series"]]
            x.append(float(row["distance_mi"]))
            y.append(float(row["value"]))

    # The continuous terrain line sits below the two segmented strategy curves.
    for index, name in enumerate(("elevation", "power", "speed")):
        axis = axes[name]
        axis.set_zorder(index + 1)
        x, y = curves[name]
        axis.plot(x, y, color=COLORS[name], linewidth=2.95 if name == "elevation" else 2.05,
                  solid_joinstyle="round", solid_capstyle="round")

    def line(x1, y1, x2, y2, color, linewidth, **options):
        artist = Line2D([x1 / WIDTH, x2 / WIDTH], [1 - y1 / HEIGHT, 1 - y2 / HEIGHT],
                        transform=fig.transFigure, color=color, linewidth=linewidth,
                        solid_capstyle="round", zorder=6, **options)
        fig.add_artist(artist)

    def label(x, y, s, size, **options):
        fig.text(x / WIDTH, 1 - y / HEIGHT, s, va="center",
                 fontsize=size, zorder=7, **options)

    for level in (26.5, 111.4, 195.5):
        # The source contains short dashes with a small leftward overhang.
        line(95.5, level, RIGHT - 0.5, level, "black", 1.0, dashes=(3.0, 4.1))
    line(LEFT - 0.4, TOP + 0.5, LEFT - 0.4, BOTTOM + 0.4, "black", 2.15)
    line(LEFT - 0.4, BOTTOM, RIGHT - 0.5, BOTTOM, "black", 2.15)
    line(95, 294.2, RIGHT - 0.5, 294.2, "#e2e7f1", 0.65)
    for mile in range(0, 13, 2):
        x = LEFT + mile / MILES_PER_PIXEL
        line(x, 294.7, x, 303.6, "#cfd7e8", 0.80)
        label(x+0.3, 312.8, str(mile), 9.6, color="#929292", ha="center", fontproperties=tick_face)
    for value in (0, 100, 200, 300):
        label(74.4, 284.1 - 0.838 * value, str(value), 9.6,
              color="#929292", ha="right", fontproperties=tick_face)
    for value in (0, 20, 40, 60):
        label(1147.3, 284.5 - 4.15 * value, str(value), 9.6,
              color="#929292", ha="left", fontproperties=tick_face)
    for value in (1800, 2400, 3000):
        label(1212.9, 201.1 - (value - 1800) * 82.9 / 600, str(value), 9.6,
              color="#929292", ha="left", fontproperties=tick_face)
    axis_style = dict(fontproperties=axis_face, ha="center")
    label(32.5, 157.5, "Power (watts)", 10.3, color="#406ea3", rotation=90, **axis_style)
    label(1180.9, 158.7, "Speed (mi/h)", 10.4, color="#e77818", rotation=270, **axis_style)
    label(1263.4, 159.4, "Elevation (ft)", 10.3, color="#2894ff", rotation=270, **axis_style)
    for name, start, end, text_x in (
        ("power", 364.5, 394, 407.7), ("speed", 536, 568, 586.4), ("elevation", 721, 753, 769.8)
    ):
        line(start, 349.5, end, 349.5, COLORS[name], 2.25)
        label(text_x, 350.65, name, 13.4, color="#0b0b0b", ha="left", fontproperties=legend_face)
    fig.savefig(BASE / "redraw.pdf", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    draw()
