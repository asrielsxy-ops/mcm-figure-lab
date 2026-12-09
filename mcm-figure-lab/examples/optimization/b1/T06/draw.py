"""Recreate annual allocation under Juneau policy 1011 from the printed shares."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import FuncFormatter
import numpy as np

HERE = Path(__file__).resolve().parent
SERIES = (
    ("infrastructure_pct","#88B0CD","Expenditure on infrastructure improvement"),
    ("conservation_pct","#EEE8A9","Expenditure on support for conservation work"),
    ("community_pct","#7FD1AE","Expenditures for carrying out community projects"),
)


def draw(years, printed, emphasize, output):
    # Display the printed values verbatim. Column lengths close to one unit as in the original.
    proportions = printed / printed.sum(axis=0)
    fig = plt.figure(figsize=(160 / 25.4,(160 / 25.4) * 781 / 1177))
    ax = fig.add_axes([124 / 1177, 52 / 781, 930 / 1177, 675 / 781])
    ax.set(xlim=(years[0]-.5,years[-1]+.5),ylim=(0,1))
    ax.set_axisbelow(True)
    ax.set_yticks(np.linspace(0,1,6))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:g}"))
    ax.grid(axis="y",color="#DEE3EB",lw=.45)
    for side in ("top","left","right"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set(color="#A5A8AB",linewidth=.8)
    ax.set_xticks(years)
    ax.tick_params(axis="both", colors="#8A8D94", labelsize=5.6, length=2, pad=2)
    ax.tick_params(axis="y", length=0, pad=4)
    first_majority = np.flatnonzero(printed[0] > 50)[0]
    bottom = np.zeros(years.size)
    for i,(_,color,_) in enumerate(SERIES):
        ax.bar(years,proportions[i],bottom=bottom,width=.60,color=color,linewidth=0)
        for j, year in enumerate(years):
            highlight = emphasize and ((i==0 and j==first_majority) or (i in (1,2) and j==len(years)-1))
            ax.text(year,bottom[j]+.5*proportions[i,j],f"{printed[i,j]:g}%",
                    ha="center",va="center",fontsize=5.3,fontweight="bold" if highlight else "normal",
                    color="#222222" if highlight else "#515151")
        bottom += proportions[i]
    for (key,color,label),left in zip(SERIES, (40,389,757)):
        # One line of the source's legend, with the three original wording/colour pairs.
        fig.add_artist(FancyBboxPatch((left / 1177, 1-23/781),30 / 1177,13 / 781,
                       boxstyle="round,pad=0.0006,rounding_size=0.002",
                       linewidth=0, facecolor=color,transform=fig.transFigure))
        fig.text((left+37)/1177,1-16/781,label,fontsize=5.55,color="#414141",ha="left",va="center")
    fig.savefig(output,metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf8",newline="") as f:
        rows = list(csv.DictReader(f))
    years=np.array([int(row["year"]) for row in rows])
    printed=np.array([[float(row[field]) for row in rows] for field,_,_ in SERIES])
    if np.max(np.abs(printed.sum(axis=0)-100)) > .101:
        raise ValueError("Unexpected discrepancy in the published share totals")
    with plt.rc_context({"pdf.fonttype":42,"font.family":"sans-serif","font.sans-serif":["Arial","DejaVu Sans"]}):
        draw(years,printed,False,HERE/"faithful.pdf")
        draw(years,printed,True,HERE/"variant.pdf")
