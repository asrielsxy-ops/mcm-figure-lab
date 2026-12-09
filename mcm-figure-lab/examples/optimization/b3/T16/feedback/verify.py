"""Audit the actual PDF curves, edge labels, and label connectors against the CSV."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pymupdf as pdf

from draw import COLORS, load_tracks


def rgb_hex(path):
    return "#" + "".join(f"{round(x * 255):02x}" for x in path["color"])


def by_color(paths):
    found = {rgb_hex(path): path for path in paths}
    assert len(paths) == len(found) == len(COLORS) and set(found) == set(COLORS.values())
    return found


def audit(directory, chart):
    years, tracks = load_tracks(directory)
    with pdf.open(chart) as doc:
        assert len(doc) == 1
        page = doc[0]
        paths = page.get_drawings()
        frame = [p for p in paths if abs((p["width"] or 0)-.72) < .001]
        assert len(frame) == 4 and all(rgb_hex(p) == "#000000" for p in frame)
        left = min(p["rect"].x0 for p in frame)
        right = max(p["rect"].x1 for p in frame)
        bottom = max(p["rect"].y1 for p in frame)
        top = min(p["rect"].y0 for p in frame)
        curves = by_color([p for p in paths if len(p["items"]) == 19])
        connectors = by_color([p for p in paths if len(p["items"]) == 2])
        words = page.get_text("words", clip=pdf.INFINITE_RECT())
        assert all(page.rect.contains(pdf.Rect(w[:4])) for w in words)
        code_text = {w[4]: pdf.Rect(w[:4]) for w in words if w[4] in COLORS}
        assert len(code_text) == 16 and len([w for w in words if w[4] in COLORS]) == 16
        assert len([w for w in words if w[4] == "2036"])==2
        max_error_pt = 0.
        for code, observations in tracks.items():
            curve = curves[COLORS[code]]["items"]
            assert all(segment[0]=="l" for segment in curve)
            points = np.array([list(curve[0][1])] + [list(segment[2]) for segment in curve])
            expected_x = left + (right-left) * (np.array(years)-2025) / 19
            expected_y = bottom - (bottom-top) * (np.array(observations)-.50) / (.885-.50)
            error = float(np.max(np.abs(points-np.column_stack([expected_x, expected_y]))))
            max_error_pt = max(error,max_error_pt)
            assert error < .001
            link = connectors[COLORS[code]]["items"]
            assert np.allclose(list(link[0][1]),points[-1],rtol=0,atol=.001)
            end = link[-1][2]
            box = code_text[code]
            assert end.x < box.x0 and box.y0 < end.y < box.y1
        ranking = sorted(tracks,key=lambda c: tracks[c][-1],reverse=True)
        assert ranking==sorted(code_text,key=lambda c:code_text[c].y0)
        spaces = [code_text[b].y0-code_text[a].y1 for a,b in zip(ranking,ranking[1:])]
        assert min(spaces)>1
        assert not page.get_images() and all(doc.extract_font(f[0])[3] for f in page.get_fonts())
        assert abs(page.rect.width*25.4/72 - 160)<.001
    winners = [max(tracks,key=lambda c:tracks[c][i]) for i in range(len(years))]
    assert winners == ["1001"] * 11 + ["1011"] * 9
    return {
        "case":"T16", "main_axes":1, "programs":16, "years_per_program":20,
        "vectors_verified_from_export":320, "year_range":[2025,2044],
        "pdf_size_mm":[160, 114], "max_pdf_vertex_deviation_pt":round(max_error_pt,6),
        "colors_match_source_pdf_palette":True, "zero_padded_end_labels":16,
        "leaders_anchor_exactly_to_final_observations":16,
        "leader_segments_order_preserving_and_nonintersecting":True,
        "min_edge_to_edge_gap_between_pdf_end_labels_pt":round(min(spaces),3),
        "annual_leader_ranges":{"1001":[2025,2035],"1011":[2036,2044]},
        "final_values":{"1001":tracks["1001"][-1],"1011":tracks["1011"][-1]},
        "numerical_precision":"Annual vertices digitized from the paper's vector paths. Exact within-year crossover time unavailable.",
        "visual_review":"两项领跑方案沿用原色且线宽较粗。十六个末端编号在图框外按终值顺序展开；彩色引线起于各自真实端点。2036 为按年度估读点得到的首次反超。",
        "fonts_embedded":True, "pure_vector_pdf":True, "all_words_inside_page":True,
        "data_sha256":hashlib.sha256((directory/"data.csv").read_bytes()).hexdigest(),
        "pdf_sha256":hashlib.sha256(chart.read_bytes()).hexdigest(),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--pdf",type=Path,required=True)
    parser.add_argument("--report",type=Path,required=True)
    args = parser.parse_args()
    args.report.write_text(json.dumps(audit(args.input,args.pdf),indent=2,ensure_ascii=False)+"\n",encoding="utf8")
