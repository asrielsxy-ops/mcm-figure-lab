"""Compare five freshwater populations in two aligned sex-ratio scenarios."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch, Rectangle
import numpy as np


SPECIES = {
    "lamprey": ("Lamprey", "#007BD1"),
    "larval_competitor": ("Larval competitor", "#E94D23"),
    "plankton": ("Plankton", "#D99500"),
    "adult_competitor": ("Adult competitor", "#9C3DBC"),
    "fish": ("Fish", "#228C43"),
}
SCENARIOS = {"variable": "(a) Variable sex ratio", "fixed": "(b) Fixed sex ratio"}
FOCUS = ("lamprey", "larval_competitor")
ZOOM_X = (72, 95)
ZOOM_Y = (0.57, 1.91)
FULL_Y = (0.53, 2.77)


def read_data(input_dir):
    with (input_dir / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    with (input_dir / "recovery.csv").open(encoding="utf-8-sig", newline="") as stream:
        recovery = {row["regime"]: int(row["recovery_years"]) for row in csv.DictReader(stream)}
    dates = [int(row["year"]) for row in rows]
    years = np.arange(min(dates), max(dates) + 1)
    indexed = {(row["regime"], int(row["year"])): row for row in rows}
    if len(rows) != len(indexed):
        raise ValueError("Duplicate scenario/year in data.csv")
    values = {}
    for regime in SCENARIOS:
        for species in SPECIES:
            raw = [indexed.get((regime, int(year)), {}).get(species) for year in years]
            values[regime, species] = np.array([float(v) if v else np.nan for v in raw])
    return years, values, recovery


def plot_lines(ax, dates, series, regime, fields, mask):
    for species in fields:
        label, color = SPECIES[species]
        ax.plot(dates[mask], series[regime, species][mask], label=label, gid=species,
                color=color, lw=1.35, solid_capstyle="round", solid_joinstyle="round")
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DEDEDE", lw=0.38, ls=(0, (2, 3)))
    ax.tick_params(direction="out", length=2.5, width=.65, pad=3, labelsize=7.8)
    for spine in ax.spines.values():
        spine.set(color="black", linewidth=.75, linestyle="-")


def check_lines(ax, dates, series, regime, fields, mask):
    assert [line.get_gid() for line in ax.lines] == list(fields)
    for line, field in zip(ax.lines, fields):
        np.testing.assert_array_equal(line.get_xdata(), dates[mask])
        np.testing.assert_array_equal(line.get_ydata(), series[regime, field][mask])
        assert line.get_color() == SPECIES[field][1]


def draw(input_dir, output, report=None):
    years, values, recovery = read_data(input_dir)
    full = np.ones(len(years), dtype=bool)
    interval = (years >= ZOOM_X[0]) & (years <= ZOOM_X[1])
    windows = []
    metrics = {}
    fig = plt.figure(figsize=(160 / 25.4, 132 / 25.4))
    for (regime, label), base in zip(SCENARIOS.items(), (.565, .126)):
        main = fig.add_axes([.100, base, .524, .298])
        detail = fig.add_axes([.682, base, .261, .298])
        main.set(xlim=(years[0], years[-1]), ylim=FULL_Y,
                 xticks=[1, 25, 50, 75, 100, 125, 150], yticks=[.6, 1.0, 1.4, 1.8, 2.2, 2.6])
        detail.set(xlim=ZOOM_X, ylim=ZOOM_Y, xticks=[72, 78, 84, 90, 95],
                   yticks=[.6, 1.0, 1.4, 1.8])
        detail.yaxis.tick_right()
        plot_lines(main, years, values, regime, SPECIES, full)
        plot_lines(detail, years, values, regime, FOCUS, interval)

        x0, x1 = ZOOM_X
        y0, y1 = ZOOM_Y
        box = Rectangle((x0, y0), x1 - x0, y1 - y0, linewidth=.72,
                        edgecolor="#555555", facecolor="#F0F1F1", linestyle=(0, (3, 2)),
                        zorder=.5)
        main.add_patch(box)
        # The two highlighted species are enlarged beside the long-term chart.
        lead = ConnectionPatch((x1, y1), (0, 1), main.transData, detail.transAxes,
                               color="#777777", lw=.63, zorder=.8, clip_on=False)
        fig.add_artist(lead)
        event = values[regime, "lamprey"][interval]
        idx = int(np.nanargmin(event))
        year, low = int(years[interval][idx]), float(event[idx])
        detail.scatter(year, low, s=16, facecolor="white", edgecolor=SPECIES["lamprey"][1],
                       lw=1.1, zorder=4)
        detail.annotate(f"{year}, ≈{low:.2f}", (year, low), (5, -5), textcoords="offset points",
                        fontsize=7.6, ha="left", va="top", color="#035993")
        main.text(0, 1.065, label, transform=main.transAxes, va="bottom", fontsize=9.4,
                  fontweight="bold")
        main.text(1, 1.065, f"{recovery[regime]} yr recovery", transform=main.transAxes,
                    ha="right", va="bottom", fontsize=8.7)

        check_lines(main, years, values, regime, SPECIES, full)
        check_lines(detail, years, values, regime, FOCUS, interval)
        assert tuple(box.get_bbox().intervalx) == detail.get_xlim()
        np.testing.assert_allclose(box.get_bbox().intervaly, detail.get_ylim())
        windows.append((main, detail))
        metrics[regime] = {
            "main_curves": len(main.lines), "detail_curves": len(detail.lines),
            "detail_fields": list(FOCUS), "lamprey_minimum": {"year": year, "value": low},
            "recovery_years": recovery[regime],
            "missing_values": {field: int(np.isnan(values[regime, field]).sum()) for field in SPECIES},
        }

    for panel1, panel2 in zip(windows[0], windows[1]):
        assert panel1.get_xlim() == panel2.get_xlim() and panel1.get_ylim() == panel2.get_ylim()
        np.testing.assert_array_equal(panel1.get_xticks(), panel2.get_xticks())
        np.testing.assert_array_equal(panel1.get_yticks(), panel2.get_yticks())
    fig.legend(handles=windows[0][0].lines, loc="upper center",
               bbox_to_anchor=(.514, .989), frameon=False, ncols=5, fontsize=8.0,
               handlelength=1.45, columnspacing=1.05, handletextpad=.39)
    fig.text(.027, .497, "Population (model units)", ha="center", va="center",
             rotation=90, fontsize=9.2)
    fig.text(.514, .040, "Year", ha="center", va="center", fontsize=9.2)
    output.parent.mkdir(exist_ok=True, parents=True)
    fig.savefig(output, metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    if report:
        hashes = {f: hashlib.sha256((input_dir / f).read_bytes()).hexdigest()
                  for f in ("data.csv", "recovery.csv")}
        summary = {
            "case": "R3", "mode": "Post-reveal layout revision", "figure_size_mm": [160, 132],
            "main_axes": 2, "detail_axes": 2, "max_data_curves_per_axis": 5,
            "main_x": [int(years[0]), int(years[-1])], "main_y": FULL_Y,
            "zoom_x": ZOOM_X, "zoom_y": ZOOM_Y, "scenarios": metrics,
            "all_four_panels_match_input_dates_values_missingness_colors": True,
            "scenarios_share_axes_limits_and_ticks": True, "source_boxes_match_detail_bounds": True,
            "source_precision": "Digitized original; population values approximate to 0.01.",
            "input_sha256": hashes, "pdf_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        }
        report.parent.mkdir(exist_ok=True, parents=True)
        report.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--check", type=Path, help="Save the data/artist verification as JSON.")
    args = parser.parse_args()
    with plt.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "font.size": 8.4}):
        draw(args.input, args.output, args.check)
