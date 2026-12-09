"""Rebuild the calibrated integer lookback-window experiment."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np


HERE = Path(__file__).resolve().parent
LINE, FILL = "#FF9933", "#FFE0C1"


def render(days, values, refined):
    fig, ax = plt.subplots(figsize=(160/25.4, 69/25.4))
    fig.subplots_adjust(left=.109, right=.976, bottom=.216, top=.952)
    ax.fill_between(days, 0, values, color=FILL)
    ax.plot(days, values, color=LINE, lw=1.30, solid_joinstyle="miter")
    ax.set(xlim=(days[0],days[-1]), ylim=(0,140000), xticks=[20,40,60,80],
           yticks=[0,50000,100000], xlabel="Lookback window (days)" if refined else "Time Length of look back",
           ylabel="Final value (USD)" if refined else "Final payoff")
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p: f"{v/1000:g}k" if v else "0"))
    ax.grid(color="#E1E5ED", lw=.72)
    for edge in ax.spines.values():
        edge.set(color="black",linewidth=.74,visible=refined)
    if refined:
        ax.set_axisbelow(True)
        i = int(np.argmax(values))
        ax.scatter(days[[i-1,i+1]], values[[i-1,i+1]], s=10, color="#D86805", zorder=4)
        ax.scatter(days[i], values[i], s=24, facecolor="white",edgecolor="#CA6205",linewidth=1.1,zorder=5)
        ax.annotate(f"{days[i]} d, ≈${values[i]/1000:.0f}k",xy=(days[i],values[i]),
                    xytext=(-7,-1), textcoords="offset points",ha="right",va="center",
                    color="#854000", fontsize=8.6)
        ax.tick_params(length=2.8,width=.65)
    else:
        ax.tick_params(length=0,colors="#4D5663")
        ax.xaxis.label.set_color("#4D5663")
        ax.yaxis.label.set_color("#4D5663")
    return fig


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf8",newline="") as source:
        records=list(csv.DictReader(source))
    days=np.array([int(r["lookback_days"]) for r in records])
    values=np.array([float(r["final_value_usd_approx"]) for r in records])
    assert np.all(np.diff(days)==1)
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":9,"pdf.fonttype":42}):
        for name, refined in [("faithful",False),("variant",True)]:
            fig=render(days,values,refined)
            fig.savefig(HERE/f"{name}.pdf",metadata={"CreationDate":None,"ModDate":None})
            plt.close(fig)
