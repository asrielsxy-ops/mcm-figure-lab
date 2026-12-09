"""Rebuild Figure 4 from its embedded image. Run in this directory with Python 3."""
from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
PIXELS = np.asarray(Image.open(HERE / 'original.png').convert('RGB'), dtype=float)
# Linear least-squares calibrations of the labelled source-figure tick marks.
X_TICKS = [141, 212, 283, 354, 425, 496, 567, 638, 709, 780]
Y_TICKS = [582, 532, 484, 435, 386, 337, 288, 239, 190, 141, 92]
SX, OX = np.polyfit(X_TICKS, np.arange(0, 901, 100), 1)
SY, OY = np.polyfit(Y_TICKS, np.arange(300, 1301, 100), 1)
SERIES = {
    'Time trial specialist': ((380.2, 26143, 25.06), '#0072B2', '-'),
    'Sprinter': ((354.5, 24010, 16.8), '#D55E00', (0, (5, 2))),
    'Female cyclist': ((321.3, 22189, 28.57), '#008566', (0, (1.4, 1.7))),
}


def centerline_position(stripe, prediction, radius):
    """Intensity-weighted line center in a narrow, model-guided image window."""
    indices = np.arange(max(0, round(prediction) - radius),
                        min(len(stripe), round(prediction) + radius + 1))
    # Luminance of the printed stroke is robust to washed-out JPEG hue.
    darkness = 255 - stripe[indices].mean(axis=1)
    darkness = np.maximum(darkness - max(8, darkness.max() * 0.28), 0)
    if darkness.sum() < 1:
        return None
    return float(np.average(indices, weights=darkness**1.7))


def trace(name, guide):
    pc, awc, offset = guide
    points = []
    # The steep early portion is resolved across horizontal scanlines. At
    # ambiguous crossings the render contains overlapping strokes; skip them.
    upper = 51 if name != 'Female cyclist' else 205
    for row in range(upper, 368, 6):
        watts = SY * row + OY
        rough_time = awc / (watts - pc) - offset
        col_guess = (rough_time - OX) / SX
        col = centerline_position(PIXELS[row], col_guess, 2)
        if col is not None and col >= 141.0:
            points.append((col, row))
    # At longer durations a vertical scan provides better precision. Windows
    # are bounded away from the legend and the high/low chart border.
    for col in list(range(177, 789, 3)) + [789]:
        seconds = SX * col + OX
        rough_watts = pc + awc / (seconds + offset)
        row_guess = (rough_watts - OY) / SY
        row = centerline_position(PIXELS[:, col], row_guess, 7)
        if row is not None and row >= 362:
            points.append((col, row))
    points.sort()
    return np.asarray(points)


def style():
    plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                         'axes.edgecolor': '#A1ACB3', 'axes.labelcolor': '#253745',
                         'xtick.color': '#40505C', 'ytick.color': '#40505C',
                         'pdf.fonttype': 42, 'figure.facecolor': 'white',
                         'axes.facecolor': 'white', 'savefig.facecolor': 'white'})


def fit_model(points, initial):
    # Equation (6) of the paper is algebraically P = Pc + AWC/(t+1/alpha).
    # Fit the curve geometry, not athlete performance data. Thin strokes in
    # the crossing region and border/tick overlap are omitted from the fit.
    x, y = points.T
    clean = (x < 777) & ((x > 180) | (y < 265))
    held = np.arange(len(x)) % 4 == 0
    use = clean & ~held
    t, w = SX * x + OX, SY * y + OY

    def residual(v):
        pc, awc, shift = v
        power = pc + awc / (t + shift)
        # Orthogonal distance approximation in original source pixels.
        scale = np.hypot(SY, SX * awc / (t + shift)**2)
        return (power - w) / scale

    model = least_squares(lambda v: residual(v)[use], initial,
                          loss='soft_l1', f_scale=0.45).x
    approx_error = abs(residual(model)[clean & held])
    return model, len(approx_error), np.percentile(approx_error, 95)


def draw(data, models):
    style()
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.65), sharey=True,
                             gridspec_kw={'width_ratios': [0.85, 1.65]})
    fig.subplots_adjust(left=0.108, bottom=0.20, right=0.97, top=0.78, wspace=0.115)
    for name, points in data.items():
        pc, awc, shift = models[name]
        ceiling = SY * points[:, 1].min() + OY
        start = max(SX * points[0,0] + OX, awc / (ceiling - pc) - shift)
        last = SX * points[:,0].max() + OX
        t = np.linspace(start, last, 2000)
        p = pc + awc / (t + shift)
        _, color, line = SERIES[name]
        for ax, unit in zip(axes, [1, 60]):
            ax.plot(t / unit, p, linewidth=2.15, color=color, linestyle=line,
                    label=name, solid_capstyle='round', dash_capstyle='round')
    for ax, xmax, xticks, title, xlabel in zip(
            axes, [60, 15.22], [[0, 15, 30, 45, 60], [0, 3, 6, 9, 12, 15]],
            ['First minute', 'Full duration'], ['Duration (s)', 'Duration (min)']):
        ax.set(xlim=(0, xmax), xticks=xticks, xlabel=xlabel, ylim=(300, 1410),
               yticks=[400, 600, 800, 1000, 1200, 1400])
        ax.set_title(title, loc='left', fontsize=11.5, fontweight='bold',
                     color='#253745', pad=10)
        ax.grid(axis='y', color='#D9E2E7', linewidth=0.8, zorder=0)
        ax.spines[['right', 'top', 'left']].set_visible(False)
        ax.tick_params(length=0, pad=5)
        ax.set_axisbelow(True)
    axes[0].set_ylabel('Sustainable power (W)', labelpad=8)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper left', bbox_to_anchor=(0.091, 0.983),
               ncols=3, frameon=False, handlelength=3, columnspacing=2.4,
               labelcolor='#263641')
    fig.savefig(HERE / 'redraw.pdf')
    fig.savefig(HERE / 'redraw.png', dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    data = {name: trace(name, values[0]) for name, values in SERIES.items()}
    models = {}
    with (HERE / 'data.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(['source_series', 'x_px', 'y_px', 'duration_s_approx', 'power_W_approx'])
        for name, points in data.items():
            for x, y in points:
                writer.writerow([name, round(x, 3), round(y, 3), round(SX*x+OX, 3), round(SY*y+OY, 3)])
            t, p = SX*points[:,0]+OX, SY*points[:,1]+OY
            print(name, 'extent', t[[0,-1]], '60s, 300s, 900s', np.interp([60,300,900], t, p))
    with (HERE / 'checks.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(['source_series', 'Pc_fit_W', 'AWC_fit_J', 'shift_fit_s',
                         'withheld_n', 'p95_normal_distance_px', 'P60_W', 'P300_W', 'P900_W'])
        for name, points in data.items():
            model, n, err = fit_model(points, SERIES[name][0]); models[name] = model
            p = model[0] + model[1] / (np.array([60,300,900]) + model[2])
            writer.writerow([name, *np.round(model, 4), n, round(err, 3), *np.round(p, 2)])
    draw(data, models)
