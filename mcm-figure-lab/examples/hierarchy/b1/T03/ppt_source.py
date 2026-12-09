"""Build the editable hierarchy and export its single slide as vector PDF."""
import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
import time
import textwrap

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


def export(deck):
    deck = deck.resolve()
    failure = None
    if os.name=="nt" and shutil.which("powershell.exe"):
        env = dict(os.environ, HIERARCHY_SOURCE=str(deck), HIERARCHY_PDF=str(deck.with_suffix(".pdf")))
        script = """
$ErrorActionPreference = 'Stop'
$hadOffice = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count -gt 0
$presentation = $null
$app = $null
try {
    $app = New-Object -ComObject PowerPoint.Application
    $app.DisplayAlerts = 1
    $presentation = $app.Presentations.Open($env:HIERARCHY_SOURCE, -1, 0, 0)
    $presentation.SaveAs($env:HIERARCHY_PDF, 32)
} finally {
    if ($presentation) { $presentation.Saved = -1; $presentation.Close(); [void][Runtime.InteropServices.Marshal]::ReleaseComObject($presentation) }
    if ($app -and -not $hadOffice -and $app.Presentations.Count -eq 0) { $app.Quit() }
    if ($app) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app) }
}
"""
        for delay in (0, 1, 3):
            if delay:
                time.sleep(delay)
            result = subprocess.run(
                ["powershell.exe","-STA","-NoProfile","-NonInteractive","-Command",script],
                env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                text=True, errors="replace", timeout=60,
            )
            if result.returncode == 0 and deck.with_suffix(".pdf").is_file():
                return
            failure = result.stderr.strip()
    office=shutil.which("soffice") or shutil.which("libreoffice")
    if office:
        subprocess.run([office,"--headless","--convert-to","pdf","--outdir",str(deck.parent),str(deck)],check=True)
        return
    if failure:
        raise RuntimeError("PowerPoint PDF export failed for "+str(deck)+"\n"+failure)
    raise RuntimeError("Install desktop PowerPoint on Windows or LibreOffice to export the editable diagram.")


def rect(slide,x,y,w,h,name,txt,size):
    obj=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    obj.name=name
    obj.shadow.inherit=False
    obj.adjustments[0]=.045
    obj.fill.solid()
    obj.fill.fore_color.rgb=RGBColor.from_string("FFFFFF")
    obj.line.color.rgb=RGBColor.from_string("252525")
    obj.line.width=Pt(1.4)
    tf=obj.text_frame
    tf.margin_left=tf.margin_right=Inches(.019)
    tf.margin_top=tf.margin_bottom=Inches(.015)
    tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    tf.word_wrap=False
    for i,s in enumerate(txt.split("\n")):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.alignment=PP_ALIGN.CENTER
        p.space_after=Pt(0)
        run=p.add_run();run.text=s
        run.font.name="Cambria";run.font.size=Pt(size);run.font.bold=True
        run.font.color.rgb=RGBColor.from_string("202020")
    return obj


def line(slide,x0,y0,x1,y1):
    obj=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Inches(x0),Inches(y0),Inches(x1),Inches(y1))
    obj.line.color.rgb=RGBColor.from_string("303030")
    obj.line.width=Pt(1.2)


def weight(row):
    return row["TI_percent_of_complete_score"]+"% / "+ row["RI_percent_of_complete_score"]+"%"


def build(data,path):
    with data.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    groups=[(r,[c for c in rows if c["information_category"]==r["information_category"]
                               and c["component_if_applicable"]]) for r in rows if not r["component_if_applicable"]]
    ppt=Presentation(); ppt.slide_width=Inches(10); ppt.slide_height=Inches(4.32)
    slide=ppt.slides.add_slide(ppt.slide_layouts[6])
    slide.background.fill.solid();slide.background.fill.fore_color.rgb=RGBColor(255,255,255)
    leaf_centers=[.67,2.04,3.40,4.77,6.13,7.48,9.06]
    offset=0; layout=[]
    for parent,children in groups:
        xs=leaf_centers[offset:offset+len(children)];center=sum(xs)/len(xs);offset+=len(children)
        layout.append((parent,children,xs,center))
    line(slide,5,.82,5,1.12)
    line(slide,layout[0][3],1.12,layout[-1][3],1.12)
    for parent,children,xs,x in layout:
        line(slide,x,1.12,x,1.45);line(slide,x,2.25,x,2.66)
        if len(xs)>1:
            line(slide,xs[0],2.66,xs[-1],2.66)
        for xc in xs:line(slide,xc,2.66,xc,2.9)
    rect(slide,3.94,.1,2.12,.72,"Mission total","TI / RI\n100% / 100%",16.0)
    for parent,children,xs,x in layout:
        name=parent["information_category"]
        rect(slide,x-.855,1.45,1.71,.8,name,name.replace(" information","\ninformation")+"\n"+weight(parent),12.5)
        for child,xc in zip(children,xs):
            name=child["component_if_applicable"]
            wide=len(children)==1
            w=1.67 if wide else 1.26
            wrap=17 if wide else 11
            label=textwrap.fill(name,width=wrap,break_long_words=False)+"\n"+weight(child).replace(" / "," /\n")
            rect(slide,xc-w/2,2.9,w,1.31,name,label,11.5 if wide else 11.4)
    ppt.save(path)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_directory",type=Path);parser.add_argument("outdir",type=Path)
    args=parser.parse_args();args.outdir.mkdir(parents=True,exist_ok=True)
    path=(args.outdir/"faithful.pptx").resolve()
    build(args.task_directory/"data.csv",path)
    export(path)
