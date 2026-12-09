# Two-lane freeway experiment

The raw file is an original solver export for this trial. It describes completed stochastic simulations. No output comes from a winning team's paper or a traffic detector in the field.

## Experiment

The freeway is a periodic two-lane ring with 200 cells of 7.5 m in each lane (1.5 km along the road). A vehicle occupies one cell. The clock advances by one second. Holding 24, 60 or 108 vehicles on the ring represents densities of 8, 20 or 36 vehicles per kilometre per lane. Density is the controlled load proxy. A ring has neither an arrival queue nor an exit bottleneck.

Each setting has 180 seconds of warm-up and 300 seconds of recorded motion. Each of eight seeds is reused across policies and controllers with the same density and speed mix. The initial positions are sampled uniformly without replacement, both lanes are permitted, and all vehicles start at rest. Each seed gives a complete run. Seeds, initial positions and vehicle-indexed random draws are paired across compatible settings. Do not treat the left and right versions as independent seed replicates.

The nominal speed ceiling is 4 cells per tick (108 km/h). In the uniform case all vehicles desire that speed. In the mixed case one quarter of the vehicles desire 3 cells per tick (81 km/h), half desire 4, and one quarter desire 5 (135 km/h). Every experiment has an integral class count. The target is the free speed preferred by each simulated vehicle, not a measured speed.

Under `keep_home_except_to_pass`, a vehicle on the home side can move outward when constrained in its current lane and the other lane offers a larger forward gap. A vehicle in the passing lane attempts to return if the home lane has room for its next desired speed. Under `symmetric_passing` either lane is available when the present forward gap is constraining and switching increases it. Both policies block a change at an occupied target cell and require a rear gap of at least the larger of one cell or the follower's current speed in cells per tick. The keep-home policy models lane preference and overtaking intent. An incidental speed difference between traffic streams is possible.

The `human` controller accepts 80% of eligible changes and has probability 0.18 of slowing by one cell per tick after the car-following rule. The `automated` controller accepts all eligible changes and uses probability 0.02. This is an illustrative smoother, more consistent local controller. It does not optimize coordinated fleet movements. The parameter choices are design assumptions; they have not been estimated from driver data.

Within each tick all lateral decisions use the same initial snapshot. After simultaneous lane changes, forward gaps are recomputed. Every vehicle accelerates by one cell per tick up to its own speed target, caps that new speed at the safe forward gap, applies one stochastic slowdown and advances. These four longitudinal operations follow the Nagel–Schreckenberg construction. The policy branches, stochastic parameters, control scenarios, performance measures and lane-changing rules are specific to this experiment. [Nagel and Schreckenberg, 1992](https://doi.org/10.1051/jp1%3A1992277)

## Counters and units

Each row of `raw_runs.csv` is one measured period for one setting, one seed and one driving side. Replicate outcomes can be derived from the integer counters below.

| Counter or derived quantity | Meaning |
| --- | --- |
| `vehicle_ticks` | Total exposure in vehicle-seconds, equal to `vehicles × observed_ticks`. |
| `distance_cells` | Total motion across both lanes during the measured period. Multiply by 7.5 for vehicle-metres. |
| Mean speed (km/h) | `distance_cells × 7.5 × 3.6 / vehicle_ticks`. |
| Space-mean flow (vehicles/h/lane) | `density_veh_km_lane × mean speed`. This is based on time-space distance, normalized per lane. |
| `detector_passages` | Wraps past a fixed cross-section of the ring, counted across both lanes. Detector flow (vehicles/h/lane) is `3600 × detector_passages / (2 × observed_ticks)`. Finite-window detector flow need not equal space-mean flow. |
| `gap_forced_slowdowns` | Vehicle-seconds where, after lateral decisions but before stochastic slowing, the forward empty space is less than the vehicle's previous speed. Per 1,000 vehicle-seconds use `1000 × gap_forced_slowdowns / vehicle_ticks`. |
| `lane_changes` | Total accepted lateral moves; use `1000 × lane_changes / vehicle_ticks` for the same exposure. |
| `physical_right_lane_vehicle_ticks` | Physical right-lane occupancy time irrespective of the driving side. Its fraction of total exposure reverses under reflection. |
| `start_position_sum`, `end_position_sum` | Sum of vehicle cell positions at the beginning and end of observation. Exact mass/displacement check: `distance_cells = end_position_sum − start_position_sum + 200 × detector_passages`. |

Gap-forced slowdowns are a braking-exposure surrogate. The model includes no crash events, injuries, exposure calibration or mapping from this surrogate to field risk. Vehicle speed and density share a deterministic identity with space-mean flow, so treat those measures as related evidence. Compare policies inside the same density, controller, speed mix and seed. Sampling intervals over the eight independent seeds describe Monte Carlo variability at that assumed setting. A physical left-side case is generated by reflecting every initial lateral cell and changing the home side, then running the full dynamics with matched random numbers. Same-direction symmetry is built into the road, controller and boundary definitions.

## Provenance and reproduction

The official task is linked from `problem.md`. This input, its assumptions and all numerical records were produced for the end-to-end skill trial. `settings.json` lists the factors and `model.py` implements the simulation in Python's standard library. Run `python model.py --output replay.csv` beside this file. The script checks cell exclusivity at every simulated second, balances distance against boundary crossings for every measured run and checks both aggregate invariance and physical lane-occupancy reflection for every paired left/right scenario.
