"""Render an independent JSON flow diagram as editable PowerPoint shapes.

Requires Python 3.9+ and python-pptx 1.0.2. Coordinates and font sizes
are CSS pixels at 96 dpi. Run: python render_flow_pptx.py graph.json out.pptx
"""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Emu, Pt

ANCHOR = {"top": 0, "left": 1, "bottom": 2, "right": 3}
KINDS = {"rect": MSO_SHAPE.RECTANGLE, "round": MSO_SHAPE.ROUNDED_RECTANGLE,
         "diamond": MSO_SHAPE.DIAMOND, "ellipse": MSO_SHAPE.OVAL,
         "parallelogram": MSO_SHAPE.PARALLELOGRAM, "cylinder": MSO_SHAPE.CAN,
         "hexagon": MSO_SHAPE.HEXAGON, "triangle_down": MSO_SHAPE.ISOSCELES_TRIANGLE,
         "triangle": MSO_SHAPE.ISOSCELES_TRIANGLE, "chevron": MSO_SHAPE.CHEVRON,
         "cube": MSO_SHAPE.CUBE, "trapezoid": MSO_SHAPE.TRAPEZOID}


def px(value):
    return Emu(round(float(value) * 9525))


def color(value):
    return RGBColor.from_string(value.lstrip("#"))


def validate_package(path, expected):
    ns = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
          "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}
    with ZipFile(path) as package:
        page = ET.fromstring(package.read("ppt/slides/slide1.xml"))
    name_by_id = {}
    for sp in page.findall(".//p:sp", ns):
        props = sp.find("p:nvSpPr/p:cNvPr", ns)
        name_by_id[props.attrib["id"]] = props.attrib["name"]
    seen = []
    for conn in page.findall(".//p:cxnSp", ns):
        start = conn.find(".//a:stCxn", ns)
        end = conn.find(".//a:endCxn", ns)
        arrow = conn.find(".//a:tailEnd", ns)
        if start is None or end is None:
            raise ValueError("PowerPoint connector lost its endpoint binding")
        seen.append((name_by_id[start.attrib["id"]], name_by_id[end.attrib["id"]],
                     arrow is not None and arrow.get("type") == "triangle"))
    if sorted(seen) != sorted(expected):
        raise ValueError("The exported edge set differs from the specified graph")


def render(spec, destination):
    prs = Presentation()
    canvas = spec["canvas"]
    prs.slide_width = px(canvas["width"])
    prs.slide_height = px(canvas["height"])
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    palette = {"node": "#EEF4FA", "border": "#8CA3B5", "text": "#19384F",
               "edge": "#587990", "frame": "#B7C4D2", **spec.get("colors", {})}

    def rect(row):
        if row["w"] <= 0 or row["h"] <= 0 or row["x"] < 0 or row["y"] < 0:
            raise ValueError(f"Invalid rectangle: {row}")
        if row["x"] + row["w"] > canvas["width"] or row["y"] + row["h"] > canvas["height"]:
            raise ValueError(f"Rectangle falls outside slide: {row}")
        bounds = [px(row[k]) for k in ("x", "y", "w", "h")]
        if row.get("kind") == "text":
            return slide.shapes.add_textbox(*bounds)
        kind = row.get("kind", "rect")
        if kind == "polygon":
            points = row["points"]
            if len(points) < 3 or any(not (0 <= x <= 1 and 0 <= y <= 1) for x, y in points):
                raise ValueError("A polygon needs at least three points in its unit box")
            coords = [(px(x * row["w"]), px(y * row["h"])) for x, y in points]
            builder = slide.shapes.build_freeform(*coords[0])
            builder.add_line_segments(coords[1:], close=True)
            shape = builder.convert_to_shape(bounds[0], bounds[1])
        else:
            shape = slide.shapes.add_shape(KINDS[kind], *bounds)
        if kind == "triangle_down":
            shape._element.spPr.xfrm.set("flipV", "1")
        if row.get("rotation"):
            shape.rotation = float(row["rotation"])
        return shape

    for frame in spec.get("frames", []):
        box = rect(frame)
        box.name = frame["name"]
        if frame.get("fill"):
            box.fill.solid()
            box.fill.fore_color.rgb = color(frame["fill"])
        else:
            box.fill.background()
        if frame.get("border", palette["frame"]):
            box.line.color.rgb = color(frame.get("border", palette["frame"]))
            box.line.width = px(frame.get("line_width", 1))
            if frame.get("dash", True):
                box.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        else:
            box.line.fill.background()

    nodes = {}
    for row in spec["nodes"]:
        key = row["id"]
        if key in nodes:
            raise ValueError(f"Duplicate node: {key}")
        node = rect(row)
        node.name = key
        if row.get("kind") == "text":
            node.fill.background()
            node.line.fill.background()
        else:
            node.fill.solid()
            node.fill.fore_color.rgb = color(row.get("fill", palette["node"]))
            node.line.color.rgb = color(row.get("border", palette["border"]))
            node.line.width = px(row.get("line_width", 1))
        text = node.text_frame
        text.clear()
        text.word_wrap = True
        text.vertical_anchor = MSO_ANCHOR.MIDDLE
        text.margin_left = text.margin_right = px(4)
        text.margin_top = text.margin_bottom = 0
        lines = row["label"].split("\n")
        formatted = row.get("runs")
        if formatted is not None and len(formatted) != len(lines):
            raise ValueError(f"Formatted paragraph count differs from label in {key}")
        for i, line in enumerate(lines):
            para = text.paragraphs[0] if i == 0 else text.add_paragraph()
            para.text = line
            para.alignment = PP_ALIGN.CENTER
            para.space_after = para.space_before = 0
            para.font.name = row.get("font_family", spec.get("font_family", "Arial"))
            para.font.size = Pt(row.get("font_size", spec.get("font_size", 20)) * .75)
            para.font.color.rgb = color(row.get("text_color", palette["text"]))
            para.font.bold = row.get("bold", False)
            if formatted is not None:
                pieces = formatted[i]
                if "".join(piece["text"] for piece in pieces) != line:
                    raise ValueError(f"Formatted runs differ from label in {key}")
                para.clear()
                for piece in pieces:
                    run = para.add_run()
                    run.text = piece["text"]
                    if "baseline" in piece:
                        run._r.get_or_add_rPr().set("baseline", str(int(piece["baseline"])))
        nodes[key] = (node, row)

    expected = []
    for edge in spec["edges"]:
        src, a = nodes[edge["from"]]
        dst, b = nodes[edge["to"]]
        dx = b["x"] + b["w"] / 2 - a["x"] - a["w"] / 2
        dy = b["y"] + b["h"] / 2 - a["y"] - a["h"] / 2
        is_vertical = abs(dx) < 1
        if is_vertical:
            sides = ("bottom", "top") if dy >= 0 else ("top", "bottom")
        else:
            sides = ("right", "left") if dx >= 0 else ("left", "right")
        source_side = edge.get("from_side", sides[0])
        target_side = edge.get("to_side", sides[1])
        kind = edge.get("route", "straight" if is_vertical or abs(dy) < 1 else "elbow")
        kind = {"straight": MSO_CONNECTOR.STRAIGHT, "elbow": MSO_CONNECTOR.ELBOW, "corner": MSO_CONNECTOR.ELBOW,
                "curved": MSO_CONNECTOR.CURVE}[kind]
        conn = slide.shapes.add_connector(kind, src.left, src.top, dst.left, dst.top)
        conn.name = f"{src.name} to {dst.name}"
        conn.begin_connect(src, ANCHOR[source_side])
        conn.end_connect(dst, ANCHOR[target_side])
        if edge.get("route") == "corner":
            # Single right-angle path: leave a side, enter the top or bottom vertically.
            # Keep existing elbow routes and all shape/connection IDs unchanged.
            if (source_side not in ("left", "right") or target_side not in ("top", "bottom")
                    or (conn.end_x-conn.begin_x)*(1 if source_side=="right" else -1) <= 0
                    or (conn.end_y-conn.begin_y)*(1 if target_side=="top" else -1) <= 0):
                raise ValueError("A corner must exit horizontally and approach the target vertically")
            conn._element.spPr.prstGeom.set("prst", "bentConnector2")
        conn.line.color.rgb = color(edge.get("color", palette["edge"]))
        conn.line.width = px(edge.get("width", 2))
        if edge.get("dash"):
            conn.line.dash_style = MSO_LINE_DASH_STYLE.DASH
        # python-pptx exposes binding but not the DrawingML arrowhead option.
        directed = edge.get("arrow", True)
        if directed:
            arrow = OxmlElement("a:tailEnd")
            arrow.set("type", "triangle")
            conn._element.spPr.get_or_add_ln().append(arrow)
        expected.append((src.name, dst.name, directed))
    if spec.get("source_note"):
        slide.notes_slide.notes_text_frame.text = spec["source_note"]
    # Keep unrequested theme shadows off both nodes and their connectors.
    for shape in slide.shapes:
        for ref in shape._element.xpath("./p:style/a:effectRef"):
            ref.set("idx", "0")
    destination.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(destination))
    validate_package(destination, expected)
    return len(nodes), len(expected)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("graph", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    result = render(json.loads(args.graph.read_text(encoding="utf-8-sig")), args.output)
    print(f"Verified {result[0]} editable nodes and {result[1]} bound connectors in {args.output}")
