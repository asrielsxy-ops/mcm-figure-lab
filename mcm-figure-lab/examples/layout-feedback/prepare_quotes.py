"""Recreate the identical Q1 and Q2 inputs from COMAP's original 2022 C ZIP."""
import argparse
import csv
from datetime import datetime
from hashlib import sha256
from io import BytesIO, StringIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent


def daily_quotes(archive, member, value_column):
    text = archive.read(member).decode("utf-8")
    return {
        datetime.strptime(row["Date"], "%m/%d/%y").date().isoformat(): row[value_column]
        for row in csv.DictReader(StringIO(text))
    }


def reconstruct(package, output_dir):
    source = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    record = source["comap_2022_c_quote_zip"]
    raw_zip = package.read_bytes()
    if sha256(raw_zip).hexdigest() != record["archive_sha256"]:
        raise ValueError("The ZIP has a different SHA-256. Use the original Problem Data download at " + record["landing_page"])
    with ZipFile(BytesIO(raw_zip)) as archive:
        gold = daily_quotes(archive, "LBMA-GOLD.csv", "USD (PM)")
        bitcoin = daily_quotes(archive, "BCHAIN-MKPRU.csv", "Value")

    stream = StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\r\n")
    writer.writerow(["date", "gold_usd_per_troy_oz_pm", "bitcoin_usd_per_btc"])
    for day in sorted(gold.keys() | bitcoin.keys()):
        writer.writerow([day, gold.get(day, ""), bitcoin.get(day, "")])
    data = stream.getvalue().encode("utf-8")
    digest = sha256(data).hexdigest()
    if digest != record["joined_csv_sha256"]:
        raise ValueError(f"Reconstructed CSV has a different SHA-256: {digest}")
    for case in ("Q1", "Q2"):
        directory = output_dir / case
        directory.mkdir(parents=True, exist_ok=True)
        dest = directory / "data.csv"
        with NamedTemporaryFile(dir=directory, delete=False) as tmp:
            staged = Path(tmp.name)
            try:
                tmp.write(data)
            except OSError:
                tmp.close()
                staged.unlink(missing_ok=True)
                raise
        try:
            staged.replace(dest)
        finally:
            staged.unlink(missing_ok=True)
        print(f"{digest}  {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("official_zip", type=Path)
    parser.add_argument("--output-dir", type=Path, default=HERE, help="Parent directory of Q1/ and Q2/")
    args = parser.parse_args()
    reconstruct(args.official_zip, args.output_dir)
