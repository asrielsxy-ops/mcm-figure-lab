"""Recover a referenced embedded illustration from the user's matching paper PDF."""
import argparse
import hashlib
import io
import json
from pathlib import Path

import pymupdf
from PIL import Image


def extract(case_id, paper, destination):
    ledger = Path(__file__).resolve().parents[1] / "references" / "figures.jsonl"
    with ledger.open(encoding="utf-8") as stream:
        case = next((r for r in map(json.loads, stream) if r["id"] == case_id), None)
    if case is None or not (case.get("source_region") or "embedded_xref" in case):
        raise ValueError(f"No image reference recorded for {case_id}.")
    if hashlib.sha256(paper.read_bytes()).hexdigest() != case["reference_pdf_sha256"]:
        raise ValueError("The PDF differs from the archived edition. Check the paper URL in figures.jsonl.")
    with pymupdf.open(paper) as document:
        if case.get("source_region"):
            region=case["source_region"]
            page=document[case["pdf_page"]-1]
            scale=region["scale"]
            clip=pymupdf.Rect(region["clip"])
            if clip.is_empty or not page.rect.contains(clip) or not 0<scale<=20:
                raise ValueError("Invalid reference crop.")
            image=page.get_pixmap(matrix=pymupdf.Matrix(scale,scale),clip=clip,alpha=False)
            destination.parent.mkdir(parents=True,exist_ok=True)
            image.save(destination)
            return
        images = document[case["pdf_page"]-1].get_images(full=True)
        entry = next(row for row in images if row[0] == case["embedded_xref"])
        xref, mask = entry[:2]
        if mask:
            if case.get("mask_composite")=="pillow":
                rgb=Image.open(io.BytesIO(document.extract_image(xref)["image"])).convert("RGB")
                opacity=Image.open(io.BytesIO(document.extract_image(mask)["image"])).convert("L")
                output=Image.new("RGB",rgb.size,"white")
                output.paste(rgb,mask=opacity)
            else:
                pixels = pymupdf.Pixmap(document, xref)
                if pixels.alpha:
                    pixels = pymupdf.Pixmap(pixels, 0)
                rgba = pymupdf.Pixmap(pixels, pymupdf.Pixmap(document, mask))
                overlay = Image.open(io.BytesIO(rgba.tobytes("png")))
                output = Image.new("RGB", overlay.size, "white")
                output.paste(overlay, mask=overlay.getchannel("A"))
        else:
            binary = document.extract_image(xref)["image"]
            output = Image.open(io.BytesIO(binary)).convert("RGB")
    destination.parent.mkdir(parents=True,exist_ok=True)
    output.save(destination,format="PNG")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("case_id", help="Example: 2023-C-2318036-fig2")
    cli.add_argument("paper", type=Path, help="Matching local PDF")
    cli.add_argument("destination", type=Path, help="PNG destination")
    args = cli.parse_args()
    extract(args.case_id,args.paper,args.destination)
