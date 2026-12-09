"""Re-create the source release from a checkout using Python's standard library."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
PREFIX = "mcm-figure-lab"


def build(output):
    names = (ROOT / "release/project-files.txt").read_text(encoding="utf8").splitlines()
    if names != sorted(set(names)):
        raise ValueError("The file inventory must contain unique, sorted entries")
    for line in (ROOT / "release/runtime.sha256").read_text(encoding="utf8").splitlines():
        expected, relative = line.split("  ", 1)
        if hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Frozen skill file differs: {relative}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        archive = Path(tmp) / "release.zip"
        with ZipFile(archive, "w") as package:
            for name in names:
                relative = PurePosixPath(name)
                if relative.is_absolute() or ".." in relative.parts or "\\" in name:
                    raise ValueError(f"Invalid release path: {name}")
                source = ROOT / relative
                item = ZipInfo(f"{PREFIX}/{name}", (2026, 12, 9, 0, 0, 0))
                item.create_system = 3
                item.external_attr = 0o100644 << 16
                # Stored members reproduce byte-for-byte across zlib and zlib-ng builds.
                package.writestr(item, source.read_bytes(), compress_type=ZIP_STORED)
        with ZipFile(archive) as package:
            if package.testzip() is not None:
                raise ValueError("ZIP integrity check failed")
        os.replace(archive, output)
    print(f"{len(names)} files; SHA-256 {hashlib.sha256(output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    version = json.loads((ROOT / "release/version.json").read_text(encoding="utf8"))["version"]
    default = ROOT.parent / f"{PREFIX}-{version}-GitHub.zip"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", default=default, type=Path)
    build(parser.parse_args().output.resolve())
