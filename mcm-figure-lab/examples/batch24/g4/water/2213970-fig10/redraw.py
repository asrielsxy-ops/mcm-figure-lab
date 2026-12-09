"""Rebuild Fig. 10 from monthly marker measurements and visible curve traces."""
import csv
import json
from collections import defaultdict
from pathlib import Path

import pymupdf
from vector_canvas import Drawing

ROOT=Path(__file__).resolve().parent
STATES=["CA","AZ","NM","CO","WY"]
USES=["General","Generation"]
COLORS=["#515151","#f14040","#1a6fdf","#37ad6b","#b177de"]

def mark(d,x,y,k,color,r):
    if k==0:
        d.rect(x-r,y-r,2*r,2*r,color)
    elif k==1:
        d.dot(x,y,r*1.07,color)
    elif k==4:
        d.path([(x,y-r*1.4),(x+r*1.4,y),(x,y+r*1.4),(x-r*1.4,y)],color,closed=True,fill=True)
    else:
        flip=1 if k==2 else -1
        d.path([(x,y-r*1.49*flip),(x+r*1.35,y+r*.76*flip),(x-r*1.35,y+r*.76*flip)],color,closed=True,fill=True)

def minor_grid(d, x, y, length, vertical=False):
    # Five one-pixel dots per 18-pixel period, drawn as areas. A dashed hairline
    # may be promoted to a device pixel by a reader when this figure is reduced.
    width = .32
    rectangles = []
    for period in range(0, int(length)+1, 18):
        for shift in range(0, 9, 2):
            start = period+shift
            size = min(1, length-start)
            if size <= 0:
                break
            if vertical:
                xx, yy, w, h = x-width/2, y+start, width, size
            else:
                xx, yy, w, h = x+start, y-width/2, size, width
            rectangles.append(f"{xx:.3f} {yy:.3f} {w:.3f} {h:.3f} re")
    d.ops.extend(["0 .937255 0 rg", *rectangles, "f"])

def render_original(data,traces):
    attrs=json.loads((ROOT/"layout.json").read_text(encoding="utf8"))
    d=Drawing(ROOT/"redraw.pdf",430,189)
    for p,use in enumerate(USES):
        box=[(1.887,7.4183,211.6221/544,162.9957/419),
             (216.494,1.5831,211.6221/544,168.8309/434)][p]
        with d.frame(*box):
            left,top,right,base=[(78.5,13.5,516.5,365.5),(73.5,20.5,510.5,372.5)][p]
            # The original uses dotted minor grids between the labelled major ticks.
            for i in range(1,13,2):
                x=left+33.65*i
                minor_grid(d,x,top+1,base-top-2,vertical=True)
            intervals,step=[(11,32),(16,22)][p]
            for j in range(1,intervals,2):
                y=base-j*step
                minor_grid(d,left+8,y,right-left-8)
            d.path([(left,top),(left,base),(right,base)],"#000000",1)
            for i in range(14):
                x=left+i*33.65
                d.path([(x,base),(x,base+(7 if i%2==0 else 3))],"#000000",.85)
            for i in range(intervals+1):
                y=base-i*step
                d.path([(left-(7 if i%2==0 else 3),y),(left,y)],"#000000",.85)
            for k,st in enumerate(STATES):
                d.path(traces[use,st],COLORS[k],.95)
                for row in data[use,st]:
                    mark(d,float(row["x_px"]),float(row["y_px"]),k,COLORS[k],3.95)
            lx,ly,lw,lh=[(445.5,86.5,81,115),(421.5,96.5,66,95)][p]
            d.rect(lx,ly,lw,lh,"#ffffff")
            d.path([(lx,ly),(lx+lw,ly),(lx+lw,ly+lh),(lx,ly+lh)],"#000000",.9,closed=True)
            for k in range(5):
                y=[99.5,106.5][p]+k*[22.25,18.55][p]
                end=[488,456][p]
                d.path([(lx+2,y),(end,y)],COLORS[k],.95)
                mark(d,[468,440][p],y,k,COLORS[k],3.9)
            for role,word,bb in attrs["panels"][p]:
                if role=="ylabel":
                    x,y,x2,y2=bb
                    with d.frame(x,y2):
                        d.ops.append("0 -1 1 0 0 0 cm")
                        d.fitted((0,0,y2-y,x2-x),word,"Times")
                else:
                    d.fitted(bb,word,"Times")
    for text,bb in attrs["captions"]:
        d.fitted(bb,text,"Palatino")
    d.save()

def render_variant(data):
    """Outline the two August markers on the faithful vector page."""
    # Embedded chart crops use different origins and heights on the paper page.
    frames = ((1.887, 7.4183, 211.6221/544, 162.9957/419),
              (216.494, 1.5831, 211.6221/544, 168.8309/434))
    ink = pymupdf.sRGB_to_pdf(int(COLORS[0][1:], 16))
    with pymupdf.open(ROOT/"redraw.pdf") as doc:
        for use, (x0, y0, sx, sy) in zip(USES, frames):
            august = next(row for row in data[use,"CA"] if int(row["month"]) == 8)
            center = (x0 + sx*float(august["x_px"]), y0 + sy*float(august["y_px"]))
            doc[0].draw_circle(center, 3.8, color=ink, width=.7, overlay=True)
        doc.save(ROOT/"variant.pdf", deflate=True, no_new_id=True)


if __name__=="__main__":
    data=defaultdict(list)
    traces=defaultdict(list)
    with (ROOT/"monthly_flows.csv").open(encoding="utf8",newline="") as stream:
        for row in csv.DictReader(stream):
            data[row["use"],row["state"]].append(row)
    with (ROOT/"line_vertices.csv").open(encoding="utf8",newline="") as stream:
        for row in csv.DictReader(stream):
            traces[row["use"],row["state"]].append((float(row["x_px"]),float(row["y_px"])))
    render_original(data,traces)
    render_variant(data)
