"""Rebuild the historical observations, fitted trajectory and forecast from data.csv."""
import csv
from datetime import date
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent
FIRST = date(2022, 1, 1)
GREEN = "#2ca02c"
OLIVE = "#bfbf00"


def days(value):
    return (date.fromisoformat(value) - FIRST).days


def render(rows, trial):
    width, height = 360, 203
    fig = plt.figure(figsize=(width / 72, height / 72))
    left, bottom, right, top = 44.306, 23.417, 356.785, 175.626
    ax = fig.add_axes([left / width, bottom / height, (right-left)/width, (top-bottom)/height])

    xmin = (162.306 - 172.4231) * 424 / (461.2634 - 172.4231)
    xmax = (474.7846 - 172.4231) * 424 / (461.2634 - 172.4231)
    yscale = 350000 / (618.6547 - 483.88025)
    ax.set(xlim=(xmin, xmax), ylim=((618.6547-624.583)*yscale, (618.6547-472.3743)*yscale))
    month_ticks = [f"{year}-{month:02d}" for year, months in [(2022, [1,3,5,7,9,11]), (2023, [1,3])]
                   for month in months]
    ax.set_xticks([days(month + "-01") for month in month_ticks], labels=month_ticks)
    ax.set_yticks(range(0, 350001, 50000))
    ax.tick_params(labelsize=7, length=2.45, width=.56, pad=2.45)
    for spine in ax.spines.values():
        spine.set_linewidth(.56)
    ax.set_axisbelow(True)
    ax.grid(True, linewidth=.7, color="black", alpha=.20, linestyle="--")
    ax.set_xlabel("(date)", fontsize=7, labelpad=2.8)
    ax.set_ylabel("(number of players)", fontsize=7, labelpad=2.8)
    ax.set_title("predicted number of reports", fontsize=11.2, pad=14.1)

    for name, color, style, label in [("observed", GREEN, "-", "ground truth"),
                                      ("model_fit", OLIVE, "-", "predict"),
                                      ("forecast", OLIVE, "--", "_nolegend_")]:
        data = [(days(r["date_on_plotted_axis"]), float(r["reports_approx"]))
                for r in rows if r["series"] == name]
        x, y = zip(*data)
        ax.plot(x, y, color=color, linestyle=style, linewidth=1.05, label=label)
        if name == "forecast":
            ax.plot(x[-1], y[-1], marker="o", mfc="white", mec="black", mew=.7, ms=4.2, zorder=5)
            ax.annotate("(19367)", (x[-1], y[-1]), xytext=(0, 2.3), textcoords="offset points",
                        ha="center", va="bottom", fontsize=7)
            if trial:
                ax.plot(x[0], y[0], marker="D", mfc="white", mec=OLIVE, mew=.8, ms=4.0, zorder=5)
    legend = ax.legend(loc="upper right", fontsize=7, framealpha=.80, borderaxespad=.5)
    legend.get_frame().set_linewidth(.7)
    fig.savefig(ROOT / ("variant.pdf" if trial else "redraw.pdf"),
                metadata={"CreationDate":None, "ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (ROOT / "data.csv").open(encoding="utf-8") as src:
        records = list(csv.DictReader(src))
    with mpl.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "path.simplify": False}):
        for trial in (False, True):
            render(records, trial)
