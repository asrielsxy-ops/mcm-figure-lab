"""Recreate the figure trace and worksheet extract: python extract.py PAPER.pdf DATA.xlsx OUT."""
import argparse
import csv
import io
from pathlib import Path
import string

import numpy as np
import openpyxl
from PIL import Image
import pymupdf


BASE = np.array([(237,125,49),(255,192,0),(112,173,71),(158,72,14),(153,115,0)],float)
SOURCE_HEIGHT = 294


def classify(rgb_column):
    # Every horizontal stripe in the image mixes one series colour with white.
    # Estimate the best tint of each base for each row. Fit ordered runs across
    # the bar; any absent position may be skipped.
    base=BASE[::-1]
    v=base-255
    delta=rgb_column[:,None,:]-255
    tint=np.clip((v*delta).sum(axis=2)/(v*v).sum(axis=1),0,1)
    err=((delta-tint[:,:,None]*v)**2).sum(axis=2)
    cost=err[0].copy()
    predecessors=np.zeros((len(rgb_column),5),dtype=int)
    for y in range(1,len(rgb_column)):
        nxt=cost.copy()
        for k in range(5):
            best=cost[:k+1].argmin()
            predecessors[y,k]=best
            nxt[k]=cost[best]+err[y,k]
        cost=nxt
    kind=int(cost.argmin())
    classes=[]
    for y in reversed(range(len(rgb_column))):
        classes.append(4-kind)
        kind=int(predecessors[y,kind])
    return np.bincount(classes,minlength=5)


def extract(paper,workbook,out):
    out.mkdir(parents=True,exist_ok=True)
    with pymupdf.open(paper) as doc:
        pg=doc[21]
        matched=[x for x in pg.get_images() if x[2:4]==(768,428)]
        assert len(matched)==1
        with Image.open(io.BytesIO(doc.extract_image(matched[0][0])["image"])) as im:
            rgb=np.asarray(im.convert("RGB"))
        inside=(rgb[23:317,:,:]<245).any(axis=2).mean(axis=0)>.99
        spans=np.flatnonzero(np.diff(np.r_[False,inside,False])).reshape(-1,2)
        spans=[(a,b) for a,b in spans if a>110 and b-a>=6]
        assert len(spans)==26
        with (out/"trace.csv").open("w",encoding="utf8",newline="") as stream:
            w=csv.writer(stream)
            w.writerow(["letter","center_x_px","first_height_px","second_height_px","third_height_px","fourth_height_px","fifth_height_px"])
            for letter,(left,right) in zip(string.ascii_lowercase,spans):
                x=(left+right-1)//2
                pixels=rgb[23:317,x-1:x+2,:].astype(float).mean(axis=1)
                heights=classify(pixels)
                assert sum(heights)==SOURCE_HEIGHT
                w.writerow([letter,x,*heights])
    wb=openpyxl.load_workbook(workbook,read_only=True,data_only=True)
    try:
        with (out/"data.csv").open("w",encoding="utf-8",newline="") as stream:
            w=csv.writer(stream)
            w.writerow(["worksheet_row","contest","word","try1","try2","try3","try4","try5","try6","X"])
            for row_no,row in enumerate(wb.active.values,1):
                if row_no>2 and isinstance(row[3],str):
                    w.writerow([row_no,int(row[2]),row[3].strip().lower(),*map(int,row[6:13])])
    finally:
        wb.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper",type=Path)
    parser.add_argument("workbook",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    extract(args.paper,args.workbook,args.out)
