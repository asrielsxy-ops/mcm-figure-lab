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


F_SIZE=(10.2,7.0)
I_SIZE=(10.2,4.55)
ROOTS={"Process":(3.2,2.13),"Technology":(6.92,2.13),"People":(5.06,4.85)}
PLACES={
    "Process":[(2.95,.40),(1.31,1.21),(1.01,2.12),(1.15,3.01),(2.02,3.85)],
    "Technology":[(7.20,.40),(8.98,1.20),(9.16,2.12),(9.03,3.04),(8.22,3.85)],
    "People":[(2.63,5.04),(3.17,5.94),(4.14,6.59),(5.95,6.59),(6.99,5.94),(7.60,5.04)]}
PALETTES={
    "Process":[("F9DAB0","BF7200"),("F9DEDB","B74332"),("B4DCDB","18888D"),("C0E6ED","168DB0"),("D8D8EE","645E8D")],
    "Technology":[("B6C9D8","3C617B"),("D0CEE0","6C678C"),("B9E1EE","247B9A"),("B8DEDC","18888D"),("F6D8D0","B6442D")],
    "People":[("F9DAB0","BF7200"),("F9DEDB","B74332"),("B4DCDB","18888D"),("C0E6ED","168DB0"),("D8D8EE","645E8D"),("B6C9D8","3C617B")]}

def groups(rows):return {k:[r["indicator"] for r in rows if r["domain"]==k] for k in ROOTS}

def faithful(slide,rows):
    source=groups(rows)
    hubs=.83
    shapes={"People":MSO_SHAPE.OVAL,"Process":MSO_SHAPE.ROUNDED_RECTANGLE,"Technology":MSO_SHAPE.HEXAGON}
    for domain,(cx,cy) in ROOTS.items():
        for i,(entry,(x,y)) in enumerate(zip(source[domain],PLACES[domain])):
            dx,dy=x-cx,y-cy;hyp=math.hypot(dx,dy);ux,uy=dx/hyp,dy/hyp
            w=2.00 if len(entry)>21 else 1.78 if len(entry)>17 else 1.56
            h=.60 if len(entry)>17 else .54
            reach=min(w/2/(abs(ux)+1e-10),h/2/(abs(uy)+1e-10))
            parent=(cx+ux*hubs,cy+uy*hubs); child=(x-ux*reach,y-uy*reach)
            points=(*parent,*child) if domain=="People" else (*child,*parent)
            line(slide,domain+" — "+entry,*points,ink="242628",width=1.20,arrow=True)
            fill,edge=PALETTES[domain][i]
            obj=shape(slide,entry,shapes[domain],x-w/2,y-h/2,w,h,fill,edge)
            boxtext(obj,entry,11.3 if len(entry)>17 else 12.2)
        hub=shape(slide,domain,MSO_SHAPE.OVAL,cx-hubs,cy-hubs,2*hubs,2*hubs,WHITE,"888888",2.9)
        text(slide,domain+" label",domain.upper(),cx-.84,cy-.18,1.68,.36,
             13.4 if domain=="Technology" else 16.1)

def improved(slide,rows):
    source=groups(rows)
    for idx,(domain,color) in enumerate(zip(ROOTS,["AE6634","505D97","167A7B"])):
        x=.18+idx*3.38
        text(slide,domain,domain,x,.12,3.12,.48,21,color,True)
        line(slide,domain+" heading",x+.10,.74,x+3.06,.74,color,1.9)
        last=1.13+.62*(len(source[domain])-1)
        line(slide,domain+" grouping",x+.23,.74,x+.23,last,color,1.25)
        for i,entry in enumerate(source[domain]):
            y=1.13+.62*i
            line(slide,domain+" / "+entry,x+.23,y,x+.44,y,color,1.25)
            text(slide,entry,entry,x+.50,y-.22,2.69,.44,13.1,align=PP_ALIGN.LEFT)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_directory",type=Path);parser.add_argument("outdir",type=Path)
    args=parser.parse_args();render(args.task_directory,args.outdir)
