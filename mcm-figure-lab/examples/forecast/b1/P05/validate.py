"""Check the finished vector PDFs at the pixel dimensions of the paper figure."""
import json
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image
from scipy.ndimage import distance_transform_edt


ROOT = Path(__file__).resolve().parent


def bbox(a, area):
    x1, y1, x2, y2 = area
    crop = a[y1:y2, x1:x2]
    y, x = np.nonzero(np.max(crop, axis=2) < 140)
    return [int(x.min() + x1), int(y.min() + y1), int(x.max() + x1), int(y.max() + y1)]


def inspect(path, width, height):
    with pymupdf.open(path) as pdf:
        page = pdf[0]
        assert len(pdf) == 1 and not page.get_images()
        matrix = pymupdf.Matrix(width / page.rect.width, height / page.rect.height)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, 3)
        assert a.shape == (height, width, 3)
        fonts = [row[3] for row in page.get_fonts()]
        assert all(pdf.extract_font(row[0])[3] for row in page.get_fonts())
        return a, page.get_text(), fonts, len(page.get_drawings())


def main():
    original = np.asarray(Image.open(ROOT / "original.png").convert("RGB"))
    height, width = original.shape[:2]
    base, text, fonts, base_paths = inspect(ROOT / "redraw.pdf", width, height)
    trial, text2, fonts2, trial_paths = inspect(ROOT / "variant.pdf", width, height)
    assert text2 == text and fonts2 == fonts and trial_paths == base_paths + 3
    different = np.any(trial != base, axis=2)
    y, x = np.nonzero(different)
    changes = [int(x.min()), int(y.min()), int(x.max()), int(y.max())]
    assert changes[0] > 590 and changes[2] < 613
    boxes = {}
    for name, bounds in {
        "points": (755, 468, 819, 495),
        "prediction_legend": (240, 88, 318, 108),
        "vertical_axis": (110, 175, 137, 328),
        "x_tick_200": (878, 452, 923, 469),
    }.items():
        a, b = bbox(original, bounds), bbox(base, bounds)
        assert max(abs(x - y) for x, y in zip(a, b)) <= 3, (name, a, b)
        boxes[name] = {"source": a, "redraw": b}
    strokes = {}
    for name, color in (("Truth", (31, 119, 180)), ("Prediction", (255, 127, 14))):
        # Restrict to the data rectangle, excluding the upper-left series key.
        masks = []
        for img in (original, base):
            mask = np.max(np.abs(img.astype(int) - color), axis=2) < 15
            mask[65:117, 197:322] = False
            masks.append(mask[65:440, 239:1341])
        a, b = masks
        distances = {"source_to_redraw": float(np.quantile(distance_transform_edt(~b)[a], .99)),
                     "redraw_to_source": float(np.quantile(distance_transform_edt(~a)[b], .99))}
        assert max(distances.values()) <= 2
        strokes[name] = distances
    report = {"renderer": "PyMuPDF at source raster dimensions",
              "fonts_in_both": fonts, "source_font_evidence": "Raster glyph shape and dimensions",
              "same_source_text_role_boxes_px": boxes,
              "vector_path_counts": [base_paths, trial_paths],
              "embedded_raster_images_in_either_pdf": 0,
              "identical_text_in_both": True, "variant_change_bbox_px": changes,
              "fraction_source_pixels_within_20_rgb_per_channel":
                  float((np.abs(original.astype(int) - base.astype(int)).max(axis=2) <= 20).mean()),
              "data_stroke_p99_distance_px": strokes}
    (ROOT / "qa.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
