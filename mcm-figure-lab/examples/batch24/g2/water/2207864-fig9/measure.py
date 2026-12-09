"""Optional: with original.png beside this file, digitize the 755 × 328 source graphic."""
import csv
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent


def main():
    with Image.open(ROOT / "original.png") as img:
        pixels = np.asarray(img.convert("RGB"), dtype=float)
    if pixels.shape[:2] != (328, 755):
        raise ValueError("Expected the native 755 by 328 image extracted from PDF xref 83.")
    with (ROOT / "gage_trace.csv").open("w", newline="", encoding="utf-8") as dest:
        output = csv.writer(dest)
        output.writerow(["hours_since_2022_02_12_0000", "gage_height_ft_digitized"])
        for column in range(181, 728):
            red, green, _ = pixels[39:256, column].T
            candidate = (red > green + 20) & (green < 155)
            if column in (389, 390):
                candidate &= green < 85  # suppress the paler vertical cursor
            weights = candidate * np.maximum(0, 150 - green)
            if weights.sum():
                center = 39.5 + np.average(np.arange(len(green)), weights=weights)
                hours = (column - 181) * 24 / 83.17
                feet = 40 + (271.88 - center) * 12 / (271.88 - 25.82)
                output.writerow([round(hours, 3), round(feet, 2)])


if __name__ == "__main__":
    main()
