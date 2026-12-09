"""Optional: measure Figure 5 from the team's source PDF. Run: python measure.py PAPER.pdf"""
import argparse
import csv
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent


def vertices(path):
    items = path["items"]
    return [items[0][1]] + [item[2] for item in items]


def extract(source):
    with pymupdf.open(source) as doc:
        paths = doc[9].get_drawings()
        with (HERE / "measured.csv").open("w", newline="", encoding="utf-8") as out:
            table = csv.writer(out)
            table.writerow(["panel", "geometry", "x", "y"])
            # Main coordinates are day and reports. The two unlabeled insets are
            # normalized to their own bounding boxes, preserving their original crops.
            for panel, left, bottom, sx, sy, band, curve, dots in [
                ("main", 149.0591, 721.6129, (455.2814-149.0591)/450, (721.6129-565.2838)/400000,
                 299, 1018, range(300,1018,2)),
                ("peak", 211.015, 639.059, 67.734, 63.071, 1042, 1075, range(1043,1075,2)),
                ("tail", 293.637, 674.312, 67.734, 63.068, 1092, 1139, range(1093,1139,2)),
            ]:
                def record(kind, x, y):
                    if panel == "main":
                        values = [round((x-left)/sx), int(round((bottom-y)/sy, -2))]
                    else:
                        values = [round((x-left)/sx, 5), round((bottom-y)/sy, 5)]
                    table.writerow([panel, kind, *values])
                for kind, index in [("interval_polygon", band), ("trend", curve)]:
                    for point in vertices(paths[index]):
                        record(kind, point.x, point.y)
                for index in dots:
                    box = paths[index]["rect"]
                    record("observed", (box.x0+box.x1)/2, (box.y0+box.y1)/2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    extract(parser.parse_args().paper)
