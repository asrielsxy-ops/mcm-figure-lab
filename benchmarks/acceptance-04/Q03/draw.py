"""Build the two feedback diagrams. Usage: python draw.py INPUT_DIR OUTPUT_DIR

Requires python-pptx, desktop PowerPoint on Windows, and Poppler pdftoppm.
Coordinates are millimetres at the intended 170-mm publication width.
"""

import argparse
import csv
import os
from pathlib import Path
import re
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


INK = "172837"
STATE = "384FAD"
EXTERNAL = "007569"
CONTROL = "9E420C"
NEUTRAL = "364F62"
STYLES = {
    "state": ("ECF0FF", STATE),
    "external": ("E2F5EF", EXTERNAL),
    "control": ("FFF0DB", CONTROL),
    "neutral": ("F0F4F7", NEUTRAL),
}
SIDES = {"top": 0, "left": 1, "bottom": 2, "right": 3}


def rgb(code):
    return RGBColor.from_string(code)


def set_text(shape, lines, size, color=INK, bold=False, align=PP_ALIGN.CENTER):
    """Underscore + braces mark a subscript in native, editable text runs."""
    frame = shape.text_frame
    frame.clear()
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.word_wrap = False
    frame.margin_left = frame.margin_right = 0
    frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    for i, line in enumerate(lines.split("\n")):
        para = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        para.alignment = align
        para.line_spacing = 1
        para.space_after = para.space_before = 0
        for item in re.split(r"(_\{[^}]+\})", line):
            if not item:
                continue
            sub = item.startswith("_{")
            run = para.add_run()
            run.text = item[2:-1] if sub else item
            run.font.name = "Arial"
            run.font.size = Pt(size)
            run.font.bold = bold
            run.font.color.rgb = rgb(color)
            if sub:
                run._r.get_or_add_rPr().set("baseline", "-23000")


def label(slide, name, x, y, w, h, content, size=9, color=INK,
          bold=False, align=PP_ALIGN.LEFT):
    shape = slide.shapes.add_textbox(Mm(x), Mm(y), Mm(w), Mm(h))
    shape.name = name
    set_text(shape, content, size, color, bold, align)
    return shape


def node(slide, name, x, y, w, h, content, family, size=10, oval=False):
    kind = MSO_SHAPE.OVAL if oval else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, Mm(x), Mm(y), Mm(w), Mm(h))
    shape.name = name
    fill, outline = STYLES[family]
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)
    shape.line.color.rgb = rgb(outline)
    shape.line.width = Pt(0.95)
    set_text(shape, content, size, outline, bold=True)
    return shape


def midpoint(shape, side):
    return {
        "top": (shape.left + shape.width // 2, shape.top),
        "left": (shape.left, shape.top + shape.height // 2),
        "bottom": (shape.left + shape.width // 2, shape.top + shape.height),
        "right": (shape.left + shape.width, shape.top + shape.height // 2),
    }[side]


def edge(slide, source, target, start, end, color, name, bend_x=None):
    p = midpoint(source, start)
    q = midpoint(target, end)
    kind = MSO_CONNECTOR.STRAIGHT if bend_x is None else MSO_CONNECTOR.ELBOW
    shape = slide.shapes.add_connector(kind, *p, *q)
    shape.name = name
    # For an ellipse, its cardinal connection sites have indices 0, 2, 4, 6.
    # Assign bindings directly so the endpoint remains at its true cardinal point.
    props = shape._element.xpath("./p:nvCxnSpPr/p:cNvCxnSpPr")[0]
    for tag, item, side in [("stCxn", source, start), ("endCxn", target, end)]:
        link = OxmlElement(f"a:{tag}")
        link.set("id", str(item.shape_id))
        index = SIDES[side]
        if item.auto_shape_type == MSO_SHAPE.OVAL:
            index *= 2
        link.set("idx", str(index))
        props.append(link)
    if bend_x is not None:
        geometry = shape._element.spPr.prstGeom
        geometry.set("prst", "bentConnector3")
        adjustment = OxmlElement("a:gd")
        adjustment.set("name", "adj1")
        adjustment.set("fmla", f"val {round(100000 * (Mm(bend_x)-p[0]) / (q[0]-p[0]))}")
        geometry.xpath("./a:avLst")[0].append(adjustment)
    shape.line.color.rgb = rgb(color)
    shape.line.width = Pt(1.05)
    tip = OxmlElement("a:tailEnd")
    tip.set("type", "triangle")
    tip.set("len", "med")
    tip.set("w", "med")
    shape._element.spPr.get_or_add_ln().append(tip)
    return shape


def panel(slide, x, plan, records):
    regime = "with plan" if plan else "baseline"
    objs = {}
    label(slide, regime + " heading", x + 2, 2, 77, 8,
          "(b)  Development plan" if plan else "(a)  Baseline", 12.2, bold=True)

    def add(key, pos, text, family, size=10, oval=False):
        left, top, width, height = pos
        objs[key] = node(slide, regime + " | " + key, left+x, top, width, height,
                         text, family, size, oval)
        records.append(("node", regime, key, "", text.replace("\n", " ").replace("_{", "_").replace("}", ""), ""))

    def connect(left, right, start, end, col, amount, meaning, bend=None):
        edge(slide, objs[left], objs[right], start, end, col,
             f"{regime} | {left} to {right}", None if bend is None else x+bend)
        records.append(("edge", regime, left, right, amount, meaning))

    add("current_state", (25, 15, 26, 10), "State  F", "state", 10)
    add("external_input", (54, 15, 26, 10), "Input  Û", "external", 10)
    add("A", (29, 33, 18, 8.5), "A", "state", 11.3)
    add("B", (58, 33, 18, 8.5), "B", "external", 11.3)
    add("sum", (34, 68, 8, 8), "+", "neutral", 15, True)
    add("integrator", (25.5, 86, 25, 9), "Integrate", "neutral", 9.1)
    add("evolving_state", (23, 103, 30, 10), "State  F(t)", "state", 10)
    if plan:
        add("indirect_control", (24, 49, 28, 12), "Indirect\nG_{cA}", "control", 8.7)
        add("direct_control", (5, 66, 19, 12), "Direct\nU_{bA}", "control", 8.7)

    connect("current_state", "A", "bottom", "top", STATE, "F", "Map the current state.")
    connect("external_input", "B", "bottom", "top", EXTERNAL, "U_hat", "Map the external input.")
    if plan:
        connect("A", "indirect_control", "bottom", "top", STATE, "AF", "Apply the indirect control to the state contribution.")
        connect("indirect_control", "sum", "bottom", "top", CONTROL, "G_cA(AF)", "Indirectly controlled state contribution.")
        connect("direct_control", "sum", "right", "left", CONTROL, "U_bA", "Add the direct plan contribution.")
        label(slide, regime+" | controlled contribution", x+39.3, 61.2, 22, 6.2,
              "G_{cA}(AF)", 8.3, CONTROL)
    else:
        connect("A", "sum", "bottom", "top", STATE, "AF", "State contribution.")
    connect("B", "sum", "bottom", "right", EXTERNAL, "B U_hat", "Retain the external contribution.", 67)
    connect("sum", "integrator", "bottom", "top", NEUTRAL, "F_prime", "The sum is the rate of change.")
    connect("integrator", "evolving_state", "bottom", "top", NEUTRAL, "F(t)", "Integrating the rate from the initial state yields F(t).")
    connect("evolving_state", "current_state", "left", "left", STATE, "F(t)", "Feed the evolving state back into the state map.", 1.3)
    label(slide, regime+" | state contribution", x+39.3, 42, 14, 6, "AF", 8.6, STATE)
    label(slide, regime+" | external contribution", x+68.6, 49, 12, 6.3, "BÛ", 8.6, EXTERNAL)
    label(slide, regime+" | rate", x+39.5, 77.1, 20, 6.5, "Rate  F′", 8.8, NEUTRAL)


def make_figure(data, out):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Mm(170), Mm(127)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = rgb("FFFFFF")
    records = [("input", row["regime"], row["term"], "", "", row["model_role"])
               for row in data]
    panel(slide, 2, False, records)
    panel(slide, 87, True, records)
    label(slide, "Recovery conditions", 4, 118, 163, 7,
          "Baseline recovery     G_{cA} = I     and     U_{bA} = 0     with the same external input Û",
          9.1, INK)
    records.extend([("setting", "recovery", "G_cA", "", "I", "Identity on AF."),
                    ("setting", "recovery", "U_bA", "", "0", "Zero direct contribution."),
                    ("setting", "recovery", "U_hat", "", "same input", "External contribution B U_hat remains in the dynamics.")])
    for shape in slide.shapes:
        for effect in shape._element.xpath("./p:style/a:effectRef"):
            effect.set("idx", "0")
    prs.core_properties.title = "State feedback before and after the development plan"
    prs.core_properties.author = "Figure author"
    with (out/"plotted.csv").open("w", encoding="utf-8", newline="") as dest:
        writer = csv.writer(dest)
        writer.writerow(["record", "regime", "source_or_term", "target", "display_or_signal", "meaning"])
        writer.writerows(records)
    prs.save(out/"chart.pptx")
    with ZipFile(out/"chart.pptx") as zipped:
        doc = etree.fromstring(zipped.read("ppt/slides/slide1.xml"))
        ns = {"p":"http://schemas.openxmlformats.org/presentationml/2006/main",
              "a":"http://schemas.openxmlformats.org/drawingml/2006/main"}
        connectors = doc.xpath("//p:cxnSp", namespaces=ns)
        assert len(connectors) == sum(row[0]=="edge" for row in records)
        assert all(len(c.xpath(".//a:stCxn|.//a:endCxn", namespaces=ns))==2 for c in connectors)
        assert not doc.xpath("//p:pic", namespaces=ns)
    caption = """**Figure. State feedback before and after the development plan.** The state F comprises environmental, social and economic components. In (a), the state map and the external input give F′ = AF + BÛ. In (b), indirect control acts on AF and the direct input enters the sum, giving F′ = G_cA(AF) + U_bA + BÛ. The integrator advances F from its initial value, and the evolving state feeds back through A. Setting G_cA to the identity I (1 for a scalar gain) and U_bA to zero restores the baseline rate law with BÛ retained. The two regimes describe the same trajectory when the initial state and external input also match. The source supplies symbolic relationships only.\n"""
    (out/"caption.md").write_text(caption, encoding="utf-8")


def export(out):
    # Each PowerPoint run owns its presentation. Leave other open decks intact.
    env = dict(os.environ, Q03_PPT=str((out/"chart.pptx").resolve()),
               Q03_PDF=str((out/"chart.pdf").resolve()))
    script = """
$ErrorActionPreference = 'Stop'
$application = New-Object -ComObject PowerPoint.Application
$presentation = $null
try {
    $presentation = $application.Presentations.Open($env:Q03_PPT, -1, 0, 0)
    $presentation.SaveAs($env:Q03_PDF, 32)
} finally {
    if ($null -ne $presentation) {
        $presentation.Close()
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($presentation)
    }
    [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($application)
}
"""
    subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script],
                   env=env, check=True, timeout=90)
    poppler = shutil.which("pdftoppm")
    if not poppler:
        raise RuntimeError("Add the Poppler pdftoppm executable to PATH.")
    subprocess.run([poppler, "-r", "300", "-png", "-singlefile",
                    str(out/"chart.pdf"), str(out/"chart")], check=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input_dir", type=Path)
    cli.add_argument("output_dir", type=Path)
    args = cli.parse_args()
    with (args.input_dir/"data.csv").open(encoding="utf-8-sig", newline="") as src:
        rows = list(csv.DictReader(src))
    required = {"F", "F_prime", "A", "U_hat", "B", "G_cA", "U_bA"}
    if len(rows) != len(required) or {r["term"] for r in rows} != required:
        raise ValueError("The model terms differ from the Q03 symbol dictionary.")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    make_figure(rows, args.output_dir)
    export(args.output_dir)


if __name__ == "__main__":
    main()
