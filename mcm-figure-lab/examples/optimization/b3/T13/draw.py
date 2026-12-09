"""Rebuild the state allocations in Figure 10 from the authors' appendix."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
BLUE, CORAL = "#4472C4", "#FF7469"


def draw(states, electricity, general, faithful):
    fig, ax = plt.subplots(figsize=(160 / 25.4, 77 / 25.4))
    fig.subplots_adjust(left=.12, right=.985, top=.86 if faithful else .94, bottom=.23)
    positions = np.arange(len(states))
    width = .432 if faithful else .37
    ax.bar(positions-width/2, electricity, width, color=BLUE, label="Electricity Generation")
    ax.bar(positions+width/2, general, width, color=CORAL, label="General Usage")
    ax.set(xticks=positions, xticklabels=states, ylim=(0,100), xlim=(-.5,4.5),
           yticks=np.arange(0,101,10 if faithful else 20))
    if faithful:
        ax.set_title("The Allocation of Water", color="#595959", fontsize=14.4, pad=6)
        ax.set_ylabel("Unit: million", color="#595959", fontsize=9.1)
        ax.tick_params(colors="#595959", length=0, labelsize=8.4, pad=4)
        for spine in ax.spines.values():
            spine.set(linewidth=.6, color="#B0ABAB")
    else:
        ax.set_ylabel("Allocated water (million m³)")
        ax.tick_params(direction="out", length=3, width=.65)
        for spine in ax.spines.values():
            spine.set(linewidth=.75, color="#000000")
        i = int(np.argmax(general - electricity))
        x = positions[i]+width+.045
        lo, hi = electricity[i], general[i]
        ax.plot([x-.037,x,x,x-.037],[lo,lo,hi,hi],color="#222222",lw=.72)
        ax.annotate(f"Δ {hi-lo:.1f}", (x,hi), xytext=(-1.5,3.8),textcoords="offset points",
                    ha="center",va="bottom",fontsize=8)
    ax.legend(loc="upper center", bbox_to_anchor=(.50,-.138), frameon=False, ncol=2,
              fontsize=8, handlelength=.9, handletextpad=.42)
    fig.savefig(HERE/("faithful.pdf" if faithful else "variant.pdf"),
                metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf-8",newline="") as stream:
        rows = list(csv.DictReader(stream))
    states = [row["state"] for row in rows]
    electricity = np.array([int(row["electricity_generation_m3"]) for row in rows])/1e6
    general = np.array([int(row["general_usage_m3"]) for row in rows])/1e6
    with plt.rc_context({"font.family":"Arial","font.size":8.5,"pdf.fonttype":42}):
        for faithful in (True,False):
            draw(states,electricity,general,faithful)
