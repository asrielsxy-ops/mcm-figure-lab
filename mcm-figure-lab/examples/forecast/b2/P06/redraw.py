"""Plot a dual-reservoir team's annual demand, supply and highlighted recovery cycle."""
import csv
import io
from pathlib import Path

import numpy as np
import pymupdf as pdf
from matplotlib.font_manager import FontProperties, findfont
from fontTools.ttLib import TTCollection
from scipy.interpolate import PchipInterpolator


ROOT = Path(__file__).resolve().parent
CROP = (98,110,529,394)
PINK = (1,.733,.733)
SUPPLY = (.616,.765,.902)
CYCLE = (.267,.447,.769)
GREY = (.349,)*3
DASH = (.686,.671,.671)
BLACK = (0,0,0)


def pos(x,y):
    return pdf.Point(x-CROP[0], y-CROP[1])


def box(x0,y0,x1,y1):
    return pdf.Rect(pos(x0,y0),pos(x1,y1))


def text_writer(page):
    families = {"tick":["Calibri","Carlito","DejaVu Sans"], "serif":["Times New Roman","Liberation Serif","DejaVu Serif"],
                "math":["Times New Roman","Liberation Serif","DejaVu Serif"]}
    fonts = {}
    for role, options in families.items():
        prop = FontProperties(family=options, style="italic" if role=="math" else "normal")
        path = str(findfont(prop))
        fonts[role] = (path, pdf.Font(fontfile=path))
    # The two italic inset labels use mathematical Unicode in Cambria Math.
    # Windows installs this face within a collection, not as a standalone file.
    math_face = None
    try:
        math_file = Path(findfont(FontProperties(family=["Cambria Math"]),fallback_to_default=False))
    except ValueError:
        math_file = None
    if math_file and math_file.suffix.lower()==".ttc":
        with TTCollection(math_file) as collection:
            for face in collection.fonts:
                if face["name"].getDebugName(6)=="CambriaMath":
                    binary=io.BytesIO()
                    face.save(binary)
                    math_face=binary.getvalue()
                    break
    elif math_file:
        math_face=math_file.read_bytes()
    if math_face:
        fonts["math"]=(None,pdf.Font(fontbuffer=math_face))
        page.insert_font(fontname="Typemath",fontbuffer=math_face)

    def put(x,y,label,role="serif",size=9.802,color=GREY,align="left",target_width=None):
        if role == "math" and math_face:
            label={"Volume":"𝑉𝑜𝑙𝑢𝑚𝑒","T":"𝑇"}[label]
        path, font = fonts[role]
        width = font.text_length(label, fontsize=size)
        target = width if target_width is None else target_width
        left = x - (target/2 if align=="center" else target if align=="right" else 0)
        start = pos(left,y)
        page.insert_text(start,label,fontname="Type"+role,fontfile=path,fontsize=size,color=color,
                         morph=(start,pdf.Matrix(target/width,1)))
    return put


def inset(page, put):
    # The inset is a qualitative diagram of replenishment, separate from the
    # main daily series. Interpolate visually read turning points only there.
    for r in [(202.3,176.62,226.76,264.34),(252.65,113.20,526.70,171.43)]:
        page.draw_rect(box(*r),color=DASH,width=.70,dashes="[2.8 2.1] 0")
    for a,b in [((202.3,176.6),(252.65,113.2)),((226.34,176.75),(252.65,171.43))]:
        page.draw_line(pos(*a),pos(*b),color=DASH,width=.70,dashes="[2.8 2.1] 0")
    page.draw_line(pos(266.15,166.8),pos(266.15,125.8),color=BLACK,width=.72)
    page.draw_line(pos(257.25,162.04),pos(339.5,162.04),color=BLACK,width=.72)
    for tri in [[(266.15,123.3),(264.05,128.1),(268.25,128.1)],[(341.9,162.04),(337.2,159.95),(337.2,164.12)]]:
        page.draw_polyline([pos(*p) for p in tri],color=None,fill=BLACK,closePath=True)
    for x,y,color in [([273.4,277.4,280.1,281.0,282.1,286.3,290.1,292.7,296.6,298.9,300.8],
                       [127.6,127.4,128.7,134.7,137.9,139.8,140.1,134.9,134.0,134.7,144.2],SUPPLY),
                      ([300.8,301.2,302.4,307.5,311,313,314.6],
                       [144.1,147.7,149,150.6,150.2,146.6,141.3],CYCLE)]:
        grid=np.linspace(x[0],x[-1],80)
        page.draw_polyline([pos(a,b) for a,b in zip(grid,PchipInterpolator(x,y)(grid))],color=color,width=.70)
    put(256.94,121.69,"Volume","math",7.38,BLACK,target_width=24.9)
    put(341.16,169.28,"T","math",7.38,BLACK,target_width=4.4)
    for y,line,w in [(126.69,"When the dam is in the recovery period (the",172.1),
                     (138.42,"diagram on the left), the in-time replenish-",166.7),
                     (150.16,"ment of water during this period can prevent",174.0),
                     (161.89,"the shortage of water for later periods.",149.65)]:
        put(345.63,y,line,color=BLACK,target_width=w)


def render(rows, trial):
    x = lambda day: 148.97 + (day-1)*(503.702-148.97)/364
    y = lambda value: 354.991 - value/1e8*31.635
    with pdf.open() as doc:
        page=doc.new_page(width=CROP[2]-CROP[0],height=CROP[3]-CROP[1])
        put=text_writer(page)
        page.draw_line(pos(148.51,y(0)),pos(504.16,y(0)),color=(.851,)*3,width=.524)
        for key,color in [("demand_approx_m3",PINK),("supply_approx_m3",SUPPLY),("supplement_highlight_approx_m3",CYCLE)]:
            points=[pos(x(int(r["simulation_day"])),y(float(r[key]))) for r in rows if r[key]]
            page.draw_polyline(points,color=color,width=1.571,lineJoin=1,lineCap=1)
        for i in range(8):
            put(139.51,357.80-31.635*i,f"{i}.00E+{'00' if i==0 else '08'}","tick",align="right",target_width=36.92)
        for day in range(1,365,30):
            s=str(day)
            put(x(day),370.53,s,"tick",align="center",target_width=len(s)*4.95)
        for left, name, width, color in [(162.71,"Actual Demand",61.61,PINK),(254.54,"Sum of Water Supply",84.95,SUPPLY),
                                        (369.74,"Supplement Cycle",71.93,CYCLE)]:
            page.draw_line(pos(left,385.11),pos(left+13.405,385.11),color=color,width=1.571,lineCap=1)
            put(left+14.857,388.19,name,target_width=width)
        inset(page,put)
        if trial:
            at=next(r for r in rows if float(r["supply_approx_m3"])<=float(r["demand_approx_m3"]))
            page.draw_circle(pos(x(int(at["simulation_day"])),y(float(at["demand_approx_m3"]))),
                             2.1,color=CYCLE,width=.86)
        doc.subset_fonts()
        doc.save(ROOT/("variant.pdf" if trial else "redraw.pdf"),garbage=4,deflate=True,no_new_id=True)


if __name__=="__main__":
    with (ROOT/"data.csv").open(encoding="utf-8",newline="") as f:
        rows=list(csv.DictReader(f))
    render(rows,False)
    render(rows,True)
