"""Calibrate each coloured trace against its own panel. Usage: extract.py PAPER OUTPUT_DIR."""
import csv
import json
from pathlib import Path
import sys

import pymupdf


def extract(paper,out):
    out.mkdir(exist_ok=True,parents=True)
    with pymupdf.open(paper) as doc:
        paths=doc[20].get_drawings()
    evidence={"page":21,"figure":"10","coordinate_system":"PDF points; origin at top left",
              "origin":"Curve coordinates are graphical readings from the coloured paths. The 100 vector vertices per line are rendering geometry rather than raw sample times.",
              "printed_graph":"Panels alpha = 1.0, 1.5, 2.0. Graph legends beta = 0.5, 1, 1.5.",
              "printed_prose":"Section 6.2 instead enumerates beta = 1.0, 1.5, 2.0. Use the figure legends for the traces and retain the discrepancy.",
              "equation":"Eq. 52 dx/dt = x(1-x)(alpha-beta), R=alpha*x. The plotted starting fraction is not independently specified in this section. Inferring it from the ink would not constitute recomputation from raw input.",
              "precision":"The trace has a 0.91-point stroke in the PDF. At 38.55 points per R unit, half that width is about 0.012 R. Report endpoint summaries to about 0.01 R. A value visually consistent with a ceiling or zero is not certified equal to that bound. No confidence interval is implied.",
              "panels":[]}
    with (out/"data.csv").open("w",newline="",encoding="utf8") as f:
        w=csv.writer(f)
        w.writerow(["panel","alpha_printed","beta_legend_printed","vertex","x_pdf_pt","y_pdf_pt","time_approx","R_approx","origin"])
        for panel,(a,start) in enumerate(((1,3),(1.5,33),(2,63))):
            x0,x10=paths[start]["rect"].x0,paths[start+5]["rect"].x0
            y0,y2=paths[start+6]["rect"].y0,paths[start+14]["rect"].y0
            evidence["panels"].append({"panel":"abc"[panel],"x_anchors":[[x0,0],[x10,10]],"y_anchors":[[y0,0],[y2,2]],
                                       "formula":"t=10*(x-x0)/(x10-x0); R=2*(y0-y)/(y0-y2)"})
            for k,b in enumerate((.5,1,1.5)):
                path=paths[start+15+k]
                assert path["type"]=="s" and len(path["items"])==99
                points=[path["items"][0][1]]+[item[2] for item in path["items"]]
                for n,p in enumerate(points):
                    t=10*(p.x-x0)/(x10-x0)
                    value=2*(y0-p.y)/(y0-y2)
                    w.writerow(["abc"[panel],a,b,n,f"{p.x:.5f}",f"{p.y:.5f}",f"{t:.2f}",f"{value:.2f}","digitized_vector_curve"])
    (out/"evidence.json").write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+"\n",encoding="utf8")


if __name__=="__main__":
    extract(Path(sys.argv[1]),Path(sys.argv[2]))
