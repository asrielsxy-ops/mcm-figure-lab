"""Draw the full gold-account history and its June 2020 detail."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib import ticker
from matplotlib.patches import ConnectionPatch, Rectangle
import pandas as pd


def draw(input_dir, output):
    data = pd.read_csv(input_dir / "data.csv", parse_dates=["date"]).sort_values("date")
    retuned = "retuned_strategy_usd"
    classic = "classic_strategy_usd"
    peak = data.loc[data[retuned].idxmax()]
    day = pd.Timestamp("2020-06-14")
    june_day = data.loc[data.date.eq(day)].iloc[0]
    start = pd.Timestamp("2020-06-01")
    end = pd.Timestamp("2020-06-21")
    detail = data.loc[data.date.between(start, end)]

    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8,
        "pdf.fonttype": 42,
        "axes.linewidth": 0.7,
        "axes.edgecolor": "black",
        "axes.axisbelow": True,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.major.size": 3,
        "ytick.major.size": 3,
        "xtick.color": "#252525",
        "ytick.color": "#252525",
    })
    fig = plt.figure(figsize=(160 / 25.4, 103 / 25.4))
    full = fig.add_axes([0.105, 0.121, 0.865, 0.756])
    zoom = fig.add_axes([0.205, 0.562, 0.365, 0.255], zorder=4)
    orange = "#CF5509"
    blue = "#1D70A2"
    styles = [
        (classic, "Classic rule", blue, "--"),
        (retuned, "Retuned rule", orange, "-"),
    ]
    for column, label, color, linestyle in styles:
        full.plot(data.date, data[column], label=label, color=color,
                  linestyle=linestyle, linewidth=1.22, solid_capstyle="round")
        zoom.plot(detail.date, detail[column], color=color, linestyle=linestyle,
                  linewidth=1.25, marker="o", markersize=2.35, clip_on=True)
    for axes in (full, zoom):
        axes.grid(axis="y", linewidth=0.45, color="#DADFE3")
        axes.yaxis.set_major_formatter(ticker.StrMethodFormatter("{x:,.0f}"))
        axes.tick_params(direction="out", pad=3)

    full.set_xlim(data.date.iloc[0] - pd.Timedelta(days=9),
                  data.date.iloc[-1] + pd.Timedelta(days=9))
    full.set_ylim(940, 1790)
    full.set_yticks(range(1000, 1800, 100))
    full.xaxis.set_major_locator(mdates.YearLocator())
    full.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    full.set_ylabel("Account value (USD)", labelpad=7)
    full.legend(loc="lower left", bbox_to_anchor=(0, 1.02), ncol=2,
                frameon=False, handlelength=2.8, columnspacing=2.4, borderaxespad=0)

    peak_value = peak[retuned]
    peak_date = peak["date"]
    full.plot(peak_date, peak_value, marker="o", markeredgecolor="white",
              markeredgewidth=0.75, color=orange, markersize=4.6, zorder=5)
    peak_text = f"{peak_date.year} Q{peak_date.quarter}  ·  ≈${round(peak_value / 10) * 10:,.0f}"
    full.annotate(peak_text, (peak_date, peak_value), xytext=(6, 15),
                  textcoords="offset points", ha="center", va="bottom",
                  fontsize=8.2, color="#262626",
                  arrowprops=dict(arrowstyle="-", linewidth=0.7, color="#656565",
                                  shrinkA=1, shrinkB=3))

    zoom.set_xlim(start, end)
    zoom.set_ylim(1380, 1470)
    zoom.set_yticks([1380, 1400, 1420, 1440, 1460])
    ticks = pd.to_datetime(["2020-06-02", "2020-06-08", "2020-06-14", "2020-06-20"])
    zoom.set_xticks(ticks, labels=["2", "8", "14", "20"])
    zoom.tick_params(labelsize=7, pad=2, length=2.25)
    zoom.set_xlabel("June 2020", fontsize=7.6, labelpad=2)

    gap = june_day[retuned] - june_day[classic]
    y_mid = (june_day[classic] + june_day[retuned]) / 2
    zoom.vlines(day, june_day[classic], june_day[retuned], color="#353535",
                linewidth=0.9, zorder=4)
    for column, _, color, _ in styles:
        zoom.plot(day, june_day[column], "o", markersize=3.8, markerfacecolor=color,
                  markeredgecolor="white", markeredgewidth=0.45, zorder=5)
    zoom.annotate(f"≈${abs(gap):.0f}", xy=(day, y_mid), xycoords="data",
                  xytext=(14, -14), textcoords="offset points", ha="left",
                  va="center", fontsize=7.2, color="#252525",
                  arrowprops=dict(arrowstyle="-", color="#676767", linewidth=0.55,
                                  shrinkA=1, shrinkB=1))

    # Use the chart limits themselves for the callout so edits cannot desynchronize it.
    left, right = zoom.get_xlim()
    low, high = zoom.get_ylim()
    frame_color = "#555F65"
    full.add_patch(Rectangle((left, low), right - left, high - low,
                             fill=False, edgecolor=frame_color,
                             linewidth=0.75, zorder=4))
    connector = ConnectionPatch(xyA=(1, 0.70), coordsA=zoom.transAxes,
                                xyB=(left, high), coordsB=full.transData,
                                color=frame_color, linewidth=0.65, zorder=2)
    fig.add_artist(connector)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    draw(args.input, args.output)
