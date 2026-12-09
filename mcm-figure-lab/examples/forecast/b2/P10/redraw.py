"""Recreate the two drought-scenario trajectories from annual values in data.csv."""
import csv
import json
from math import sqrt
from pathlib import Path

import numpy as np
import pymupdf as pdf
from matplotlib.font_manager import FontProperties, findfont

ROOT=Path(__file__).resolve().parent
INK=(.149,.149,.149)
PANELS=(
    dict(metric="total",box=(21.63019,11.51208,190.20685,144.51648),
         upper=700, step=100, linewidth=1.16514, axes_width=.45311,
         colours=((0,.447,.741),(.851,.325,.098)), legend=(156.80223,14.6181,187.09943,28.01563)),
    dict(metric="individual",box=(235.34137,12.66772,399.27356,142.01147),
         upper=.25, step=.05, linewidth=1.13305, axes_width=.44063,
         colours=((.467,.675,.188),(.494,.184,.557)), legend=(366.78925,15.68829,396.25174,28.71704)),
)


def draw_marker(page, point, shape, colour, width):
    x,y=point
    if shape=="normal":
        height=width*2.222
        side=height*sqrt(3)/2
        vertices=[(x,y-height),(x-side,y+height/2),(x+side,y+height/2),(x,y-height)]
        page.draw_polyline(vertices, color=colour, width=width, closePath=True)
    else:
        page.draw_circle((x,y),width*1.667,color=colour,width=width)


def draw_panel(page, spec, rows, marked):
    box=pdf.Rect(spec["box"])
    left,top,right,bottom=box
    width=spec["linewidth"]
    axes=spec["axes_width"]
    page.draw_rect(box,color=INK,width=axes)
    tick=box.width*.01
    for year in range(20,61,5):
        x=left+(year-20)*box.width/40
        page.draw_line((x,top),(x,top+tick),color=INK,width=axes)
        page.draw_line((x,bottom),(x,bottom-tick),color=INK,width=axes)
    ticks=round(spec["upper"]/spec["step"])
    for i in range(ticks+1):
        y=bottom-i*box.height/ticks
        page.draw_line((left,y),(left+tick,y),color=INK,width=axes)
        page.draw_line((right,y),(right-tick,y),color=INK,width=axes)
    for scenario,colour in zip(("normal","severe"),spec["colours"]):
        series=sorted((int(row["simulation_year"]),float(row["approx_kg"])) for row in rows
                      if row["drought_scenario"]==scenario and row["metric"]==spec["metric"])
        points=[(left+(year-20)*box.width/40,bottom-value*box.height/spec["upper"])
                for year,value in series]
        page.draw_polyline(points,color=colour,width=width,lineJoin=1,closePath=False)
        for (year,value),point in zip(series,points):
            draw_marker(page,point,scenario,colour,width)
            if marked and spec["metric"]=="total" and scenario=="severe" and year==55:
                # Neighbouring segments are close: keep the highlight inside the marker.
                page.draw_circle(point,1.43,fill=colour,color=None)
                page.draw_line((point[0]-3.05,153.48),(point[0]+3.05,153.48),color=colour,width=.72)
    legend=pdf.Rect(spec["legend"])
    page.draw_rect(legend,color=INK,width=axes,fill=(1,1,1))
    for i,(scenario,colour) in enumerate(zip(("normal","severe"),spec["colours"])):
        x=legend.x0+legend.width*.0512
        end=legend.x0+legend.width*.436
        y=legend.y0+legend.height*(.2753+.4492*i)
        page.draw_line((x,y),(end,y),color=colour,width=width)
        draw_marker(page,((x+end)/2,y),scenario,colour,width)


def put_text(page, labels):
    fonts={}
    for bold in (False,True):
        props=FontProperties(family=["Times New Roman","Liberation Serif","STIXGeneral"],
                             weight="bold" if bold else "normal")
        font_file=str(findfont(props))
        fonts[bold]=(font_file,pdf.Font(fontfile=font_file))
    with pdf.open() as words:
        placements=[]
        for label in labels:
            font_path,font=fonts[label["bold"]]
            value=label["text"]
            q=words.new_page(width=font.text_length(value,fontsize=40)+32,height=60)
            rgb=tuple(((label["rgb"]>>shift)&255)/255 for shift in (16,8,0))
            q.insert_text((12,42),value,fontname="Serif",fontfile=font_path,fontsize=40,color=rgb)
            pix=q.get_pixmap(matrix=pdf.Matrix(2,2),colorspace=pdf.csGRAY,alpha=False)
            ar=np.frombuffer(pix.samples,np.uint8).reshape((pix.height,pix.width))
            ys,xs=np.nonzero(ar<160)
            glyph_rect=pdf.Rect(xs.min()/2,ys.min()/2,(1+xs.max())/2,(1+ys.max())/2)
            # Typeset a fresh glyph run. Only typography and measured ink bounds come from the original.
            placements.append((label,q.number,glyph_rect))
        for label,number,glyph_rect in placements:
            page.show_pdf_page(pdf.Rect(label["ink_box_pt"]),words,number,clip=glyph_rect,
                               keep_proportion=False,rotate=label["rotation"])


def draw(rows, labels, marked):
    with pdf.open() as doc:
        page=doc.new_page(width=404,height=162)
        for spec in PANELS:
            draw_panel(page,spec,rows,marked)
        put_text(page,labels)
        doc.subset_fonts()
        doc.save(ROOT/("variant.pdf" if marked else "redraw.pdf"),garbage=4,deflate=True,no_new_id=True)


if __name__=="__main__":
    with (ROOT/"data.csv").open(encoding="utf-8",newline="") as src:
        rows=list(csv.DictReader(src))
    labels=json.loads((ROOT/"labels.json").read_text(encoding="utf-8"))
    draw(rows,labels,False)
    draw(rows,labels,True)
