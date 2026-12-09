"""Measure annual values and text ink bounds from the archived edition of Figure 10."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import pymupdf as pdf

ROOT = Path(__file__).resolve().parent
CLIP = pdf.Rect(88, 586, 492, 748)
PANEL_AXES = ((94, 700.0), (225, 0.25))
SERIES = (("total", "normal", 133), ("total", "severe", 175),
          ("individual", "normal", 260), ("individual", "severe", 302))


def digitize(page):
    drawings = page.get_drawings()
    output = []
    for metric, scenario, path_index in SERIES:
        axis_index, upper = PANEL_AXES[0 if metric == "total" else 1]
        bounds = drawings[axis_index]["rect"]
        lines = drawings[path_index]["items"]
        assert len(lines) == 42 and all(item[0] == "l" for item in lines)
        # Both end segments extend a fraction of a point beyond the framed x limits.
        centres = [item[1] for item in lines[1:]]
        for year, point in zip(range(20, 61), centres, strict=True):
            x = 20 + 40 * (point.x - bounds.x0) / bounds.width
            assert abs(year-x) < .001
            value = upper * (bounds.y1-point.y)/bounds.height
            output.append((year, metric, scenario, f"{value:.6f}"))
    return output


def measure_labels(page):
    resolution = 12
    raster = page.get_pixmap(matrix=pdf.Matrix(resolution, resolution), clip=CLIP, alpha=False)
    rgb = np.frombuffer(raster.samples, np.uint8).reshape(raster.height, raster.width, 3)
    gray_ink = (np.ptp(rgb, axis=2) <= 2) & (rgb.max(axis=2) < 160)
    renames = {"Simulation Time year": "Simulation Time[year]", "Total Weight kg": "Total Weight[kg]",
               "Individual Biomass kg": "Individual Biomass[kg]"}
    labels = []
    for block in page.get_text("dict", clip=CLIP)["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                text = span["text"].strip()
                if not text:
                    continue
                box = pdf.Rect(span["bbox"]) - (CLIP.x0, CLIP.y0, CLIP.x0, CLIP.y0)
                x0,y0,x1,y1 = (box * pdf.Matrix(resolution,resolution)).irect
                # The mathematical brackets have no usable Unicode mapping in this edition.
                text = renames.get(text, text)
                region = gray_ink[y0:y1,x0:x1]
                if text.replace(".", "").isdigit():
                    # The upper right 0.25 box also catches the edge of the title above it.
                    bands = np.flatnonzero(np.diff(np.r_[False,region.any(axis=1),False])).reshape(-1,2)
                    begin,end = max(bands,key=lambda pair: pair[1]-pair[0])
                    region = region[begin:end]
                    y0 += begin
                ys,xs = np.nonzero(region)
                assert xs.size, text
                ink = [(xs.min()+x0)/resolution, (ys.min()+y0)/resolution,
                       (1+xs.max()+x0)/resolution, (1+ys.max()+y0)/resolution]
                labels.append({"text": text, "ink_box_pt": [round(v, 4) for v in ink],
                               "bold": "Bold" in span["font"], "rgb": span["color"],
                               "rotation": 90 if line["dir"][1] < -.95 else 0})
    return labels


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    args=parser.parse_args()
    with pdf.open(args.paper) as doc:
        page=doc[17]
        assert "Figure 10: Evolution of The Plant Community" in page.get_text()
        page.get_pixmap(matrix=pdf.Matrix(3,3),clip=CLIP,alpha=False).save(ROOT/"original.png")
        with (ROOT/"data.csv").open("w",newline="",encoding="utf-8") as f:
            writer=csv.writer(f)
            writer.writerow(["simulation_year","metric","drought_scenario","approx_kg"])
            writer.writerows(digitize(page))
        (ROOT/"labels.json").write_text(json.dumps(measure_labels(page),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Source PDF SHA-256", hashlib.sha256(args.paper.read_bytes()).hexdigest())


if __name__=="__main__":
    main()
