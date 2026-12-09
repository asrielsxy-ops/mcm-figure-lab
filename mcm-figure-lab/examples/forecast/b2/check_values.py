"""Verify the scientific reading tasks from the five forecast tables in this batch."""
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def table(sample):
    with (ROOT / sample / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def reservoir():
    rows = table("P06")
    assert [int(r["simulation_day"]) for r in rows] == list(range(1, 366))
    assert len({float(r["demand_approx_m3"]) for r in rows}) == 1
    differences = [float(r["supply_approx_m3"]) - float(r["demand_approx_m3"]) for r in rows]
    contact = next(i for i, delta in enumerate(differences, 1) if delta <= 0)
    deficit = next(i for i, delta in enumerate(differences, 1) if delta < 0)
    assert (contact, deficit) == (59, 60)
    marked_days = [int(r["simulation_day"]) for r in rows if r["supplement_highlight_approx_m3"]]
    assert marked_days == list(range(59,80))
    return {"daily_values": len(rows), "first_contact_day": contact, "first_below_day": deficit,
            "highlighted_days": [marked_days[0], marked_days[-1]]}


def forest():
    rows = table("P07")
    trends = [r for r in rows if r["series"] == "average"]
    assert [int(r["year"]) for r in trends] == list(range(101))
    trend_end = float(trends[-1]["carbon_approx_Mg_per_ha"])
    model = {(int(r["year"]), r["position"]): float(r["carbon_approx_Mg_per_ha"])
             for r in rows if r["series"] == "model"}
    for year in range(5,101,5):
        assert model[year,"before_reset"] > model[year,"after_reset"]
    high, low = model[100,"before_reset"], model[100,"after_reset"]
    assert low < trend_end < high and 648 < trend_end < 652 and high > 674
    return {"cycles": 20, "end_of_year_100_average_approx": trend_end,
            "year_100_before_after_approx": [high, low], "paper_text_value": 649.74, "units": "Mg/ha"}


def boat_prices():
    rows = table("P08")
    printed = {"monohull": [169000,168500,220000,330000,359000,1480000,125000,249000,339000],
               "catamaran": [159000,335000,495000,875000,365000,575000,415000,200000,295000]}
    assert len(rows) == 18
    for hull, known in printed.items():
        panel = [r for r in rows if r["hull"] == hull]
        assert [int(r["plotted_index"]) for r in panel] == list(range(9))
        assert [int(r["listing_price_table5"]) for r in panel] == known
    greatest = max(rows, key=lambda r: abs(int(r["model_price_approx"]) - int(r["listing_price_table5"])))
    assert (greatest["hull"], greatest["plotted_index"]) == ("monohull", "5")
    observed = int(greatest["listing_price_table5"])
    model = int(greatest["model_price_approx"])
    assert 1.14e6 < model < 1.16e6
    return {"table_5_matched_bars": len(rows), "largest_discrepancy": {"hull": "monohull", "index": 5,
            "listing": observed, "model_approx": model, "model_minus_listing_approx": model - observed}}


def policy_scenarios():
    rows = {int(r["year"]): r for r in table("P09")}
    assert sorted(rows) == list(range(1970, 2101))
    absent = [year for year,r in rows.items() if not r["unchanged_approx_billion"]]
    assert 2075 in absent and 2077 not in absent
    def difference(year):
        r = rows[year]
        return float(r["reformed_approx_billion"]) - float(r["unchanged_approx_billion"])
    assert difference(2074) < 0 < difference(2077) < difference(2100)
    return {"author_reported_recovery_year": 2077, "missing_blue_readings": len(absent),
            "end_year": 2100, "readable_end_gap_approx_billion": round(difference(2100),2)}


def plant_community():
    rows = table("P10")
    data = {(r["metric"],r["drought_scenario"],int(r["simulation_year"])): float(r["approx_kg"]) for r in rows}
    assert set(data) == {(m,s,y) for m in ("total","individual") for s in ("normal","severe") for y in range(20,61)}
    reversals = [y for y in range(20,61) if data["total","severe",y] > data["total","normal",y]]
    assert reversals == [55]
    assert data["individual","severe",55] < data["individual","normal",55]
    return {"years_per_series": 41, "total_weight_reversal_years": reversals, "year_55_approx_kg":
            {m: {s: data[m,s,55] for s in ("normal","severe")} for m in ("total","individual")}}


def check():
    return {"P06": reservoir(), "P07": forest(), "P08": boat_prices(),
            "P09": policy_scenarios(), "P10": plant_community()}


if __name__ == "__main__":
    print(json.dumps(check(), ensure_ascii=False, indent=2))
