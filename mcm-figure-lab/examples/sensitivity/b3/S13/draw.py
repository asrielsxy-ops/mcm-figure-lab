"""Draw the global equity response for the five published market-share caps."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import numpy as np

HERE=Path(__file__).resolve().parent
COLORS=["#FFA500","#999999","#075BFF","#FF1414","#00CE00"]

def draw(rows, faithful):
    fig,ax=plt.subplots(figsize=(160/25.4,105/25.4))
    fig.subplots_adjust(left=.090,right=.987,bottom=.12,top=.971)
    ax.set_facecolor("#EBEBEB")
    ax.set_axisbelow(True)
    for cap,color in zip([.26,.28,.30,.32,.34],COLORS):
        records=[r for r in rows if float(r["share_cap"])==cap]
        x=[float(r["company_count"]) for r in records]
        y=[float(r["equity_index"] or np.nan) for r in records]
        label=(r"$\delta^{U}$ = " if faithful else "")+f"{cap:.2f}"
        ax.plot(x,y,color=color,lw=.95,label=label)
    ax.set(xlim=(-290,3790),ylim=(.455,.760),xlabel="Number of Companies",ylabel="Global Equity Index",
           xticks=[0,1000,2000,3000],yticks=np.arange(.5,.751,.05))
    ax.xaxis.set_minor_locator(MultipleLocator(500))
    ax.yaxis.set_minor_locator(MultipleLocator(.025))
    ax.grid(True,which="both",color="white",linewidth=.8)
    ax.tick_params(length=2.5,pad=2,labelsize=7.7)
    ax.tick_params(which="minor",length=0)
    for spine in ax.spines.values(): spine.set_visible(not faithful)
    ax.legend(loc="upper right",facecolor="white",edgecolor="none",fancybox=False,
              framealpha=1,fontsize=7.4,handlelength=1.5,borderaxespad=0,
              title=None if faithful else r"$\delta^{U}$",title_fontsize=8)
    fig.savefig(HERE/("faithful.pdf" if faithful else "variant.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf8") as file: rows=list(csv.DictReader(file))
    with plt.rc_context({"pdf.fonttype":42,"font.family":"DejaVu Sans","font.size":9,"axes.linewidth":.6}):
        for faithful in (True,False):draw(rows,faithful)
