"""Locate numbered figure captions in the text layer of archived contest papers."""
import argparse
import csv
import hashlib
from pathlib import Path
import re

import pymupdf


CAPTION = re.compile(r"\bFig(?:ure|\.)\s*(\d{1,3})\s*[:.：–]\s*", re.IGNORECASE)


def caption_lines(page):
    # Splitting at each marker also handles two side-by-side captions on one line.
    for line in page.get_text("text", sort=True).splitlines():
        text = line.strip()
        if not CAPTION.match(text):
            continue
        matches = list(CAPTION.finditer(text))
        for i, marker in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            words = text[marker.end():end].strip()
            if words:
                yield int(marker.group(1)), words


def write_csv(file, headers, rows):
    with file.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def index(archive, year, problem, destination):
    with archive.open(encoding="utf-8-sig", newline="") as f:
        papers = [r for r in csv.DictReader(f)
                  if (year is None or r["year"] == year) and
                  (problem is None or r["problem"] == problem)]
    if not papers:
        raise ValueError("No papers match this year and problem.")
    figures, summaries = [], []
    for r in papers:
        base = {key: r[key] for key in ("year", "problem", "team", "award")}
        item = {**base, "pages": "", "pages_with_little_text": "", "candidate_count": 0}
        summaries.append(item)
        if not r["local_path"]:
            item["status"] = "no_local_pdf"
            continue
        file = archive.parent / r["local_path"]
        try:
            with file.open("rb") as source:
                actual = hashlib.file_digest(source, "sha256").hexdigest()
            if actual != r["sha256"]:
                item["status"] = "hash_mismatch"
                continue
            found = []
            with pymupdf.open(file) as doc:
                item["pages"] = len(doc)
                sparse = []
                for page in doc:
                    if len(page.get_text().strip()) < 90:
                        sparse.append(str(page.number + 1))
                    for number, words in caption_lines(page):
                        found.append({**base, "pdf_page": page.number + 1, "figure": number,
                                      "caption_first_line": words, "status": "candidate"})
                item["pages_with_little_text"] = " ".join(sparse)
            figures.extend(found)
            item["candidate_count"] = len(found)
            item["status"] = "needs_visual_check" if found else "no_caption_candidates"
        except (OSError, ValueError, RuntimeError) as exc:
            item["status"] = "read_error: " + type(exc).__name__
    destination.mkdir(parents=True, exist_ok=True)
    write_csv(destination / "candidate_figures.csv",
              ["year","problem","team","award","pdf_page","figure","caption_first_line","status"], figures)
    write_csv(destination / "paper_coverage.csv",
              ["year","problem","team","award","pages","pages_with_little_text","candidate_count","status"], summaries)
    return len(papers), len(figures)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--archive", required=True, type=Path, help="Path to archive_manifest.csv")
    ap.add_argument("--year")
    ap.add_argument("--problem", type=str.upper)
    ap.add_argument("--output-dir", required=True, type=Path, help="Directory for private caption candidates")
    args = ap.parse_args()
    papers, count = index(args.archive, args.year, args.problem, args.output_dir)
    print(f"{papers} paper records, {count} candidate caption rows; visual verification pending.")
