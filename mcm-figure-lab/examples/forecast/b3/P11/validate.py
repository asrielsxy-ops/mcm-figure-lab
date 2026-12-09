"""Audit the standalone vector rendering against its local source crop, if present."""
import csv
import json
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image
from scipy.ndimage import distance_transform_edt

HERE = Path(__file__).resolve().parent


def native_render(page):
    m = pymupdf.Matrix(1099/page.rect.width, 386/page.rect.height)
    return np.asarray(page.get_pixmap(matrix=m,alpha=False).pil_image(),dtype=int)


def chromatic_mask(im, site):
    r,g,b = im.transpose(2,0,1)
    if site=="2":
        color = (r-g>60) & (g-b<17)
    else:
        color = (r-g>45) & (g-b>38)
    y,x = np.indices(color.shape)
    # Use the main forecast region after the overprinted triangles end.
    return color & (x>=352) & (x<=972) & (y>=50) & (y<=240)


def inspect():
    with (HERE/"data.csv").open(encoding="utf-8",newline="") as handle:
        data = {int(r["year"]):r for r in csv.DictReader(handle)}
    assert list(data)==list(range(2013,2074))
    assert [y for y,item in data.items() if item["period"]=="forecast"]==list(range(2024,2074))
    def vals(year):
        return {s:float(data[year][c]) for s,c in [("point2_left","point2_left_axis_approx"),
                       ("point28_right","point28_right_axis_approx")]}
    audit = {"year_count":len(data),"values_per_year":2,"boundary_year":2023,
             "2023_readings":vals(2023),"2072_readings":vals(2072),"2073_readings":vals(2073),
             "reading_precision_note":"CSV carries calibration digits; image resolution is about 0.031 left-axis or 0.171 right-axis units per pixel. Occluded early-time symbols are less certain."}
    assert 3.19<vals(2073)["point2_left"]<3.27
    assert 91.0<vals(2073)["point28_right"]<92 and 95.5<vals(2072)["point28_right"]<96.3
    with pymupdf.open(HERE/"redraw.pdf") as a, pymupdf.open(HERE/"variant.pdf") as b:
        for key,d in [("redraw",a),("variant",b)]:
            pg=d[0]
            audit[key]={"paths":len(pg.get_drawings()),"embedded_fonts":[r[3].split("+")[-1] for r in pg.get_fonts()],
                        "text_labels":len(pg.get_text().splitlines()),"raster_objects":len(pg.get_images())}
            assert len(pg.get_text().splitlines())>=20 and not pg.get_images()
        assert a[0].get_text()==b[0].get_text()
        assert len(a[0].get_drawings())+1==len(b[0].get_drawings())
        base,trial = native_render(a[0]),native_render(b[0])
        yy,xx=np.nonzero(np.abs(base-trial).max(axis=2)>5)
        bbox=[int(xx.min()),int(yy.min()),int(xx.max()),int(yy.max())]
        audit["trial_changed_bbox_native_px"]=bbox
        assert 962<bbox[0]<972 and 972<bbox[2]<981 and 174<bbox[1] and bbox[3]<194
    if (HERE/"original.png").exists():
        source=np.array(Image.open(HERE/"original.png"),dtype=int)
        assert source.shape==base.shape
        audit["forecast_series_ink_distance_px"]={}
        for site in ["2","28"]:
            m1,m2=chromatic_mask(source,site),chromatic_mask(base,site)
            d1,d2=distance_transform_edt(~m2)[m1],distance_transform_edt(~m1)[m2]
            d={"p95":[float(np.percentile(d1,95)),float(np.percentile(d2,95))],
               "p99":[float(np.percentile(d1,99)),float(np.percentile(d2,99))]}
            assert max(d["p95"])<=1.1
            audit["forecast_series_ink_distance_px"][site]=d
        audit["ink_distance_method"]="Native 1099 x 386 px, x=352..972, y=50..240. Two-way nearest same-hue pixel distance ordered [source to redraw, redraw to source], per chromatic thresholds in validate.py. Excludes the early region with overlapping marks."
    return audit


if __name__=="__main__":
    result=json.dumps(inspect(),ensure_ascii=False,indent=2)
    (HERE/"audit.json").write_text(result+"\n",encoding="utf-8")
    print(result)
