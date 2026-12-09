"""Generate editable PowerPoint figures and export both views through PowerPoint."""
import argparse
import csv
import math
import os
import subprocess
from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt
from pptx.oxml.xmlchemy import OxmlElement

WHITE="FFFFFF"; INK="182333"

def shape(slide, name, code, x, y, w, h, fill=None, stroke=None, thickness=1.2):
    obj=slide.shapes.add_shape(code, Inches(x), Inches(y), Inches(w), Inches(h))
    obj.name=name
    obj.shadow.inherit=False
    if fill:
        obj.fill.solid();obj.fill.fore_color.rgb=RGBColor.from_string(fill)
    else:obj.fill.background()
    if stroke:
        obj.line.color.rgb=RGBColor.from_string(stroke);obj.line.width=Pt(thickness)
    else:obj.line.fill.background()
    return obj

def boxtext(obj,value,size,ink=INK,bold=False,align=PP_ALIGN.CENTER):
    frame=obj.text_frame;frame.clear();frame.word_wrap=True;frame.auto_size=MSO_AUTO_SIZE.NONE
    frame.margin_top=frame.margin_bottom=0
    frame.margin_left=frame.margin_right=Inches(.02)
    frame.vertical_anchor=MSO_ANCHOR.MIDDLE
    for i,line in enumerate(value.split("\n")):
        para=frame.paragraphs[0] if i==0 else frame.add_paragraph()
        para.alignment=align;para.space_after=para.space_before=0
        run=para.add_run();run.text=line
        run.font.name="Arial";run.font.bold=bold;run.font.size=Pt(size);run.font.color.rgb=RGBColor.from_string(ink)
    return obj

def text(slide,name,value,x,y,w,h,size,ink=INK,bold=False,align=PP_ALIGN.CENTER):
    box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));box.name=name
    return boxtext(box,value,size,ink,bold,align)

def line(slide,name,x0,y0,x1,y1,ink="405061",width=1.4,arrow=False):
    obj=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x0),Inches(y0),Inches(x1),Inches(y1))
    obj.name=name;obj.shadow.inherit=False;obj.line.color.rgb=RGBColor.from_string(ink);obj.line.width=Pt(width)
    if arrow:
        head=OxmlElement("a:tailEnd");head.set("type","triangle");head.set("w","sm");head.set("len","sm")
        obj.line._get_or_add_ln().append(head)
    return obj

def poly(slide,name,points,fill,stroke=None,thickness=1):
    coords=[(Inches(x),Inches(y)) for x,y in points]
    builder=slide.shapes.build_freeform(*coords[0]);builder.add_line_segments(coords[1:],close=True)
    obj=builder.convert_to_shape();obj.name=name;obj.shadow.inherit=False
    obj.fill.solid();obj.fill.fore_color.rgb=RGBColor.from_string(fill)
    if stroke:obj.line.color.rgb=RGBColor.from_string(stroke);obj.line.width=Pt(thickness)
    else:obj.line.fill.background()
    return obj

def file(slug, width, height, renderer, rows, output):
    deck=Presentation();deck.slide_width=Inches(width);deck.slide_height=Inches(height)
    deck.core_properties.author="";deck.core_properties.title=slug
    slide=deck.slides.add_slide(deck.slide_layouts[6])
    slide.background.fill.solid();slide.background.fill.fore_color.rgb=RGBColor.from_string(WHITE)
    renderer(slide,rows)
    deck.save(output/(slug+".pptx"))

def render(task,dest):
    with (task/"data.csv").open(encoding="utf-8-sig",newline="") as stream:rows=list(csv.DictReader(stream))
    dest=dest.resolve();dest.mkdir(parents=True,exist_ok=True)
    file("faithful",*F_SIZE,faithful,rows,dest);file("improved",*I_SIZE,improved,rows,dest)
    command=r"""
    $ErrorActionPreference = 'Stop'
    $app = New-Object -ComObject PowerPoint.Application
    try {
      foreach ($stem in 'faithful','improved') {
        $base = Join-Path $env:FIG_OUTPUT $stem
        $presentation = $null
        for ($attempt=0; $attempt -lt 5; $attempt++) {
          try { $presentation = $app.Presentations.Open(($base+'.pptx'),-1,0,0); break }
          catch { if ($attempt -eq 4) {throw}; Start-Sleep -Milliseconds 800 }
        }
        try {
          $presentation.SaveAs($base+'.pdf',32)
          $s=$presentation.Slides.Item(1)
          $height=[math]::Round(2400*$presentation.PageSetup.SlideHeight/$presentation.PageSetup.SlideWidth)
          $s.Export($base+'.png','PNG',2400,$height)
          [void][Runtime.InteropServices.Marshal]::ReleaseComObject($s)
        } finally {
          $presentation.Close()
          [void][Runtime.InteropServices.Marshal]::ReleaseComObject($presentation)
        }
      }
    } finally {[void][Runtime.InteropServices.Marshal]::ReleaseComObject($app)}
    """
    subprocess.run(["powershell.exe","-NoLogo","-NoProfile","-NonInteractive","-Command",command],
                   check=True,env={**os.environ,"FIG_OUTPUT":str(dest)})


F_SIZE=(6.4,5.70)
I_SIZE=(7.70,7.25)
MODELS={
    "Economic":("DCEDF9","346E9A"),
    "Society":("E1F1D9","43864E"),
    "Environment":("FFF0CB","A56E00")}

def icon(slide,kind,x,y,s,ink):
    def mark(name,typ,xx,yy,w,h,fill=ink,stroke=None):
        return shape(slide,kind+" "+name,typ,x+xx*s,y+yy*s,w*s,h*s,fill,stroke,1.1)
    def stroke(name,x1,y1,x2,y2,width=1.4):
        return line(slide,kind+" "+name,x+x1*s,y+y1*s,x+x2*s,y+y2*s,ink,width)
    if kind=="gear":
        mark("teeth",MSO_SHAPE.GEAR_9,0,0,1,1)
        mark("hole",MSO_SHAPE.OVAL,.31,.31,.38,.38,WHITE)
    elif kind=="person":
        mark("head",MSO_SHAPE.OVAL,.32,.03,.36,.36,ink)
        mark("shoulders",MSO_SHAPE.ROUNDED_RECTANGLE,.16,.45,.68,.43,ink)
    elif kind=="plant":
        stroke("stem",.5,.12,.5,.98)
        for i in range(3):
            y0=.15+i*.23
            a=mark("left leaf",MSO_SHAPE.TEAR,.15,y0,.34,.19,ink);a.rotation=47
            b=mark("right leaf",MSO_SHAPE.TEAR,.51,y0-.04,.34,.19,ink);b.rotation=320
        stroke("field",.06,.95,.94,.95)
    elif kind=="home":
        mark("roof",MSO_SHAPE.ISOSCELES_TRIANGLE,.01,.04,.98,.50)
        mark("house",MSO_SHAPE.RECTANGLE,.19,.48,.62,.42,WHITE,ink)
        mark("door",MSO_SHAPE.RECTANGLE,.45,.62,.18,.28)
    elif kind=="road":
        poly(slide,"road surface",[(x+.12*s,y+.91*s),(x+.44*s,y+.02*s),(x+.60*s,y+.02*s),(x+.9*s,y+.91*s)],ink)
        mark("centerline",MSO_SHAPE.RECTANGLE,.50,.18,.048,.19,WHITE);mark("centerline",MSO_SHAPE.RECTANGLE,.50,.57,.050,.24,WHITE)
    elif kind=="building":
        mark("tower",MSO_SHAPE.RECTANGLE,.08,.27,.42,.66);mark("wing",MSO_SHAPE.RECTANGLE,.53,.05,.39,.88)
        for col in (.17,.33,.61,.76):
            for row in (.37,.56,.75):mark("window",MSO_SHAPE.RECTANGLE,col,row,.07,.07,WHITE)
    elif kind=="water":
        for yy,xx in [(0,.02),(.30,.5)]:
            drop=mark("droplet",MSO_SHAPE.TEAR,xx,yy,.50,.50,None,ink);drop.rotation=315
    elif kind=="animal":
        mark("paw",MSO_SHAPE.OVAL,.25,.40,.56,.43)
        for xx,yy in [(.07,.31),(.27,.10),(.52,.07),(.77,.25)]:
            mark("toe",MSO_SHAPE.OVAL,xx,yy,.16,.20)
    elif kind=="lamp":
        shade=mark("shade",MSO_SHAPE.ARC,.12,.10,.78,.68,ink,ink)
        shade.rotation=180
        mark("light",MSO_SHAPE.OVAL,.28,.30,.44,.42,"FFC654")
        mark("cap",MSO_SHAPE.TRAPEZOID,.12,.22,.78,.32,ink)
        for a,b,c,d in [(.18,.66,.02,.82),(.50,.77,.50,.97),(.81,.65,.98,.82)]:
            stroke("ray",a,b,c,d,1.8)

def faithful(slide,rows):
    cx,cy,r=3.2,2.85,2.56
    focus={"Economic":(150,270),"Environment":(270,390),"Society":(30,150)}
    for row in rows:
        key=row["domain"];fill,ink=MODELS[key];lo,hi=focus[key]
        rad=math.radians((lo+hi)/2);xx=cx+.065*math.cos(rad);yy=cy+.065*math.sin(rad)
        angles=[math.radians(lo+(hi-lo)*j/60) for j in range(61)]
        poly(slide,key+" conceptual segment",[(xx,yy)]+[(xx+r*math.cos(a),yy+r*math.sin(a)) for a in angles],fill,ink,.8)
    labels={"Economic":(1.50,.43,1.64),"Environment":(4.18,2.78,1.93),"Society":(2.50,4.93,1.4)}
    for row in rows:
        key=row["domain"];x,y,w=labels[key];text(slide,key,key,x,y,w,.34,17,MODELS[key][1],True)
    for kind,x,y,size,key in [
        ("gear",1.22,1.59,.62,"Economic"),("plant",2.04,.93,.57,"Economic"),("person",1.13,2.56,.61,"Economic"),
        ("water",4.37,1.00,.63,"Environment"),("plant",4.91,2.00,.49,"Environment"),("animal",3.69,1.00,.48,"Environment"),
        ("home",2.61,4.11,.54,"Society"),("road",1.92,3.59,.54,"Society"),("building",3.51,4.03,.54,"Society")]:
        icon(slide,kind,x,y,size,MODELS[key][1])
    for i,key in enumerate(["Economic","Environment","Society"]):
        lo,hi=focus[key];a=math.radians((lo+hi)/2)
        line(slide,key+" ray",cx+.31*math.cos(a),cy+.31*math.sin(a),cx+1.02*math.cos(a),cy+1.02*math.sin(a),MODELS[key][1],4,True)
    icon(slide,"lamp",cx-.37,cy-.37,.74,"275878")

def ellipse(slide, name, x, y, width, height, color, stroke=None):
    return shape(slide, name, MSO_SHAPE.OVAL, x, y, width, height, color, stroke, 1)


def block(slide, name, x, y, width, height, color):
    return shape(slide, name, MSO_SHAPE.RECTANGLE, x, y, width, height, color)


def arc_points(cx, cy, rx, ry, start, end, steps=30):
    angles = (math.radians(start + (end-start)*i/steps) for i in range(steps+1))
    return [(cx + rx*math.cos(a), cy + ry*math.sin(a)) for a in angles]


def curved_path(slide, name, start, curves, fill):
    points = [start]
    for control1, control2, end in curves:
        begin = points[-1]
        for step in range(1, 13):
            t = step / 12
            u = 1-t
            points.append(tuple(u**3*begin[k] + 3*u*u*t*control1[k]
                                + 3*u*t*t*control2[k] + t**3*end[k] for k in (0, 1)))
    return poly(slide, name, points, fill)


def lit_industries(slide):
    """Primary, secondary and tertiary activities supply the economic model's inputs."""
    dark, mid, pale = "21608C", "5798BF", "A3C9DD"
    line(slide, "Industrial and agricultural sites – ground", .80, 2.94, 2.94, 2.94, dark, 1.5)
    # Wheat and its field furrows.
    for i, (x, h) in enumerate(((.96,.32),(1.09,.47),(1.22,.36))):
        y = 2.83-h
        line(slide, "Crop stalk", x, 2.84, x, y-.04, dark, 1.25)
        for j in range(3):
            base = y + .10*j
            poly(slide,"Wheat ear", [(x-.087,base-.06),(x-.081,base+.03),
                 (x,base+.086),(x-.018,base+.01)],mid)
            poly(slide,"Wheat ear", [(x+.087,base-.06),(x+.081,base+.03),
                 (x,base+.086),(x+.018,base+.01)],dark)
    block(slide,"Field",.84,2.82,.50,.09,pale)
    # The plant and shop windows share the warm hue of the central lamp.
    poly(slide, "Industrial chimney", [(1.47,2.66),(1.50,1.81),(1.62,1.81),(1.66,2.66)], dark)
    block(slide, "Industrial chimney band", 1.49, 1.91, .14, .047, pale)
    poly(slide,"Factory sawtooth roof and facade",
         [(1.34,2.92),(1.34,2.48),(1.55,2.34),(1.55,2.47),
          (1.79,2.27),(1.79,2.46),(2.04,2.27),(2.04,2.92)],mid,dark,1.2)
    for x in (1.41,1.60,1.79):
        block(slide, "Lit factory window", x, 2.59, .12,.12, "FFDB86")
    block(slide,"Workshop door",1.86,2.76,.11,.16,dark)
    block(slide,"Shop facade",2.22,2.22,.60,.69,dark)
    block(slide,"Shop sign",2.25,2.11,.54,.13,mid)
    for i in range(5):
        x=2.17+i*.14
        poly(slide,"Striped commercial awning",
             [(x+.035,2.34),(x+.163,2.34),(x+.14,2.49),(x,2.49)],
             "E8F4FA" if i%2 else mid)
    block(slide,"Lit shop window",2.29,2.53,.25,.24,"FFDB86")
    block(slide,"Shop entrance",2.62,2.53,.13,.38,pale)


def habitat(slide):
    """Birds, trees and fish are explicit subjects of the ecological submodel."""
    dark, mid, light = "99611A", "CF8A31", "E7AF54"
    for x, y, w, h in ((5.67,1.93,.50,.53),(5.94,1.76,.62,.73),(6.25,2.01,.42,.47)):
        ellipse(slide,"Tree canopy",x,y,w,h,mid)
    poly(slide,"Tree trunk",
         [(6.05,2.76),(6.09,2.46),(5.88,2.23),(6.14,2.39),
          (6.16,2.11),(6.23,2.39),(6.42,2.24),(6.27,2.49),(6.29,2.76)],dark)
    curved_path(slide,"Bird in flight",(4.80,1.99),[
        ((4.93,1.96),(5.06,2.03),(5.17,2.06)),
        ((5.10,1.91),(5.07,1.75),(5.12,1.63)),
        ((5.20,1.80),(5.34,1.88),(5.38,2.01)),
        ((5.48,1.99),(5.55,1.91),(5.59,1.98)),
        ((5.61,2.00),(5.66,2.00),(5.72,2.03)),
        ((5.63,2.05),(5.62,2.05),(5.56,2.07)),
        ((5.41,2.23),(5.22,2.22),(5.06,2.15)),
        ((4.96,2.10),(4.85,2.08),(4.80,1.99))], dark)
    # A fish under a short waterline distinguishes the aquatic model component.
    wave = [(4.91+i*.047,2.51+.027*math.sin(i*math.pi/5)) for i in range(23)]
    for p, q in zip(wave,wave[1:]):
        line(slide,"Surface of water",*p,*q,light,1.5)
    curved_path(slide,"Fish body",(5.05,2.72),[
        ((5.21,2.53),(5.47,2.53),(5.66,2.69)),
        ((5.48,2.89),(5.21,2.91),(5.05,2.72))],mid)
    poly(slide,"Fish tail",[(5.56,2.72),(5.80,2.56),(5.76,2.86)],mid)
    ellipse(slide,"Fish eye",5.17,2.66,.045,.045,dark)
    line(slide,"Stream bank",5.93,2.77,6.61,2.77,dark,1.3)


def land_uses(slide):
    """Show the housing, commercial uses and green land measured in the social model."""
    dark, mid, pale = "34744E", "6EAB79", "F1F6ED"
    # Warm gold follows the source lamp down to the illuminated part of the land.
    beam = poly(slide, "Light cone from pendant to ground",
                [(3.82,3.73),(3.88,3.73),(4.57,5.55),(3.10,5.55)], "FFE29A")
    alpha = OxmlElement("a:alpha")
    alpha.set("val", "65000")
    beam.fill.fore_color._xFill.srgbClr.append(alpha)
    line(slide,"Left light cone boundary",3.82,3.75,3.10,5.55,"E5B052",1)
    line(slide,"Right light cone boundary",3.88,3.75,4.57,5.55,"E5B052",1)
    poly(slide,"Residential and commercial parcels",
         [(2.06,5.53),(2.43,5.29),(5.30,5.29),(5.65,5.53),(5.20,5.93),(2.50,5.93)],pale,dark,1.1)
    ellipse(slide, "Illuminated footprint on a subset of the land",
            3.08,5.32,1.49,.55,"FFCD66","C28425")
    for x,y,w,h in ((3.24,5.76,.10,-.12),(3.46,5.81,.13,-.15),
                     (3.70,5.84,.14,-.16),(3.93,5.84,.13,-.16),(4.18,5.81,.11,-.14)):
        line(slide,"Ground marking inside illuminated area",x,y,x+w,y+h,"CC872D",.9)
    poly(slide,"Street through the land parcels",
         [(2.19,5.60),(5.54,5.60),(5.40,5.70),(2.32,5.70)],dark)
    poly(slide,"Illuminated portion of the same street",
         [(3.09,5.60),(4.56,5.60),(4.51,5.70),(3.14,5.70)],"AF7627")
    for x in (2.57,3.00,3.43,3.86,4.29,4.72):
        block(slide,"Road lane marking",x,5.644,.22,.014,"F4F7D6")
    # Two buildings and public green land sit on adjacent parcels of the same area.
    block(slide,"House walls",2.43,5.11,.63,.43,"FFF5D7")
    poly(slide,"House roof",[(2.34,5.15),(2.74,4.81),(3.15,5.15)],dark)
    block(slide,"House door",2.77,5.27,.13,.27,mid)
    block(slide,"Lit house window",2.53,5.24,.12,.13,"F6BB4E")
    block(slide,"Commercial low rise",4.19,4.94,.32,.60,mid)
    block(slide,"Commercial tower",4.51,4.65,.40,.89,dark)
    for x in (4.25,4.39,4.58,4.75):
        for y in ((5.06,5.23) if x<4.5 else (4.82,5.00,5.18)):
            block(slide,"Commercial window",x,y,.072,.086,"FFE09C")
    block(slide,"Green land tree trunk",3.71,5.20,.075,.33,dark)
    for x,y,w in ((3.56,5.02,.26),(3.68,4.91,.30),(3.83,5.04,.25)):
        ellipse(slide,"Green land tree canopy",x,y,w,w,mid)


def pendant(slide, cx, cy):
    dark, mid, gold = "145A85", "2478AA", "FFC35A"
    for i, angle in enumerate((26,54,90,126,154)):
        a=math.radians(angle)
        line(slide,"Light source ray",cx+.34*math.cos(a),cy+.04+.34*math.sin(a),
             cx+.44*math.cos(a),cy+.04+.44*math.sin(a),gold,2.2)
    ellipse(slide,"Illuminated bulb",cx-.155,cy-.10,.31,.31,gold)
    block(slide,"Pendant cap",cx-.075,cy-.38,.15,.20,dark)
    points=arc_points(cx,cy+.01,.31,.29,180,360)
    poly(slide,"Pendant shade",points,dark)
    block(slide,"Shade rim",cx-.34,cy-.005,.68,.075,mid)


def improved(slide, rows):
    cx, cy, radius = 3.85, 3.62, 3.46
    sectors = {"Economic": (150,270,"E1EFF9","558AB4","225A83"),
               "Society": (30,150,"E4F1DF","69A363","346945"),
               "Environment": (270,390,"FFF2CD","DDA343","865711")}
    for name, (start,end,fill,edge,ink) in sectors.items():
        angle=math.radians((start+end)/2)
        x,y=cx+.043*math.cos(angle),cy+.043*math.sin(angle)
        poly(slide,name+" qualitative sector",[(x,y)]+arc_points(x,y,radius,radius,start,end,90),fill,edge,1.15)
    for key, source, target in (
            ("Economic",(3.46,3.40),(2.68,2.98)),
            ("Environment",(4.24,3.40),(5.00,2.99))):
        line(slide,key+" model branch",*source,*target,sectors[key][3],2.5,True)
    lit_industries(slide)
    habitat(slide)
    land_uses(slide)
    pendant(slide,cx,cy)
    label_boxes={"Economic":(1.68,.76,2.02),"Environment":(4.02,.76,2.16),
                 "Society":(2.55,6.03,2.60)}
    for row in rows:
        key=row["domain"]
        x,y,w=label_boxes[key]
        ink=sectors[key][4]
        text(slide,key+" subsystem",key,x,y,w,.40,20,ink,True)
        text(slide,key+" measure",row["symbol"]+"  ·  "+row["short_measure"],
             x-.17,y+.44,w+.34,.23,10.9,ink)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_directory",type=Path);parser.add_argument("outdir",type=Path)
    args=parser.parse_args();render(args.task_directory,args.outdir)
