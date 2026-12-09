"""Measure plotted mark centres in Figure 8 of team 2332142's archived paper."""
import argparse
import csv
import hashlib
from pathlib import Path

import pymupdf

PAPER_SHA = "07991688a6e75c7f2292a416ebb94881bb5bb437cf4b007eb7a90d49b9401ab7"
CLIP = (309, 569, 509, 732)
AXES = (331.4100952, 581.6895752, 500.6357422, 711.6309814)
HERE = Path(__file__).resolve().parent


def measure(pdf, destination):
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != PAPER_SHA:
        raise ValueError("The PDF does not match the archived edition for team 2332142.")
    left, top, right, bottom = AXES
    with pymupdf.open(pdf) as document:
        paths = document[12].get_drawings()
    with destination.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("mark", "fitted_price_approx", "residual_approx"))
        count = 0
        for drawing in paths:
            fill = drawing.get("fill")
            if not fill or not pymupdf.Rect(CLIP).contains(drawing["rect"]):
                continue
            # Each marker consists of a filled disc (4 curves) and an edge (8 curves).
            if len(drawing["items"]) != 4 or max(abs(a-b) for a,b in zip(fill,(0, .651, .427))) > .0001:
                continue
            count += 1
            bbox = drawing["rect"]
            x, y = (bbox.tl + bbox.br) / 2
            fitted = (x-left) / (right-left) * 350000
            residual = (bottom-y) / (bottom-top) * 200000 - 80000
            writer.writerow((count, f"{fitted:.1f}", f"{residual:.1f}"))
        if count != 128:
            raise ValueError(f"Expected 128 plotted discs; read {count}.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf", type=Path)
    cli.add_argument("--output", type=Path, default=HERE / "data.csv")
    args = cli.parse_args()
    measure(args.pdf, args.output)
