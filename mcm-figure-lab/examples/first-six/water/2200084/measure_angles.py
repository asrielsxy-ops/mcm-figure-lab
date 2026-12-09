"""Measure clockwise ring boundaries in the embedded source image, independent of label totals."""
from pathlib import Path
import csv

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
# Centre of the circle, in zero-based image coordinates (x, y); y grows down.
CENTER = (609.7, 417.3)
# Angles safely inside each visible segment, clockwise from 12 o'clock.
# Inner order is AZ, CA, WY, NM, CO. Outer order within each state is
# residential, agricultural, industrial, following the printed leaders.
INNER = [15, 125, 248, 285, 325]
OUTER = [4, 20, 37.8, 56, 135, 211, 223.35, 248, 274.4,
         276, 285, 293.1, 297, 330, 359.45]


def median_colors(image, angles, radii):
    # Median across radii suppresses printed words and JPEG colour noise.
    radians = np.deg2rad(np.array(angles))[:, None]
    x = np.rint(CENTER[0] + np.sin(radians) * radii).astype(int)
    y = np.rint(CENTER[1] - np.cos(radians) * radii).astype(int)
    return np.median(image[y, x], axis=1)


def boundaries(image, samples, radii):
    palette = median_colors(image, samples, radii)
    result = [0.0]
    for i, (start, stop) in enumerate(zip(samples, samples[1:])):
        angles = np.linspace(start, stop, int((stop - start) / 0.015) + 1)
        measured = median_colors(image, angles, radii)
        left_distance = ((measured - palette[i]) ** 2).sum(axis=1)
        right_distance = ((measured - palette[i+1]) ** 2).sum(axis=1)
        # Change point minimizes total binary misclassification in sample order.
        right = (right_distance < left_distance).astype(int)
        errors = np.cumsum(right) + (1 - right)[::-1].cumsum()[::-1]
        best = np.flatnonzero(errors == errors.min())
        result.append(round(float(np.median(angles[best])), 3))
    return result + [360.0]


if __name__ == "__main__":
    image = np.asarray(Image.open(HERE / "original.png").convert("RGB"), dtype=float)
    inner = boundaries(image, INNER, np.arange(125, 195, 2))
    outer = boundaries(image, OUTER, np.arange(225, 297, 2))
    codes = ["AZ", "CA", "WY", "NM", "CO"]
    with (HERE / "angle_estimates.csv").open("w", newline="", encoding="ascii") as target:
        writer = csv.writer(target)
        writer.writerow(["state", "ring", "sector", "start_deg_clockwise", "end_deg_clockwise"])
        for i, code in enumerate(codes):
            writer.writerow([code, "inner", "all", inner[i], inner[i+1]])
            for j, sector in enumerate(["residential", "agricultural", "industrial"]):
                k = 3*i + j
                writer.writerow([code, "outer", sector, outer[k], outer[k+1]])
