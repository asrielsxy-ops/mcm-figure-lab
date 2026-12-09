"""Rebuild the two wind/power PDFs from the digitized traces alongside this file."""
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
DATA = np.genfromtxt(HERE / "power-traces.csv", names=True, delimiter=",")
X, OUT, WIND = (DATA[name] for name in DATA.dtype.names)


def face(preferred, fallback="DejaVu Sans"):
    names = {entry.name for entry in fm.fontManager.ttflist}
    return preferred if preferred in names else fallback


def baseline():
    # Original embedded raster is 830 × 570; position the elements in its coordinates.
    w, h = 830, 570
    fig = plt.figure(figsize=(w/144, h/144))
    ax = fig.add_axes([102/w, 1-492.7/h, (813-102)/w, (492.7-10)/h])
    ax.set_xlim((102-458.35)/322.7, (813-458.35)/322.7)
    ax.set_ylim((273.65-492.7)/7.298, (273.65-10)/7.298)
    ax.plot(X, OUT, color="#1F77B4", lw=1.45)
    ax.plot(X, WIND, color="green", lw=1.45)
    ticks = np.arange(-1, 1.001, .25)
    ax.set_xticks(ticks, [f"{t:.2f}".replace("-", "−") for t in ticks])
    ax.set_yticks(np.arange(-30, 31, 10))
    ax.tick_params(direction="out", width=.9, length=3.3, pad=5.1, labelsize=11.5)
    for label in ax.get_xticklabels() + ax.get_yticklabels():
        label.set_fontfamily(face("Tahoma"))
    for spine in ax.spines.values():
        spine.set_linewidth(.95)
    def label(x, y, value, **kw):
        fig.text(x/w, 1-y/h, value, ha="center", va="center", **kw)
    label(457, 550, "Deviation(%)", family=face("Calibri"), fontsize=14)
    label(23.5, 258, "Error(%)", family=face("Calibri"), fontsize=14, rotation=90)
    rect = FancyBboxPatch((605/w, 1-482/h), 197/w, 91/h,
                          boxstyle="round,pad=0.0001,rounding_size=.007",
                          transform=fig.transFigure, fc="white", ec="#d8d8d8", lw=1)
    fig.add_artist(rect)
    for y, name, subscript, c in [(414,"Wind − P","out","#1F77B4"),(456,"Wind − P","W","green")]:
        fig.add_artist(plt.Line2D([611/w,657/w],[1-y/h]*2, transform=fig.transFigure,
                                 color=c, lw=1.7, solid_capstyle="butt"))
        fig.text(673/w, 1-y/h, name, ha="left", va="center",
                 family=face("Calibri"), style="italic", fontsize=13.2)
        fig.text(765/w, 1-(y+6)/h, subscript, ha="left", va="center",
                 family=face("Calibri"), style="italic", fontsize=8.5)
    fig.savefig(HERE/"redraw.pdf")
    plt.close(fig)


def variant():
    # Reuse the accepted axes, paths, lettering, and legend at the original size.
    # The only additions are two small rings and approximate right-end values.
    with pymupdf.open(HERE / "redraw.pdf") as document:
        page = document[0]
        page.insert_font(fontname="Endpoint", fontfile=str(fm.findfont(face("Calibri"))))
        x = (458.35 + 322.7 * X[-1]) / 2
        for values, color, label_origin in [
            (WIND, (0, 128/255, 0), (349, 18)),
            (OUT, (31/255,119/255,180/255), (372, 59)),
        ]:
            y = (273.65 - 7.298 * values[-1]) / 2
            page.draw_circle((x, y), 2.25, color=color, fill=(1,1,1), width=1.15)
            page.insert_text(label_origin, f"≈{values[-1]:.0f}%", fontname="Endpoint",
                             fontsize=10.6, color=color)
        document.subset_fonts()
        document.save(HERE / "variant.pdf", garbage=4, deflate=True)


if __name__ == "__main__":
    with mpl.rc_context({"pdf.fonttype":42,"font.family":face("Calibri"),"axes.unicode_minus":True}):
        baseline()
        variant()

