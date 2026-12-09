"""Rebuild the five-period forest management outcomes from Table 10."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shutil import copyfile
import numpy as np

HERE = Path(__file__).resolve().parent
COLORS = ["#799244", "#91AF53", "#AEC683", "#CDDBB8"]
FIELDS = ["carbon_increment_t","water_increment_t","soil_increment_t","timber_output_m3"]
LABELS = ["Carbon sequestration","Water conservation","Soil conservation","Timber output"]
POSITION = np.arange(5)


def export(fig, filename):
    fig.savefig(HERE/filename, metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


def faithful(values, periods):
    fig, ax = plt.subplots(figsize=(160/25.4,95/25.4))
    fig.subplots_adjust(left=.115,right=.87,top=.95,bottom=.255)
    right = ax.twinx()
    width=.194
    for j in range(3):
        ax.bar(POSITION+(j-1)*width,values[j],width,color=COLORS[j])
    right.plot(POSITION,values[3],color=COLORS[3],linewidth=1.5)
    ax.set(xlim=(-.5,4.5),xticks=POSITION,xticklabels=["2010-2040"]+periods[1:],
           ylim=(0,200000),yticks=np.arange(0,200001,20000))
    right.set(ylim=(0,500000),yticks=np.arange(0,500001,50000))
    for axis in (ax,right):
        axis.tick_params(length=0,pad=4,labelsize=10.1,colors="#575757")
        for spine in axis.spines.values():
            spine.set_visible(False)
    ax.spines["bottom"].set(visible=True,color="#D9D9D9",linewidth=.8)
    handles = [Patch(facecolor=COLORS[i],label=LABELS[i]+" increment(t)") for i in range(3)]
    handles.append(Line2D([],[],color=COLORS[3],lw=1.5,label="Timber output(m³)"))
    ax.legend(handles=[handles[i] for i in [0,2,1,3]],ncol=2,frameon=False,fontsize=9.4,
              loc="upper center",bbox_to_anchor=(.50,-.125),handlelength=2.2,columnspacing=1.2)
    export(fig,"faithful.pdf")


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf-8",newline="") as stream:
        rows=list(csv.DictReader(stream))
    periods=[row["start_year"]+"-"+row["end_year"] for row in rows]
    values=np.array([[float(row[field]) for row in rows] for field in FIELDS])
    with plt.rc_context({"pdf.fonttype":42,"font.family":"Times New Roman","font.size":9}):
        faithful(values,periods)
    # The reviewed final uses the faithful rendering, including the printed period label.
    copyfile(HERE/"faithful.pdf", HERE/"variant.pdf")
