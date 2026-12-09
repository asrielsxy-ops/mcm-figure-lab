"""Digitize Figure 15 from the archived 2023 ICM E paper, team 2312411.

Pass the paper path as the only argument. The published image has no underlying
data table. Calibration is performed separately for the two vertical axes.
"""
import argparse
import csv
import hashlib
import io
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
SHA = "1c9bb83f3ed7e8b39359dac19113abbe51dc753c82ef599ab95e85a5902ab767"
YEARS = np.arange(2013, 2074)
# Manually read centres for 2013–26. In 2013 the red vertex is partly
# covered by the original heading; its height is extrapolated a few pixels
# along the visible descending segment. The historical symbols obscure the
# centre lines. The red (left-axis) series bears pale downward symbols,
# and the orange (right-axis) series has darker upward symbols.
EARLY_RED = [53, 98, 125, 125, 266, 288, 288, 288, 288, 274, 261, 251, 242, 235]
EARLY_ORANGE = [274, 273, 267, 265, 261, 255, 255, 254, 254, 249, 262, 249, 236, 255]
# Rough picks constrain ambiguous crossings before robust regression against
# chromatic line interiors. These are not the final numeric data.
LATE_ORANGE = [230,228,216,211,218,200,228,229,195,207,206,195,189,177,194,
               184,182,179,155,167,173,139,156,155,136,154,124,141,142,136,
               141,126,107,116,107,101,119,93,95,88,73,58,94,95,92,52,79]


def weighted_centres(score, x, guide, radius):
    y = np.arange(score.shape[0])[:, None]
    weights = np.maximum(score[:, x] - 15, 0) ** 1.7
    weights[np.abs(y - guide) > radius] = 0
    totals = weights.sum(axis=0)
    valid = totals > 0
    centres = (weights[:, valid] * y).sum(axis=0) / totals[valid]
    return x[valid], centres


def digitize(img):
    r, g, b = np.asarray(img, dtype=float).transpose(2, 0, 1)
    red = np.minimum(r-g, np.maximum(r-g - 1.8*(g-b), 0))
    orange = np.minimum(0.9*(r-b), 1.5*(g-b))
    x = np.arange(353, 973)
    guess_nodes = 164 + 13.46*np.arange(14, 61)
    initial = np.interp(x, guess_nodes, LATE_ORANGE)
    ox, oy = weighted_centres(orange, x, initial, 7)

    def orange_residual(parameters):
        nodes = parameters[0] + np.arange(47)*parameters[1]
        return np.interp(ox, nodes, parameters[2:]) - oy

    orange_fit = least_squares(orange_residual, np.r_[352.5,13.46,LATE_ORANGE],
                               loss="soft_l1", f_scale=0.65)
    nodes = orange_fit.x[0] + np.arange(47)*orange_fit.x[1]
    # Saturation is a visual search guide only. The reconstructed red curve is
    # made from empirical annual ordinates fitted to raster centres.
    initial_red = 183 + 46*np.exp(-(x-353)/99)
    rx, ry = weighted_centres(red, x, initial_red, 8)
    raw = np.interp(nodes, rx, ry)

    def red_residual(ordinates):
        return np.r_[np.interp(rx, nodes, ordinates)-ry, 1.2*np.diff(ordinates, n=2)]

    red_fit = least_squares(red_residual, raw, loss="soft_l1", f_scale=0.5)
    return np.r_[EARLY_RED,red_fit.x], np.r_[EARLY_ORANGE,orange_fit.x[2:]]


def main(paper):
    if hashlib.sha256(paper.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the archived 25-page team 2312411 PDF.")
    with pymupdf.open(paper) as doc:
        assert 239 in {im[0] for im in doc[19].get_images()}
        img = Image.open(io.BytesIO(doc.extract_image(239)["image"])).convert("RGB")
    assert img.size == (1099, 386)
    img.save(HERE/"original.png")
    y2, y28 = digitize(img)
    with (HERE/"data.csv").open("w", newline="", encoding="utf-8") as handle:
        w = csv.writer(handle)
        w.writerow(["year","period","point2_left_axis_approx","point28_right_axis_approx"])
        for year, left, right in zip(YEARS, y2, y28):
            # Left axis 0 and 8 ticks: y=288.0 and 27.7. Right axis:
            # 50 and 100 ticks: y=320.5 and 27.7, in native pixel coordinates.
            period = "historical" if year < 2023 else "boundary" if year == 2023 else "forecast"
            w.writerow([year, period, f"{(288-left)*8/260.3:.03f}",
                        f"{50+(320.5-right)*50/292.8:.02f}"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("paper", type=Path)
    main(p.parse_args().paper)
