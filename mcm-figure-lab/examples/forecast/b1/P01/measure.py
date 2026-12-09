"""Digitize the three displayed series from Wordle team 2318036, Figure 4.

Usage: python measure.py paper.pdf [--official-xlsx path/to/2023_MCM_Problem_C_Data.xlsx]
The optional official sheet independently checks the observed vertices.
"""
import argparse
import csv
from datetime import date, timedelta
from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parent


def read_series(paper):
    with pymupdf.open(paper) as document:
        page = document[9]
        paths = page.get_drawings()
        january, march = paths[6]["rect"].x0, paths[69]["rect"].x0
        zero, high = paths[84]["rect"].y0, paths[134]["rect"].y0
        page.get_pixmap(matrix=pymupdf.Matrix(3, 3), clip=pymupdf.Rect(118, 445, 478, 648),
                        alpha=False).save(ROOT / "original.png")
        rows = []
        for index, name in [(159, "observed"), (160, "model_fit"), (161, "forecast")]:
            segments = paths[index]["items"]
            assert all(segment[0] == "l" for segment in segments)
            for point in [segments[0][1], *(segment[2] for segment in segments)]:
                days = round(424 * (point.x - january) / (march - january))
                count = round(350000 * (zero - point.y) / (zero - high))
                day = date(2022, 1, 1) + timedelta(days=days)
                rows.append((name, day.isoformat(), count))
    return rows


def check_observations(rows, official):
    from openpyxl import load_workbook
    workbook = load_workbook(official, read_only=True, data_only=True)
    observations = {row[1].date().isoformat(): int(row[4]) for row in workbook.active.values
                    if hasattr(row[1], "date")}
    workbook.close()
    differences = [abs(count - observations[day]) for name, day, count in rows if name == "observed"]
    assert len(differences) == 342 and max(differences) <= 7
    print(f"{len(differences)} observed vertices checked. Largest absolute difference: {max(differences)} reports.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("--official-xlsx", type=Path)
    args = parser.parse_args()
    values = read_series(args.paper)
    with (ROOT / "data.csv").open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["series", "date_on_plotted_axis", "reports_approx"])
        writer.writerows(values)
    if args.official_xlsx:
        check_observations(values, args.official_xlsx)
