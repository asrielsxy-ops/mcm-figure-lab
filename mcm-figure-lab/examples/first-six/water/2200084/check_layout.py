"""Check searchable labels, their printed positions, the palette and the callouts."""
import csv
import json
import math
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image

from measure_angles import INNER, OUTER, CENTER, median_colors


HERE = Path(__file__).resolve().parent


def read_csv(name):
    with (HERE/name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def ink_center(row, image):
    left, top, right, bottom = (int(row["ink_"+side])
                                for side in ("left", "top", "right", "bottom"))
    x0, y0 = max(0,left-7), max(0,top-4)
    block = image[y0:bottom+6,x0:right+9].astype(int)
    y, x = np.where((block.max(axis=2) < 110) & (np.ptp(block,axis=2) < 23))
    return np.array([x0+(x.min()+x.max())/2, y0+(y.min()+y.max())/2])


source = np.asarray(Image.open(HERE/"original.png").convert("RGB"))
with pymupdf.open(HERE/"redraw.pdf") as doc:
    assert len(doc) == 1
    page = doc[0]
    assert len(page.get_images()) == 0
    pix = page.get_pixmap(matrix=pymupdf.Matrix(160/72,160/72))
    view = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height,pix.width,pix.n)
    lines = [line for b in page.get_text("dict")["blocks"]
             for line in b.get("lines",[])]
    text_rects = [pymupdf.Rect(line["bbox"]) for line in lines]
    text = ["".join(s["text"] for s in l["spans"]) for l in lines]
    assert len(text)==20 and sum("%" in t for t in text)==15
    assert all(page.rect.contains(rect) for rect in text_rects)
    assert all(not (a & b).get_area() for i,a in enumerate(text_rects) for b in text_rects[i+1:])
    assert sum(path["type"]=="s" for path in page.get_drawings()) == 15
    fonts = sorted({s["font"] for line in lines for s in line["spans"]})

layout = read_csv("source_layout.csv")
rings = read_csv("angle_estimates.csv")
colors = np.array([tuple(bytes.fromhex(row["color_hex"][1:])) for row in layout])
for image in (source,view):
    inner = median_colors(image,INNER,np.arange(125,195,2))
    outer = median_colors(image,OUTER,np.arange(225,297,2))
    sampled = np.column_stack((inner.reshape(5,3),outer.reshape(5,9))).reshape(20,3)
    error = np.abs(colors - sampled).max()
    assert error <= 1, error

center_errors = [float(np.linalg.norm(ink_center(r,source)-ink_center(r,view))) for r in layout]
outside = [r for r in layout if r["sector"] != "all"]
radial_errors = []
for r in outside:
    x,y = float(r["edge_x"])-CENTER[0], float(r["edge_y"])-CENTER[1]
    radial_errors.append(abs(math.hypot(x,y)-308.3))
    angle = math.degrees(math.atan2(x,-y)) % 360
    arc = next(s for s in rings if (s["state"],s["sector"])==(r["state"],r["sector"]))
    assert float(arc["start_deg_clockwise"])-0.15 <= angle <= float(arc["end_deg_clockwise"])+0.15,(r,angle)
assert max(radial_errors)<2 and max(center_errors)<3
report = {"source_image_px":[1170,788], "measured_sector_colors":20,
          "max_palette_difference_per_rgb_channel":float(error),
          "sector_labels_with_source_bound_leaders":15,"state_names":5,
          "max_label_center_displacement_px":round(max(center_errors),2),
          "max_leader_endpoint_radial_error_px":round(max(radial_errors),2),
          "clipped_or_intersecting_text_boxes":0,"raster_objects_in_redraw":0,
          "fonts": fonts,"NM_printed_subtotal_pct":99.0}
(HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps(report))
