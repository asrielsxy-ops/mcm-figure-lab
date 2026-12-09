"""Check the meaning and scale of the five published forecast example tables."""
from collections import Counter, defaultdict
import csv
import json
from math import isclose
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def rows(sample):
    with (ROOT / sample / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check():
    history = rows("P01")
    counts = Counter(r["series"] for r in history)
    assert counts == {"observed": 342, "model_fit": 63, "forecast": 42}
    future = [r for r in history if r["series"] == "forecast"]
    assert future[0]["date_on_plotted_axis"] == "2023-01-01"
    assert (future[-1]["date_on_plotted_axis"], int(future[-1]["reports_approx"])) == ("2023-02-28", 19371)
    areas = defaultdict(float)
    bins = Counter()
    for r in rows("P02"):
        group = (r["variable"], r["conditioning"])
        width = float(r["right_approx"]) - float(r["left_approx"])
        density = float(r["density_approx"])
        assert width > 0 and density >= 0
        areas[group] += density * width
        bins[group] += 1
    assert len(areas) == 6 and set(bins.values()) == {50}
    assert all(isclose(v, 1, abs_tol=2e-6) for v in areas.values())
    medals = rows("P03")
    assert [r["noc"] for r in medals] == "USA CHN GBR AUS ITA FRA JPN NED GER".split()
    endpoints = [(113,142,37,53), (105,125,31,49), (52,75,13,24), (45,65,15,27),
                 (45,65,14,25), (43,63,10,20), (40,58,16,26), (31,47,11,20), (29,47,9,19)]
    for r, published in zip(medals, endpoints):
        assert tuple(int(r[k]) for k in ("total_p025","total_p975","gold_p025","gold_p975")) == published
    frequencies = {int(r["first_medal_countries"]): int(r["estimated_frequency"]) for r in rows("P04")}
    assert sorted(frequencies) == list(range(12)) and min(frequencies.values()) > 0
    assert max(frequencies, key=frequencies.get) == 3
    cumulative = 0
    for count in sorted(frequencies):
        cumulative += frequencies[count]
        if cumulative >= sum(frequencies.values()) / 2:
            median = count
            break
    assert median == 4
    tennis = rows("P05")
    assert [int(r["point"]) for r in tennis] == list(range(1, 332, 3))
    truth = [int(r["truth_thirds"]) / 3 for r in tennis]
    errors = [int(r["prediction_thirds"]) / 3 - t for r,t in zip(tennis,truth)]
    best = max(abs(e) for e in errors)
    maximum_at = [int(r["point"]) for r,e in zip(tennis,errors) if isclose(abs(e), best)]
    assert maximum_at == [109] and isclose(best, 4/3)
    mean = sum(truth) / len(truth)
    r2 = 1 - sum(e*e for e in errors) / sum((t-mean)**2 for t in truth)
    assert round(r2 * 100, 2) == 61.51
    return {"P01": {"visible_vertices": dict(counts), "paper_target_reports": 19367,
                    "last_visible_approx_reports": 19371},
            "P02": {"bin_count": sum(bins.values()), "max_absolute_area_error": max(abs(v-1) for v in areas.values())},
            "P03": {"published_endpoints": len(endpoints)*4},
            "P04": {"mode": 3, "median": median, "published_limits": [1,8]},
            "P05": {"paired_values": len(tennis), "R_squared": r2, "largest_difference_at_point": maximum_at[0]}}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
