"""Rebuild the calendar from the embedded original and audit it against the COMAP workbook."""
import json
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
FIRST_MONDAY = pd.Timestamp("2022-01-03")
INK = "#223741"
MUTED = "#53636D"


def check_original_borders(dates, raster):
    """Test the middle of every adjacency where consecutive calendar months meet."""
    measured = {date.month: [] for date in dates if date.month != 1}
    dates = set(dates)
    for date in dates:
        col = (date - FIRST_MONDAY).days // 7
        x, y = 36 + 17.245 * col, 27 + 22.2 * date.weekday()
        adjacent = [(date + pd.Timedelta(days=7), x + 17.245 / 2, y)]
        if date.weekday() < 6:
            adjacent.append((date + pd.Timedelta(days=1), x, y + 22.2 / 2))
        for neighbor, edge_x, edge_y in adjacent:
            if neighbor not in dates or neighbor.month == date.month:
                continue
            u, v = round(edge_x), round(edge_y)
            darkness = int(raster[v-2:v+3, u-2:u+3].max(axis=2).min())
            measured[neighbor.month].append(darkness)
    assert len(measured) == 11 and sum(map(len, measured.values())) == 87
    assert all(max(samples) <= 128 for samples in measured.values())
    return {str(month): len(samples) for month, samples in sorted(measured.items())}


def read_source():
    frame = pd.read_excel(HERE / "2023_MCM_Problem_C_Data.xlsx", header=1)
    frame = frame.dropna(subset=["Date"]).sort_values("Date").set_index("Date")
    out = frame[["Contest number", "Number of  reported results"]].copy()
    out.columns = ["contest_number", "reports_comap"]
    assert len(out) == 359 and out.index.to_series().diff().dropna().eq(pd.Timedelta(days=1)).all()
    assert out.loc["2022-11-30", "reports_comap"] == 2569
    out["reports_team"] = out["reports_comap"]
    out.loc["2022-11-30", "reports_team"] = 25690
    out["week"] = (out.index - FIRST_MONDAY).days // 7
    groups = out.groupby("week").reports_team
    out["week_mean"] = groups.transform("mean")
    out["deviation_from_week_mean_pct"] = 100 * (out.reports_team / out.week_mean - 1)

    # Cell centers measured on the native 941 x 234 image. Use a 5 x 5
    # interior patch per cell, well away from grid lines and monthly borders.
    raster = np.array(Image.open(HERE / "original.png").convert("RGB"), dtype=float)
    assert raster.shape == (234, 941, 3)
    colors = []
    for date, row in out.iterrows():
        x = round(36 + 17.245 * row.week)
        y = round(27 + 22.2 * date.weekday())
        patch = raster[y-2:y+3, x-2:x+3]
        colors.append(np.median(patch, axis=(0, 1)))
    colors = np.array(colors)
    out["source_rgb"] = ["#%02X%02X%02X" % tuple(c.astype(int)) for c in colors]

    # Least squares projection on the two measured RGB segments. The paper's
    # printed 0.7..1.3 legend is not interpreted as a global numerical scale.
    center = np.array([252., 252., 255.])
    vectors = [np.array([99., 190., 123.]) - center, np.array([248., 105., 107.]) - center]
    estimates, errors = [], []
    for vector in vectors:
        fraction = np.clip((colors - center) @ vector / (vector @ vector), 0, 1)
        estimates.append(fraction)
        errors.append(np.linalg.norm(colors - center - fraction[:, None] * vector, axis=1))
    out["source_color_strength"] = np.where(errors[0] < errors[1], -estimates[0], estimates[1])
    midpoint = groups.transform("median")
    span = np.where(out.reports_team <= midpoint, midpoint - groups.transform("min"),
                    groups.transform("max") - midpoint)
    out["min_median_max_fit"] = (out.reports_team - midpoint) / span
    out["absolute_fit_error"] = abs(out.min_median_max_fit - out.source_color_strength)
    model = out[out.week < 51]
    lows = out[out.reports_team == groups.transform("min")]
    highs = out[out.reports_team == groups.transform("max")]
    assert len(lows) == 52 and lows.source_rgb.eq("#63BE7B").all()
    assert len(highs) == 52 and highs.source_rgb.eq("#F8696B").all()
    checks = {
        "n_days": len(out), "n_weeks": out.week.nunique(),
        "original_month_boundary_edge_samples": check_original_borders(out.index,raster),
        "redraw_half_year_transition":"June 27–30 (Mon–Thu) and July 1–3 (Fri–Sun) occupy complementary partial columns.",
        "fit_error_first_353_days_max": float(model.absolute_fit_error.max()),
        "fit_error_dec_28": float(out.at[pd.Timestamp("2022-12-28"), "absolute_fit_error"]),
        "color_projection_max_residual_rgb_distance": float(np.minimum(*errors).max()),
        "global_fit_pearson_r": float(out.min_median_max_fit.corr(out.source_color_strength)),
        "min_rgb_all_52_weeks": "#63BE7B", "max_rgb_all_52_weeks": "#F8696B",
        "same_red_dates_and_percent_above_week_mean": {
            d: float(out.loc[d, "deviation_from_week_mean_pct"]) for d in ["2022-01-16", "2022-09-26"]},
    }
    out.to_csv(HERE / "calendar_cells.csv", index_label="date", encoding="utf-8", float_format="%.8f")
    (HERE / "audit.json").write_text(json.dumps(checks, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def month_perimeter(dates, start):
    """Keep edges exposed around this month's actual occupied date cells."""
    perimeter = set()
    for date in dates:
        x, y = (date-start).days//7, 6-date.weekday()
        corners = [(x,y),(x+1,y),(x+1,y+1),(x,y+1)]
        for p,q in zip(corners,corners[1:]+corners[:1]):
            edge = tuple(sorted([p,q]))
            if edge in perimeter:
                perimeter.remove(edge)
            else:
                perimeter.add(edge)
    return perimeter


def draw_half(ax, part, cmap):
    start = part.index[0] - pd.Timedelta(days=part.index[0].weekday())
    patches, values = [], []
    for date, row in part.iterrows():
        col = (date - start).days // 7
        patches.append(Rectangle((col, 6-date.weekday()), 1, 1))
        values.append(row.source_color_strength)
    tiles = PatchCollection(patches, cmap=cmap, norm=Normalize(-1, 1),
                            edgecolor="white", linewidth=.5)
    tiles.set_array(np.array(values))
    ax.add_collection(tiles)
    # Draw every month as a closed calendar outline, including both halves of
    # split weeks. Set union leaves a single stroke on shared boundaries.
    boundaries = set()
    for _, month in part.groupby(part.index.month):
        boundaries.update(month_perimeter(month.index, start))
    edges = LineCollection(sorted(boundaries), colors="#27312F", linewidths=1.25,
                           capstyle="projecting", zorder=4, clip_on=False)
    ax.add_collection(edges)
    months = pd.Series(part.index, index=part.index).groupby(part.index.month).first()
    for d in months:
        col = (d-start).days // 7
        ax.text(col+.09, 7.32, d.strftime("%b"), color=INK, size=9.5, weight="bold")
    ax.set(xlim=(0, 27), ylim=(-.04, 7.94), xticks=[], yticks=np.arange(.5,7))
    ax.set_yticklabels(["Sun","Sat","Fri","Thu","Wed","Tue","Mon"], size=8.4, color=MUTED)
    ax.tick_params(axis="y", length=0, pad=4)
    for sp in ax.spines.values():
        sp.set_visible(False)


def main():
    data = read_source()
    cmap = LinearSegmentedColormap.from_list("local_week", [
        (0,"#21658B"), (.25,"#76ADC3"), (.5,"#EDF0EB"), (.75,"#EAB07E"), (1,"#AE4C1F"),
    ], N=1025)
    with mpl.rc_context({"font.family":"DejaVu Sans", "pdf.fonttype":42, "axes.facecolor":"white"}):
        fig = plt.figure(figsize=(7.55,4.80), facecolor="white")
        fig.text(.078,.925,"Wordle reporting within each week", size=18, color=INK, weight="bold")
        fig.text(.962,.934,"2022", ha="right", size=10, color=MUTED)
        top = fig.add_axes((.080,.542,.888,.285))
        bottom = fig.add_axes((.080,.192,.888,.285))
        draw_half(top, data.loc[:"2022-06-30"], cmap)
        draw_half(bottom, data.loc["2022-07-01":], cmap)
        cb_ax = fig.add_axes((.35,.094,.38,.031))
        cb = fig.colorbar(mpl.cm.ScalarMappable(Normalize(-1,1),cmap), cax=cb_ax,
                          orientation="horizontal", ticks=[-1,0,1])
        cb.solids.set_rasterized(False)
        cb.solids.set_edgecolor("face")
        cb.set_ticklabels(["Weekly low","Midpoint","Weekly high"])
        cb.ax.get_xticklabels()[0].set_ha("left")
        cb.ax.get_xticklabels()[-1].set_ha("right")
        cb.ax.tick_params(length=0, pad=3, colors=INK, labelsize=8.5)
        cb.outline.set_visible(False)
        fig.savefig(HERE/"redraw.pdf",facecolor="white",metadata={"Title":"Wordle reporting within each week"})
        fig.savefig(HERE/"preview.png",dpi=150,facecolor="white")
        plt.close(fig)


if __name__ == "__main__":
    main()
