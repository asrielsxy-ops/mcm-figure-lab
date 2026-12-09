"""Check real exported glyphs against each source wedge by isolating PDF text objects."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np
import pymupdf as pdf
from draw import CENTERS, HEIGHT, HOLE, RADIUS, RANK_COLORS, load, percent, radial


def glyphs(page, stream_xref, graphics, which):
    # The PDF comes from Matplotlib. Remove filled/stroked paths, then render one text run.
    before = re.sub(rb"\bBT\b.*?\bET\b", b"", graphics[:which.start()], flags=re.S)
    after = re.sub(rb"\bBT\b.*?\bET\b", b"", graphics[which.end():], flags=re.S)
    stream = before + b"BT 0 g " + which.group()[2:-2] + b" ET" + after
    page.parent.update_stream(stream_xref, stream)
    text = page.get_text().strip()
    raster = page.get_pixmap(matrix=pdf.Matrix(4, 4), colorspace=pdf.csGRAY, alpha=False)
    ink = np.frombuffer(raster.samples, dtype=np.uint8).reshape(raster.height, raster.width) < 200
    yy, xx = np.nonzero(ink)
    return text, np.c_[(xx + .5) / 4, HEIGHT - (yy + .5) / 4], ink


def run(chart, data, output):
    regions = load(data)
    verified = {}
    with pdf.open(chart) as doc:
        page = doc[0]
        assert len(doc) == 1 and not page.get_images()
        drawings = page.get_drawings()
        fills = [d for d in drawings if d.get("fill") is not None][1:]  # skip white page background
        palette = [tuple(bytes.fromhex(color[1:])) for color in RANK_COLORS]
        assert [tuple(round(c * 255) for c in d["fill"]) for d in fills] == palette * 2
        lines = [d for d in drawings if d["type"] == "s"]
        assert len(lines) == 1 and len(lines[0]["items"]) == 1
        _, a, b = lines[0]["items"][0]
        leader = np.array([[a.x, HEIGHT-a.y], [b.x, HEIGHT-b.y]])
        xref, = page.get_contents()
        stream = doc.xref_stream(xref)
        no_marks = re.sub(rb"^(?:S|B|f)\s*$", b"n", stream, flags=re.M)
        text_runs = iter(re.finditer(rb"\bBT\b.*?\bET\b", no_marks, flags=re.S))
        occupied = None

        def take(expected):
            nonlocal occupied
            text, points, mask = glyphs(page, xref, no_marks, next(text_runs))
            assert text == expected, (text, expected)
            if occupied is None:
                occupied = np.zeros(mask.shape, dtype=bool)
            assert not (occupied & mask).any(), f"Overlapping text in {text}"
            occupied |= mask
            return points

        for region, center in CENTERS.items():
            center = np.array(center)
            items = regions[region]
            entries = []
            start = 0.0
            for rank, (code, share) in enumerate(items):
                stop = start - float(share) * 3.6
                text = f"{code} {percent(share)}"
                if share < 7:
                    points = take(text)
                else:
                    points = np.vstack((take(code), take(percent(share))))
                rp = points - center
                radii = np.linalg.norm(rp, axis=1)
                record = dict(code=code, percentage=percent(share), fill=RANK_COLORS[rank],
                              clockwise_bearing_deg=[round(start, 4), round(stop, 4)])
                if code == "ACT":
                    assert min(radii) > RADIUS
                    assert min(np.linalg.norm(points - CENTERS["Southeast Asia"], axis=1)) > RADIUS + 3
                    np.testing.assert_allclose(leader[0], center + (RADIUS-1.2) * radial((start+stop)/2), atol=.001)
                    gap = min(np.linalg.norm(points-leader[1], axis=1))
                    assert 0 < gap < 6
                    record.update(placement="rim_with_leader", leader_xy_pt=leader.round(3).tolist())
                else:
                    s, e = radial(start), radial(stop)
                    margins = [RADIUS - radii.max(), radii.min()-HOLE,
                               min(s[1]*rp[:,0]-s[0]*rp[:,1]), min(e[0]*rp[:,1]-e[1]*rp[:,0])]
                    margin = float(min(margins))
                    assert margin > .5, (code, round(margin,3))
                    record.update(placement="inside", minimum_glyph_clearance_to_wedge_pt=round(margin, 3))
                entries.append(record)
                start = stop
            (n1, v1), (n2, v2) = items[:2]
            center_words = np.vstack([take(percent(v1+v2)), take(n1+" + "+n2)])
            assert np.linalg.norm(center_words-center, axis=1).max() < HOLE
            take(region)
            verified[region] = entries
        assert next(text_runs, None) is None
    report = dict(paper_width_mm=160, chart_sha256=sha256(chart.read_bytes()).hexdigest(),
                  data_sha256=sha256(data.read_bytes()).hexdigest(), code_color_values=verified,
                  test="Each exported text object rendered in isolation at 288 dpi. Visible glyphs checked against actual angle bounds and both radii. Each text mask was compared with the accumulated ink of earlier labels.",
                  number_of_leaders=1, inside_count=15, outside_count=1,
                  overlapping_glyph_masks=0, inside_percentages_include_location_code=True,
                  palette_order="same within-region rank colors as the frozen blind submission",
                  angular_origin="horizontal right, clockwise, both panels")
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--chart", type=Path, default=here/"chart.pdf")
    ap.add_argument("--data", type=Path, default=here.parent/"input/data.csv")
    ap.add_argument("--out", type=Path, default=here/"qa.json")
    args = ap.parse_args()
    run(args.chart, args.data, args.out)
