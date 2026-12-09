"""Check the finish-time labels at native PDF scale. Use --previous for the former table."""
import argparse
import json
from pathlib import Path

import numpy as np
import pymupdf as fitz


ROOT = Path(__file__).resolve().parent


def old_layout(page):
    rows = [(w[4], fitz.Rect(w[:4])) for w in page.get_text("words")]
    percentages = {name: box for name,box in rows if name.endswith("%") and "." in name}
    grids = sorted({round(d["rect"].x0,2) for d in page.get_drawings()
                    if d["rect"].width < .01 and d["rect"].height > 100})
    crossings = {name: [x for x in grids if box.x0<x<box.x1]
                 for name,box in percentages.items()}
    scale = 8
    pix = page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False)
    rgb = np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3).astype(int)
    ink_counts = {}
    for name, lines in crossings.items():
        if not lines:
            continue
        box = percentages[name]
        x = lines[0]
        band=rgb[int(np.ceil(box.y0*scale)):int(np.floor(box.y1*scale)),
                 int(np.ceil((x-.275)*scale)):int(np.floor((x+.275)*scale))+1]
        # Old result values are saturated teal or rust; grid is pale and neutral.
        glyph_pixels=(np.ptp(band,axis=2)>35) & (band.mean(axis=2)<160)
        ink_counts[name]=int(glyph_pixels.sum())
    header = {name: box for name,box in rows if 47<box.y0<54}
    delta = next(box for name,box in header.items() if name.startswith("Δ"))
    unit = next(box for name,box in header.items() if "m/s)" in name)
    markers = [d for d in page.get_drawings() if d.get("fill") and d["rect"].width<8
               and 135 < (d["rect"].y0+d["rect"].y1)/2 < 145]
    zero = percentages["0.00%"]
    marker = markers[0]
    # Shape bounding boxes omit half the stroke width at either edge.
    gap = zero.x0 - (marker["rect"].x1 + marker["width"]/2)
    col_gap = percentages["−0.81%"].x0 - next(box.x1 for name,box in rows if name=="−25%")
    return {"grid_x_pt": grids, "result_text_boxes_crossed_by_grid": {k:v for k,v in crossings.items() if v},
            "coloured_glyph_pixel_counts_in_grid_strips_at_8px_per_pt":ink_counts,
            "gap_header1_to_header2_pt": round(delta.x0-unit.x1,2),
            "first_row_gap_wind_change_to_time_value_pt": round(col_gap,2),
            "gap_zero_diamond_to_zero_value_pt": round(gap,2)}


def clearance_to_baseline(pdf, base_page, scale=8):
    """Distance from each new word box to the nearest old ink-pixel centre, in pt."""
    pix = base_page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False,colorspace=fitz.csGRAY)
    plane = np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width)
    iy,ix=np.nonzero(plane < 180)
    x=(ix+.5)/scale
    y=(iy+.5)/scale
    result={}
    for word in pdf.get_text("words"):
        if not word[4].startswith("≈"):
            continue
        b=fitz.Rect(word[:4])
        dx=np.maximum.reduce([b.x0-x,x-b.x1,np.zeros_like(x)])
        dy=np.maximum.reduce([b.y0-y,y-b.y1,np.zeros_like(y)])
        result[word[4]] = {"box_pt":[round(v,2) for v in b],
                           "clearance_to_baseline_ink_pt":round(float(np.hypot(dx,dy).min()),2)}
    return result


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--previous",type=Path)
    args=cli.parse_args()
    with fitz.open(ROOT/"redraw.pdf") as base,fitz.open(ROOT/"variant.pdf") as variant:
        old,now=base[0],variant[0]
        inks=clearance_to_baseline(now,old)
        assert set(inks)=={"≈−0.81%", "≈+0.84%"}
        assert all(r["clearance_to_baseline_ink_pt"]>=1.8 for r in inks.values())
        assert old.rect==now.rect
        assert old.get_drawings()==now.get_drawings()
        assert not now.get_images()
        result={"figure":22,"units":"PDF pt","clearance_method":"Baseline rasterized at 8 px/pt. Ink has grey value below 180. Distances use new word boxes and old ink-pixel centres, including curves, markers, ticks, frames and text.",
                "revised_label_clearance":inks,"unchanged_vector_paths":len(old.get_drawings()),
                "result_labels_now":2,"curve_markers":7,
                "embedded_fonts":list(sorted({font[3].split('+')[-1] for font in now.get_fonts()}))}
    if args.previous:
        with fitz.open(args.previous) as before:
            result["previous"]=old_layout(before[0])
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
