"""Build the editable hierarchy and export its single slide as vector PDF."""
import argparse
import csv
import os
from pathlib import Path
import math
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


def ink(code):
    return RGBColor.from_string(code)


def form(slide,kind,name,x,y,w,h,fill,stroke=None,width=.85):
    shape=slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.name=name
    shape.shadow.inherit=False
    if fill:
        shape.fill.solid();shape.fill.fore_color.rgb=ink(fill)
    else:shape.fill.background()
    if stroke:
        shape.line.color.rgb=ink(stroke);shape.line.width=Pt(width)
    else:shape.line.fill.background()
    return shape


def text(shape,string,size,bold=True):
    tf=shape.text_frame;tf.clear()
    tf.margin_left=tf.margin_right=Inches(.01)
    tf.margin_top=tf.margin_bottom=Inches(.01)
    tf.word_wrap=False;tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    for i,line in enumerate(string.split("\n")):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        p.alignment=PP_ALIGN.CENTER;p.space_after=Pt(0)
        r=p.add_run();r.text=line;r.font.name="Cambria";r.font.size=Pt(size);r.font.bold=bold
        r.font.color.rgb=ink("202223")


def polygon(slide,name,points,fill):
    units=914400
    builder=slide.shapes.build_freeform(round(points[0][0]*units),round(points[0][1]*units))
    builder.add_line_segments([(round(x*units),round(y*units)) for x,y in points[1:]],close=True)
    shape=builder.convert_to_shape();shape.name=name;shape.shadow.inherit=False
    shape.fill.solid();shape.fill.fore_color.rgb=ink(fill);shape.line.fill.background()
    return shape


def line(slide,a,b,color="365C58",width=1.5):
    sh=slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(a[0]), Inches(a[1]), Inches(b[0]), Inches(b[1]))
    sh.line.color.rgb=ink(color);sh.line.width=Pt(width)


def boundary(point,radii,dx,dy):
    scale=1/math.hypot(dx/radii[0],dy/radii[1])
    return point[0]+dx*scale,point[1]+dy*scale


def arrow(slide,source,target,source_r,target_r,color):
    dx,dy=target[0]-source[0],target[1]-source[1]
    source=boundary(source,source_r,dx,dy)
    end=boundary(target,target_r,-dx,-dy)
    length=math.hypot(dx,dy); ux,uy=dx/length,dy/length
    base=(end[0]-.084*ux,end[1]-.084*uy)
    line(slide,source,base,color,1.7)
    polygon(slide,"direction",[(base[0]-.045*uy,base[1]+.045*ux),end,(base[0]+.045*uy,base[1]-.045*ux)],color)


def globe(slide,x,y):
    r=.436
    form(slide,MSO_SHAPE.OVAL,"Earth",x-r,y-r,r*2,r*2,"42A6CB","26627A",1.35)
    for i,points in enumerate([
        [(-.32,-.20),(-.24,-.30),(-.08,-.32),(.02,-.21),(-.08,-.11),(-.15,-.10),(-.18,.01),(-.27,-.04)],
        [(-.21,.02),(-.06,.05),(.00,.10),(-.03,.21),(-.12,.35),(-.18,.27)],
        [(.05,-.13),(.14,-.25),(.23,-.23),(.34,-.13),(.30,-.02),(.18,.00),(.15,.12),(.09,.19),(.02,.10),(-.02,-.02)],
        [(.22,.18),(.33,.17),(.35,.24),(.27,.29),(.20,.26)]]):
        polygon(slide,f"Land {i+1}",[(x+a,y+b) for a,b in points],"6FAF52")


def icon(slide,kind,x,y):
    if kind=="Provisioning services":
        line(slide,(x,y+.10),(x,y-.11),"477741",1.6)
        for dx,dy in [(-.065,-.02),(.065,-.08)]:
            leaf=form(slide,MSO_SHAPE.OVAL,"Leaf",x+dx-.069,y+dy-.035,.14,.07,"63994B")
            leaf.rotation=33 if dx<0 else -33
    elif kind=="Regulating services":
        form(slide,MSO_SHAPE.CLOUD,"Cloud",x-.16,y-.16,.33,.20,"61A6C5")
        for dx in [-.08,.02,.12]:line(slide,(x+dx,y+.05),(x+dx-.03,y+.12),"3B85A8",1.5)
    elif kind=="Biotope services":
        form(slide,MSO_SHAPE.RECTANGLE,"Trunk",x-.03,y,.06,.15,"885523")
        form(slide,MSO_SHAPE.OVAL,"Canopy",x-.15,y-.16,.30,.23,"618F42")
    else:
        polygon(slide,"Temple pediment",[(x-.18,y-.03),(x,y-.16),(x+.18,y-.03)],"A77A20")
        for dx in [-.11,0,.11]:form(slide,MSO_SHAPE.RECTANGLE,"Temple column",x+dx-.017,y-.01,.034,.14,"A77A20")
        form(slide,MSO_SHAPE.RECTANGLE,"Temple plinth",x-.17,y+.15,.34,.035,"A77A20")


def build(data,path):
    with data.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    settings={
      "Provisioning services":((3.10,1.78),[(2.95,.49),(1.03,2.29),(1.02,1.10)],"AED494"),
      "Regulating services":((6.92,1.82),[(7.12,.47),(8.95,1.07),(8.95,2.30)],"A1C8E4"),
      "Biotope services":((6.92,4.02),[(8.87,3.31),(8.90,4.53),(7.40,5.42)],"F5C49F"),
      "Cultural services":((3.03,4.03),[(1.03,3.92),(2.55,5.39)],"F7D879")
    }
    deck=Presentation();deck.slide_width=Inches(10);deck.slide_height=Inches(5.9)
    slide=deck.slides.add_slide(deck.slide_layouts[6])
    slide.background.fill.solid();slide.background.fill.fore_color.rgb=ink("FFFFFF")
    center=(5.02,2.92)
    node_r=(.89,.39);group_r=(.76,.36)
    for group,(g,positions,color) in settings.items():
        subset=[r for r in rows if r["service_family"]==group]
        if len(subset)!=len(positions): raise ValueError("Unexpected indicator count for "+group)
        for pos in positions:arrow(slide,pos,g,node_r,group_r,"424241")
        arrow(slide,g,center,group_r,(.55,.46),"477CA4")
        for row,pos in zip(subset,positions):
            label=row["indicator"]
            if label=="Recreation and tourism":display="Recreation\n& tourism"
            elif label=="Performance and art":display="Performance\n& art"
            else:display=textwrap.fill(label,width=14)
            sh=form(slide,MSO_SHAPE.OVAL,label,pos[0]-node_r[0],pos[1]-node_r[1],node_r[0]*2,node_r[1]*2,
                    color,"AB8528",.95)
            text(sh,display,13.2)
        # The grouping text and small thematic symbol stay editable.
        sh=form(slide,MSO_SHAPE.RECTANGLE,group,g[0]-.76,g[1]-.19,1.52,.49,"FFFFFF")
        text(sh,group.replace(" services","\nservices"),13.4)
        icon(slide,group,g[0],g[1]-.33)
    globe(slide,*center)
    center_label=form(slide,MSO_SHAPE.RECTANGLE,"Center label",center[0]-1.03,center[1]+.50,2.06,.34,"FFFFFF")
    text(center_label,"Ecosystem services",14.6)
    deck.save(path)


def weighted_label(shape, lines, emphasized=False):
    """Keep the service or indicator and its own reported weight in one editable node."""
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(.015)
    tf.margin_top = tf.margin_bottom = Inches(0)
    for i, (label, size, bold) in enumerate(lines):
        paragraph = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        paragraph.alignment = PP_ALIGN.CENTER
        paragraph.space_before = paragraph.space_after = Pt(0)
        paragraph.line_spacing = 1.0
        run = paragraph.add_run()
        run.text = label
        run.font.name = "Cambria"
        run.font.size = Pt(size)
        run.font.bold = bold or (emphasized and i == len(lines) - 1)
        run.font.color.rgb = ink("1C2424")


def tree_edge(slide, name, start, end, color, bend=None):
    """Point from each child towards its parent, matching the paper's convention."""
    points = [start, end] if bend is None else [start, bend, end]
    for i, (a, b) in enumerate(zip(points, points[1:])):
        edge = slide.shapes.add_connector(
            MSO_CONNECTOR.STRAIGHT, Inches(a[0]), Inches(a[1]), Inches(b[0]), Inches(b[1])
        )
        edge.name = name if len(points) == 2 else f"{name} ({i + 1})"
        edge.line.color.rgb = ink(color)
        edge.line.width = Pt(1.25)
        edge.shadow.inherit = False
        if b == end:
            from pptx.oxml.xmlchemy import OxmlElement
            head = OxmlElement("a:tailEnd")
            head.set("type", "triangle")
            head.set("w", "sm")
            head.set("len", "med")
            edge._element.spPr.get_or_add_ln().append(head)


def weighted_tree(data, path):
    with data.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    groups = {}
    for row in rows:
        groups.setdefault(row["service_family"], []).append(row)
    if len(groups) != 4 or len(rows) != 11:
        raise ValueError("The four groups and eleven indicators from Table 2 are required.")

    # Exterior leaves and interior family nodes form the four original quadrants.
    # Neither the node dimensions nor the edge widths encode the numeric weights.
    styles = {
        "Provisioning services": ("left", 1.62, "D2E7B4", "668641"),
        "Regulating services": ("right", 1.62, "BFDDEF", "427FA0"),
        "Biotope services": ("right", 4.98, "F8D4B4", "AC6B3E"),
        "Cultural services": ("left", 4.98, "F8DC87", "A47B25"),
    }
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(11.8), Inches(6.64)
    slide = deck.slides.add_slide(deck.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = ink("FFFFFF")
    cx, cy = 5.90, 3.12
    rx, ry = 1.29, .48
    family_max = max(float(r["reported_family_weight"]) for r in rows)
    leaf_max = max(float(r["reported_indicator_weight"]) for r in rows)
    for family, members in groups.items():
        side, fy, fill, stroke = styles[family]
        sign = 1 if side == "left" else -1
        lx, fx = (1.40, 4.04) if side == "left" else (10.40, 7.76)
        offsets = (-1.055, 0, 1.055) if len(members) == 3 else (-.57, .57)
        family_value = members[0]["reported_family_weight"]
        if any(r["reported_family_weight"] != family_value for r in members):
            raise ValueError(f"Inconsistent family weights for {family}")
        parent_key = f"Family: {family}"
        for record, offset in zip(members, offsets):
            y = fy + offset
            ix = record["indicator"]
            # Edges leave the side of each ellipse and converge on separate family ports.
            outer = (lx + sign * rx, y)
            target = (fx - sign * .89, fy + offset * .23)
            tree_edge(slide, f"{ix} -> {family}", outer, target, stroke)
        upper = fy < cy
        offset = -.20 if upper else .20
        root_port = (cx - sign * math.sqrt(.436 ** 2 - offset ** 2), cy + offset)
        bend = (cx - sign * .82, cy + offset * 1.65)
        tree_edge(slide, f"{family} -> Ecosystem services",
                  (fx + sign * .88, fy + (.13 if upper else -.13)), root_port, stroke, bend)
        for record, offset in zip(members, offsets):
            name = record["indicator"]
            value = record["reported_indicator_weight"]
            y = fy + offset
            leaf = form(slide, MSO_SHAPE.OVAL, f"Indicator: {name}", lx - rx, y - ry,
                        2 * rx, 2 * ry, fill, stroke, 1.15)
            label = textwrap.wrap(name, width=18, break_long_words=False)
            weighted_label(leaf, [(s, 15.8, False) for s in label] + [(value, 14.8, False)],
                           float(value) == leaf_max)
        parent = form(slide, MSO_SHAPE.ROUNDED_RECTANGLE, parent_key, fx - .88, fy - .44,
                      1.76, .88, "FFFFFF", stroke, 1.15)
        parent.adjustments[0] = .10
        weighted_label(parent, [(family.split()[0], 18, True), ("services", 18, True),
                                (family_value, 15.5, False)], float(family_value) == family_max)
        icon(slide, family, fx, fy - .68)
    globe(slide, cx, cy)
    root = form(slide, MSO_SHAPE.RECTANGLE, "Root: Ecosystem services", cx - .78, cy + .49,
                1.56, .62, None)
    weighted_label(root, [("Ecosystem", 18, True), ("services", 18, True)])
    note = form(slide, MSO_SHAPE.RECTANGLE, "Normalization by level", 3.0, 5.96, 5.8, .37, None)
    weighted_label(note, [("Σ family weights = 1     ·     Σ indicator weights = 1", 14, False)])
    for shape in slide.shapes:
        shape.shadow.inherit = False
    deck.save(path)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_directory",type=Path);parser.add_argument("outdir",type=Path)
    args=parser.parse_args();args.outdir.mkdir(parents=True,exist_ok=True)
    path=(args.outdir/"faithful.pptx").resolve()
    build(args.task_directory/"data.csv",path);export(path)
    reviewed=(args.outdir/"improved.pptx").resolve()
    weighted_tree(args.task_directory/"data.csv",reviewed);export(reviewed)


