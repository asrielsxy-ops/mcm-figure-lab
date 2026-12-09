"""Rebuild the two panels of team 2300348, Figure 11, from digitized geometry."""
from pathlib import Path
from io import BytesIO
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import FormatStrFormatter
from matplotlib.transforms import ScaledTranslation
import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent


def read_by_panel(filename):
    with (HERE / filename).open(encoding="utf8") as fp:
        data = list(csv.DictReader(fp))
    return {key: [row for row in data if row["panel"] == key] for key in ("a", "b")}


def values(rows, field):
    return [float(row[field]) for row in rows]


def caption_fontfile():
    distributed_face = HERE / "TeXGyreTermesX-Regular.otf"
    if distributed_face.is_file():
        return distributed_face
    candidates = ("TeXGyreTermesX", "TeX Gyre Termes X", "TeX Gyre TermesX", "TeX Gyre Termes",
                  "Times New Roman", "Liberation Serif", "STIXGeneral")
    present = set(font_manager.get_font_names())
    return font_manager.findfont(next(family for family in candidates if family in present))


points = read_by_panel("visible_points.csv")
fits = read_by_panel("visible_fits.csv")
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "pdf.fonttype": 42})
fig = plt.figure(figsize=(10.5, 4.38), facecolor="white")
panels = [
    ("a", [.061, .218, .42, .695], [-8.282, -2.452], np.arange(-8, -2),
     "Word frequency(log10)", "Regression analysis of Word frequency and percentage of hard mode",
     "(a) Word frequency"),
    ("b", [.565, .218, .42, .695], [.08453, .48150], np.arange(.10, .46, .05),
     "Letter frequency", "Regression analysis of Letter frequency and Percentage of hard mode",
     "(b) Letter frequency"),
]
for key, position, xlim, xticks, label, title, caption in panels:
    ax = fig.add_axes(position)
    curve = fits[key]
    dots = points[key]
    ax.fill_between(values(curve, "x"), values(curve, "ribbon_low"),
                    values(curve, "ribbon_high"), color="#f2f7f0", linewidth=0, zorder=1)
    ax.scatter(values(dots, "x"), values(dots, "hard_mode_share"), s=29,
               color="#add39a", linewidths=0, zorder=2)
    ax.plot(values(curve, "x"), values(curve, "fit"), color="#add39a", linewidth=1.65, zorder=3)
    ax.set(xlim=xlim, ylim=(.00553,.13961), xticks=xticks, yticks=np.arange(.02,.13,.02),
           ylabel="Percentage of hard mode", xlabel=label)
    ax.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
    ax.xaxis.set_major_formatter(FormatStrFormatter("%.2f" if key == "b" else "%d"))
    ax.tick_params(length=2.7, width=.65, labelsize=7.65)
    ax.tick_params(axis="x", pad=4.7)
    ax.tick_params(axis="y", pad=4.4)
    for tick in ax.get_yticklabels():
        tick.set_transform(tick.get_transform() + ScaledTranslation(0, 1.8/72, fig.dpi_scale_trans))
    ax.xaxis.set_label_coords(.497 if key == "a" else .50, -.086)
    for spine in ax.spines.values():
        spine.set_linewidth(.65)
chart_layer = BytesIO()
fig.savefig(chart_layer, format="pdf")
plt.close(fig)

# Keep the raster titles' original width-to-height proportions and the paper's
# original CFF caption face as selectable, embedded text.
with pymupdf.open(stream=chart_layer.getvalue(), filetype="pdf") as document:
    page = document[0]
    page.insert_font(fontname="PanelSans", fontfile=str(font_manager.findfont("DejaVu Sans")))
    page.insert_font(fontname="PanelCaption", fontfile=str(caption_fontfile()))
    scale_x, scale_y = page.rect.width / 433, page.rect.height / 179
    for key, _, _, _, _, title, caption in panels:
        title_x = (87.7 if key == "a" else 961.5) * page.rect.width / 1732
        title_base = pymupdf.Point(title_x, 45.7 * page.rect.height / 716)
        page.insert_text(title_base, title, fontname="PanelSans", fontsize=10.75,
                         morph=(title_base, pymupdf.Matrix(9.51/10.75, 1)))
        # The panel marker and its words have distinct starts in the printed PDF.
        # Separate the strongly kerned W-o pair at its original typeset origin.
        runs = ([(155.183, "(a)"), (170.107, "W"), (178.775, "ord frequency")] if key == "a"
                else [(373.543, "(b)"), (389.025, "Letter frequency")])
        for paper_x, chunk in runs:
            base = pymupdf.Point((paper_x - 88) * scale_x, (430.393 - 256) * scale_y)
            page.insert_text(base, chunk, fontname="PanelCaption", fontsize=9.9626 * scale_x,
                             morph=(base, pymupdf.Matrix(1, scale_y/scale_x)))
    document.subset_fonts()
    document.save(HERE / "redraw.pdf", garbage=4, deflate=True)
