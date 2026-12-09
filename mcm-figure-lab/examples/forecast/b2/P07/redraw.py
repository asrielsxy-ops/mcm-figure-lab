"""Draw a century of modelled carbon sequestration from digitised cycle/trend values."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


HERE=Path(__file__).resolve().parent
BLUE="#1F77B4"
ORANGE="#FF7F0E"
GREEN="#32CD32"


def points(rows, key):
    return np.transpose([(float(r["year"]),float(r["carbon_approx_Mg_per_ha"])) for r in rows if r["series"]==key])


def render(rows, trial):
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":10.0,"pdf.fonttype":42,"axes.linewidth":.8}):
        fig=plt.figure(figsize=(6.4,4.8),dpi=100)
        ax=fig.add_axes([.125,.11,.775,.77])
        model,average=points(rows,"model"),points(rows,"average")
        ax.plot(*model,color=BLUE,lw=1.5,label="model prediction")
        ax.plot(*average,color=ORANGE,lw=1.5,label="average")
        # Pixel-calibrated limits preserve the published frame around the curves.
        gain,offset=np.polyfit([96,138,181,223,266,308,350,393],range(650,299,-50),1)
        ax.set_ylim(gain*427+offset,gain*57.6+offset)
        ax.set_xlim(-5,105)
        ax.set_yticks(np.arange(300,651,50))
        ax.set_xticks(np.arange(0,101,20))
        for s in ax.spines.values():
            s.set_color(GREEN)
            s.set_linewidth(1.5)
        ax.legend(loc="upper left",edgecolor=".8",framealpha=.8,fontsize=10)
        ax.set_xlabel("Year  (a)",fontsize=16,labelpad=.75,x=.453)
        # The doubled closing parenthesis is part of the original label.
        ax.set_ylabel("Carbon Sequestration(Mg /ha))",fontsize=17.55,labelpad=1.3,y=.506)
        if trial:
            end=average[:,-1]
            ax.plot(*end,marker="o",markersize=6.0,markerfacecolor="none",markeredgewidth=1.15,
                    markeredgecolor=ORANGE,linestyle="none")
        fig.savefig(HERE/("variant.pdf" if trial else "redraw.pdf"),metadata={"CreationDate":None,"ModDate":None})
        plt.close(fig)


if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf-8",newline="") as source:
        rows=list(csv.DictReader(source))
    render(rows,False)
    render(rows,True)
