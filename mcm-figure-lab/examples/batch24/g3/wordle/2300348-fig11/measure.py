"""Digitize visible point centres and ribbon boundaries from original PDF images.

Optional audit utility: python measure.py path/to/O_C_2300348.pdf output_directory
The redraw needs only the two CSV files, and never opens the original figure.
"""
import argparse
import csv
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image
import pymupdf
from scipy import ndimage, optimize


def read_centres(red, line):
    # Each round marker has a radius of about 4.6 source pixels. Match inward
    # versus outward colour at its rim, including partial rims in crowded areas.
    darkness = (255.0 - red) / 82
    yy, xx = np.mgrid[-8:9, -8:9]
    radius = np.hypot(yy, xx)
    inner = np.exp(-0.5*((radius-3.2)/.72)**2)
    outer = np.exp(-0.5*((radius-6.0)/.85)**2)
    ring = inner/inner.sum() - outer/outer.sum()
    score = ndimage.correlate(darkness, ring)
    support = ndimage.minimum_filter(darkness, size=3) > .52
    score[~support] = 0
    score[:43] = score[415:] = 0
    score[:, :85] = score[:, 611:] = 0
    maxima = (score == ndimage.maximum_filter(score, size=5)) & (score > .115)
    indices = sorted(np.argwhere(maxima), key=lambda yx: -score[tuple(yx)])
    centres = []
    for y, x in indices:
        # The regression line can create matches without a round marker.
        if abs(y-line(x)) < 4 and np.count_nonzero(
                darkness[y-4:y+5, x-3:x+4] > .55) < 42:
            continue
        if any((y-sy)**2+(x-sx)**2 < 4.15**2 for sy,sx in centres):
            continue
        centres.append((y, x))
    # In touching groups, look for an additional disk supported by currently
    # uncovered dark ink. Do not infer wholly hidden centres or multiplicities.
    dy, dx = np.mgrid[-5:6, -5:6]
    disk = (dx*dx+dy*dy <= 4.3**2)
    ink = (darkness > .54)
    within = ndimage.correlate(ink.astype(float), disk.astype(float))
    possible = (within >= .94*disk.sum()) & support
    possible[:43] = possible[415:] = False
    possible[:, :85] = possible[:, 611:] = False
    covered = np.zeros_like(ink)
    def mark(y, x):
        covered[y-5:y+6,x-5:x+6] |= disk
        possible[y-5:y+6,x-5:x+6] &= dx*dx+dy*dy >= 3.3**2
    for y,x in centres:
        mark(y,x)
    while True:
        uncovered = ndimage.correlate((ink & ~covered).astype(float), disk.astype(float))
        merit = np.where(possible, uncovered + 10*score, -1)
        y,x = np.unravel_index(np.argmax(merit),merit.shape)
        if merit[y,x] < 11:
            break
        centres.append((y,x))
        mark(y,x)
    return sorted(centres)


def ribbon_edges(red, line, xs):
    # From original colour, white is 255; ribbon background is about 242.
    # Obtain boundaries from luminance steps, omitting marker/line pixels.
    smoothed = ndimage.gaussian_filter(red.astype(float), .58)
    gradient = ndimage.sobel(smoothed, axis=0) / 8
    clean = ndimage.minimum_filter(red, size=(5,3)) > 227
    result = []
    for x in xs:
        center = line(x)
        pair = []
        for sign in (-1,1):
            levels = np.arange(3, 32)
            evidence = []
            for offset in levels:
                py = int(round(center+sign*offset))
                left, right = max(100,x-9), min(599,x+9)
                valid = clean[py,left:right+1]
                values = gradient[py,left:right+1][valid]
                evidence.append(np.median(sign*values) if len(values)>=3 else -1)
            winner = int(np.argmax(evidence))
            pair.append(center+sign*levels[winner] if evidence[winner]>1.25 else np.nan)
        result.append(pair)
    edges=np.array(result)
    for column in range(2):
        values=edges[:,column]
        valid=np.isfinite(values)
        # Capture the gradual narrowing/widening and resist markers in the band.
        sign=-1 if column==0 else 1
        offsets=sign*(values-line(xs))
        def width(params,locations):
            minimum, slope, midpoint=params
            return np.hypot(minimum,slope*(locations-midpoint))
        fit=optimize.least_squares(
            lambda params:width(params,xs[valid])-offsets[valid],
            x0=(7,.07,350),bounds=([1,0,160],[20,.4,560]),loss="soft_l1",f_scale=.7)
        edges[:,column]=line(xs)+sign*width(fit.x,xs)
    return edges


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_pdf",type=Path)
    parser.add_argument("destination",type=Path)
    args=parser.parse_args()
    args.destination.mkdir(exist_ok=True,parents=True)
    ymap=np.poly1d(np.polyfit([93,151,208,266,323,380],[.12,.10,.08,.06,.04,.02],1))
    data=[
        ("a",418,[-8,-7,-6,-5,-4,-3],[102,196,290,384,479,573],199.2,245.4),
        ("b",419,[.1,.15,.2,.25,.3,.35,.4,.45],[96,166,235,304,374,443,512,581],222.35,220.85),
    ]
    points,curves=[],[]
    with pymupdf.open(args.source_pdf) as doc:
        for panel,xref,xvalues,pixels,yleft,yright in data:
            arr=np.array(Image.open(BytesIO(doc.extract_image(xref)["image"])).convert("RGB"),dtype=float)
            red=arr[:,:,0]
            xmap=np.poly1d(np.polyfit(pixels,xvalues,1))
            line=np.poly1d(np.polyfit([99.5,599.5],[yleft,yright],1))
            for y,x in read_centres(red,line):
                points.append((panel,f"{xmap(x):.6f}",f"{ymap(y):.6f}"))
            xs=np.arange(100,601,5)
            for x,(upper,lower) in zip(xs,ribbon_edges(red,line,xs)):
                curves.append((panel,f"{xmap(x):.6f}",f"{ymap(line(x)):.6f}",
                               f"{ymap(lower):.6f}",f"{ymap(upper):.6f}"))
    for name,rows,headers in [
        ("visible_points.csv",points,["panel","x","hard_mode_share"]),
        ("visible_fits.csv",curves,["panel","x","fit","ribbon_low","ribbon_high"]),
    ]:
        with (args.destination/name).open("w",newline="",encoding="utf8") as fp:
            writer=csv.writer(fp)
            writer.writerow(headers)
            writer.writerows(rows)


if __name__=="__main__":
    main()
