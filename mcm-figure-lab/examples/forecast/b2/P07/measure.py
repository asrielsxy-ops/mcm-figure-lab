"""Digitize counted five-year cycles and the average trend of the published raster."""
import argparse
import csv
import io
from pathlib import Path

import numpy as np
from PIL import Image
import pymupdf as pdf


HERE=Path(__file__).resolve().parent


def measure(paper):
    with pdf.open(paper) as doc:
        xref,mask=next(row[:2] for row in doc[15].get_images() if row[0]==272)
        assert np.all(np.frombuffer(pdf.Pixmap(doc,mask).samples,np.uint8)==255)
        im=Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("RGB")
        im.save(HERE/"original.png")
    a=np.asarray(im).astype(float)
    blue=(a[:,:,2]-a[:,:,0]>55)&(a[:,:,1]-a[:,:,0]>20)
    orange=(a[:,:,0]-a[:,:,2]>70)&(a[:,:,0]-a[:,:,1]>35)
    # Calibrate the y-axis at the eight true tick marks, not at text edges.
    black=np.max(a,axis=2)<55
    ticks_y=np.flatnonzero(black[:,77])
    assert len(ticks_y)==8 and list(np.flatnonzero(black[429]))==[103,193,283,373,463,553]
    slope,offset=np.polyfit(ticks_y,range(650,299,-50),1)
    value=lambda row: round(float(slope*row+offset),2)
    # Find the vertical harvest reset near each year divisible by five.  Mid-line
    # estimation of rising limbs excludes the reset and crossings with orange.
    bounds=[102.1]
    for year in range(5,101,5):
        guess=round(102.5+year*4.51)
        columns=np.arange(guess-2,guess+3)
        counts=blue[62:420,columns].sum(axis=0)
        chosen=columns[counts>0.85*counts.max()]
        bounds.append(float(chosen.mean()))
    out=[]
    for i,(start,end) in enumerate(zip(bounds,bounds[1:])):
        points=[]
        for column in range(int(np.ceil(start+2)),int(np.floor(end-2))+1):
            candidates=np.flatnonzero(blue[62:419,column])+62
            # Omit isolated legend pixels well outside the plotting trajectory.
            candidates=candidates[abs(candidates-(409-3.2*(i*5+2.5)))<85]
            if 1<=len(candidates)<=10:
                points.append((column,float(np.median(candidates))))
        assert len(points)>=10
        xx,yy=np.transpose(points)
        model=np.polyfit(xx,yy,1)
        depart=abs(np.polyval(model,xx)-yy)
        keep=depart<2
        model=np.polyfit(xx[keep],yy[keep],1)
        out += [("model",5*i,"after_reset" if i else "initial",value(np.polyval(model,start))),
                ("model",5*i+5,"before_reset",value(np.polyval(model,end)))]
    edge=round(bounds[-1])
    final_ink=np.flatnonzero(blue[62:130,edge])+62
    out.append(("model",100,"after_reset",value(final_ink.max()-.5)))
    for year in range(101):
        # Select orange's center at the given year, excluding frame and legend.
        u=102.05+(bounds[-1]-102.05)*year/100
        cols=range(max(102,int(np.floor(u))-1),min(554,int(np.ceil(u))+2))
        xc=[]; ys=[]
        for col in cols:
            y=np.flatnonzero(orange[72:420,col])+72
            y=y[abs(y-(395-3*year))<45]
            if len(y):
                xc.append(col);ys.append(np.mean(y))
        assert xc
        out.append(("average",year,"trend",value(np.polyval(np.polyfit(xc,ys,1),u) if len(xc)>1 else ys[0])))
    with (HERE/"data.csv").open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f)
        w.writerow(["series","year","position","carbon_approx_Mg_per_ha"])
        w.writerows(out)
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("paper",type=Path)
    measure(cli.parse_args().paper)
