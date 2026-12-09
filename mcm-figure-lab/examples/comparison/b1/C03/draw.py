"""Rebuild the three-course comparison from the twelve published labels."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator, MultipleLocator
import numpy as np


ROOT = Path(__file__).resolve().parent
RIDERS = ["Women", "Men", "Time Trial Specialist", "Sprinter"]
COURSES = ["Olympic", "UCI", "Own design"]
COLORS = ["#4d85bd", "#59a95a", "#f7903d"]


def load_times():
    with (ROOT/"data.csv").open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    lookup = {(r["rider_condition"], r["course"]): int(r["minimum_time_s"]) for r in rows}
    assert len(lookup) == len(rows) == 12
    times = np.array([[lookup[rider, course] for course in COURSES] for rider in RIDERS])
    assert list(times.max(axis=1)) == [4303, 4377, 4001, 4372]
    return times


def render(times, *, zero_baseline):
    with plt.rc_context({
        "font.family":"serif", "font.serif":["Times New Roman","STIXGeneral","DejaVu Serif"],
        "pdf.fonttype":42, "font.size":12, "figure.facecolor":"white",
        "axes.linewidth":.72, "axes.edgecolor":"black", "axes.axisbelow":True,
    }):
        fig = plt.figure(figsize=(7.7,5.13))
        ax = fig.add_axes([100/770,56/513,596/770,418/513])
        ax.set_facecolor("#f1f5fa")
        y_min = 0 if zero_baseline else 1500
        ax.set_ylim(y_min,6200 if zero_baseline else 5500)
        ax.set_xlim(-.5,3.5)
        ax.set_xticks(range(len(RIDERS)), RIDERS)
        ax.set_ylabel("Finish time(s)", fontsize=16.5, labelpad=6)
        ax.yaxis.set_major_locator(MultipleLocator(1000 if zero_baseline else 500))
        ax.yaxis.set_minor_locator(AutoMinorLocator(5))
        ax.xaxis.set_minor_locator(AutoMinorLocator(5))
        ax.tick_params(which="both", direction="in", top=True, right=True)
        ax.tick_params(which="major", length=4, labelsize=14.3, pad=4)
        ax.tick_params(which="minor", length=2)
        ax.grid(which="major", linestyle=(0,(3.7,3.1)), linewidth=.55, color="#bbc0c5")
        positions = np.arange(len(RIDERS))
        for k, (course, shade) in enumerate(zip(COURSES, COLORS)):
            xx = positions + (k-1)*.22
            ax.bar(xx,times[:,k],width=.18,color=shade,edgecolor="white",linewidth=.8,zorder=3,label=course)
            for j,(x,value) in enumerate(zip(xx, times[:,k])):
                emphasize = zero_baseline and k == times[j].argmax()
                ax.annotate(str(value), (x,value), xytext=(0,1.5), textcoords="offset points",
                            ha="center", va="bottom", fontsize=9.0, fontweight="bold" if emphasize else "normal")
        leg = ax.legend(loc="upper right", bbox_to_anchor=(.989,.982), borderaxespad=0,
                        frameon=True, fancybox=False, facecolor="white", edgecolor="black", framealpha=1,
                        handlelength=1.9, handletextpad=.3, handleheight=1.0, borderpad=.30,
                        labelspacing=.2, fontsize=14.3)
        leg.get_frame().set_linewidth(.7)
        fig.savefig(ROOT/("variant.pdf" if zero_baseline else "faithful.pdf"),
                    metadata={"CreationDate":None,"ModDate":None})
        plt.close(fig)


if __name__ == "__main__":
    result = load_times()
    render(result, zero_baseline=False)
    render(result, zero_baseline=True)
