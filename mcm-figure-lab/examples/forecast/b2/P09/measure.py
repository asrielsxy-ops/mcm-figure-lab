"""Read the Brunei scenario paths and original tick/legend positions from Figure 14."""
import argparse
import csv
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
import pymupdf as pdf


ROOT = Path(__file__).resolve().parent
X0, YEAR_WIDTH = 104.8, 7.0
Y0, PX_PER_BILLION = 419.0, .89286
SERIES = {"unchanged": (0,176,240), "reformed": (237,125,49)}


def colour_fraction(rgb, ink):
    target = 255 - np.array(ink, dtype=float)
    darkness = 255 - rgb.astype(float)
    alpha = (darkness*target).sum(axis=2)/(target@target)
    error = np.linalg.norm(darkness-alpha[:,:,None]*target,axis=2)
    return np.where((alpha > .13) & (error < 22),alpha,0)


def text_layout(rgb):
    neutral = (np.max(rgb,axis=2)-np.min(rgb,axis=2)<70) & (rgb.mean(axis=2)<180)
    out = []
    def find(value,crop,angle=0):
        a,b,c,d = crop
        y,x=np.where(neutral[b:d,a:c])
        assert len(x)>0
        out.append({"text":value,"ink_box":[int(x.min()+a),int(y.min()+b),int(x.max()+a+1),int(y.max()+b+1)],"angle":angle})
    for value in range(0,451,50):
        cy=round(Y0-value*PX_PER_BILLION)
        find(str(value),(43,cy-15,93,cy+15))
    for yr in range(1970,2097,7):
        end=round(X0+(yr-1970)*YEAR_WIDTH)
        find(str(yr),(end-44,442,end+3,496),45)
    find("GGDP(billion)",(3,135,45,306),90)
    find("Year",(510,505,604,536))
    find("Not to Change",(272,43,434,79))
    find("To Change",(272,82,432,122))
    return out


def measure(paper):
    with pdf.open(paper) as doc:
        raw=Image.open(io.BytesIO(doc.extract_image(79)["image"])).convert("RGB")
        mask=Image.open(io.BytesIO(doc.extract_image(78)["image"])).convert("L")
        assert mask.getextrema()==(255,255)
        raw.save(ROOT/"original.png")
    rgb=np.asarray(raw)
    height,width,_=rgb.shape
    assert (width,height)==(1026,537)
    y,x=np.mgrid[:height,:width]
    weights={}
    for name,ink in SERIES.items():
        c=colour_fraction(rgb,ink)
        c[(y>419)|(y<40)|((x<477)&(y<120))]=0
        weights[name]=c
    results=[]
    for yr in range(1970,2101):
        cx=X0+(yr-1970)*YEAR_WIDTH
        row=[yr]
        for key in SERIES:
            lo, hi = max(105,int(np.floor(cx))-1), min(1015,int(np.ceil(cx))+1)
            column=weights[key][:,lo:hi+1].sum(axis=1)
            value=""
            if column.sum()>.1:
                pixel=np.average(np.arange(height)+.5,weights=column)
                value=round((Y0-pixel)/PX_PER_BILLION,2)
            row.append(value)
        row.append("two colours separable" if row[1]!="" else "blue centre unreadable at year")
        results.append(row)
    with (ROOT/"data.csv").open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(["year","unchanged_approx_billion","reformed_approx_billion","visible_at_sample"])
        writer.writerows(results)
    (ROOT/"text-layout.json").write_text(json.dumps(text_layout(rgb),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper",type=Path)
    measure(parser.parse_args().paper)
