"""Rebuild the editable life-cycle diagram: python draw.py input_dir output_dir.

Requires python-pptx, Windows PowerShell and desktop PowerPoint.
"""
import argparse
import csv
import os
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Mm, Pt


INK = RGBColor.from_string("222222")
WHITE = RGBColor.from_string("FFFFFF")
TINT = RGBColor.from_string("F0F0EE")


def element(parent, tag, **attrs):
    item = OxmlElement("a:" + tag)
    for k, v in attrs.items():
        item.set(k, str(v))
    parent.append(item)
    return item


def add_ports(box, sites):
    """Keep orthogonal routes attached to independently editable PowerPoint nodes."""
    geom = OxmlElement("a:custGeom")
    props = box._element.spPr
    props.replace(props.prstGeom, geom)
    element(geom, "avLst")
    guides = element(geom, "gdLst")
    element(geom, "ahLst")
    cxns = element(geom, "cxnLst")
    for i, (u, v, angle) in enumerate(sites):
        element(guides, "gd", name=f"x{i}", fmla=f"*/ w {round(u * 10000)} 10000")
        element(guides, "gd", name=f"y{i}", fmla=f"*/ h {round(v * 10000)} 10000")
        element(element(cxns, "cxn", ang=angle * 60000), "pos", x=f"x{i}", y=f"y{i}")
    element(geom, "rect", l="l", t="t", r="r", b="b")
    path = element(element(geom, "pathLst"), "path", w=100, h=100)
    for i, (u, v) in enumerate(((0, 0), (100, 0), (100, 100), (0, 100))):
        element(element(path, "moveTo" if i == 0 else "lnTo"), "pt", x=u, y=v)
    element(path, "close")


def write_text(box, labels, size=9, bold=False):
    f = box.text_frame
    f.clear()
    f.word_wrap = False
    f.vertical_anchor = MSO_ANCHOR.MIDDLE
    f.margin_top = f.margin_bottom = f.margin_left = f.margin_right = Mm(0)
    for i, text in enumerate(labels.split("\n")):
        para = f.paragraphs[0] if i == 0 else f.add_paragraph()
        para.alignment = PP_ALIGN.CENTER
        para.space_before = para.space_after = Pt(0)
        para.line_spacing = 1.0
        run = para.add_run()
        run.text = text
        run.font.name = "Arial"
        run.font.size = Pt(size if i == 0 else size - 1)
        run.font.bold = bold if i == 0 else False
        run.font.color.rgb = INK


class Diagram:
    def __init__(self, slide):
        self.slide = slide
        self.nodes = {}
        self.sites = defaultdict(list)

    def box(self, name, x, y, w, h, label=None, tint=False):
        box = self.slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *(Mm(v) for v in (x,y,w,h)))
        box.name = name
        box.shadow.inherit = False
        box.fill.solid()
        box.fill.fore_color.rgb = TINT if tint else WHITE
        box.line.color.rgb, box.line.width = INK, Pt(.9)
        if label:
            write_text(box, label, 9.0, tint)
        self.nodes[name] = (box,x,y,w,h)

    def note(self, name, label, x, y, w, h, size=8, bold=False):
        shape = self.slide.shapes.add_textbox(*(Mm(v) for v in (x,y,w,h)))
        shape.name = name
        write_text(shape, label, size, bold)

    def port(self, name, side, frac=.5):
        node,x,y,w,h = self.nodes[name]
        location = {"l": (0,frac,180), "r": (1,frac,0),
                    "t": (frac,0,270), "b": (frac,1,90)}[side]
        sites = self.sites[name]
        if location not in sites:
            sites.append(location)
        return (x+w*location[0], y+h*location[1], node.shape_id, sites.index(location))

    def junction(self, name, x, y):
        if name not in self.nodes:
            epsilon=.014
            self.box(name,x-epsilon/2,y-epsilon/2,epsilon,epsilon)
            node=self.nodes[name][0]
            node.fill.background()
            node.line.fill.background()
        return self.port(name,"r",.5)

    def route(self, name, points, arrow=True):
        for i,(start,end) in enumerate(zip(points,points[1:])):
            x,y,from_id,si = start
            xx,yy,to_id,ei = end
            conn = self.slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT,Mm(x),Mm(y),Mm(xx),Mm(yy))
            conn.name = name + f" [{i+1}]"
            conn.shadow.inherit = False
            conn.line.color.rgb, conn.line.width = INK, Pt(.85)
            nv = conn._element.nvCxnSpPr.cNvCxnSpPr
            element(nv,"stCxn",id=from_id,idx=si)
            element(nv,"endCxn",id=to_id,idx=ei)
            if arrow and i == len(points)-2:
                element(conn.line._get_or_add_ln(),"tailEnd",type="triangle",w="med",len="med")

    def finish(self):
        for name,(shape,*_coords) in self.nodes.items():
            add_ports(shape,self.sites[name])


DEGREES = {"Associate studies":"Associate","Bachelor studies":"Bachelor",
           "Master studies":"Master","Doctoral studies":"PhD"}


def get_model(path):
    with path.open(encoding="utf-8-sig",newline="") as src:
        rows=list(csv.DictReader(src))
    def number(start,end):
        row=next(r for r in rows if (r["current_state"],r["subsequent_state"])==(start,end))
        return float(re.search(r"\d+(?:\.\d+)?",row["source_detail"]).group())
    years={label:int(number(s,"Job search")) for s,label in DEGREES.items()}
    ages=[int(number(a,b)) for a,b in (("Pre-school","School"),("Working","Retired"),("Retired","Death"))]
    loss=100*number("Working","Unemployed")
    return rows,years,ages,loss


def draw(slide,years,ages,loss):
    d=Diagram(slide)
    p=d.port
    j=d.junction
    for name,x,w,label in [
        ("Pre-school",3,23,"Pre-school"),("School",36,24,f"School\nAge {ages[0]}"),
        ("Working",80,29,"Working"),("Retired",121,22,f"Retired\n≈{ages[1]} yr"),
        ("Death",152,16,f"Death\n≈{ages[2]} yr")]:
        d.box(name,x,6,w,12,label,True)
    d.box("Childcare",121,23,33,8,"Childcare exit")
    d.box("Job search",80,66,29,12,"Job search",True)
    d.box("Unemployed",127,66,35,12,"Unemployed")
    degree_y={name:40+14*i for i,name in enumerate(years)}
    for name,y in degree_y.items():
        d.box(name,13,y,35,8)
        d.note(name+" label",name,13,y,23,8,8.7)
        d.note(name+" years",str(years[name]),36,y,12,8,8.7)
        d.route(name+" divider",[p(name,"t",23/35),p(name,"b",23/35)],False)
    d.note("degree column","Degree",13,33,23,5,8,True)
    d.note("duration column","Total years",34.7,33,14.6,5,8,True)
    d.route("Start school",[p("Pre-school","r"),p("School","l")])
    d.route("Retire",[p("Working","r"),p("Retired","l")])
    d.route("End of modeled life",[p("Retired","r"),p("Death","l")])
    d.route("School to first degree",[p("School","b"),j("School bend 1",48,28),
                                    j("School bend 2",8.5,28),j("School bend 3",8.5,44),p("Associate","l")])
    d.route("Caregiving exit",[p("Working","r",.80),j("Childcare bend 1",115,15.6),
                               j("Childcare bend 2",115,27),p("Childcare","l")])

    # Four degree completions share a bus. Only the three higher degrees have
    # incoming branches from the pre-doctorate, no-offer route.
    returns={}
    bus={}
    for name,y in degree_y.items():
        bus[name]=j(name+" graduate junction",56,y+4)
        d.route(name+" completed",[p(name,"r"),bus[name]],False)
        if name!="Associate":
            returns[name]=j(name+" return junction",4,y+4)
            d.route("Next degree: "+name,[returns[name],p(name,"l")])
    d.route("Graduate bus",[bus[n] for n in years],False)
    d.route("Enter job search",[bus["Master"],p("Job search","l")])
    d.route("No offer return",[p("Job search","b",.37),j("Return bend 1",90.73,98),
                               j("Return bend 2",4,98),returns["PhD"],returns["Master"],returns["Bachelor"]],False)
    d.note("Return condition","No offer · next degree (pre-PhD)",15,99.5,69,6,8.5)

    # Both parallel arrow pairs occupy separate tracks.
    d.route("Seek better match while employed",[p("Working","b",.16),p("Job search","t",.16)])
    d.note("In-work search","On-the-job search",60.9,42,23.2,6,8)
    d.route("Eligible offer",[p("Job search","t",.55),p("Working","b",.55)])
    d.note("Offer condition","Hired",96.8,50,11.5,6,8)
    d.route("Job loss",[p("Working","b",.91),j("Loss bend 1",106.39,37),
                        j("Loss bend 2",144.5,37),p("Unemployed","t")])
    d.note("Loss probability",f"Job loss · {loss:g}%/yr",111,38.3,30,6,8)
    d.route("Unsuccessful search",[p("Job search","r",.29),p("Unemployed","l",.29)])
    d.route("Retry job search",[p("Unemployed","l",.75),p("Job search","r",.75)])
    d.note("No eligible offer","No offer",109.5,63,17,5.4,8)
    d.note("Retry label","Retry",109.5,76.3,17,5.4,8)
    d.finish()


def exported_powerpoint(out):
    script="""
    $ErrorActionPreference='Stop'
    $ppt=New-Object -ComObject PowerPoint.Application
    try {
        $doc=$ppt.Presentations.Open($env:QFR_SOURCE,$true,$false,$false)
        try {
            $doc.SaveAs($env:QFR_PDF,32)
            $doc.Slides.Item(1).Export($env:QFR_PNG,'PNG',2040,1308)
        } finally {$doc.Close();[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($doc)}
    } finally {[void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($ppt)}
    """
    env=dict(os.environ,QFR_SOURCE=str((out/"chart.pptx").resolve()),
             QFR_PDF=str((out/"chart.pdf").resolve()),QFR_PNG=str((out/"chart.png").resolve()))
    subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",script],env=env,check=True)


def build(inputs,out):
    rows,years,ages,loss=get_model(inputs/"data.csv")
    out.mkdir(exist_ok=True,parents=True)
    doc=Presentation()
    doc.slide_width,doc.slide_height=Mm(170),Mm(109)
    draw(doc.slides.add_slide(doc.slide_layouts[6]),years,ages,loss)
    doc.core_properties.title="Education, work and retirement"
    doc.save(out/"chart.pptx")
    exported_powerpoint(out)
    with (out/"plotted.csv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=[*rows[0],"display_path"])
        writer.writeheader()
        for row in rows:
            a,b=row["current_state"],row["subsequent_state"]
            route=f"{DEGREES.get(a,a)} -> {DEGREES.get(b,b)}"
            if a in DEGREES:
                route=f"{DEGREES[a]} -> graduate bus -> Job search"
            elif b=="Next degree":
                route="Job search -> pre-PhD return bus -> next of Bachelor, Master, PhD"
            elif b=="Out of labor force":
                route="Working -> Childcare exit"
            writer.writerow({**row,"display_path":route})
    (out/"caption.md").write_text(
        "Years are cumulative from college entry. An eligible offer leads to the highest "
        "available post the resident qualifies for. A worker seeking a better match keeps "
        "the current post. Without an offer, the next degree is an option only below a doctorate.\n",
        encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir",type=Path)
    parser.add_argument("output_dir",type=Path)
    args=parser.parse_args()
    build(args.input_dir,args.output_dir)
