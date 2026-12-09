"""Draw the Indian higher-education implementation schedule as an editable figure.

Run: python draw.py input.csv output-directory
Requires python-pptx and Microsoft PowerPoint on Windows. Alternatively, install
LibreOffice and Poppler (pdftoppm) for export.
"""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt


WIDTH, HEIGHT = 7.0, 3.38
METRICS = (
    ("end_enrollment_target_percent", "Enrollment rate", "Period-end target", "%"),
    ("new_top_500_universities_during_period", "Global top 500 universities", "New entries per period", ""),
    ("international_student_growth_target_percent", "International students", "Growth target", "%"),
)
BLUE = "366D9F"
INK = "182F40"
MUTED = "41596B"
OUTLINE = "87A8C2"
WHITE = "FFFFFF"
PPT_EXPORT = r"""
$ErrorActionPreference = 'Stop'
$hadPowerPoint = @(Get-Process POWERPNT -ErrorAction SilentlyContinue).Count -gt 0
$app = $null
$doc = $null
try {
    $app = New-Object -ComObject PowerPoint.Application
    $doc = $app.Presentations.Open($env:SCHEDULE_PPTX, -1, 0, 0)
    $doc.SaveAs($env:SCHEDULE_PDF, 32)
    $doc.Slides.Item(1).Export($env:SCHEDULE_PNG, 'PNG', 2100, 1014)
} finally {
    if ($null -ne $doc) { $doc.Close() }
    if ($null -ne $app -and -not $hadPowerPoint -and $app.Presentations.Count -eq 0) { $app.Quit() }
}
"""
NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main"}


def color(code):
    return RGBColor.from_string(code)


def set_text(shape, text, size, ink, bold=False):
    frame = shape.text_frame
    frame.margin_top = frame.margin_bottom = Pt(0)
    frame.margin_left = frame.margin_right = Pt(0)
    frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.word_wrap = False
    paragraph = frame.paragraphs[0]
    paragraph.alignment = PP_ALIGN.CENTER
    paragraph.space_after = paragraph.space_before = Pt(0)
    run = paragraph.add_run()
    run.text = text
    run.font.name = "Segoe UI"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color(ink)


def label(slide, name, x, y, w, h, text, size, ink, bold=False):
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    shape.name = name
    set_text(shape, text, size, ink, bold)
    return shape


def layout(rows, deck):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(WIDTH), Inches(HEIGHT)
    prs.core_properties.title = "India higher education implementation schedule"
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color(WHITE)
    phase_x, phase_width = 0.09, 1.27
    first_y, step, depth = 0.53, 0.652, 0.147
    columns = [(1.36, 1.59), (2.95, 1.98), (4.93, 1.99)]
    label(slide, "Period heading", phase_x, 0.115, phase_width, 0.31,
          "Target period", 10.0, INK, True)
    for (x, w), (_, name, scope, _) in zip(columns, METRICS):
        label(slide, name, x, 0.07, w, 0.20, name, 10.4, INK, True)
        label(slide, name + " scope", x, 0.279, w, 0.17, scope, 9.1, MUTED)

    for i, row in enumerate(rows):
        y = first_y + i * step
        period = row["period_start"] + "–" + row["period_end"]
        card_y = y + 0.067
        card_h = step - 0.09
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.18),
                                      Inches(card_y), Inches(5.73), Inches(card_h))
        card.name = f"{period} target card"
        card.adjustments[0] = 0.11
        card.shadow.inherit = False
        card.fill.solid()
        card.fill.fore_color.rgb = color(WHITE)
        card.line.color.rgb = color(OUTLINE)
        card.line.width = Pt(0.95)

        # The difference between the two adjacent V boundaries is the white seam.
        w, h, d = (Inches(length) for length in (phase_width, step - 0.018, depth))
        path = slide.shapes.build_freeform(0, 0)
        path.add_line_segments([(w // 2, d), (w, 0), (w, h), (w // 2, h+d), (0, h)])
        arrow = path.convert_to_shape(Inches(phase_x), Inches(y))
        arrow.name = f"{period} milestone"
        arrow.shadow.inherit = False
        arrow.fill.solid()
        arrow.fill.fore_color.rgb = color(BLUE)
        arrow.line.fill.background()
        set_text(arrow, period, 11.6, WHITE, True)
        for (x, col_width), (key, name, _, suffix) in zip(columns, METRICS):
            peak = max(float(r[key]) for r in rows)
            is_peak = float(row[key]) == peak
            label(slide, f"{period} {name}", x, y + depth / 2, col_width, step,
                  row[key] + suffix, 16, BLUE if is_peak else INK, is_peak)
    prs.save(deck)


def export(deck):
    pdf, png = deck.with_suffix(".pdf"), deck.with_suffix(".png")
    shell = shutil.which("powershell.exe") if os.name == "nt" else None
    if shell:
        environment = dict(os.environ, SCHEDULE_PPTX=str(deck), SCHEDULE_PDF=str(pdf),
                           SCHEDULE_PNG=str(png))
        office = subprocess.run([shell, "-NoProfile", "-NonInteractive", "-Command", PPT_EXPORT],
                                env=environment, capture_output=True, text=True)
        if office.returncode == 0:
            return "PowerPoint desktop: SaveAs(PDF) and Slide.Export(PNG)"
    soffice, raster = shutil.which("soffice"), shutil.which("pdftoppm")
    if not (soffice and raster):
        detail = office.stderr.strip() if shell else "No PowerPoint on this host"
        raise RuntimeError(f"Figure export requires PowerPoint or LibreOffice plus Poppler. {detail}")
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([soffice, "-env:UserInstallation=" + Path(profile).as_uri(),
                        "--headless", "--convert-to", "pdf", "--outdir", str(deck.parent),
                        str(deck)], check=True)
    subprocess.run([raster, "-r", "300", "-singlefile", "-png", str(pdf),
                    str(deck.with_suffix(""))], check=True)
    return "LibreOffice PPTX-to-PDF; Poppler rendering of that PDF"


def verify(deck, rows):
    with ZipFile(deck) as archive:
        xml = ET.fromstring(archive.read("ppt/slides/slide1.xml"))
    shapes = {}
    for shape in xml.findall(".//p:sp", NS):
        name = shape.find("p:nvSpPr/p:cNvPr", NS).get("name")
        shapes[name] = shape
    assert not xml.findall(".//p:pic", NS)
    for row in rows:
        period = row["period_start"] + "–" + row["period_end"]
        arrow = shapes[f"{period} milestone"]
        assert arrow.find("p:spPr/a:custGeom", NS) is not None
        assert arrow.find(".//a:t", NS).text == period
        for key, name, _, suffix in METRICS:
            shape = shapes[f"{period} {name}"]
            assert shape.find(".//a:t", NS).text == row[key] + suffix
            bold = shape.find(".//a:rPr", NS).get("b") == "1"
            assert bold == (float(row[key]) == max(float(r[key]) for r in rows))
    return {"native_shapes": len(shapes), "editable_milestones": len(rows),
            "editable_numeric_values": len(rows) * len(METRICS), "picture_objects": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    with args.input_csv.open(encoding="utf-8-sig", newline="") as source:
        rows = list(csv.DictReader(source))
    rows.sort(key=lambda r: int(r["period_start"]))
    if len(rows) != 4 or any(int(a["period_end"]) != int(b["period_start"])
                             for a, b in zip(rows, rows[1:])):
        parser.error("Expected four successive periods in the input file.")
    folder = args.output_directory.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    deck = folder / "revised.pptx"
    layout(rows, deck)
    native = verify(deck, rows)
    exporter = export(deck)
    notes = {
        "source": "2021 ICM F, team 2102185, Figure 6, Implementation schedule, PDF page 15",
        "data_sha256": hashlib.sha256(args.input_csv.read_bytes()).hexdigest(),
        "visual_reading_order": "Four descending blue period chevrons, each paired with one three-target row.",
        "scope": [
            "Enrollment is the target rate at the end of the indicated period.",
            "The university count is how many newly enter the global top 500 within that period.",
            "International-student growth is the stated percentage for the period. The base and cadence are unspecified."
        ],
        "peak_encoding": "Largest target in each column uses bold blue text.",
        "peaks": {key: [f"{r['period_start']}–{r['period_end']}" for r in rows
                        if float(r[key]) == max(float(s[key]) for s in rows)] for key, *_ in METRICS},
        "period_targets": rows,
        "editable_slide_checks": native,
        "export": exporter,
        "export_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                          for f in (deck, deck.with_suffix(".pdf"), deck.with_suffix(".png"))},
    }
    (folder / "notes.json").write_text(json.dumps(notes, indent=2, ensure_ascii=False) + "\n",
                                       encoding="utf-8")


if __name__ == "__main__":
    main()
