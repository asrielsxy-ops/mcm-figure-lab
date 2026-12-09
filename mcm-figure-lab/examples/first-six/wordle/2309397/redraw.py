"""Rebuild the three-phase time series with the input correction in Table 2."""
import json
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image

HERE = Path(__file__).resolve().parent
PLOT_FRAME = (54,16,1140,574)  # left, top, right, bottom in original pixels
IMAGE_SIZE = (1149,618)
FILL_SAMPLES = [(70,110),(150,355),(500,1000)]


def read_source():
    x = pd.read_excel(HERE / "2023_MCM_Problem_C_Data.xlsx", header=1)
    x = x.dropna(subset=["Date"]).sort_values("Date").set_index("Date")
    frame = x[["Contest number", "Number of  reported results"]].copy()
    frame.columns = ["contest_number", "reports_comap"]
    assert len(frame) == 359 and frame.index.to_series().diff().dropna().eq(pd.Timedelta(days=1)).all()
    assert frame.loc["2022-11-30", "reports_comap"] == 2569
    frame["reports_team"] = frame.reports_comap
    frame.loc["2022-11-30", "reports_team"] = 22569
    frame["phase"] = np.select([frame.index <= "2022-02-02", frame.index <= "2022-05-29"], [1,2], default=3)
    frame.to_csv(HERE / "daily_counts.csv", index_label="date", encoding="utf-8")
    assert frame.reports_team.idxmax() == pd.Timestamp("2022-02-02")

    # At the late-November anchor, a vertical pixel coordinate can distinguish
    # the raw 2,569 from the authors' correction, but not certify single counts.
    im = np.asarray(Image.open(HERE / "original.png").convert("RGB"), dtype=float)
    assert im.shape == (618,1149,3)
    column_x = 945
    column = im[:,column_x]
    y = np.arange(len(column))
    line = y[(np.ptp(column,axis=1)<35) & (column.mean(axis=1)<200) & (y>35) & (y<572)]
    assert 541 <= np.median(line) <= 544
    counts = frame.reports_team
    # Sample well inside each phase, above the baseline, below every curve.
    colors = []
    for left,right in FILL_SAMPLES:
        sample = im[553:565,left:right].astype("uint8").reshape(-1,3)
        rgb, times = np.unique(sample,axis=0,return_counts=True)
        colors.append("#%02X%02X%02X" % tuple(rgb[times.argmax()]))
    assert colors == ["#FFE4E1","#FFF8DC","#E5E6FA"]
    days = ["2022-01-07","2022-02-02","2022-02-03","2022-05-29","2022-05-30","2022-11-30","2022-12-31"]
    checks = {
        "fill_rgb_mode":colors, "reference_frame_ltrb_px":PLOT_FRAME,
        "reference_canvas_px":IMAGE_SIZE,
        "rendered_polygons":"Three fills under the observed daily polyline, closed at zero.",
        "n_days": len(frame), "phase_sizes": {int(k):int(v) for k,v in frame.phase.value_counts().sort_index().items()},
        "counts": {d:int(counts.loc[d]) for d in days},
        "nov_30_column_original_native_px": column_x, "nov_30_line_y_original_px": line.tolist(),
        "nov_30_expected_y_after_correction":574 - 558 * 22569 / 400000,
        "nov_30_expected_y_uncorrected":574 - 558 * 2569 / 400000,
        "declines_from_prior_phase_end_pct": [
            100 * (1-counts["2022-05-29"]/counts["2022-02-02"]),
            100 * (1-counts["2022-12-31"]/counts["2022-05-29"])],
        "declines_from_phase_first_day_pct": [
            100 * (1-counts["2022-05-29"]/counts["2022-02-03"]),
            100 * (1-counts["2022-12-31"]/counts["2022-05-30"])],
    }
    (HERE/"audit.json").write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding="utf-8")
    return counts, colors


def main():
    counts, colors = read_source()
    width, height = IMAGE_SIZE
    left, top, right, bottom = PLOT_FRAME
    values = counts.to_numpy(dtype=float)/100000
    # One plotted column per elapsed day; 0..400 retains the manuscript's
    # right-side margin and alignment of the four selected date annotations.
    day = (counts.index-counts.index[0]).days.to_numpy()+1
    transitions = [counts.index.get_loc(pd.Timestamp("2022-02-03")),
                   counts.index.get_loc(pd.Timestamp("2022-05-30"))]
    with mpl.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42}):
        fig = plt.figure(figsize=(7.78, 7.78*height/width), facecolor="white")
        ax = fig.add_axes((left/width, (height-bottom)/height,
                           (right-left)/width, (bottom-top)/height))
        for first,last,fill in zip([0,*transitions], [*transitions,len(day)-1], colors):
            # Both neighbors meet on the following phase's first sample. A
            # one-dimensional boundary has zero area and is drawn once below.
            along = slice(first,last+1)
            ax.fill_between(day[along],values[along],0,facecolor=fill,
                            edgecolor="none",zorder=1)
        lines_at = [0,*transitions,len(day)-1]
        ax.vlines(day[lines_at],0,values[lines_at],color="#777771",lw=.58,zorder=2)
        ax.plot(day,values,color="#64645F",lw=.68,solid_joinstyle="round",
                solid_capstyle="round",zorder=3)
        ax.set(xlim=(0,400),ylim=(0,4),xticks=np.arange(0,401,50),
               yticks=np.arange(0,4.01,.5))
        ax.set_yticklabels([f"{v:g}" for v in np.arange(0,4.01,.5)],size=6.5)
        ax.tick_params(axis="x",top=True,bottom=False,labelbottom=False,length=4.8,
                       direction="in",color="#777777",width=.55)
        ax.tick_params(axis="y",right=True,left=True,direction="in",length=4.6,
                       pad=2,color="#777777",width=.55)
        for spine in ax.spines.values():
            spine.set_color("#787878")
            spine.set_linewidth(.62)
        fig.text(left/width,1-17/height,"×10⁵",ha="left",va="bottom",size=6.8)
        fig.text(.014,1-(top+bottom)/(2*height),"Number of reported results",
                 ha="center",va="center",rotation=90,size=10.6)
        # In the original, the two January/February labels are spread apart
        # to avoid collision, and the last date is right-aligned to its sample.
        for x,label,align in [(57,"2022/1/7","center"),(150,"2022/2/2","center"),
                             (445,"2022/5/29","center"),(1052,"2022/12/31","right")]:
            fig.text(x/width,1-583/height,label,ha=align,va="top",size=8.9)
        fig.text(.525,1-595/height,"Date",ha="center",va="top",size=10.7)
        fig.savefig(HERE/"redraw.pdf",facecolor="white",
                    metadata={"Title":"Changes in the number of reported results"})
        fig.savefig(HERE/"preview.png",dpi=150,facecolor="white")
        plt.close(fig)


if __name__ == "__main__":
    main()
