"""Calibrate the two lines in Figure 12 against the original PDF vector ticks."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path

import pymupdf as pdf


CLIP = (315.0, 154.0, 540.0, 287.5)
SERIES = {"judges": "#2c7fb8", "fans": "#7fcdbb"}
PAPER_DIGEST = "ab837f28944fce38f7677fe833ed89360ff38da754e47f7f406273dfae31bf55"


def read_seasons(paper):
    if sha256(paper.read_bytes()).hexdigest() != PAPER_DIGEST:
        raise ValueError("Please provide the archived edition of paper 2627351.")
    with pdf.open(paper) as document:
        page = document[21]
        paths = [p for p in page.get_drawings() if pdf.Rect(CLIP).contains(p["rect"])]
        ticks = [p["rect"].x0 for p in paths if p["rect"].width < .01 and 1.84 < p["rect"].height < 1.86]
        grid = [p["rect"].y0 for p in paths if p["stroke_opacity"] and .29 < p["stroke_opacity"] < .31]
        ticks.sort()
        grid.sort(reverse=True)
        assert len(ticks) == len(grid) == 8
        per_season = (ticks[-1] - ticks[0]) / 35
        per_unit = (grid[0] - grid[-1]) / .7
        values = {}
        for column, color in SERIES.items():
            rgb = tuple(bytes.fromhex(color[1:]))
            line, = [p for p in paths if len(p["items"]) == 33 and tuple(round(255*c) for c in p["color"]) == rgb]
            vertices = [line["items"][0][1]] + [segment[2] for segment in line["items"]]
            by_season = {}
            for x, y in vertices:
                season = (x - ticks[0]) / per_season
                assert abs(round(season) - season) < .001
                by_season[round(season)] = round((grid[0] - y) / per_unit, 5) + 0.
            assert sorted(by_season) == list(range(1, 35))
            values[column] = by_season
    return [(s, values["judges"][s], values["fans"][s]) for s in range(1, 35)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = read_seasons(args.paper)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["season", "judges_consistency_approx", "fans_consistency_approx"])
        writer.writerows(rows)
