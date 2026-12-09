"""Rebuild both external-market panels from the independently tabulated prices."""
import csv
import io
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pymupdf as pdf


ROOT = Path(__file__).resolve().parent
BLUE, ORANGE = "#1f77b4", "#ff7f0e"
CLIP = pdf.Rect(76,74,536,265)
PANELS = [("monohull",(79.868,76.982,304.508,245.462)),
          ("catamaran",(307.494,76.982,532.134,245.462))]
CAPTIONS = [(108.189, "(a)", 123.113, "Forecast of Hong Kong monohull data"),
            (334.167, "(b)", 349.649, "Forecast of Hong Kong catamaran data")]


def chart(rows, mark):
    x = np.arange(len(rows))
    listed = [int(r["listing_price_table5"]) for r in rows]
    model = [int(r["model_price_approx"]) for r in rows]
    with plt.rc_context({"font.family":"DejaVu Sans", "font.size":10,
                         "pdf.fonttype":42, "axes.linewidth":.8}):
        fig, ax = plt.subplots(figsize=(6.4,4.8))
        ax.bar(x-.125,listed,width=.25,color=BLUE,label="fact")
        ax.bar(x+.125,model,width=.25,color=ORANGE,label="pre")
        ax.set(xlim=(-.5,8.5), ylim=(0,max(listed)*1.05))
        ax.set_xticks(x, labels=[str(i) for i in x], rotation=90)
        ax.legend(loc="upper right")
        if mark:
            error = np.subtract(model,listed)
            i = int(np.argmax(np.abs(error)))
            label = f"≈−{abs(error[i])/1e6:.2f}M"
            ax.annotate(label,(x[i]+.125,model[i]),xytext=(5.43,1260000),
                        ha="left",va="center",fontsize=10,color=ORANGE,
                        arrowprops={"arrowstyle":"-", "lw":.65,"color":ORANGE,"shrinkA":1,"shrinkB":1})
        blob = io.BytesIO()
        fig.savefig(blob,format="pdf",metadata={"CreationDate":None,"ModDate":None})
        plt.close(fig)
    return blob.getvalue()


def render(rows, trial):
    from matplotlib.font_manager import FontProperties, findfont
    face = str(findfont(FontProperties(family=["Times New Roman","Liberation Serif","STIXGeneral"])))
    with pdf.open() as out:
        page = out.new_page(width=CLIP.width,height=CLIP.height)
        for family, coords in PANELS:
            subset = [r for r in rows if r["hull"] == family]
            box = pdf.Rect(coords) - (CLIP.x0,CLIP.y0,CLIP.x0,CLIP.y0)
            with pdf.open(stream=chart(subset,trial and family=="monohull"),filetype="pdf") as panel:
                page.show_pdf_page(box,panel,keep_proportion=False)
        for x,prefix,x2,text in CAPTIONS:
            for pos,value in ((x,prefix),(x2,text)):
                page.insert_text((pos-CLIP.x0,259.908-CLIP.y0),value,fontname="BodySerif",
                                 fontfile=face,fontsize=9.9626,color=(0,0,0))
        out.subset_fonts()
        out.save(ROOT/("variant.pdf" if trial else "redraw.pdf"),deflate=True,garbage=4,no_new_id=True)


if __name__ == "__main__":
    with (ROOT/"data.csv").open(encoding="utf-8",newline="") as stream:
        rows = list(csv.DictReader(stream))
    for trial in (False, True):
        render(rows,trial)
