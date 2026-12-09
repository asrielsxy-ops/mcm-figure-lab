"""Audit the ticks-only facsimile of Fig. 9, team 2218897, against the original PDF.

python check_fidelity.py figure.pdf --source paper.pdf --data data.csv --out audit.json
Requires PyMuPDF and NumPy. The original figure and source PDF are not distributed.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

import numpy as np
import pymupdf


COLORS = [(1, 0, 0), (0, .5, 0), (0, 0, 1)]
DOMAINS = ["People", "Technology", "Process"]
SOURCE_DIGEST = "893fe4680ecaaf8be8098082fb4c99f71a8f974c7840e4396681cd21ed6199fe"


def equal_rgb(value, target):
    return value is not None and np.allclose(value, target, atol=.003)


def subpaths(path):
    """Flatten PDF curves and split disconnected drawing operations."""
    segments = []
    points = []
    for item in path["items"]:
        if item[0] not in {"l", "c"}:
            continue
        coords = [np.array(p) for p in item[1:]]
        if points and not np.allclose(points[-1], coords[0], rtol=0, atol=.03):
            segments.append(np.array(points))
            points = []
        if not points:
            points = [coords[0]]
        if item[0] == "l":
            points.append(coords[-1])
        else:
            a,b,c,d = coords
            points.extend((1-t)**3*a + 3*t*(1-t)**2*b + 3*t**2*(1-t)*c + t**3*d
                          for t in np.linspace(0,1,9)[1:])
    if points:
        segments.append(np.array(points))
    return segments


def rings(paths):
    found = []
    for path in paths:
        if not path["color"] or path["width"] is None or len(path["items"]) < 4:
            continue
        rect = path["rect"]
        if min(rect.width, rect.height) < 10:
            continue
        for pts in subpaths(path):
            if len(pts) < 15:
                continue
            low, high = pts.min(axis=0), pts.max(axis=0)
            center = (low+high)/2
            diameter = high-low
            r = float(diameter.mean()/2)
            if r < 4 or max(diameter)-min(diameter) > .02*r:
                continue
            if max(abs(np.linalg.norm(pts-center, axis=1)-r)) > .018*r:
                continue
            angles = np.mod(np.arctan2(*(pts-center).T[::-1]),2*math.pi)
            gaps = np.diff(np.r_[np.sort(angles),min(angles)+2*math.pi])
            if max(gaps) > math.radians(30):
                continue
            found.append((center,r,path["width"]))
    return found


def is_ink(path,color,paint):
    return equal_rgb(path.get(paint),color) and min(path["rect"].width,path["rect"].height)>10


def read_art(paths):
    circles = rings(paths)
    panels = []
    for color in COLORS:
        profiles = [p for p in paths if is_ink(p,color,"color")]
        fills = [p for p in paths if is_ink(p,color,"fill")]
        if len(profiles)!=1 or len(fills)!=1:
            panels.append({})
            continue
        profile = profiles[0]
        box = profile["rect"]
        mean = np.array([(box.x0+box.x1)/2,(box.y0+box.y1)/2])
        possible = [(c,r,width) for c,r,width in circles if np.linalg.norm(c-mean)<.6*r]
        if not possible:
            panels.append({})
            continue
        center,r,width = max(possible,key=lambda entry:entry[1])
        inner_widths=[wid for c,rad,wid in circles if np.linalg.norm(c-center)<.006*r and rad<.99*r]
        relative = sorted({round(rad/r,3) for c,rad,wid in circles
                           if np.linalg.norm(c-center)<.006*r and rad<=r*1.01})
        xy = [np.array(item[1]) for item in profile["items"] if item[0]=="l"]
        if xy:
            xy.append(np.array(profile["items"][-1][-1]))
        panels.append(dict(center=center, radius=r, rim_ratio=width/(2*r),
                           profile_ratio=profile["width"]/(2*r), rings=relative,
                           max_inner_ratio=max(inner_widths, default=0)/(2*r),
                           alpha=fills[0]["fill_opacity"], xy=np.array(xy)))
    return panels


def normalize(s):
    return unicodedata.normalize("NFKC",s).replace("−","-").replace("‐","-").replace("‑","-").lower()


def text_tokens(s):
    return re.findall(r"[a-z]+|\d+(?:\.\d+)?",normalize(s))


TICK_SETS = [(60,70,80,90,100), (30,50,70,90,100), (60,70,80,90,100)]


def words_and_ticks(page, panels, clip):
    """Read independently painted text runs. Adjacent 90 and 100 can merge in words()."""
    visible=[]
    ticks=[{} for _ in panels]
    for trace in page.get_texttrace():
        if trace["type"]==3 or trace["opacity"]<.01 or not trace["chars"]:
            continue
        text=normalize("".join(chr(c[0]) for c in trace["chars"])).strip()
        origin=np.array(trace["chars"][0][2])
        if not clip.contains(pymupdf.Point(*origin)):
            continue
        visible.append(text)
        if not re.fullmatch(r"(?:30|50|60|70|80|90|100)",text):
            continue
        for j,panel in enumerate(panels):
            if not panel:
                continue
            relative=(origin-panel["center"])/panel["radius"]
            if np.linalg.norm(relative)<1.23:
                ticks[j].setdefault(int(text),[]).append(relative)
    return visible,ticks


def read_markers(paths, panel, color):
    markers=[]
    for path in paths:
        box=path["rect"]
        if not equal_rgb(path.get("fill"),color) or not equal_rgb(path.get("color"),color):
            continue
        size=(box.width+box.height)/2
        if not 0 < size < panel["radius"]*.13 or abs(box.width-box.height)>.02*size:
            continue
        segs=subpaths(path)
        if not segs or len(segs[0])<15:
            continue
        center=np.array([(box.x0+box.x1)/2,(box.y0+box.y1)/2])
        if max(abs(np.linalg.norm(segs[0]-center,axis=1)-size/2))>.025*size:
            continue
        coordinate=(center-panel["center"])/panel["radius"]
        if not any(np.linalg.norm(p["xy"]-coordinate)<.002 for p in markers):
            markers.append({"xy":coordinate,"diameter_over_r":size/panel["radius"],
                            "edge_width_over_r":path["width"]/panel["radius"]})
    return markers


def bidirectional_error(a,b):
    if not a.size or not b.size:
        return float("inf")
    dists=np.linalg.norm(a[:,None,:]-b[None,:,:],axis=2)
    return float(max(dists.min(axis=0).max(),dists.min(axis=1).max()))


def vec(v):
    return [round(float(x),6) for x in v]


def verify(target, source, data):
    if hashlib.sha256(source.read_bytes()).hexdigest()!=SOURCE_DIGEST:
        raise ValueError("Use the archived 2218897 PDF version specified in the case.")
    with data.open(encoding="utf-8-sig",newline="") as file:
        rows=list(csv.DictReader(file))
    with pymupdf.open(source) as doc:
        page=doc[19]
        table=page.get_text().split("Table 5: Evaluation for indicators")[0]
        for i,name in enumerate(DOMAINS):
            group=sorted((row for row in rows if row["dimension"]==name),
                         key=lambda row: int(row["indicator_order"]))
            values=r"\s+".join(re.escape(row["maturity_score"]) for row in group)
            assert re.search(r"\bV"+str(i+1)+r"\s+"+values+r"(?:\s+Nan)?\b",table)
        clip=pymupdf.Rect(90,374,516,506)
        paths=[p for p in page.get_drawings() if clip.contains(p["rect"])]
        reference=read_art(paths)
        _,ref_ticks=words_and_ticks(page, reference, clip)
        ref_marks=[read_markers(paths,panel,color) for panel,color in zip(reference,COLORS)]
        assert [sorted(t) for t in ref_ticks]==[list(v) for v in TICK_SETS]
    with pymupdf.open(target) as doc:
        page=doc[0]
        paths=page.get_drawings()
        checks={"one_vector_page":len(doc)==1 and not page.get_image_info() and bool(paths) and bool(page.get_fonts())}
        observed=read_art(paths)
        labels,actual_ticks=words_and_ticks(page,observed,page.rect)
        # Keep the visible page text inventory independent of the trace/anchor test.
        raw=normalize(page.get_text())
        words=Counter(text_tokens(raw.replace("90100","90 100")))
    checks["three_circular_panels"]=all(observed)
    expected=[]
    for row in rows:
        expected.extend(text_tokens(row["indicator"]))
    for i,scale in enumerate(TICK_SETS):
        expected.extend(text_tokens(f"({chr(97+i)}) V{i+1}"))
        expected.extend(map(str,scale))
    # Some paper exports crop the endings of 'product(s)' and 'leve(l)'.
    if words["product"]==1 and words["products"]==0:
        words["products"]=words.pop("product")
    if words["leve"]==1 and words["level"]==1:
        words["level"]+=words.pop("leve")
    target_counts=Counter(expected)
    extra,missing=words-target_counts,target_counts-words
    checks["exact_visible_inventory"]=not extra and not missing
    checks["no_extra_heading_or_legend"]=not any(k.isalpha() for k in extra)
    decimals=sorted(re.findall(r"\b\d+\.\d+\b"," ".join(labels)))
    checks["no_direct_observation_labels"]=not decimals
    report={"paper_sha256":SOURCE_DIGEST,"figure_sha256":hashlib.sha256(target.read_bytes()).hexdigest(),
            "unexpected_tokens":dict(extra),"missing_tokens":dict(missing),"direct_numeric_labels":decimals,
            "panels":[]}
    for j,(ref,test,source_ticks,cand_ticks,markers) in enumerate(zip(reference,observed,ref_ticks,actual_ticks,ref_marks)):
        if not test:
            report["panels"].append({"name":DOMAINS[j],"complete_vector_circles_and_profile":False})
            continue
        passed={}
        src_xy=(ref["xy"]-ref["center"])/ref["radius"]
        obs_xy=(test["xy"]-test["center"])/test["radius"]
        path_err=bidirectional_error(src_xy,obs_xy)
        passed["actual_paper_vertices_including_closure"]=path_err<=.002
        passed["ring_radii_match"]=(len(test["rings"])==4 and
                      np.allclose(test["rings"],ref["rings"],atol=.002,rtol=0))
        passed["thin_source_lines"]=all(0<test[k]<=1.12*ref[k] for k in ["rim_ratio","profile_ratio","max_inner_ratio"])
        passed["transparent_source_fill"]=abs(test["alpha"]-ref["alpha"])<.005
        cand_markers=read_markers(paths,test,COLORS[j])
        actual_m=np.array([m["xy"] for m in cand_markers])
        source_m=np.array([m["xy"] for m in markers])
        marker_err=bidirectional_error(source_m,actual_m)
        passed["marker_positions_and_count"]=(len(markers)==len(cand_markers) and marker_err<=.002)
        passed["marker_diameter_and_line"]=(bool(cand_markers) and all(
            abs(m[k]-markers[0][k])<.002 for k in ["diameter_over_r","edge_width_over_r"] for m in cand_markers))
        passed["only_original_tick_values"]=sorted(cand_ticks)==list(TICK_SETS[j]) and all(len(v)==1 for v in cand_ticks.values())
        tick_metrics=[]
        for value in TICK_SETS[j]:
            ref_xy=source_ticks[value][0]
            hit=cand_ticks.get(value,[])
            if len(hit)!=1:
                continue
            dd=float(np.linalg.norm(hit[0]-ref_xy))
            tick_metrics.append({"value":value,"ref_baseline_left_R":vec(ref_xy),
                                 "export_baseline_left_R":vec(hit[0]),"distance_R":round(dd,4)})
        # The rendered outer two numbers may be staggered by less than a glyph to avoid overlap.
        passed["labels_stay_on_reference_tick_ray"]=(len(tick_metrics)==5 and
                                all(t["distance_R"]<=.172 for t in tick_metrics))
        checks.update({DOMAINS[j]+"/"+name:bool(ok) for name,ok in passed.items()})
        report["panels"].append({"name":DOMAINS[j],"radial_ticks":tick_metrics,
                   "ring_radii_fractions":test["rings"],"reference_marker_count":len(markers),
                   "export_marker_count":len(cand_markers),"bidirectional_profile_vertex_error_R":round(path_err,7),
                   "profile_pt":round(test["profile_ratio"]*2*test["radius"],4),
                   "rim_pt":round(test["rim_ratio"]*2*test["radius"],4),
                   "interior_grid_pt":round(test["max_inner_ratio"]*2*test["radius"],4)})
    report.update(checks=checks,passed=all(checks.values()))
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target",type=Path)
    parser.add_argument("--source",type=Path,required=True)
    parser.add_argument("--data",type=Path,required=True)
    parser.add_argument("--out",type=Path)
    args=parser.parse_args()
    result=verify(args.target,args.source,args.data)
    if args.out:
        args.out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
    print("PASS" if result["passed"] else "FAIL",[k for k,v in result["checks"].items() if not v])
    raise SystemExit(0 if result["passed"] else 1)


