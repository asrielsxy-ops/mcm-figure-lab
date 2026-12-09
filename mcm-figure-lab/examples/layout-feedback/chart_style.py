"""Paper-sized vector export and checks for the revised price and level examples."""
import csv
import hashlib
import json
from itertools import combinations
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.text import Text
import pymupdf as pdf

PLOT_PAPER = "#EAEAF2"
INK = "#23232B"
FRAME = "#696972"


def read_table(script):
    with Path(script).with_name("data.csv").open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 8.4, "pdf.fonttype": 42,
        "axes.labelsize": 9, "axes.labelcolor": INK, "text.color": INK,
        "xtick.labelsize": 8, "ytick.labelsize": 8,
        "xtick.color": INK, "ytick.color": INK, "xtick.major.width": .55,
        "ytick.major.width": .55, "xtick.major.size": 2.8, "ytick.major.size": 2.8,
        "legend.frameon": False, "legend.fontsize": 8.2, "figure.facecolor": "white",
        "savefig.facecolor": "white"
    })


def closed_frame(ax, background="white", grid=False):
    ax.set_facecolor(background)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color(FRAME)
        spine.set_linewidth(.65)
        spine.set_zorder(10)
    ax.set_axisbelow(True)
    if grid:
        ax.grid(color="white", linewidth=.7)


def export(fig, script, audit):
    folder = Path(script).resolve().parent
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    canvas = fig.bbox
    for t in fig.findobj(Text):
        if t.get_visible() and t.get_text():
            box = t.get_window_extent(renderer)
            assert box.x0 >= -.1 and box.y0 >= -.1 and box.x1 <= canvas.x1+.1 and box.y1 <= canvas.y1+.1, t.get_text()
    frames = [{side:spine.get_visible() for side,spine in ax.spines.items()} for ax in fig.axes]
    assert all(s.get_visible() and s.get_linewidth() >= .6 for ax in fig.axes for s in ax.spines.values())
    path = folder/"chart.pdf"
    fig.savefig(path, metadata={"CreationDate": None, "ModDate": None})
    with pdf.open(path) as doc:
        page = doc[0]
        assert len(doc)==1 and page.get_drawings() and not page.get_images() and page.get_text().strip()
        files = [doc.extract_font(f[0]) for f in page.get_fonts()]
        assert files and all(f[-1] for f in files)
        spans = [span for block in page.get_text("dict")["blocks"] for line in block.get("lines",[])
                 for span in line["spans"] if span["text"].strip()]
        boxes = [pdf.Rect(span["bbox"]) for span in spans]
        # Exclude floating-point noise at touching edges. Check final PDF text, not just plot metadata.
        overlap_pairs = sum((a & b).get_area() > .03 for a,b in combinations(boxes,2))
        assert overlap_pairs==0
        audit.update(frames=frames, page_size_pt=[page.rect.width,page.rect.height],
                     fonts=sorted({f[0].split("+")[-1] for f in files}),
                     raster_image_count=len(page.get_images()), outside_canvas_text_count=0,
                     pdf_text_span_count=len(spans), overlapping_pdf_text_pairs=overlap_pairs,
                     data_sha256=hashlib.sha256((folder/"data.csv").read_bytes()).hexdigest())
    (folder/"checks.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    plt.close(fig)
