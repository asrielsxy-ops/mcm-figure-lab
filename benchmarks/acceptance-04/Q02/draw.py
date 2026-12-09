"""Draw the editable Q02 hierarchy. Run: python draw.py INPUT_DIR OUTPUT_DIR

Requirements: python-pptx, desktop PowerPoint on Windows, and Poppler pdftoppm.
All layout coordinates are in millimetres at the publication width of 170 mm.
"""

import argparse
import csv
import os
from pathlib import Path
import shutil
import subprocess
from zipfile import ZipFile

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Mm, Pt


INK = "192D40"
MUTED = "4A5A69"
ASPECTS = [("2B628B", "E8F3FA"), ("127165", "E3F5EE"), ("7A4779", "F7EDF6")]
OPTIONS = [("334EA0", "EBEFFF"), ("A64A0D", "FFF0DE")]
LINE_PT = 0.95
SPLIT = 2.9  # Two distinct terminals per measure, one for each option.


def el(tag, **attrs):
    item = OxmlElement("a:" + tag)
    for key, value in attrs.items():
        item.set(key, str(value))
    return item


def text(shape, content, size, color=INK, bold=False, align=PP_ALIGN.CENTER):
    frame = shape.text_frame
    frame.clear()
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.word_wrap = False
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.margin_left = frame.margin_right = 0
    frame.margin_top = frame.margin_bottom = 0
    for i, line in enumerate(content.split("\n")):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.alignment = align
        p.space_before = p.space_after = 0
        p.line_spacing = 1.0
        r = p.add_run()
        r.text = line
        r.font.name = "Arial"
        r.font.size = Pt(size)
        r.font.color.rgb = RGBColor.from_string(color)
        r.font.bold = bold


def label(slide, name, xywh, size):
    s = slide.shapes.add_textbox(*(Mm(v) for v in xywh))
    s.name = name + " level"
    text(s, name, size, MUTED, align=PP_ALIGN.LEFT)


def custom_shape(slide, name, xywh, sites, segments, text_width, words, size, colors, bold):
    """Make one editable, moveable shape with a native text area and named ports.

    The option shapes each consist of a label and a horizontal connection rail.
    The short gaps in the first rail let the second option's links pass through.
    """
    x, y, w, h = xywh
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *(Mm(v) for v in xywh))
    shape.name = name
    sp = shape._element.spPr
    geom = el("custGeom")
    for item in ["avLst", "gdLst", "ahLst"]:
        geom.append(el(item))
    connections = el("cxnLst")
    for sx, sy, angle in sites:
        cxn = el("cxn", ang=angle)
        cxn.append(el("pos", x=Mm(sx), y=Mm(sy)))
        connections.append(cxn)
    geom.append(connections)
    geom.append(el("rect", l=0, t=0, r=Mm(text_width), b=Mm(h)))
    paths = el("pathLst")

    def path(points, closed):
        p = el("path", w=Mm(w), h=Mm(h), fill="norm" if closed else "none")
        for i, (px, py) in enumerate(points):
            cmd = el("moveTo" if i == 0 else "lnTo")
            cmd.append(el("pt", x=Mm(px), y=Mm(py)))
            p.append(cmd)
        if closed:
            p.append(el("close"))
        paths.append(p)

    path([(0, 0), (text_width, 0), (text_width, h), (0, h)], True)
    for a, b in segments:
        path([a, b], False)
    geom.append(paths)
    sp.replace(sp.prstGeom, geom)
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(colors[1])
    shape.line.color.rgb = RGBColor.from_string(colors[0])
    shape.line.width = Pt(LINE_PT)
    text(shape, words, size, colors[0], bold)
    return shape, [(Mm(x+a), Mm(y+b)) for a, b, _ in sites]


def box(slide, name, x, y, w, h, label_text, size, colors, bold=False, measure=False):
    ports = [(w/2, 0, 16200000), (w/2, h, 5400000)]
    if measure:
        ports.extend([(w/2-SPLIT, h, 5400000), (w/2+SPLIT, h, 5400000)])
    return custom_shape(slide, name, (x, y, w, h), ports, [], w,
                        label_text, size, colors, bold)


def connect(slide, nodes, source, destination, i, j, color, dot=False):
    start_shape, start_sites = nodes[source]
    end_shape, end_sites = nodes[destination]
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, *start_sites[i], *end_sites[j])
    conn.name = f"{source} → {destination}"
    props = conn._element.xpath("./p:nvCxnSpPr/p:cNvCxnSpPr")[0]
    props.append(el("stCxn", id=start_shape.shape_id, idx=i))
    props.append(el("endCxn", id=end_shape.shape_id, idx=j))
    conn.line.color.rgb = RGBColor.from_string(color)
    conn.line.width = Pt(LINE_PT)
    if dot:
        conn._element.spPr.get_or_add_ln().append(el("tailEnd", type="oval", w="med", len="med"))
    return conn


def build(rows, out):
    goal_edges = [r for r in rows if r["relationship"] == "contributes to overall evaluation"]
    measure_edges = [r for r in rows if r["relationship"] == "assigned to evaluation dimension"]
    decision_edges = [r for r in rows if r["relationship"] == "assessed on"]
    if [len(goal_edges), len(measure_edges), len(decision_edges)] != [3, 7, 14]:
        raise ValueError("Expected the 3, 7 and 14 stated relationships.")
    goals = set(r["considered_in"] for r in goal_edges)
    if len(goals) != 1:
        raise ValueError("Expected one evaluation goal.")
    goal, = goals
    aspects = [r["factor"] for r in goal_edges]
    groups = {a:[r["factor"] for r in measure_edges if r["considered_in"] == a] for a in aspects}
    measures = [m for a in aspects for m in groups[a]]
    options = list(dict.fromkeys(r["factor"] for r in decision_edges))
    if len(set(measures)) != 7 or len(options) != 2:
        raise ValueError("Expected seven distinct measures and two decision options.")
    if {(r["factor"], r["considered_in"]) for r in decision_edges} != {(o,m) for o in options for m in measures}:
        raise ValueError("Each option must have one relationship with every measure.")

    prs = Presentation()
    prs.slide_width, prs.slide_height = Mm(170), Mm(86)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGBColor.from_string("FFFFFF")
    nodes = {}
    records = []
    centers = [34.4+20.6*i for i in range(7)]
    by_measure = dict(zip(measures, centers))
    short = {
        "Winning percentage":"Winning\npercentage", "Stability":"Stability",
        "Significant victories":"Significant\nvictories", "Draftee number":"Draftee\nnumber",
        "Player personal honors":"Player\npersonal\nhonors",
        "Coach personal honor":"Coach\npersonal\nhonor", "Clicking rate":"Clicking\nrate",
    }
    for level, name, area in [
        ("goal", "Goal", (2.2, 2, 20, 8)),
        ("dimension", "Aspects", (2.2, 20, 20, 9)),
        ("measure", "Measures", (2.2, 44, 20, 9)),
    ]:
        label(slide, name, area, 8.8)
    nodes[goal] = box(slide, goal, 69.2, 2, 54, 8.5, goal, 10.7, (INK,"EEF2F5"), True)
    for group_index, aspect in enumerate(aspects):
        members = groups[aspect]
        center = sum(by_measure[m] for m in members)/len(members)
        width = 38 if aspect == "Coach personal prestige" else 37
        nodes[aspect] = box(slide, aspect, center-width/2, 20, width, 9,
                            aspect, 8.8, ASPECTS[group_index], True)
        for measure in members:
            x = by_measure[measure]
            nodes[measure] = box(slide, measure, x-9.65, 39.8, 19.3, 17.2,
                                 short[measure], 8.1, ASPECTS[group_index], measure=True)

    for k, option in enumerate(options):
        y = 66.5 + k*13
        left = 2.2
        box_width = 23.5
        ports = [x + (-SPLIT if k == 0 else SPLIT) -left for x in centers]
        end = ports[-1]
        segments = []
        last = box_width
        if k == 0:
            for center in centers[:-1]:
                crossing = center + SPLIT - left
                segments.append(((last, 4.5), (crossing-1.0, 4.5)))
                last = crossing+1.0
        segments.append(((last, 4.5), (end, 4.5)))
        nodes[option] = custom_shape(slide, option, (left, y-4.5, end, 9),
                                     [(u,4.5,16200000) for u in ports], segments, box_width,
                                     option.replace(" option", "\noption"), 8.6, OPTIONS[k], True)

    # All 24 native connectors link semantic nodes. The matching circular
    # endpoints identify true joins, even in a grayscale PDF.
    for group_index, aspect in enumerate(aspects):
        color = ASPECTS[group_index][0]
        connect(slide, nodes, goal, aspect, 1, 0, color)
        for m in groups[aspect]:
            connect(slide, nodes, aspect, m, 1, 0, color)
    for k, option in enumerate(options):
        for i, measure in enumerate(measures):
            connect(slide, nodes, measure, option, k+2, i, OPTIONS[k][0], dot=True)

    for name in nodes:
        lvl = ("goal" if name == goal else "aspect" if name in aspects else
               "measure" if name in measures else "option")
        records.append(("node", lvl, name, "", "", "", ""))
    for row in rows:
        records.append(("edge", "", "", row["considered_in"], row["factor"],
                        row["relationship"], "diagram direction: general to specific"))
    with (out/"plotted.csv").open("w",encoding="utf-8",newline="") as dest:
        w = csv.writer(dest)
        w.writerow(["record", "level", "name", "upstream_node", "downstream_node",
                    "relationship_in_source", "direction_note"])
        w.writerows(records)
    for shape in slide.shapes:
        for effect in shape._element.xpath("./p:style/a:effectRef"):
            effect.set("idx","0")
    prs.core_properties.title = "Coaching evaluation hierarchy"
    prs.core_properties.author = "Figure author"
    prs.save(out/"chart.pptx")
    caption = """**Figure. Evaluation hierarchy for two coaching decision options.** Seven measures belong to three aspects of the College Coaching Legends evaluation. Player personal honors enter through player performance. The coach's own honor enters through coach personal prestige. Each measure connects to both decision options. A dot marks the corresponding option line, and gaps let the links to option 2 pass through. The neutral option identifiers distinguish identical labels in the source. The relationships carry no numerical weights, scores or rankings.\n"""
    (out/"caption.md").write_text(caption,encoding="utf-8")
    with ZipFile(out/"chart.pptx") as archive:
        doc = etree.fromstring(archive.read("ppt/slides/slide1.xml"))
        ns = {key:doc.nsmap[key] for key in ["p","a"]}
        names = {n.get("id"):n.get("name") for n in doc.xpath("//p:sp/p:nvSpPr/p:cNvPr",namespaces=ns)}
        edges = doc.xpath("//p:cxnSp",namespaces=ns)
        pairs = [(names[e.xpath(".//a:stCxn",namespaces=ns)[0].get("id")],
                  names[e.xpath(".//a:endCxn",namespaces=ns)[0].get("id")]) for e in edges]
        assert len(pairs)==24 and set(pairs)=={(r["considered_in"],r["factor"]) for r in rows}
        assert not doc.xpath("//p:pic",namespaces=ns)


def export(out):
    script = """
$ErrorActionPreference = 'Stop'
$application = New-Object -ComObject PowerPoint.Application
$presentation = $null
try {
    $presentation = $application.Presentations.Open($env:Q02_PPT, -1, 0, 0)
    $presentation.SaveAs($env:Q02_PDF, 32)
} finally {
    if ($null -ne $presentation) {
        $presentation.Close()
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($presentation)
    }
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($application)
}
"""
    env = dict(os.environ, Q02_PPT=str((out/"chart.pptx").resolve()),
               Q02_PDF=str((out/"chart.pdf").resolve()))
    subprocess.run(["powershell","-NoProfile","-NonInteractive","-Command",script],
                   env=env,check=True,timeout=90)
    poppler = shutil.which("pdftoppm")
    if not poppler:
        raise RuntimeError("Add the Poppler pdftoppm executable to PATH.")
    subprocess.run([poppler,"-r","300","-png","-singlefile",str(out/"chart.pdf"),str(out/"chart")],
                   check=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input_dir",type=Path)
    cli.add_argument("output_dir",type=Path)
    args = cli.parse_args()
    with (args.input_dir/"data.csv").open(encoding="utf-8-sig",newline="") as source:
        rows = list(csv.DictReader(source))
    args.output_dir.mkdir(parents=True,exist_ok=True)
    build(rows,args.output_dir)
    export(args.output_dir)


if __name__ == "__main__":
    main()
