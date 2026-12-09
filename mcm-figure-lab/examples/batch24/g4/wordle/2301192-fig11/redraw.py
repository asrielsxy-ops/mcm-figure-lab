"""Draw a published SSE curve from measured coordinates, and a typography study.

Run `python redraw.py` in any directory. Requires PyMuPDF, NumPy and Matplotlib.
The PDF reference and its bitmap are not used by this program.
"""
import csv
import json
import math
import os
from pathlib import Path

from matplotlib import font_manager
import numpy as np
import pymupdf as pdf


ROOT = Path(__file__).resolve().parent
LAYOUT = json.loads((ROOT/'layout.json').read_text(encoding='utf-8'))
with (ROOT/'visible_curve.csv').open(encoding='utf-8') as stream:
    DATA = list(csv.DictReader(stream))
FIRST = LAYOUT['team'] == '2301192'
BLACK = (0, 0, 0)
BLUE = (0, 0, .88) if FIRST else (31/255,119/255,180/255)


def face(windows_name, portable_name):
    local = Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/windows_name
    return str(local) if local.is_file() else font_manager.findfont(portable_name)


def write_original_labels(layer, on):
    # A large independently typeset label gives an ink bounding box. Only the native
    # editable PDF text is placed in the result; the small raster probe is discarded.
    windows_mono = face('simhei.ttf','DejaVu Sans Mono')
    axis_font = windows_mono if FIRST else face('times.ttf','STIXGeneral')
    tick_font = windows_mono if FIRST else font_manager.findfont('DejaVu Sans')
    labels = pdf.open(); placements=[]
    for label in LAYOUT['labels']:
        text = label['text']
        font_path = axis_font if label['role']=='axis' else tick_font
        work = labels.new_page(width=1500,height=135)
        work.insert_text((14,99),text,fontfile=str(font_path),fontname='LabelFont',fontsize=78)
        pixels = work.get_pixmap(colorspace=pdf.csGRAY,alpha=False)
        picture = np.frombuffer(pixels.samples,dtype=np.uint8).reshape(pixels.height,pixels.width)
        y,x = np.where(picture<150)
        ink = pdf.Rect(x.min(),y.min(),x.max()+1,y.max()+1)
        placements.append((pdf.Rect(label['box']),work.number,ink,label['angle']))
    for target,index,ink,angle in placements:
        layer[on].show_pdf_page(target,labels,index,clip=ink,rotate=angle,keep_proportion=False)
    labels.close()


def draw_faithful(line_color=BLUE, *, mark_selected=False):
    width,height = LAYOUT['size']
    left,top,right,bottom = LAYOUT['frame']
    plot = pdf.open(); plot.new_page(width=width,height=height)
    p = plot[0]; points = [(float(d['x_pixel']),float(d['y_pixel'])) for d in DATA]
    if FIRST:
        # Filled dots retain their area when a PDF reader enlarges thin stroked lines.
        # In the paper the dots repeat every 5.55 source pixels, in one-pixel rows.
        dots = p.new_shape()
        for x in LAYOUT['x_ticks'][1:-1]:
            for y in np.arange(top + 1, bottom - 1, 5.55):
                dots.draw_rect(pdf.Rect(x-.55,y-.9,x+.55,y+.9))
            p.draw_line((x,top),(x,top+6.5),color=BLACK,width=.78)
            p.draw_line((x,bottom-6.5),(x,bottom),color=BLACK,width=.78)
        for y in LAYOUT['y_ticks'][1:-1]:
            for x in np.arange(left + 1, right - 1, 5.55):
                dots.draw_rect(pdf.Rect(x-.9,y-.55,x+.9,y+.55))
            p.draw_line((left,y),(left+6.5,y),color=BLACK,width=.78)
            p.draw_line((right-6.5,y),(right,y),color=BLACK,width=.78)
        dots.finish(color=None,fill=(.60,.60,.60)); dots.commit(overlay=False)
    else:
        for x in LAYOUT['x_ticks']:
            p.draw_line((x,bottom),(x,bottom+19),color=BLACK,width=4)
        for y in LAYOUT['y_ticks']:
            p.draw_line((left-19,y),(left,y),color=BLACK,width=4)
    p.draw_rect(pdf.Rect(left,top,right,bottom),color=BLACK,width=1.45 if FIRST else 4)
    # Draw in a separate vector layer; trim first/last stars exactly at the plot frame.
    traces=pdf.open(); trace=traces.new_page(width=width,height=height)
    trace.draw_polyline(points,color=line_color,width=4.25 if FIRST else 8.5,lineJoin=1)
    if FIRST:
        for x,y in points:
            vertices=[]
            for j in range(10):
                radius=10 if j%2==0 else 3.75
                angle=-math.pi/2+j*math.pi/5
                vertices.append((x+radius*math.cos(angle),y+radius*math.sin(angle)))
            trace.draw_polyline(vertices+[vertices[0]],color=(.05,.05,.14),fill=line_color,width=.78)
    else:
        x,y=points[3]; orange=(1,165/255,0)
        trace.draw_line((x,y),(x,bottom),color=orange,width=9)
        trace.draw_circle((x,y),18.8,color=orange,fill=orange,width=1)
    frame=pdf.Rect(left,top,right,bottom)
    p.show_pdf_page(frame,traces,0,clip=frame)
    write_original_labels(plot,0)
    out=pdf.open()
    printed_width=362 if FIRST else 382
    page=out.new_page(width=printed_width,height=printed_width*height/width)
    page.show_pdf_page(page.rect,plot,0)
    if mark_selected:
        selected = next(row for row in DATA if int(row['k']) == 3)
        scale = page.rect.width / width
        center = pdf.Point(float(selected['x_pixel']) * scale, float(selected['y_pixel']) * scale)
        page.draw_circle(center, radius=17 * scale, color=line_color, width=0.90)
    out.subset_fonts()
    out.save(ROOT / ('variant.pdf' if mark_selected else 'redraw.pdf'), garbage=4, deflate=True)
    out.close(); traces.close(); plot.close()


def draw_variant():
    """Apply the blue sampled from the paper's JPEG to all three marks."""
    draw_faithful((0, 1/255, 253/255), mark_selected=True)


if __name__=='__main__':
    draw_faithful(); draw_variant()
