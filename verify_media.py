"""Cross-version sample audit, offline. Requires both skills' requirements plus Pillow/NumPy.

Run with a Python environment that already has the dependencies installed:
    python -B -X utf8 verify_media.py BASELINE_SKILL CANDIDATE_SKILL OUTPUT
Only run trusted skills. Copies isolate generated files, not arbitrary Python code.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from hashlib import sha256
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pymupdf


VERSIONS = ("baseline", "candidate")
FLOWS = {
    "merge": ("examples/editable-flow/graph.json", 3, 0, 2),
    "loop": ("examples/flowcharts/b1/F02/variant.json", 13, 2, 9),
}
NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
}
CJK = re.compile(r"[\u2e80-\u9fff\uf900-\ufaff\U00020000-\U000323af，。；：、（）【】《》]")
CAPTION = re.compile(r"(?i)(?:^|\n)\s*(?:Figure|Fig\.?|Table)\s*\d|https?://|[^\s]+\.(?:csv|py|pdf)\b")
DPI = 240
# Stem, relative example directory, CLI options, PDF relative to case, PNG (if exported).
CHARTS = {
    "radar": ("radial/port-maturity", ["--output-dir", "out"], "out/none.pdf", "out/none.png"),
    "combined": ("evaluation/optimization-03/H05/feedback",
                 ["--input", "../input", "--output", "out/chart.pdf", "--check", "out/check.json"],
                 "out/chart.pdf", None),
    "threshold": ("evaluation/optimization-01/H02/feedback", [], "chart.pdf", None),
    "readings": ("precision/feedback-h02", ["input", "out"], "out/revised.pdf", "out/revised.png"),
    "shares": ("precision/feedback-q06", ["input", "out"], "out/chart.pdf", "out/chart.png"),
    "surface": ("evaluation/spatial-detail-01/R2/feedback",
                ["--input", "../input", "--output", "out/chart.pdf"], "out/chart.pdf", None),
}


def prepare(source, root):
    # Copy only the scripts and inputs actually exercised. Never reuse generated media.
    chosen = ["scripts/render_flow_pptx.py", "scripts/check_radar_colors.py",
              "scripts/check_figure_language.py"] + [entry[0] for entry in FLOWS.values()]
    for d, *_ in CHARTS.values():
        case = Path("examples") / d
        chosen.append(case / "draw.py")
        if d.startswith("evaluation/"):
            chosen.append(case.parent / "input" / "data.csv")
        elif d.startswith("precision/"):
            chosen.extend((case / "input" / f.name) for f in (source / case / "input").glob("*.csv"))
        else:
            chosen.extend(case / f for f in ("data.csv", "palette.json", "printed_geometry.json"))
    for rel in chosen:
        (root / rel).parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(source / rel, root / rel)
    return {Path(p).as_posix(): digest(root / p) for p in chosen}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def run(root, cwd, *args):
    env = dict(os.environ, MPLCONFIGDIR=str(root.parent / "mpl"), MPLBACKEND="Agg",
               PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", TMP=str(root.parent),
               TEMP=str(root.parent), TMPDIR=str(root.parent))
    env.pop("PYTHONOPTIMIZE", None)  # Some bundled scripts rely on assert statements.
    result = subprocess.run([sys.executable, "-B", "-X", "utf8", *args], cwd=cwd, env=env,
                            capture_output=True, text=True, encoding="utf-8", errors="replace",
                            timeout=120)
    require(not result.returncode, f"{args[0]} exited {result.returncode}\n{result.stdout}{result.stderr}")
    require(not re.search("Glyph .* missing", result.stderr), result.stderr)
    return result.stdout


def generate_flow(root, key, dst):
    source, n_nodes, n_frames, n_edges = FLOWS[key]
    workflow = read_json(root / source)
    path = root / (key + ".pptx")
    run(root, root, "scripts/render_flow_pptx.py", source, path.name)
    with ZipFile(path) as z:
        require(z.testzip() is None, "Corrupted PPTX")
        slides = [s for s in z.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", s)]
        require(slides == ["ppt/slides/slide1.xml"], "Expected a single slide")
        raw = z.read(slides[0])
        slide = ET.fromstring(raw)
        size = ET.fromstring(z.read("ppt/presentation.xml")).find("p:sldSz", NS)
    bounds = [int(size.get(k)) for k in ("cx", "cy")]
    require(bounds == [round(workflow["canvas"][k]*9525) for k in ("width", "height")],
            "Slide dimensions changed")
    for tag in ("p:pic", "a:blip", "p:graphicFrame"):
        require(slide.find(".//" + tag, NS) is None, f"Unexpected {tag}")
    ids, texts = {}, {}
    for shape in slide.findall(".//p:sp", NS):
        props = shape.find("p:nvSpPr/p:cNvPr", NS)
        name, number = props.get("name"), props.get("id")
        require(number not in ids and name not in texts, "Duplicate native shape")
        ids[number] = name
        texts[name] = "\n".join("".join(t.text or "" for t in p.findall(".//a:t", NS))
                                 for p in shape.findall("p:txBody/a:p", NS))
    expected = {n["id"]: n["label"] for n in workflow["nodes"]}
    frames = {f["name"]: "" for f in workflow.get("frames", [])}
    require((len(expected), len(frames)) == (n_nodes, n_frames), "Unexpected node count")
    require(texts == {**expected, **frames}, "Editable text or panel frames differ from graph")
    require(all(re.search("[A-Za-z]", t) and not CJK.search(t) for t in expected.values()),
            "Non-English or empty flow label")
    known_sides = {"top": "0", "left": "1", "bottom": "2", "right": "3"}
    edges = []
    for link in slide.findall(".//p:cxnSp", NS):
        left, right = [link.find(".//a:" + tag, NS) for tag in ("stCxn", "endCxn")]
        require(left is not None and right is not None, "Unbound connector")
        arrow = link.find(".//a:tailEnd", NS)
        require(arrow is not None and arrow.get("type") == "triangle", "Arrow missing")
        edges.append((ids[left.get("id")], ids[right.get("id")], left.get("idx"), right.get("idx")))
    plan = [(e["from"], e["to"], known_sides[e.get("from_side", "right")],
             known_sides[e.get("to_side", "left")]) for e in workflow["edges"]]
    require(len(edges) == n_edges and Counter(edges) == Counter(plan), "Edge set / anchor mismatch")
    shutil.copyfile(path, dst / path.name)
    return {"graph": source, "nodes": n_nodes, "frames": n_frames, "bound_arrows": n_edges,
            "picture_count": 0, "edges_with_anchor_indices": edges,
            "input_sha256": digest(root / source), "slide_xml_sha256": sha256(raw).hexdigest()}


def check_details(key, root, case, page, words, paths):
    content = " ".join(page.get_text().split())

    def labels(*items):
        for item in items:
            require(item in content, f"{key}: missing label {item!r}")

    if key == "radar":
        check = json.loads(run(root, case, root / "scripts/check_radar_colors.py",
                               "out/none.pdf", "palette.json"))
        require(len(check) == 3 and all(c["fill"] and c["stroke"] for c in check), "Radar palette")
        axes = rows(case / "data.csv")
        labels("(a) V1", "(b) V2", "(c) V3", *(r["indicator"] for r in axes))
        ticks = [[], [], []]
        for x, _, _, _, token, *_ in sorted(words):
            if re.fullmatch(r"\d+(?:\.\d+)?", token):
                ticks[int(3*x/page.rect.width)].append(float(token))
        expected = [[60, 70, 80, 90, 100], [30, 50, 70, 90, 100], [60, 70, 80, 90, 100]]
        require(ticks == expected and len(axes) == 16, "Printed radial ticks / labels")
        return {"printed_ticks": ticks, "axis_labels": len(axes), "palette": check}
    if key == "combined":
        data = rows(case.parent / "input/data.csv")
        check = read_json(case / "out/check.json")
        for field, column, cls in [("clusters", "clusters_k", int), ("bar_heights_from_zero", "inertia", int),
                                   ("right_axis_line", "silhouette_score", float)]:
            require(check[field] == [cls(r[column]) for r in data], f"{field} differs from CSV")
        labels("Number of clusters", "Inertia", "Mean silhouette score", "0.43", "−59", "−26")
        require(check["printed_peak_k"] == 4 and check["author_selected_k"] == 3, "Peak vs author choice")
        return {k: check[k] for k in ("clusters", "bar_heights_from_zero", "right_axis_line",
                                      "printed_peak_k", "author_selected_k")}
    if key == "threshold":
        labels("Waiting time (min)", "Estimated initial search success (%)")
        points = [(float(r["delay_min"]), 100*float(r["estimated_initial_success_probability"]))
                  for r in rows(case.parent / "input/data.csv")]
        orange = [p for p in paths if p["color"] and
                  tuple(round(255*v) for v in p["color"]) == (239, 130, 47) and p["type"] == "s"]
        require(len(orange) == 1 and len(orange[0]["items"]) == 12, "Orange line segments")
        segs = orange[0]["items"]
        coords = [segs[0][1], *(s[2] for s in segs)]
        # Fixed axis limits and plot rectangle of the approved chart.
        x, y = page.rect.width, page.rect.height
        plan = [[x*(.125 + (t+2)*.851/124), y*(.04 + (104-prob)*.778/54)] for t, prob in points]
        require(len(points) == 13 and np.allclose([[p.x, p.y] for p in coords], plan, atol=.01, rtol=0),
                "Search curve differs from the 13 CSV readings by more than 0.01 pt")
        require(points[7:9] == [(70, 81), (80, 76)], "Threshold pair")
        return {"points_verified": len(coords), "threshold_pair_min_percent": points[7:9]}
    if key == "readings":
        labels("Growing network", "Current network", "Printed milestone", "Unresolved trace",
               "(36, 1)", "(108, 1)", "0.91–0.96", "0.03–0.05")
        intervals = {r["series"]: [float(r[k]) for k in ("i_low", "interpolated_i", "i_high")]
                     for r in rows(case / "out/reading_bounds.csv") if float(r["nominal_t"]) == 20}
        require(np.allclose(intervals["Growing network"], [.91171, .94054, .95964], atol=.00001)
                and np.allclose(intervals["Current network"], [.03365, .04034, .04869], atol=.00001),
                "EV trace reading at t=20")
        return {"t20_low_reading_high": intervals}
    if key == "shares":
        labels("Financial 15%", "Industrial 15%", "Display gap 1%", "Entertainment <1%", "Research <1%")
        plotted = {r["item"]: r["angle_degrees"] for r in rows(case / "out/plotted.csv")}
        data = rows(case / "input/data.csv")
        require(len(data) == 17 and len(plotted) == 18 and plotted["Displayed-label gap"] == "3.6",
                "Unexpected sector count / rounding gap")
        for r in data:
            value = r["published_label"]
            angle = "" if value == "<1%" else f"{int(value[:-1])*3.6:.1f}"
            require(plotted[r["industry"]] == angle, f"Incorrect angle for {r['industry']}")
        return {"published_labels": len(data), "gap_degrees": 3.6,
                "no_angle": [k for k, v in plotted.items() if not v]}
    if key == "surface":
        data = {(float(r["ambient_temperature_C"]), float(r["system_power_W"])): float(r["time_to_empty_min"])
                for r in rows(case.parent / "input/data.csv")}
        marks = [data[t, w] for t, w in [(-10, 1), (10, 1), (30, 1), (10, 1.84)]]
        require(len(data) == 40 and marks == [475, 505, 515, 280], "Battery grid / marks")
        labels("Ambient temperature (°C)", "Power (W)", "Runtime (min)", "1.00 W", "10 °C",
               *(f"≈{v:.0f}" for v in marks))
        return {"grid_points": len(data), "labels_min": marks}
    raise KeyError(key)


def generate_chart(root, key, stage):
    folder, args, pdf, png = CHARTS[key]
    case = root / "examples" / folder
    run(root, case, "draw.py", *args)
    with pymupdf.open(case / pdf) as doc:
        require(len(doc) == 1, f"{key}: expected one page")
        page = doc[0]
        words = page.get_text("words", clip=pymupdf.INFINITE_RECT())
        text = page.get_text(clip=pymupdf.INFINITE_RECT())
        paths, fonts = page.get_drawings(), page.get_fonts()
        require(words and not CJK.search(text) and not CAPTION.search(text) and "\ufffd" not in text,
                f"{key}: unexpected text")
        require(all(page.rect.contains(pymupdf.Rect(*w[:4])) for w in words), f"{key}: clipped words")
        require(paths and not page.get_image_info() and fonts and all(doc.extract_font(f[0])[3] for f in fonts),
                f"{key}: missing paths or font data, or embedded image")
        details = check_details(key, root, case, page, words, paths)
        page.get_pixmap(dpi=DPI, alpha=False).save(stage / f"{key}-pdf.png")
    if png:
        shutil.copyfile(case / png, stage / f"{key}-png.png")
    extras = {p.name: digest(p) for p in (case / "out").glob("*") if p.suffix in (".md", ".csv", ".json")}
    return {"script": f"examples/{folder}/draw.py", "args": args, "pdf": pdf, "png": png,
            "vector_paths": len(paths), "words": len(words), "fonts_embedded": True, "raster_images": 0,
            "text": text.strip().splitlines(), "checks": details, "auxiliary_sha256": extras}


def compare_png(a, b):
    with Image.open(a) as original, Image.open(b) as current:
        first, second = [np.asarray(im.convert("RGBA")) for im in (original, current)]
    shape_matches = first.shape == second.shape
    changed = int(np.count_nonzero(np.any(first != second, axis=2))) if shape_matches else None
    return {"baseline_px": list(first.shape[1::-1]), "candidate_px": list(second.shape[1::-1]),
            "baseline_rgba_sha256": sha256(first.tobytes()).hexdigest(),
            "candidate_rgba_sha256": sha256(second.tobytes()).hexdigest(),
            "changed_pixels": changed}


def make_contact_sheet(stage, out, differences):
    title_font = ImageFont.load_default(size=21)
    label_font = ImageFont.load_default(size=17)
    sheet = Image.new("RGB", (1480, 6 * 346 + 64), "#edf2f6")
    pen = ImageDraw.Draw(sheet)
    headings = ["01   Port maturity / printed ticks", "02   Inertia and silhouette",
                "03   Search success / 80% threshold", "04   EV adoption / reading bounds",
                "05   Industry shares / upper bounds", "06   Battery runtime / measured grid"]
    for col, heading in enumerate(["BASELINE", "CANDIDATE"]):
        pen.text((24 + 738*col, 16), heading, font=title_font, fill="#123c58")
    for row, (key, title) in enumerate(zip(CHARTS, headings)):
        y = 56 + 346*row
        for col, label in enumerate(VERSIONS):
            x = 12 + 738*col
            pen.rectangle((x, y, x+718, y+334), fill="white")
            pen.text((x+13, y+9), title, font=label_font, fill="#243847")
            changed = differences[f"{key}-pdf"]["changed_pixels"]
            if col:
                note = f"{changed:,} changed pixels" if changed is not None else "Size changed"
                pen.text((x+704, y+9), note, font=label_font, anchor="ra",
                         fill="#136358" if changed == 0 else "#aa312d")
            with Image.open(stage / label / f"{key}-pdf.png") as im:
                im.thumbnail((694, 291), Image.Resampling.LANCZOS)
                sheet.paste(im, (x+(718-im.width)//2, y+33+(291-im.height)//2))
    sheet.save(out / "comparison.png")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in (*VERSIONS, "output"):
        cli.add_argument(arg, type=lambda x: Path(x).resolve())
    args = cli.parse_args()
    out = args.output
    require(args.baseline != args.candidate, "Pass two distinct skill directories")
    for source in (args.baseline, args.candidate):
        require((source / "SKILL.md").is_file(), f"Missing SKILL.md in {source}")
        require(out != source and source not in out.parents and out not in source.parents,
                "Output must be independent of both skill directories")
    out.mkdir(parents=True, exist_ok=True)
    versions = {k: version(k) for k in ("matplotlib", "numpy", "Pillow", "PyMuPDF", "python-pptx")}
    report = {"python": sys.version.split()[0], "packages": versions, "pdf_render_dpi": DPI,
              "pptx_check": "Slide XML, editable labels, arrow direction and binding indices. No slide rendering.",
              "pdf_check": "Selectable text, expected labels, no CJK or inline captions, word boxes, embedded fonts, "
                           "no raster images. No OCR or automatic judgment of overall legibility."}
    with TemporaryDirectory(dir=out, prefix="samples-") as tmp:
        stage = Path(tmp)
        for label, source in zip(VERSIONS, (args.baseline, args.candidate)):
            where = stage / label
            root = where / "skill"
            inventory = prepare(source, root)
            flows = {k: generate_flow(root, k, where) for k in FLOWS}
            charts = {}
            for key in CHARTS:
                print(label, key, flush=True)
                charts[key] = generate_chart(root, key, where)
            run(root, root, "scripts/check_figure_language.py",
                *(root / "examples" / d / pdf for d, _, pdf, _ in CHARTS.values()))
            report[label] = {"input_sha256": inventory, "pptx": flows,
                             "charts": charts, "bundled_language_check": True}
        a, b = [report[v] for v in VERSIONS]
        report["same_inputs"] = a["input_sha256"] == b["input_sha256"]
        report["same_slides"] = a["pptx"] == b["pptx"]
        report["same_chart_checks"] = a["charts"] == b["charts"]
        names = [k + "-pdf" for k in CHARTS] + [k + "-png" for k, t in CHARTS.items() if t[-1]]
        diffs = {n: compare_png(*(stage / v / f"{n}.png" for v in VERSIONS)) for n in names}
        report["pixel_comparisons"] = diffs
        report["pass"] = (report["same_slides"] and report["same_chart_checks"] and
                          all(item["changed_pixels"] == 0 for item in diffs.values()))
        make_contact_sheet(stage, out, diffs)
        for v in VERSIONS:
            (out / v).mkdir(exist_ok=True)
            for key in FLOWS:
                shutil.copyfile(stage / v / f"{key}.pptx", out / v / f"{key}.pptx")
        (out / "summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")
    print("PASS" if report["pass"] else "FAIL", "—", len(CHARTS), "PDF pairs,", len(names)-len(CHARTS),
          "direct PNG pairs,", len(FLOWS), "native PPTX pairs")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
