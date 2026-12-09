"""Calibrate hand-picked marker centres on the actual PDF crop. Usage: extract.py PAPER OUTPUT_DIR."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
import pymupdf

# Pixel locations on the PDF crop (95, 527, 320, 696) at three pixels/point.
# Plane origin at its upper left. Both curves have 17 visible markers; their endpoints differ.
POINTS = {
    "With artificial light at night":[(193,135),(216,127),(239,212),(262,179),(285,195),(308,229),
        (331,239),(354,260),(376,244),(399,259),(422,274),(445,337),(468,341),(491,408),
        (514,365),(537,365),(560,377)],
    "Without artificial light at night":[(147,70),(170,78),(193,92),(216,103),(239,135),(262,146),
        (285,164),(308,182),(331,173),(354,216),(376,223),(399,254),(422,234),(445,277),
        (468,292),(491,304),(514,354)],
}


def extract(paper,out):
    out.mkdir(exist_ok=True,parents=True)
    clip=(95,527,320,696)
    with pymupdf.open(paper) as doc:
        px=doc[7].get_pixmap(matrix=pymupdf.Matrix(3,3),clip=pymupdf.Rect(clip),alpha=False)
    pixels=np.frombuffer(px.samples,dtype=np.uint8).reshape(px.height,px.width,3).astype(int)
    # Independent ink check on every selected centre, including the two nearby at x=399.
    with (out/"data.csv").open("w",newline="",encoding="utf8") as f:
        w=csv.writer(f)
        w.writerow(["series","marker_index","x_crop_px","y_crop_px","temperature_approx","day_approx","origin"])
        for series,points in POINTS.items():
            for i,(x,y) in enumerate(points,1):
                patch=pixels[y-3:y+4,x-3:x+4]
                r,g,b=patch.transpose((2,0,1))
                mask=(g-r>18)&(b-r>15) if series.startswith("With ") else (r-b>35)&(g-b>18)
                assert mask.any(),(series,i,x,y)
                t=30+(x-99)*40/(608-99)
                day=60+(446-y)*80/(446-45)
                w.writerow([series,i,x,y,f"{t:.1f}",round(day),"digitized_marker"])
    evidence={"page":8,"figure":"5","crop_pdf_points":clip,"pdf_to_pixel_scale":3,
        "axes":{"x":[[99,30],[608,70]],"y":[[446,60],[45,140]]},
        "formula":"x = 30 + (pixel_x-99) × 40/509; day = 60 + (446-pixel_y) × 80/401",
        "unit":"The figure says Different temperatures; the paper prints no temperature unit for this figure. The ordinate is the day of year.",
        "origin":"Hand-picked hollow diamond/square centres verified against local original-colored pixels. No original numeric pairs printed on fig.5.",
        "upstream":"The contest paper cites reference [10], Meng et al., doi:10.1093/pnasnexus/pgac046, for a study of approximately 3,000 urban sites. The 34 markers measured here are only locations on the two trajectories as drawn by the contest team. They do not identify individual study sites, provide a site-level dataset, or establish how the team aggregated the original research. The roughly 20-day separation at a particular displayed temperature is a local graphical readout, not the study-wide mean.",
        "upstream_url":"https://pubmed.ncbi.nlm.nih.gov/36713313/",
        "resolution":"Allow about 2 pixels when locating a marker centre, equivalent to 0.16 temperature units and 0.40 day before rounding. Report temperature to 0.1, day to the nearest full day. Use about one day / 0.2 temperature units as a reading tolerance; this is not sampling uncertainty.",
        "coverage":"Parameters outside a given trace's first/last marker have no shown observations. For example the with-light trace has no shown point at the leftmost two without-light markers, and the without-light trace has none at the rightmost two with-light markers. No extrapolation."}
    (out/"evidence.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    extract(Path(sys.argv[1]),Path(sys.argv[2]))
