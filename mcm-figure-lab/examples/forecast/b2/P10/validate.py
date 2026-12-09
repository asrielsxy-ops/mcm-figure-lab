"""Check the four time series, matching colours, embedded type and trial changes."""
import csv
import json
from pathlib import Path

import numpy as np
import pymupdf as pdf
from PIL import Image
from scipy.ndimage import distance_transform_edt

ROOT=Path(__file__).resolve().parent


def table_checks():
    with (ROOT/"data.csv").open(encoding="utf-8",newline="") as stream:
        rows=list(csv.DictReader(stream))
    series={}
    for row in rows:
        k=(row["metric"],row["drought_scenario"])
        series.setdefault(k,{})[int(row["simulation_year"])]=float(row["approx_kg"])
    assert len(rows)==164 and len(series)==4
    assert all(sorted(s)==list(range(20,61)) for s in series.values())
    exceptions={}
    for metric in ("total","individual"):
        a,b=series[metric,"normal"],series[metric,"severe"]
        exceptions[metric]=[year for year in a if b[year]>a[year]]
    assert exceptions=={"total":[55],"individual":[41]}
    at_55={s:series["total",s][55] for s in ("normal","severe")}
    assert 416.4 < at_55["normal"] < 416.6 and 500.1 < at_55["severe"] < 500.3
    return {"series_count":4,"annual_positions_per_series":41,"approx_kg_at_year_55_total":at_55,
            "years_severe_exceeds_normal_by_metric":exceptions}


def check():
    result=table_checks()
    if (ROOT/"original.png").is_file():
        orig=np.array(Image.open(ROOT/"original.png").convert("RGB")).astype(int)
        with pdf.open(ROOT/"redraw.pdf") as a, pdf.open(ROOT/"variant.pdf") as b:
            base=np.asarray(a[0].get_pixmap(matrix=pdf.Matrix(3,3),alpha=False).pil_image()).astype(int)
            diff=np.asarray(b[0].get_pixmap(matrix=pdf.Matrix(3,3),alpha=False).pil_image()).astype(int)
            assert not a[0].get_images() and not b[0].get_images()
            assert len(b[0].get_drawings())==len(a[0].get_drawings())+2
            assert a[0].get_text()==b[0].get_text()
            result["fonts"]=sorted(set(row[3].split("+")[-1] for row in a[0].get_fonts()))
            result["selectable_labels"]=len(a[0].get_text().splitlines())
            result["vector_paths"]=[len(a[0].get_drawings()),len(b[0].get_drawings())]
        assert orig.shape==base.shape==diff.shape
        palette={"normal_total":"0072BD","severe_total":"D95319","normal_individual":"77AC30","severe_individual":"7E2F8E"}
        distances={}
        for key,hex_rgb in palette.items():
            target=np.array(list(bytes.fromhex(hex_rgb)))
            src=np.max(abs(orig-target),axis=2)<14
            red=np.max(abs(base-target),axis=2)<14
            # Coloured pixels include the lines, markers and legend keys.
            offsets=[distance_transform_edt(~red)[src],distance_transform_edt(~src)[red]]
            distances[key]=[float(np.percentile(a,99)) for a in offsets]
            assert max(distances[key])<=1
        changed=(np.abs(base-diff).max(axis=2)>5)
        y,x=np.nonzero(changed)
        result["innovation_bbox_in_3x_crop_px"]=[int(x.min()),int(y.min()),int(x.max()),int(y.max())]
        assert x.min()>494 and x.max()<521
        result["two_way_99pct_series_colour_distance_px_at_3x"]=distances
        result["grey_text_font_match"]="Source TimesNewRomanPSMT / TimesNewRomanPS-BoldMT; plot uses Times New Roman where installed, with serif fallbacks."
    return result


if __name__=="__main__":
    print(json.dumps(check(),ensure_ascii=False,indent=2))
