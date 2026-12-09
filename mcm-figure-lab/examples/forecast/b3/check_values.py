"""Verify the reading tasks using only the four public plotting tables."""
import csv
import json
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def table(sample):
    with (ROOT / sample / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def light_forecast():
    rows = table("P11")
    assert [int(r["year"]) for r in rows] == list(range(2013, 2074))
    boundary, = [int(r["year"]) for r in rows if r["period"] == "boundary"]
    assert boundary == 2023
    assert all(r["period"] == ("historical" if int(r["year"]) < boundary else "forecast")
               for r in rows if r["period"] != "boundary")
    forecast = [r for r in rows if r["period"] == "forecast"]
    left = [float(r["point2_left_axis_approx"]) for r in forecast]
    right = [float(r["point28_right_axis_approx"]) for r in forecast]
    assert len(forecast) == 50 and len(left) == len(right)
    assert 3.22 < left[-1] < 3.25 and 91 < right[-1] < 92
    assert max(left[-10:])-min(left[-10:]) < .02 and max(right[-10:])-min(right[-10:]) > 6
    return {"boundary_year": boundary, "forecast_years": [2024, 2073],
            "years_per_series_including_history": len(rows),
            "end_values_approx": {"point2_left_axis": left[-1], "point28_right_axis": right[-1]}}


def boat_residuals():
    rows = table("P12")
    assert [int(r["mark"]) for r in rows] == list(range(1, 129))
    points = [(float(r["fitted_price_approx"]), float(r["residual_approx"])) for r in rows]
    high = max(points, key=lambda p: p[1])
    low = min(points, key=lambda p: p[1])
    assert high == (196657.5, 107018.6) and low == (247223.8, -71089.8)
    assert high == max(points, key=lambda p: abs(p[1]))
    return {"plotted_marks_including_overlaps": len(points), "training_fraction": .75,
            "holdout_fraction": .25, "max_positive_pair_approx": high, "most_negative_pair_approx": low}


def wordle_shares():
    rows = table("P13")
    assert [r["legend"] for r in rows] == ["1 try", "2 tries", "3 tries", "4 tries", "5 tries", "6 tries", "X"]
    values = [Decimal(r["expected_percent"]) for r in rows]
    assert values == list(map(Decimal, ["1.0041","1.3331","11.9922","20.8153","34.4803","23.8940","5.7858"]))
    total = sum(values)
    assert total == Decimal("99.3048") and max(values) == values[4]
    return {"printed_percent_sum": str(total), "largest_category": "5 tries",
            "largest_printed_percent": str(values[4]), "largest_sector_degrees": round(float(values[4]/total*360),3),
            "last_category": "unsolved after six attempts"}


def season_validation():
    rows = table("P14")
    assert [int(r["season"]) for r in rows] == list(range(1, 35))
    pairs = {int(r["season"]): (float(r["judges_consistency_approx"]), float(r["fans_consistency_approx"])) for r in rows}
    assert all(0 <= rate <= 1 for pair in pairs.values() for rate in pair)
    gaps = {s: abs(j-f) for s,(j,f) in pairs.items()}
    assert [s for s,gap in gaps.items() if gap == max(gaps.values())] == [22]
    assert pairs[22] == (.42857, .14286)
    return {"heldout_seasons": len(rows), "largest_gap_season": 22, "season_22_rates_approx": pairs[22],
            "gap_percentage_points_approx": round(100*gaps[22], 3)}


def check():
    return {"P11": light_forecast(), "P12": boat_residuals(), "P13": wordle_shares(), "P14": season_validation()}


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
