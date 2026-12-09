"""Check selectable text in MCM paper figure PDFs for Chinese labels."""
import argparse
from pathlib import Path
import re

import pymupdf

CHINESE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f，。；：、（）【】《》]")


def check(path):
    issues = []
    with pymupdf.open(path) as document:
        for number, page in enumerate(document, 1):
            lines = page.get_text().splitlines()
            if not any(line.strip() for line in lines):
                issues.append(f"{path}, page {number}: no selectable text; inspect the rendered page")
            for line in lines:
                if CHINESE.search(line):
                    issues.append(f"{path}, page {number}: {line.strip()}")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs="+", type=Path)
    issues = [issue for path in parser.parse_args().pdf for issue in check(path)]
    for issue in issues:
        print(issue)
    raise SystemExit(1 if issues else 0)
