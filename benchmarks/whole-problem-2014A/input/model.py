"""Run a two-lane periodic cellular automaton and emit replicate-level counters."""
import argparse
import csv
import json
import random
from bisect import bisect_left
from itertools import product
from pathlib import Path


def lane_lists(lanes, positions):
    ordered = [[], []]
    for car, (lane, position) in enumerate(zip(lanes, positions)):
        ordered[lane].append((position, car))
    return [sorted(cars) for cars in ordered]


def following_gaps(ordered, count, length):
    gaps = [length - 1] * count
    for lane in ordered:
        for index, (position, car) in enumerate(lane):
            ahead_position = lane[(index + 1) % len(lane)][0]
            gaps[car] = (ahead_position - position - 1) % length
    return gaps


def target_gaps(other_lane, position, speeds, length):
    if not other_lane:
        return length - 1, True
    index = bisect_left(other_lane, (position, -1))
    leader_position = other_lane[index % len(other_lane)][0]
    if leader_position == position:
        return -1, False
    follower_position, follower = other_lane[index - 1]
    rear_gap = (position - follower_position - 1) % length
    return (leader_position - position - 1) % length, rear_gap >= max(1, speeds[follower])


def simulate(config, density, policy, controller, mix, side, seed):
    length = config["cells_per_lane"]
    lane_km = length * config["cell_metres"] / 1000
    n = round(density * 2 * lane_km)
    home = 0 if side == "right" else 1
    rng = random.Random(seed)
    slots = rng.sample(range(2 * length), n)
    # The same seed reflects the lateral coordinate when the driving side changes.
    lanes = [(slot // length) ^ home for slot in slots]
    positions = [slot % length for slot in slots]
    categories = rng.sample(range(n), n)
    slow = round(n * config["mixed_fraction_slow"])
    fast = round(n * config["mixed_fraction_fast"])
    target = [config["posted_cells_per_tick"]] * n
    if mix == "mixed":
        for car in categories[:slow]:
            target[car] -= 1
        for car in categories[-fast:]:
            target[car] += 1
    speeds = [0] * n
    driven = passages = switches = restrictive = right_lane_ticks = 0
    warm = config["warmup_ticks"]
    observed = config["observe_ticks"]
    params = config["control"][controller]
    for tick in range(warm + observed):
        if tick == warm:
            start_sum = sum(positions)
        ordered = lane_lists(lanes, positions)
        gaps = following_gaps(ordered, n, length)
        new_lanes = lanes[:]
        for car in range(n):
            permission = rng.random()
            wanted = min(speeds[car] + 1, target[car])
            returning = policy == "keep_home_except_to_pass" and lanes[car] != home
            if not returning and gaps[car] >= wanted:
                continue
            other = 1 - lanes[car]
            front, rear_safe = target_gaps(ordered[other], positions[car], speeds, length)
            if returning:
                useful = front >= wanted
            else:
                useful = front > gaps[car]
            if useful and rear_safe and permission < params["eligible_switch_probability"]:
                new_lanes[car] = other
                if tick >= warm:
                    switches += 1
        lanes = new_lanes
        after_switch = lane_lists(lanes, positions)
        gaps = following_gaps(after_switch, n, length)
        for car in range(n):
            desired = min(speeds[car] + 1, target[car])
            must_slow = gaps[car] < speeds[car]
            speed = min(desired, gaps[car])
            noise = rng.random()
            if speed > 0 and noise < params["random_brake_probability"]:
                speed -= 1
            advance = positions[car] + speed
            if tick >= warm:
                driven += speed
                passages += advance >= length
                restrictive += must_slow
                right_lane_ticks += lanes[car] == 0
            positions[car] = advance % length
            speeds[car] = speed
        if len(set(zip(lanes, positions))) != n:
            raise ArithmeticError("Two vehicles occupied the same lane and cell.")
    end_sum = sum(positions)
    if driven != end_sum - start_sum + passages * length:
        raise ArithmeticError("Periodic distance balance failed.")
    return {
        "density_veh_km_lane": density, "policy": policy, "control": controller,
        "speed_mix": mix, "driving_side": side, "seed": seed,
        "vehicles": n, "slow_vehicles": slow if mix == "mixed" else 0,
        "fast_vehicles": fast if mix == "mixed" else 0,
        "observed_ticks": observed, "vehicle_ticks": n * observed,
        "distance_cells": driven, "detector_passages": passages, "lane_changes": switches,
        "gap_forced_slowdowns": restrictive, "physical_right_lane_vehicle_ticks": right_lane_ticks,
        "start_position_sum": start_sum, "end_position_sum": end_sum}


def main():
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=here/"settings.json")
    parser.add_argument("--output", type=Path, default=here/"raw_runs.csv")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf8"))
    if config["lanes"] != 2 or config["driving_side"] != ["right", "left"]:
        raise ValueError("This experiment requires a paired reflection on two lanes.")
    rows = []
    factors = product(config["densities_veh_per_km_lane"], config["policy"],
                      config["control"], config["speed_mix"], config["seeds"])
    for density, policy, control, mix, seed in factors:
        right, left = [simulate(config, density, policy, control, mix, side, seed)
                       for side in config["driving_side"]]
        excluded = {"driving_side", "physical_right_lane_vehicle_ticks"}
        if any(right[key] != left[key] for key in right.keys() - excluded):
            raise ArithmeticError("Aggregate mirror invariant failed.")
        if right["physical_right_lane_vehicle_ticks"] + left["physical_right_lane_vehicle_ticks"] != right["vehicle_ticks"]:
            raise ArithmeticError("Physical lane reflection failed.")
        rows.extend([right, left])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf8", newline="") as fout:
        writer = csv.DictWriter(fout, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} runs; {len(rows)//2} mirror pairs passed lane, count and distance checks.")


if __name__ == "__main__":
    main()
