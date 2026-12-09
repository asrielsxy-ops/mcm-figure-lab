"""Rebuild the seven EERIE forecasts as editable vector sectors, callouts and text."""
import csv
import json
import math
from pathlib import Path

from matplotlib.font_manager import FontProperties, findfont
from PIL import Image, ImageDraw, ImageFont
import pymupdf as pdf

ROOT = Path(__file__).resolve().parent


def rgb(value):
    return tuple(c / 255 for c in bytes.fromhex(value))


def offset(centre, radius, angle):
    return pdf.Point(centre[0] + radius * math.cos(angle), centre[1] + radius * math.sin(angle))


def sector(page, centre, radius, first, last, inset, fill):
    """Draw the circular sector, or its inset face within the darker rim."""
    half_angle = (last - first) / 2
    arc_radius = radius - inset
    tip_distance = inset / math.sin(half_angle)
    if tip_distance >= arc_radius:
        return
    tip = offset(centre, tip_distance, (first + last) / 2)
    adjustment = math.asin(inset / arc_radius)
    start, end = first + adjustment, last - adjustment
    shape = page.new_shape()
    shape.draw_line(tip, offset(centre, arc_radius, start))
    segments = math.ceil((end-start) / (math.pi/3))
    for step in range(segments):
        a = start + (end - start)*step/segments
        b = start + (end - start)*(step+1)/segments
        size = 4/3 * math.tan((b-a)/4) * arc_radius
        p = offset(centre, arc_radius, a)
        q = offset(centre, arc_radius, b)
        u = pdf.Point(p.x - size * math.sin(a), p.y + size * math.cos(a))
        v = pdf.Point(q.x + size * math.sin(b), q.y - size * math.cos(b))
        shape.draw_bezier(p, u, v, q)
    shape.draw_line(q, tip)
    shape.finish(color=None, fill=fill, closePath=True)
    shape.commit()


def font_file(weight):
    for family in ('Calibri', 'Carlito', 'DejaVu Sans'):
        try:
            return str(findfont(FontProperties(family=family, weight=weight), fallback_to_default=False))
        except ValueError:
            continue
    raise RuntimeError('Install Calibri, Carlito or DejaVu Sans to render the labels.')


def label(page, value, target, font_path, resource):
    """Fit a live text run to the measured ink box using its own font metrics."""
    em = 256
    pil_font = ImageFont.truetype(font_path, em)
    bounds = pil_font.getbbox(value, anchor='ls')
    image = Image.new('L', (bounds[2] - bounds[0]+8, bounds[3]-bounds[1]+8))
    ImageDraw.Draw(image).text((4-bounds[0], 4-bounds[1]), value, font=pil_font, fill=255, anchor='ls')
    ink = image.point(lambda c: 255 if c>=160 else 0).getbbox()
    left = ink[0]-4+bounds[0]
    top = ink[1]-4+bounds[1]
    sx = (target[2]-target[0])/(ink[2]-ink[0])
    sy = (target[3]-target[1])/(ink[3]-ink[1])
    origin = pdf.Point(target[0]-left*sx, target[1]-top*sy)
    page.insert_text(origin, value, fontsize=em*sy, color=rgb('595959'), fontname=resource,
                     fontfile=font_path, morph=(origin, pdf.Matrix(sx/sy,1)))


def draw(rows, layout, trial):
    width, height = layout['canvas']
    amounts = [float(row['expected_percent']) for row in rows]
    fonts = {key:font_file(key) for key in ('normal','bold')}
    with pdf.open() as drawing:
        page = drawing.new_page(width=width, height=height)
        page.draw_rect(pdf.Rect(1,1,width-1,height-1), width=1.9, color=rgb('dadada'))
        first = -math.pi/2
        for value, item in zip(amounts, layout['slices']):
            last = first + 2*math.pi*value/sum(amounts)
            for inset, field in [(0,'edge'),(10.8,'face')]:
                sector(page, item['centre'], item['radius'], first, last, inset, rgb(item[field]))
            first = last
        for i,row in enumerate(rows):
            pts = layout['callouts'][i]
            page.draw_polyline(pts, closePath=True, fill=rgb('ffffff'), color=rgb('c0c0c0'),
                               width=1.85, lineJoin=1)
            label(page,row['expected_percent'],layout['label_ink_bounds'][i],fonts['bold'],'Amounts')
            y = layout['legend_marker_y'][i]
            page.draw_rect(pdf.Rect(921.9,y-7.5,936.9,y+7.5), color=None, fill=rgb(layout['slices'][i]['edge']))
            label(page,row['legend'],layout['legend_ink_bounds'][i],fonts['normal'],'Legend')
        if trial:
            i = max(range(len(amounts)), key=amounts.__getitem__)
            for boxes in ('label_ink_bounds','legend_ink_bounds'):
                left, _, right, bottom = layout[boxes][i]
                y = bottom+4
                page.draw_line((left,y),(right,y),width=2.25,color=rgb(layout['slices'][i]['edge']))
        drawing.subset_fonts()
        drawing.save(ROOT / ('variant.pdf' if trial else 'redraw.pdf'),deflate=True,garbage=4,no_new_id=True)


if __name__ == '__main__':
    with (ROOT/'data.csv').open(encoding='utf-8',newline='') as stream:
        rows = list(csv.DictReader(stream))
    layout = json.loads((ROOT/'layout.json').read_text(encoding='utf-8'))
    for trial in (False,True):
        draw(rows,layout,trial)

