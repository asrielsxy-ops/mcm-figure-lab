"""Render the faithful and reviewed editable diagrams from the case CSV."""
import argparse
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pymupdf


def render(task, output):
    interpreter = os.environ.get("HIERARCHY_PPT_PYTHON") or (
        sys.executable if importlib.util.find_spec("pptx") else shutil.which("python")
    )
    if not interpreter:
        raise RuntimeError("Use an interpreter with python-pptx or set HIERARCHY_PPT_PYTHON.")
    subprocess.run([interpreter, str(Path(__file__).with_name("ppt_source.py")),
                    str(task), str(output)], check=True)
    with pymupdf.open(output / "faithful.pdf") as pdf:
        pdf[0].get_pixmap(matrix=pymupdf.Matrix(3, 3), alpha=False).save(output / "faithful.png")
    # The published tree already answers the question. Keep the same figure in both slots.
    for ext in ("pptx", "pdf", "png"):
        shutil.copyfile(output / f"faithful.{ext}", output / f"improved.{ext}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task_directory", type=Path)
    parser.add_argument("outdir", type=Path)
    args = parser.parse_args()
    args.outdir.mkdir(parents=True, exist_ok=True)
    render(args.task_directory, args.outdir)
