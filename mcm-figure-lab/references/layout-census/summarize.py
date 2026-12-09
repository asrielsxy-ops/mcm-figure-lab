"""Recount source figure observations in the adjacent census.csv (Python standard library)."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def count(rows, field):
    return dict(sorted(Counter(row[field] for row in rows).items()))


def summarize(rows):
    axes = [row for row in rows if row["kind"] == "quantitative"]
    peers = [row for row in axes if row["layout"] in {"side_by_side", "stacked", "grid", "mixed"}]
    return {
        "source_figures": len(rows),
        "kind_counts": count(rows, "kind"),
        "quantitative_2d_figures": len(axes),
        "frame_counts": count(axes, "frame"),
        "layout_counts": count(axes, "layout"),
        "peer_multipanel_figures": len(peers),
        "peer_layout_counts": count(peers, "layout"),
        "full_background_counts": count(axes, "background"),
        "local_fill_counts": count(axes, "local_fill"),
        "distinct_papers": len({row["source_id"].split("-fig")[0] for row in rows}),
    }


def main():
    with (ROOT / "census.csv").open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == len({row["source_id"] for row in rows})
    for row in rows:
        is_axes = row["kind"] == "quantitative"
        assert (row["frame"] != "na") == is_axes
        assert (row["background"] != "na") == is_axes
        assert (row["local_fill"] != "na") == is_axes
    result = {group: summarize([row for row in rows if row["cohort"] == group])
              for group in ("training", "review")}
    text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    (ROOT / "summary.json").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
