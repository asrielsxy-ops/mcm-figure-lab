"""Optional: remeasure Figure 4 from the author's PDF. Run: python measure.py PAPER.pdf"""
import argparse
import csv
import io
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image


HERE = Path(__file__).resolve().parent


def extract(source):
    with pymupdf.open(source) as doc:
        page = doc[7]
        paths = page.get_drawings()
        images = {item["xref"]: item for item in page.get_image_info(xrefs=True)}
        with (HERE / "traces.csv").open("w", newline="", encoding="utf-8") as out:
            table = csv.writer(out)
            table.writerow(["panel", "series", "day", "reports_approx"])
            for panel, x0, xunit, y0, yunit, indexes in [
                ("main", 117.141, 0.96675, 247.2255, 0.00038355, (50, 51)),
                ("zoom", 399.471, 132.51/90, 191.5005, 57.7725/50000, (162, 163)),
            ]:
                for index, series in zip(indexes, ["observed", "predicted"]):
                    items = paths[index]["items"]
                    vertices = [items[0][1]] + [item[2] for item in items]
                    for point in vertices:
                        day = (point.x - x0) / xunit + (330 if panel == "zoom" else 0)
                        if panel == "zoom" and day < 328:
                            continue
                        table.writerow([panel, series, round(day, 3), round((y0-point.y)/yunit, -1)])
        with (HERE / "bounds.csv").open("w", newline="", encoding="utf-8") as out:
            table = csv.writer(out)
            table.writerow(["panel", "day", "lower_approx", "upper_approx"])
            for panel, ref, days, x0, xunit, y0, yunit in [
                ("main", 173, range(419), 117.141, 0.96675, 247.2255, 0.00038355),
                ("zoom", 178, range(330, 419), 399.471, 132.51/90, 191.5005, 57.7725/50000),
            ]:
                img = np.array(Image.open(io.BytesIO(doc.extract_image(ref)["image"])), dtype=int)
                left, top, right, bottom = images[ref]["bbox"]
                height, width = img.shape[:2]
                for day in days:
                    x = x0 + xunit * (day - (330 if panel == "zoom" else 0))
                    column = int(np.clip((x-left) * width / (right-left), 0, width-1))
                    rgb = img[:,column]
                    colored = np.where(rgb[:,2] - rgb[:,0] > 20)[0]
                    if not len(colored):
                        continue
                    ypdf = top + (colored[[0,-1]] + 0.5) * (bottom-top) / height
                    upper, lower = np.round((y0-ypdf)/yunit, -1)
                    table.writerow([panel, day, int(lower), int(upper)])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    extract(parser.parse_args().paper)
