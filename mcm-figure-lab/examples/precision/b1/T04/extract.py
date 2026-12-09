"""Read the geometry of Figure 10 from its source PDF. Usage: extract.py PAPER OUTPUT_DIR."""
import csv
import json
from pathlib import Path
import sys

import pymupdf

FEATURES = ("F", "LFsum", "ND2", "LF2", "LF4", "ND1", "LF3", "LF1", "LF5", "Nc", "NFI2", "Nv")
GROUPS = ("Familiarity", "Composition", "Association", "Confusion")
RGB = ((31,119,180), (255,127,14), (44,160,44), (214,39,40))


def extract(paper, out):
    out.mkdir(exist_ok=True, parents=True)
    with pymupdf.open(paper) as doc:
        paths = doc[18].get_drawings()
    ticks = sorted(
        (p["rect"].y0 for p in paths if p["color"] and
         abs(p["color"][0] - .69) < .01 and p["rect"].width > 300 and p["rect"].height == 0),
        reverse=True,
    )
    assert len(ticks) == 6
    y_zero, y_top = ticks[2], ticks[-1]
    bars = sorted((p for p in paths if p["type"]=="f" and abs(p["rect"].width-19.26)<.1 and
                   175 < p["rect"].x0 < 445 and p["fill"] is not None),key=lambda p:p["rect"].x0)
    assert len(bars) == len(FEATURES)
    with (out/"data.csv").open("w", newline="", encoding="utf8") as f:
        w=csv.writer(f)
        w.writerow(["feature","group","x_pdf_pt","end_y_pdf_pt","coefficient_approx","origin"])
        for name,p in zip(FEATURES,bars):
            r=p["rect"]
            edge = max((r.y0,r.y1), key=lambda y:abs(y-y_zero))
            group = GROUPS[RGB.index(tuple(round(c*255) for c in p["fill"]))]
            value=.3*(y_zero-edge)/(y_zero-y_top)
            w.writerow([name,group,f"{(r.x0+r.x1)/2:.4f}",f"{edge:.4f}",f"{value:.2f}","digitized_vector_bar"])
    audit={"page":19,"figure":"10","coordinate_system":"PDF points, origin at upper left; calibration only",
           "axis_ticks":[{"printed":f"{v:.1f}","y_pt":y} for v,y in zip((-.2,-.1,0,.1,.2,.3),ticks)],
           "conversion":"r = 0.3 * (y0 - bar_end_y) / (y0 - y_at_0.3)",
           "legend":"Four printed categories; original order of the twelve features is the paper's importance order, not coefficient order. Table 3 defines the symbols.",
           "raw_table_status":"Table 3 provides names, not the twelve numerical coefficients. Fig. 10 has no printed bar values. Results are graphical approximations even though the PDF uses rectangles.",
           "resolution":"A one-point graphical displacement is about 0.0042 on the coefficient scale. Report only to 0.01; the underlying statistical estimation error is unknown.",
           "rendering":"The faithful geometry uses PDF edge locations. The improved display highlights the largest positive and negative bars with approximate, rounded values."}
    (out/"evidence.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


if __name__ == "__main__":
    extract(Path(sys.argv[1]),Path(sys.argv[2]))
