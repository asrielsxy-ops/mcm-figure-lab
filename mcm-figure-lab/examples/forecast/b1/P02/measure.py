"""Recover the 50 visible density-bin edges and heights per distribution in Fig. 11.

Run python measure.py path/to/O_C_2322645.pdf to rebuild the source crop and CSV.
"""
import argparse
import csv
from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parent


def measure(pdf):
    with pymupdf.open(pdf) as src:
        page = src[17]
        draws = page.get_drawings()
        page.get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=pymupdf.Rect(74, 67, 558, 223),
                        alpha=False).save(ROOT / "original.png")
        calibration = [
            ("reports", (3, 4), (20000, 30000), (5, 9), .00020, (10, 11)),
            ("hardmoders", (18, 19), (2000, 3000), (21, 24), .0015, (25, 26)),
            ("hardmode_proportion", (33, 34), (.10, .15), (35, 38), 30, (39, 40)),
        ]
        rows = []
        for measure, xticks, values, yticks, ymax, curves in calibration:
            xa, xb = [draws[i]["rect"].x0 for i in xticks]
            y0, yt = [draws[i]["rect"].y0 for i in yticks]
            def xvalue(px):
                return values[0] + (px-xa) * (values[1]-values[0])/(xb-xa)
            for idx, group in zip(curves, ("date_only", "given_eerie")):
                bins = [(p, q) for _, p, q in draws[idx]["items"] if abs(p.y-q.y)<.0001 and q.x>p.x]
                assert len(bins) == 50
                area = 0
                for b, (p, q) in enumerate(bins, 1):
                    left, right = xvalue(p.x), xvalue(q.x)
                    density = (y0-p.y) * ymax / (y0-yt)
                    area += (right-left)*density
                    rows.append([measure, group, b, f"{left:.10g}", f"{right:.10g}", f"{density:.10g}"])
                assert abs(area-1) < .001, (measure, group, area)
                print(measure, group, len(bins), f"area={area:.6f}")
    with (ROOT / "data.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["variable", "conditioning", "bin", "left_approx", "right_approx", "density_approx"])
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    measure(parser.parse_args().pdf)
