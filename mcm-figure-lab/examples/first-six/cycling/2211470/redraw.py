"""Trace four printed profiles in image space and rebuild the source figure."""
from pathlib import Path
import csv
import json

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
TIME_S = [1,15,60,300,600,1200,1800,2700,3600,5400,7200,10800,14400,18000,21600,25200]
# Centers of printed time labels in the native 1125 x 635 figure image.
# At 1 s and 7 h the first/last ink sample falls one pixel inside the label.
TICK_X = [128,228,304,424,489,563,612,665,705,765,811,880,933,976,1012,1045]
SAMPLE_X = [129,*TICK_X[1:-1],1043]
TICK_Y = [497.5,445.2,392.3,340.1,287.2,234.8,182.1,129.8]
POWER = np.arange(0, 1401, 200)
SY, OY = np.polyfit(TICK_Y, POWER, 1)
SERIES = {
    'Sprinter': ('#FF0000','SPRINTER','EFFORTS UNDER 30″'),
    'Pursuit rider': ('#00A50B','PURSUITER','EFFORTS BETWEEN 3 - 8′'),
    'All-rounder': ('#FCAD29','ALL-ROUNDER','GOOD ACROSS BOARD'),
    'Endurance rider': ('#0121FF','ENDURANCE RIDER','EFFORTS OVER 30′'),
}
TIME_LABELS = ['1s','15s','1m','5m','10m','20m','30m','45m','1h','1.5h',
               '2h','3h','4h','5h','6h','7h']
GRID_X = [171,231,277,346,399,442,466,506,566,612,682,710,750,810,856,925,978,1021]


def center(array, name, col):
    # Opponent-channel thresholds distinguish the original red, green, amber
    # and blue traces even after the source JPEG's chroma subsampling.
    values = array[130:496, col].T
    red, green, blue = values
    weights = {
        'Sprinter': np.where((red-green) > 0.78*(red-blue), red-np.maximum(green,blue), 0),
        'Pursuit rider': green-np.maximum(red,blue),
        'All-rounder': np.where((red>green)&((green-blue)>0.32*(red-blue)), green-blue, 0),
        'Endurance rider': blue-np.maximum(red,green),
    }[name]
    peak = int(np.argmax(weights))
    if weights[peak] < 12:
        return np.nan
    idx = np.arange(max(0,peak-2), min(len(weights),peak+3))
    w = np.maximum(weights[idx] - max(5, weights[peak]*0.25), 0)
    return 130 + np.average(idx, weights=w)


def extract(array):
    result = {}
    for name in SERIES:
        rows = []
        for i, x in enumerate(SAMPLE_X):
            # First and last have no traces outside the source's plotted range.
            cols = [x] if i in (0,len(SAMPLE_X)-1) else [x-1,x,x+1]
            value = np.nanmedian([center(array,name,col) for col in cols])
            # Two partly overprinted intersections mix opponent colors at the
            # printed tick. Trace the same stroke on both unobstructed sides.
            overlap = ((x == 424 and name in ('Pursuit rider','Endurance rider')) or
                       (x == 489 and name in ('All-rounder','Endurance rider')))
            if overlap:
                neighbors = np.r_[np.arange(-24,-16), np.arange(16,24)]
                centers = [center(array, name, x+dx) for dx in neighbors]
                value = np.polyfit(neighbors, centers, 2)[-1]
            rows.append(value)
        assert np.isfinite(rows).all(), f'Unreadable source ink for {name}'
        result[name] = np.array(rows)
    return result


def dense_profiles(image, anchors):
    """Measure native image columns; reserve every fifth column for checking."""
    x = np.arange(SAMPLE_X[0], SAMPLE_X[-1]+1)
    coarse = {name:PchipInterpolator(SAMPLE_X,rows)(x) for name, rows in anchors.items()}
    readings = {name:np.array([center(image,name,col) for col in x]) for name in SERIES}
    traces, errors = {}, {}
    with (HERE/'trace_pixels.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(['source_series','source_x_px','measured_y_px','fit_y_px','use'])
        for name, raw in readings.items():
            # Ambiguous overprinted colors can jump to another stroke. Compare
            # with the surrounding contour and skip inseparable measured strokes.
            ok = np.isfinite(raw) & (np.abs(raw-coarse[name]) < 25)
            for other, other_raw in readings.items():
                if other != name:
                    ok &= ~(np.isfinite(other_raw) & (np.abs(raw-other_raw)<3.5))
            hold = ok & (x % 5 == 0)
            train = ok & ~hold
            # Local quadratic centers suppress one-pixel JPEG stair steps.
            # Sparse knots + shape-preserving interpolation bridge hidden ink.
            knots, rows = [], []
            for knot in [*range(x[0],x[-1],9),x[-1]]:
                near = train & (np.abs(x-knot) <= 13)
                if near.sum() < 6 or (knot != x[0] and knot != x[-1] and
                                      np.min(np.abs(x[near]-knot)) > 3):
                    continue
                offset = x[near]-knot
                fit = np.polyfit(offset,raw[near],2)
                residual = np.abs(np.polyval(fit,offset)-raw[near])
                reliable = residual <= max(1.1, 3*np.median(residual))
                if reliable.sum() >= 6:
                    fit = np.polyfit(offset[reliable],raw[near][reliable],2)
                knots.append(knot)
                rows.append(float(fit[-1]))
            assert knots[0] == x[0] and knots[-1] == x[-1], name
            curve = PchipInterpolator(knots,rows,extrapolate=False)
            traces[name] = curve
            fit = curve(x)
            validation = np.abs(raw[hold]-fit[hold])
            errors[name] = {'measured_columns':int(ok.sum()),'validation_columns':int(hold.sum()),
                            'error_p95_source_px':round(float(np.percentile(validation,95)),3),
                            'max_gap_between_knots_px':int(np.max(np.diff(knots))),
                            'max_error_at_16_labels_W':round(float(np.max(
                                 np.abs(anchors[name]-curve(SAMPLE_X))*abs(SY))),2)}
            for col, measure, value, valid, test in zip(x,raw,fit,ok,hold):
                writer.writerow([name,col,round(measure,3) if np.isfinite(measure) else '',
                                 round(value,3),'withheld' if test else
                                 ('training' if valid else 'ambiguous')])
    (HERE/'trace_audit.json').write_text(json.dumps(errors,indent=2),encoding='utf-8')
    return traces


def draw(traces):
    width, height = 1125, 635
    plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42,
                         'savefig.facecolor':'white','axes.facecolor':'white'})
    fig = plt.figure(figsize=(9, 9*height/width),facecolor='white')
    # All verticals, the display positions of the time labels and the legend
    # share the original pixel coordinate system. Time between ticks is unknown.
    ax = fig.add_axes([128/width,(height-497.5)/height,
                       (1051-128)/width,(497.5-129.8)/height])
    ax.set(xlim=(128,1051),ylim=(0,1400),xticks=TICK_X,xticklabels=TIME_LABELS,
           yticks=POWER,yticklabels=[f'{w:,} W' for w in POWER])
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#E0E0E0',linewidth=0.65)
    for col in GRID_X:
        ax.axvline(col,color='#EDEDED',linewidth=.55,zorder=0)
    display_x = np.linspace(SAMPLE_X[0],SAMPLE_X[-1],1830)
    for name, curve in traces.items():
        ax.plot(display_x,SY*curve(display_x)+OY,color=SERIES[name][0],
                lw=1.05,solid_capstyle='round')
    ax.spines[['top','right']].set_visible(False)
    for edge in ['left','bottom']:
        ax.spines[edge].set_color('#ACACAC'); ax.spines[edge].set_linewidth(.65)
    ax.tick_params(axis='both',length=2.0,width=.55,pad=2.4,
                   colors='#666666',labelsize=6.8)
    fig.text(560/width, (height-556)/height, 'TIME', ha='center',va='center',
             fontsize=24.5,weight='bold')
    fig.text(48/width, (height-330)/height, 'POWER', ha='center',va='center',
             fontsize=24.5,weight='bold',rotation=90)
    legend = fig.add_axes([0,0,1,1],frameon=False)
    legend.set(xlim=(0,width),ylim=(height,0))
    legend.axis('off')
    legends = []
    for left,(color,name,description) in zip([57,315,574,832],SERIES.values()):
        capsule = FancyBboxPatch((left,54),235,41,
                           boxstyle='round,pad=0,rounding_size=19',lw=0,
                           facecolor=color)
        legend.add_patch(capsule)
        label = legend.text(left+117.5,74.5,f'{name}\n{description}',color='white',
                    size=7.8,weight='bold',linespacing=1.03,ha='center',va='center')
        legends.append((capsule,label))
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for capsule,label in legends:
        box = capsule.get_window_extent(renderer)
        text = label.get_window_extent(renderer)
        assert box.x0+3 < text.x0 < text.x1 < box.x1-3
        assert box.y0+1 < text.y0 < text.y1 < box.y1-1
    fig.savefig(HERE/'redraw.pdf')
    fig.savefig(HERE/'redraw.png',dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    image = np.asarray(Image.open(HERE / 'original.png').convert('RGB'), dtype=float)
    data = extract(image)
    with (HERE / 'data.csv').open('w', newline='', encoding='utf-8') as out:
        writer=csv.writer(out)
        writer.writerow(['source_series','duration_s','time_label_px','sample_x_px','center_y_px','power_W_approx'])
        for name, rows in data.items():
            for t,xt,x,row in zip(TIME_S,TICK_X,SAMPLE_X,rows):
                writer.writerow([name,t,xt,x,round(row,2),round(SY*row+OY,1)])
            print(name, np.round(SY*rows+OY).astype(int))
    # Separately read rounded checks from the source against its 200-W grid.
    visual_anchors = {60: [230,790,520,375], 25200: [60,120,170,220]}
    with (HERE / 'checks.csv').open('w', newline='', encoding='utf-8') as out:
        writer=csv.writer(out)
        writer.writerow(['source_series','duration_s','visual_anchor_approx_W','digitized_W','abs_diff_W'])
        for stamp, checks in visual_anchors.items():
            for (name, rows), anchor in zip(data.items(),checks):
                value = SY*rows[TIME_S.index(stamp)]+OY
                writer.writerow([name,stamp,anchor,round(value,2),round(abs(value-anchor),2)])
    draw(dense_profiles(image,data))
