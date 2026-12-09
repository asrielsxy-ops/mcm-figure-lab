"""Read the daily model series in the verified paper, independently calibrated to its ticks."""
import argparse
import csv
from pathlib import Path

import numpy as np
import pymupdf as pdf


HERE = Path(__file__).resolve().parent
CROP = (98, 110, 529, 394)


def measure(paper):
    with pdf.open(paper) as doc:
        pg = doc[10]
        paths = pg.get_drawings()
        values = {}
        # Calibration uses the eight y-tick label baselines. The 0 tick has the
        # same relative vertical text offset as the seven nonzero ticks.
        spans = [s for b in pg.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]]
        yt = sorted((float(s["text"]), s["origin"][1]) for s in spans if "E+0" in s["text"])
        assert len(yt) == 8
        step = -np.polyfit([v/1e8 for v, _ in yt], [y for _, y in yt], 1)[0]
        zero = paths[2]["rect"].y0
        for key, index in [("demand", 3), ("supply", 4), ("supplement", 5)]:
            line = paths[index]["items"]
            assert all(item[0] == "l" for item in line)
            points = [line[0][1]] + [item[2] for item in line]
            if key == "demand":
                xfirst, xlast = points[0].x, points[-1].x
            values[key] = {round(1 + 364*(p.x-xfirst)/(xlast-xfirst)):
                           round((zero-p.y)/step*1e8, -3) for p in points}
        assert len(values["supply"]) == len(values["demand"]) == 365
        assert list(values["supplement"]) == list(range(59,80))
        with (HERE/"data.csv").open("w", newline="", encoding="utf-8") as dst:
            output = csv.writer(dst)
            output.writerow(["simulation_day", "demand_approx_m3", "supply_approx_m3", "supplement_highlight_approx_m3"])
            for day in range(1,366):
                selected = values["supplement"].get(day)
                output.writerow([day, int(values["demand"][day]), int(values["supply"][day]),
                                 int(selected) if selected is not None else ""])
        pg.get_pixmap(matrix=pdf.Matrix(3,3), clip=pdf.Rect(CROP), alpha=False).save(HERE/"original.png")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    measure(parser.parse_args().paper)
