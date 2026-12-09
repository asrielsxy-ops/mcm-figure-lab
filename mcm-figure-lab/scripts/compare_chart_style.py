"""Compare vector geometry, paint and text in a one-page baseline and its trial.

Usage: python compare_chart_style.py redraw.pdf variant.pdf
Colors describe PDF drawing instructions. Compare a raster source or a change of
series identity visually as well. Requires PyMuPDF.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

import pymupdf


def rgb_hex(components):
    if components is None:
        return None
    return "#" + "".join(f"{round(255*c):02X}" for c in components)


def freeze(value):
    if isinstance(value, (pymupdf.Rect, pymupdf.Point, pymupdf.Quad, list, tuple)):
        return tuple(freeze(v) for v in value)
    if isinstance(value, float):
        return round(value, 4)
    return value


def page_features(page):
    geometry,paint,text,ink=Counter(),Counter(),Counter(),set()
    for path in page.get_drawings():
        shape=tuple((key,freeze(path.get(key))) for key in
                    ("type","items","width","dashes","lineCap","lineJoin","even_odd","closePath"))
        color=(rgb_hex(path.get("color")),rgb_hex(path.get("fill")),
               path.get("stroke_opacity"),path.get("fill_opacity"))
        geometry[shape]+=1
        paint[(shape,color)]+=1
        ink.update(c for c in color[:2] if c is not None)
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines",[]):
            for span in line["spans"]:
                if span["text"].strip():
                    text[span["text"].strip()]+=1
                    ink.add(f"#{span['color']:06X}")
    return geometry,paint,text,ink


def compare(baseline,trial):
    with pymupdf.open(baseline) as a,pymupdf.open(trial) as b:
        if len(a)!=1 or len(b)!=1:
            raise ValueError("Supply two single-page chart PDFs.")
        original,changed=a[0],b[0]
        old_shape,old_paint,old_text,old_ink=page_features(original)
        new_shape,new_paint,new_text,new_ink=page_features(changed)
        return {
            "same_page_size":original.rect==changed.rect,
            "reference_paths":sum(old_shape.values()),
            "reference_geometry_missing":sum((old_shape-new_shape).values()),
            "reference_geometry_added":sum((new_shape-old_shape).values()),
            "reference_paths_with_changed_or_removed_paint":sum((old_paint-new_paint).values()),
            "vector_and_text_palette":sorted(new_ink),
            "colors_added":sorted(new_ink-old_ink),"colors_removed":sorted(old_ink-new_ink),
            "labels_added":sorted((new_text-old_text).elements()),
            "labels_removed":sorted((old_text-new_text).elements()),
        }


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline",type=Path)
    parser.add_argument("trial",type=Path)
    args=parser.parse_args()
    print(json.dumps(compare(args.baseline,args.trial),ensure_ascii=False,indent=2))
