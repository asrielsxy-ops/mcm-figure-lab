"""Count one vote per verified radar figure. Run from any working directory."""
from collections import Counter
import csv
import json
from pathlib import Path


def summarize(rows):
    seen = set()
    counts = {name: Counter() for name in ("all_figures", "one_radar_panel", "multiple_radar_panels")}
    modes = ("none", "some", "all", "mixed")
    for row in rows:
        key = tuple(row[k] for k in ("year", "problem", "team", "figure"))
        mode = row["mode"]
        panels = int(row["panels"])
        if key in seen or mode not in modes or panels < 1:
            raise ValueError(f"Check figure key, labeling mode and panel count for {key}")
        seen.add(key)
        counts["all_figures"][mode] += 1
        scope = "one_radar_panel" if panels == 1 else "multiple_radar_panels"
        counts[scope][mode] += 1
    result = {}
    for scope, count in counts.items():
        n = sum(count.values())
        result[scope] = {"n": n, "counts": {m: count[m] for m in modes},
                         "weights": {m: round(count[m]/n, 4) if n else None for m in modes}}
    return result


if __name__ == "__main__":
    with (Path(__file__).with_name("figures.csv")).open(encoding="utf-8-sig", newline="") as file:
        print(json.dumps(summarize(csv.DictReader(file)), ensure_ascii=False, indent=2))
