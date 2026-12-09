"""Measure figure 12 of team 2416613 from its original 1539 × 500 RGB plot.

Usage: python digitize.py SOURCE_PAPER.pdf --output-dir .
Writes the original crop, a graph-read table and its independent checks.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image


BLUE = (31, 119, 180)
ORANGE = (255, 127, 14)
LEVEL_ROWS = (78, 194, 311, 428)
THIRDS = (3, 1, -1, -3)


def votes(mask, x):
    return np.array([mask[y - 2:y + 3, x - 2:x + 3].sum() for y in LEVEL_ROWS])


def measure(source, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(source) as doc:
        images = doc[19].get_images()
        assert any(row[:4] == (59, 62, 1539, 500) for row in images)
        mask = pymupdf.Pixmap(doc, 62)
        assert set(mask.samples) == {255}
        pix = pymupdf.Pixmap(doc, 59)
        pix.save(str(output_dir / "original.png"))
    image = np.asarray(Image.open(output_dir / "original.png").convert("RGB"))
    blue = np.all(image == BLUE, axis=2)
    orange = np.all(image == ORANGE, axis=2)
    rows = []
    for index in range(111):
        # Observed first and last marker centres, checked against the labelled x ticks.
        x = round(246.9 + index * (1330.9 - 246.9) / 110)
        orange_counts = votes(orange, x)
        blue_counts = votes(blue, x)
        orange_level = int(orange_counts.argmax())
        assert orange_counts.max() >= 15 and np.count_nonzero(orange_counts >= 15) == 1
        distinct = blue_counts.max() >= 8
        assert np.count_nonzero(blue_counts >= 8) <= 1
        # A different level would expose a blue circular marker. When orange
        # fully occludes blue, also verify the reconstructed line and R².
        blue_level = int(blue_counts.argmax()) if distinct else orange_level
        rows.append((1 + 3 * index, THIRDS[blue_level], THIRDS[orange_level],
                     "visible" if distinct else "covered_by_prediction"))
    with (output_dir / "data.csv").open("w", encoding="utf-8", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(("point", "truth_thirds", "prediction_thirds", "truth_marker_evidence"))
        writer.writerows(rows)
    truth = np.array([row[1] for row in rows]) / 3
    prediction = np.array([row[2] for row in rows]) / 3
    error = np.abs(truth - prediction)
    r_squared = 1 - np.sum(error ** 2) / np.sum((truth - truth.mean()) ** 2)
    largest = np.flatnonzero(np.isclose(error, error.max()))
    assert round(r_squared * 100, 2) == 61.51
    assert [rows[k][0] for k in largest] == [109]
    audit = {
        "crop_rgb_px": [1539, 500], "source_page_1_based": 20,
        "source_xref": 59, "fully_opaque_smask_xref": 62,
        "calibration_pixels": {"x0": 243.6, "x300": 1229.1,
                               "y_at_1": 78, "y_at_minus_1": 428,
                               "four_marker_rows_top_down": list(LEVEL_ROWS)},
        "marker_count_per_trace": len(rows), "point_first_last_step": [1, 331, 3],
        "k_levels_top_down": ["1", "1/3", "-1/3", "-1"],
        "visibly_distinct_blue_points": int(np.count_nonzero(truth != prediction)),
        "coincident_point_estimates": int(np.count_nonzero(truth == prediction)),
        "r_squared_from_digitized_traces": float(r_squared), "paper_r_squared_percent": 61.51,
        "largest_gap": {"point": 109, "truth": "1/3", "prediction": "-1", "absolute_gap": "4/3"},
        "prediction_horizon": "作者使用一场留出比赛进行验证。图中分数按三分分组，论文未给出该图每个位置提前多少分生成预测。",
        "evidence": "从公开图面按点心和离散取值读取。橙点覆盖蓝点的位置记录为重合推定，核对重绘线形和文中整体决定系数。两条面积填充各自到零轴，颜色叠加表示覆盖。",
    }
    (output_dir / "digitization.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    measure(args.paper, args.output_dir)
