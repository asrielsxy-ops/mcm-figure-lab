"""Rebuild the article's ranked importance table and its lightly edited version."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.patches import Rectangle


HERE = Path(__file__).resolve().parent
W, H, PAGE_DPI = 968, 456, 150
FAMILY = FontProperties(fname=findfont(FontProperties(family=["Times New Roman", "STIXGeneral"]))).get_name()


def render(rows, variant):
    fig = plt.figure(figsize=(W/PAGE_DPI, H/PAGE_DPI), dpi=PAGE_DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, W), ylim=(H, 0))
    ax.set_axis_off()

    def label(x, y, value, alignment, bold=False):
        return ax.text(x, y, value, ha=alignment, va="center", family=FAMILY,
                       fontsize=37*72/PAGE_DPI, color="black", fontweight="bold" if bold else "normal")

    def band(top, bottom, color):
        ax.add_patch(Rectangle((0, top), W, bottom-top, facecolor=color, edgecolor="none"))

    band(1, 52, "#E7E6E6")
    band(53, 168, "#A9D08E")
    band(168, 342, "#C6E0B4")
    band(342, H, "#E2EFDA")
    columns = [477, 705] if variant else [350]
    for x in columns:
        ax.add_patch(Rectangle((x, 1), 1, H-1, facecolor="white", edgecolor="none"))
    if variant:
        label(18, 27, "Feature", "left")
        label(674, 27, "Weight", "right")
        label(938, 27, "Reported ±", "right")
    else:
        label(333, 27, "Weight", "right")
        label(366, 27, "Feature", "left")
    for i, row in enumerate(rows):
        center = 53 + (i+.5) * (H-53)/7
        if variant:
            label(18, center, row["short_label"], "left")
            label(674, center, row["reported_weight"], "right", bold=i<2)
            label(938, center, row["reported_plus_minus"], "right")
        else:
            value = row["reported_weight"] + "±" + row["reported_plus_minus"]
            label(333, center, value, "right")
            label(366, center, row["feature"], "left")
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for item in ax.texts:
        box = item.get_window_extent(renderer)
        assert box.x0 > 1 and box.x1 < W-1 and box.y0 >= 1 and box.y1 <= H-1, item.get_text()
    name = "variant" if variant else "faithful"
    fig.savefig(HERE / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


def main():
    with (HERE / "data.csv").open(encoding="utf-8-sig", newline="") as f:
        ordered = sorted(csv.DictReader(f), key=lambda r: -float(r["reported_weight"]))
    assert [(r["reported_weight"], r["reported_plus_minus"]) for r in ordered[:2]] == [
        ("4.226", "0.502"), ("3.993", "1.211")]
    with plt.rc_context({"pdf.fonttype": 42, "figure.facecolor": "white"}):
        for variant in (False, True):
            render(ordered, variant)


if __name__ == "__main__":
    main()
