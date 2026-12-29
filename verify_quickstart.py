"""Run the public quickstart examples from this checkout and verify their outputs."""
import argparse
import csv
from decimal import Decimal
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "mcm-figure-lab"
XML = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
       "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def verify_runtime():
    count = 0
    for line in (ROOT / "release/runtime.sha256").read_text(encoding="utf8").splitlines():
        expected, relative = line.split("  ", maxsplit=1)
        actual = hashlib.sha256((ROOT / relative).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Runtime content changed: {relative}")
        count += 1
    return count


def launch(*args):
    subprocess.run([sys.executable, "-B", "-X", "utf8", *map(str, args)], check=True, cwd=ROOT)


def inspect_deck(path):
    with ZipFile(path) as package:
        assert package.testzip() is None
        slide = ET.fromstring(package.read("ppt/slides/slide1.xml"))
    shapes = slide.findall(".//p:sp", XML)
    links = slide.findall(".//p:cxnSp", XML)
    assert links and not slide.findall(".//p:pic", XML)
    ids = {node.get("id") for node in slide.findall(".//p:cNvPr", XML)}
    for link in links:
        for tag in ("stCxn", "endCxn"):
            endpoint = link.find(".//a:" + tag, XML)
            assert endpoint is not None and endpoint.get("id") in ids, (path, tag)
    return {"shapes": len(shapes), "bound_connectors": len(links)}


def check_corner(out):
    """Compare a single-bend return edge with the original bound elbow."""
    graph = SKILL / "examples/flowcharts/b1/F02/variant.json"
    spec = json.loads(graph.read_text(encoding="utf-8-sig"))
    edge = spec["edges"][-1]
    assert (edge["from"], edge["to"], edge["route"]) == ("repeat", "compete", "elbow")
    script = SKILL / "scripts/render_flow_pptx.py"
    launch(script, graph, out / "elbow.pptx")
    edge["route"] = "corner"
    trial = out / "corner.json"
    trial.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf8")
    target = out / "corner.pptx"
    launch(script, trial, target)
    def slide(path):
        with ZipFile(path) as package:
            return package.read("ppt/slides/slide1.xml")
    xml = slide(target)
    assert xml.count(b"bentConnector2") == 1
    assert xml.replace(b"bentConnector2", b"bentConnector3") == slide(out / "elbow.pptx")
    deck = inspect_deck(target)
    assert deck["bound_connectors"] == 9
    edge["to_side"] = "left"
    invalid = out / "invalid.json"
    invalid.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf8")
    proc = subprocess.run([sys.executable, "-B", "-X", "utf8", str(script), str(invalid),
                           str(out / "invalid.pptx")], capture_output=True, cwd=ROOT)
    assert proc.returncode != 0 and b"exit horizontally" in proc.stderr
    return dict(deck, only_bend_changed=True, incompatible_direction_rejected=True)


def inspect_chart(folder):
    with Image.open(folder / "chart.png") as im:
        im.verify()
    with pymupdf.open(folder / "chart.pdf") as pdf:
        assert len(pdf) == 1 and pdf[0].get_text().strip()
        assert pdf[0].get_drawings(), "Expected a vector chart"
        return round(pdf[0].rect.width * 25.4/72, 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--powerpoint", action="store_true", help="Test the Windows desktop PowerPoint export too.")
    args = parser.parse_args()
    out = args.output_dir.resolve()
    out.mkdir(exist_ok=True, parents=True)
    report = {"python": platform.python_version(), "platform": platform.system(),
              "dependencies": {p: importlib.metadata.version(p) for p in
                               ("matplotlib", "python-pptx", "PyMuPDF")},
              "verified_runtime_files": verify_runtime()}
    industry = SKILL / "examples/precision/feedback-q06"
    figures = out / "industry"
    launch(industry / "draw.py", industry / "input", figures)
    width = inspect_chart(figures)
    rows = read_csv(figures / "plotted.csv")
    assert rows == read_csv(industry / "plotted.csv")
    upper = {r["item"] for r in rows if r["published_label"] == "<1%" and not r["angle_degrees"]}
    angles = [Decimal(r["angle_degrees"]) for r in rows if r["angle_degrees"]]
    assert upper == {"Research", "Entertainment"} and sum(angles) == Decimal(360)
    report["industry"] = {"width_mm": width, "printed_integer_percentage_sum": 99,
                          "separate_upper_bounds": sorted(upper)}
    launch(SKILL / "scripts/render_flow_pptx.py", SKILL / "examples/editable-flow/graph.json",
           out / "museum.pptx")
    report["museum"] = inspect_deck(out / "museum.pptx")
    assert report["museum"] == {"shapes": 3, "bound_connectors": 2}
    report["return_edge"] = check_corner(out)
    if args.powerpoint:
        example = SKILL / "examples/editable-flow/feedback-q08"
        lifecycle = out / "lifecycle"
        launch(example / "draw.py", example / "input", lifecycle)
        assert read_csv(lifecycle / "plotted.csv") == read_csv(example / "plotted.csv")
        rows = read_csv(example / "input/data.csv")
        assert len(rows) == 16
        structure = inspect_deck(lifecycle / "chart.pptx")
        assert structure["bound_connectors"] == 37
        report["lifecycle"] = dict(structure,
                                   width_mm=inspect_chart(lifecycle), source_transitions=len(rows))
    result = json.dumps(report, ensure_ascii=False, indent=2)
    (out / "quickstart-report.json").write_text(result + "\n", encoding="utf8")
    print(result)


if __name__ == "__main__":
    main()
