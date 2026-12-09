"""Audit this case against the private source's Figure 14 embedded PNG (xref 74)."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from PIL import Image
import pymupdf as pdf

from draw import HERE, SCENARIOS, SERIES, TITLE, read_yields


def column_top(pixels, x):
    """Walk from the baseline and tolerate antialiasing of horizontal gridlines."""
    matches = np.all(pixels[:, x] == pixels[500, x], axis=1)
    blank = np.convolve((~matches[35:535]).astype(int), np.ones(8, dtype=int), "valid")
    first_gap_end = int(np.where(blank == 8)[0][-1]) + 35 + 8
    return int(np.where(matches[first_gap_end:535])[0][0]) + first_gap_end


def audit(source, data):
    im = np.array(Image.open(source).convert("RGB"))
    result = np.array(Image.open(HERE / "preview.png").convert("RGB"))
    assert im.shape == result.shape == (590, 989, 3)
    x_samples = [150, 200, 300, 445, 500, 600, 735, 805, 900]
    values = read_yields(data)
    evidence = []
    with pdf.open(HERE / "chart.pdf") as doc:
        page = doc[0]
        paths = page.get_drawings()
        width_mm = page.rect.width * 25.4 / 72
        assert abs(width_mm - 160) < .01 and not page.get_image_info()
        legend_box = next(p["rect"] for p in paths if p["type"] == "fs" and p["fill"] == (1, 1, 1))
        point_per_px = page.rect.width / 989
        frame = np.array([70, 32, 980, 537]) * point_per_px
        for index, x in enumerate(x_samples):
            col = index % 3
            a, b, color = SERIES[col]
            scenario = SCENARIOS[index // 3][0]
            rgb = tuple(bytes.fromhex(color[1:]))
            assert list(im[500, x]) == list(result[500, x]) == list(rgb)
            original_y = column_top(im, x)
            current_y = column_top(result, x)
            expected = round((537 - original_y) * 300 / 485)
            assert expected == values[(scenario, a, b)]
            assert abs(current_y - original_y) <= 1
            bar = next(p["rect"] for p in paths
                       if p["fill"] and tuple(round(c * 255) for c in p["fill"]) == rgb
                       and p["rect"].x0 < x * point_per_px < p["rect"].x1
                       and abs(p["rect"].y1 - frame[3]) < .05)
            assert not bar.intersects(legend_box)
            height_value = bar.height / point_per_px * 300 / 485
            assert abs(height_value - expected) < .005
            evidence.append({"scenario": scenario, "coefficients": [str(a), str(b)],
                             "approx_yield": expected, "fill": color,
                             "source_top_px": original_y, "redraw_top_px": current_y})
        ticks = [p for p in paths if p["type"] == "s" and p["color"] and all(abs(c - 176/255) < .0001 for c in p["color"])]
        assert len(ticks) == 10
        edges = [p["rect"] for p in paths if p["type"] == "s" and p["color"] == (0,0,0)]
        required = [[70,32,70,537],[980,32,980,537],[70,32,980,32],[70,537,980,537]]
        for coords in required:
            assert any(np.max(np.abs(np.array(edge)-np.array(coords)*point_per_px)) < .03 for edge in edges)
        contents = page.get_text()
        assert contents.count(TITLE) == 1
        assert all(label in contents for _,label in SCENARIOS)
        assert "Chemical Usage Scenarios" in contents and "Organic Nitrogen Yield of Crops H(t)" in contents
        assert contents.count("rw, c") == contents.count("rc, w") == 3
        assert all((page.rect + (-.01,-.01,.01,.01)).contains(pdf.Rect(w[:4])) for w in page.get_text("words"))
        assert all(doc.extract_font(f[0])[3] for f in page.get_fonts())
    return {"source":"2025 E，2515324 队（F 奖），PDF 第 23 页，图 14，原嵌入图像 xref 74。",
            "data_basis":"9 个整数均为图面估读。单柱约 ±1 个产量单位，两根柱之差约 ±2。",
            "paper_original_title":"忠实版保留原稿已有的英文标题。",
            "native_comparison_dimensions_px":[989,590],
            "pdf_width_mm":round(width_mm,4), "png_source_sha256":sha256(source.read_bytes()).hexdigest(),
            "input_csv_sha256":sha256(data.read_bytes()).hexdigest(),
            "bars_checked":evidence,"max_top_deviation_px":max(abs(r["source_top_px"]-r["redraw_top_px"]) for r in evidence),
            "grid":{"horizontal":7,"vertical":3}, "verified_closed_frame":True,"legend_overlaps_bars":False,
            "raster_images_in_pdf":0,"fonts_embedded":True,"typesetting":"DejaVu Sans，数学字母采用同族斜体。"}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_png",type=Path)
    parser.add_argument("--data",type=Path,default=HERE.parent/"input/data.csv")
    args=parser.parse_args()
    report=audit(args.source_png, args.data)
    (HERE/"qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    print("Nine vector bars match source colors, heights and grouping.")
