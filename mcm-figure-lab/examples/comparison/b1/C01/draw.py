"""Rebuild three-run permutation-importance comparisons from the measured CSV."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.patches import Rectangle


HERE = Path(__file__).resolve().parent
PAGE_DPI, W, H = 150, 1110, 604
INK, GRID = "#595959", "#D9D9D9"
RUNS = [(3, "#A5A5A5"), (2, "#ED7D31"), (1, "#4472C4")]
FAMILY = FontProperties(fname=findfont(FontProperties(family=["DengXian", "DejaVu Sans"]))).get_name()


def render(rows, variant):
    fig = plt.figure(figsize=(W / PAGE_DPI, H / PAGE_DPI), dpi=PAGE_DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, W), ylim=(H, 0))
    ax.set_axis_off()

    def rect(x, y, width, height, color):
        ax.add_patch(Rectangle((x, y), width, height, facecolor=color, edgecolor="none"))

    def label(x, y, value, size, ha="center"):
        return ax.text(x, y, value, ha=ha, va="center", color=INK,
                       family=FAMILY, fontsize=size * 72 / PAGE_DPI)

    # The original has a frame around the whole visual and vertical plot grid.
    ax.add_patch(Rectangle((1, 1), W - 2, H - 2, fill=False,
                           edgecolor=GRID, linewidth=1.8 * 72 / PAGE_DPI))
    if variant:
        records = sorted(rows, key=lambda r: -sum(float(r[f"run_{i}_approx"]) for i in (1, 2, 3)))
        x0, xend, top, bottom = 258, 1079.5, 37, 476
    else:
        records = rows
        x0, xend, top, bottom = 427.5, 1079.5, 103, 478
        label(W/2, 41, "Feature importance score_Lasso", 37.1)
    step, group = (xend - x0) / 6, (bottom - top) / len(records)
    for tick in range(7):
        x = x0 + tick * step
        rect(x - .85, top, 1.7, bottom - top, GRID)
        label(x, bottom + 29, str(tick), 24)
    for i, r in enumerate(records):
        center = top + group * (i + .5)
        label(x0 - 16, center, r["short_label" if variant else "feature"], 24, ha="right")
        thickness = group * .209
        for idx, (run, color) in enumerate(RUNS):
            bar_y = center + (idx - 1.5) * thickness
            score = float(r[f"run_{run}_approx"])
            rect(x0, bar_y, score * step, thickness, color)
    legend_labels = ["Run 3", "Run 2", "Run 1"] if variant else ["Num_3", "Num_2", "Num_1"]
    if variant:
        label((x0 + xend) / 2, 536, "Importance score", 21)
    for (run, color), x, name in zip(RUNS, [401, 506, 611], legend_labels):
        rect(x, 556.5, 15.5, 15.5, color)
        label(x + 24, 564.25, name, 24, ha="left")
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for text in ax.texts:
        box = text.get_window_extent(renderer)
        assert box.x0 > 2 and box.x1 < W - 2 and box.y0 > 2 and box.y1 < H - 2, text.get_text()
    name = "variant" if variant else "faithful"
    fig.savefig(HERE / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def main():
    with (HERE / "data.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 7 and len({r["feature"] for r in rows}) == len(rows)
    biggest = [max(rows, key=lambda r: float(r[f"run_{i}_approx"]))["short_label"] for i in (1, 2, 3)]
    assert biggest == ["Distinct vowels", "Distinct consonants", "Distinct consonants"]
    with plt.rc_context({"pdf.fonttype": 42, "figure.facecolor": "white"}):
        for variant in (False, True):
            render(rows, variant)


if __name__ == "__main__":
    main()
