"""Overlay January responses with separately labelled units and scale limits."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import numpy as np
from scipy.interpolate import PchipInterpolator


HERE = Path(__file__).resolve().parent
WATER, SATISFACTION = "#1F77B4", "#D62728"
PLOT_FACE, FRAME = "#EAEAF2", "#696A73"


def load():
    with (HERE / "data.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    return tuple(np.array([float(row[column]) for row in rows])
                 for column in ("precipitation_input_ml", "optimal_water_level_m", "satisfaction_reported_scale"))


def main():
    rain, water, satisfaction = load()
    assert np.all(np.diff(rain) == 5)
    # PCHIP is confined to the 41 sampled input levels and preserves turning
    # points without a cubic spline's overshoot. It is a visual interpolant.
    smooth_x = np.linspace(rain[0], rain[-1], 1001)
    style = {"font.family": "DejaVu Sans", "font.size": 9, "pdf.fonttype": 42,
             "axes.labelsize": 10.1, "legend.fontsize": 9, "axes.linewidth": .70,
             "xtick.major.size": 3, "ytick.major.size": 3,
             "xtick.major.width": .6, "ytick.major.width": .6}
    with plt.rc_context(style):
        fig, left = plt.subplots(figsize=(6.5, 3.95))
        fig.subplots_adjust(left=.104, right=.889, bottom=.145, top=.963)
        right = left.twinx()
        left.set_facecolor(PLOT_FACE)
        left.set_axisbelow(True)
        left.grid(color="white", linewidth=.85)
        left.set(xlim=(790, 1010), ylim=(73.65, 77.15), xticks=np.arange(800, 1001, 25),
                 yticks=np.arange(74., 77.01, .5), xlabel="Precipitation (ml)")
        right.set(ylim=(.90, 1.), yticks=np.arange(.9, 1.001, .01))
        left.yaxis.set_major_formatter(FormatStrFormatter("%.1f"))
        right.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
        left.set_ylabel("Water level (m)", color=WATER)
        right.set_ylabel("Satisfaction (reported scale)", color=SATISFACTION)
        # Draw only one quadrilateral frame. The twinned axes otherwise double
        # its horizontal strokes. Axis colours pair the scale with its series.
        for spine in left.spines.values():
            spine.set_visible(True)
            spine.set_color(FRAME)
        for spine in right.spines.values():
            spine.set_visible(False)
        left.tick_params(axis="y", colors=WATER)
        right.tick_params(axis="y", colors=SATISFACTION)
        left.tick_params(axis="x", colors="#323237")
        for ax, series, color, text, corner in [
            (left, water, WATER, "Water level", "upper left"),
            (right, satisfaction, SATISFACTION, "Satisfaction", "upper right"),
        ]:
            interpolator = PchipInterpolator(rain, series, extrapolate=False)
            smooth_y = interpolator(smooth_x)
            assert np.allclose(interpolator(rain), series)
            assert smooth_y.min() >= min(series)-1e-10 and smooth_y.max() <= max(series)+1e-10
            ax.plot(smooth_x, smooth_y, color=color, linewidth=1.95, label=text)
            ax.legend(loc=corner, handlelength=1.9, handletextpad=.4, frameon=False, borderpad=.1)
        fig.savefig(HERE / "chart.pdf", metadata={"CreationDate": None})
        plt.close(fig)


if __name__ == "__main__":
    main()
