"""Draw the two published site trajectories from independent, axis-calibrated data."""
import csv
from pathlib import Path

import numpy as np
import pymupdf
from matplotlib.font_manager import FontProperties, findfont

HERE = Path(__file__).resolve().parent
# Plot page is the printed dimensions of the source chart. Geometry below is
# expressed in units of the original 1099 by 386 pixel plotting viewport.
SCALE = 395.74 / 1099
INK = "#141414"
RED = "#f04349"
ORANGE = "#f3a050"
HISTORICAL_PINK = "#fff0f3"
PINK_BORDER = "#e5bdc5"


def point(x, y):
    return pymupdf.Point((x + .5)*SCALE, (y + .5)*SCALE)


def rgb(h):
    return tuple(int(h[i:i+2], 16)/255 for i in (1,3,5))


def year_position(year):
    if year < 2027:
        return 163.9 + (year-2013)*13.46
    return 353.51 + (year-2027)*13.42


def draw(rows, trial):
    doc = pymupdf.open()
    page = doc.new_page(width=1099*SCALE, height=386*SCALE)
    faces = {}
    for name, weight in [("serif","normal"),("bold","bold")]:
        path = findfont(FontProperties(family=["Times New Roman","Liberation Serif","DejaVu Serif"],
                                       weight=weight))
        faces[name] = (path, pymupdf.Font(fontfile=path))

    def label(x, baseline, text, size, span, align="left", bold=False, vertical=False):
        role = "bold" if bold else "serif"
        path, font = faces[role]
        inkspan = font.text_length(text, fontsize=size)
        offset = span/2 if align == "center" else span if align == "right" else 0
        if vertical:
            start = point(x,baseline+offset)
            scaling = pymupdf.Matrix(1,span/inkspan)
        else:
            start = point(x-offset,baseline)
            scaling = pymupdf.Matrix(span/inkspan,1)
        page.insert_text(start, text, fontsize=size*SCALE, fontname="Type"+role, fontfile=str(path),
                         color=rgb(INK), rotate=90 if vertical else 0, morph=(start,scaling))

    def line(points, color, width=1.5, dashes=None):
        page.draw_polyline([point(x,y) for x,y in points], color=rgb(color),
                           width=width*SCALE, lineCap=0, lineJoin=1, dashes=dashes)

    def solid(points, color):
        page.draw_polyline([point(x,y) for x,y in points], color=None, fill=rgb(color),
                           closePath=True)

    # Preserve the publication's distinct historical area and break-year rule.
    page.draw_rect(pymupdf.Rect(point(56.6,27.4),point(296.9,320.6)),
                   color=rgb("#efdfe3"), fill=rgb(HISTORICAL_PINK), width=1.05*SCALE)
    line([(296.8,24),(296.8,320.7)],PINK_BORDER,2.45,dashes=f"[{8*SCALE} {8*SCALE}] 0")

    # The horizontal axis in the paper extends beyond the right ordinate.
    line([(53,320.6),(1060,320.6)],INK,1.8)
    solid([(1054,315),(1066,320.6),(1054,326.3)],INK)
    for x in [56.6,1028]:
        line([(x,320.8),(x,34.2)],INK,1.8)
        solid([(x,26.3),(x-5.8,38),(x+5.8,38)],INK)

    left_y = lambda value: 288 - value*260.3/8
    right_y = lambda value: 320.5 - (value-50)*292.8/50
    for val in range(-1,9):
        y = left_y(val)
        if val < 8:
            line([(49 if val%2==0 else 53,y),(56.5,y)],INK,1.55)
        if val >= 0 and val%2==0:
            label(43.2,y+5.45,str(val),16.5,9.0,align="right",bold=True)
    for val in range(50,101,5):
        y = right_y(val)
        if 50 < val < 100:
            line([(1020 if val%10==0 else 1024,y),(1028,y)],INK,1.55)
        if val%10==0:
            label(1038.3,y+5.7,str(val),16.5,len(str(val))*9.0,bold=True)

    decade_x = {2010:123.7,2020:257.8,2030:394.3,2040:528.7,
                2050:662.7,2060:796.8,2070:930.9,2080:1065.5}
    for year,x in decade_x.items():
        if year<2080:
            line([(x,320.7),(x,328)],INK,1.6)
            line([(x+67.1,320.7),(x+67.1,324.4)],INK,1.3)
        label(x,347.0,str(year),16.7,38,align="center",bold=True)
    label(297.1,347,"2023",17.0,39,align="center",bold=True)
    label(562.2,379.5,"Year",21.5,44.8,align="center")
    label(21.6,165.3,"Point 2",20.8,61,align="center",vertical=True)
    label(1081.1,163.1,"Point 28",20.8,70.2,align="center",vertical=True)

    read = lambda key: np.array([float(r[key]) for r in rows])
    xx = np.array([year_position(int(r["year"])) for r in rows])
    y2 = left_y(read("point2_left_axis_approx"))
    y28 = right_y(read("point28_right_axis_approx"))
    boundary = next(i for i, r in enumerate(rows) if r["period"]=="boundary")
    for ys, old, forecast in [(y2,"#ed929e",RED),(y28,"#d1a67d",ORANGE)]:
        line(list(zip(xx[:boundary+1],ys[:boundary+1])),old,2.4)
        line(list(zip(xx[boundary:],ys[boundary:])),forecast,2.45)
    # The source image has crossed triangle symbols through 2026, including
    # three values after the break. They are reproduced without extrapolating
    # them onto the unmarked remainder of the forecasts.
    for i, year in enumerate(read("year")):
        if year > 2026:
            break
        for y, sign, old, fresh in [(y2[i],-1,"#efe5bd","#e7d69e"),
                                     (y28[i],1,"#b79992","#8c6250")]:
            x = xx[i]-1.3
            color = old if year < 2023 else fresh
            triangle = [(x-5.8,y+sign*4.8),(x,y-sign*6.0),(x+5.8,y+sign*4.8)]
            line(triangle+[triangle[0]],color,1.05)
            line([(x-7.0,y-7.1),(x+7.0,y+7.1)],color,0.85)
            line([(x-7.0,y+7.1),(x+7.0,y-7.1)],color,0.85)

    label(127.4,56.5,"Historical data",18.3,124.2,bold=True)
    label(618.5,56.5,"Forecast data",18.3,115.4,bold=True)
    for y,name,w,color in [(14.0,"Point 2",64.5,RED),(39.7,"Point 28",75.9,ORANGE)]:
        line([(864.2,y),(916.7,y)],color,3.35)
        label(921.2,y+6.7,name,20.6,w)
    if trial:
        # This mark uses only the red series' scale and the last available year.
        page.draw_circle(point(xx[-1],y2[-1]),4.6*SCALE,color=rgb(RED),width=1.55*SCALE)
    doc.subset_fonts()
    doc.save(HERE/("variant.pdf" if trial else "redraw.pdf"),
             garbage=4,deflate=True,no_new_id=True)
    doc.close()


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f))
    for trial in [False,True]:
        draw(rows,trial)


