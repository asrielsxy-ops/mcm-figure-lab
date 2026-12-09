"""Measure predicted bar heights and check the listings in Table 5 (paper 2330646)."""
import argparse
import csv
import io
from pathlib import Path

import numpy as np
import pymupdf as pdf
from PIL import Image


ROOT = Path(__file__).resolve().parent
PANELS = {
    "monohull": (296, [169000, 168500, 220000, 330000, 359000, 1480000, 125000, 249000, 339000]),
    "catamaran": (297, [159000, 335000, 495000, 875000, 365000, 575000, 415000, 200000, 295000]),
}


def measure(src):
    rows = []
    with pdf.open(src) as doc:
        doc[15].get_pixmap(matrix=pdf.Matrix(3,3), clip=pdf.Rect(76,74,536,265),
                           alpha=False).save(ROOT/"original.png")
        for family,(xref, printed) in PANELS.items():
            a = np.asarray(Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("RGB"))
            assert a.shape == (480,640,3)
            # Frame follows the native chart's 0.11–0.88 figure-height limits.
            baseline = 480*(1-.11)
            unit_per_px = 1.05*max(printed)/(.77*480)
            for n, known in enumerate(printed):
                tops = []
                for shift, ink in [(-.125,(31,119,180)),(.125,(255,127,14))]:
                    x = round(80+(n+.5+shift)*(496/9))
                    inside = np.all(a[:,x] == ink,axis=1)
                    # Walk up from the bar interior to exclude a matching legend key.
                    y = 410
                    assert inside[y]
                    while inside[y-1]:
                        y -= 1
                    tops.append(y-.5)
                reconstructed = (baseline-tops[0])*unit_per_px
                assert abs(reconstructed-known) < 1.2*unit_per_px
                price = int(round((baseline-tops[1])*unit_per_px/1000)*1000)
                rows.append((family,n,known,price,tops[0],tops[1],round(unit_per_px,2)))
    with (ROOT/"data.csv").open("w",encoding="utf-8",newline="") as stream:
        w = csv.writer(stream)
        w.writerow(["hull","plotted_index","listing_price_table5","model_price_approx",
                    "listing_bar_top_px","model_bar_top_px","price_per_source_pixel"])
        w.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper",type=Path)
    measure(parser.parse_args().paper)
