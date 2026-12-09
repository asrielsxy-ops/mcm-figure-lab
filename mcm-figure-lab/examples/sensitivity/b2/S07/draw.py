"""Reproduce Figure 14 from the four digitised vertices."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter
HERE=Path(__file__).resolve().parent
def draw(x,y,faithful):
    fig,ax=plt.subplots(figsize=(160/25.4,(106 if faithful else 83)/25.4))
    fig.subplots_adjust(left=.13,right=.96,top=.92,bottom=.17)
    ax.plot(x,y,color="#0072bd",lw=2.5 if faithful else 2.0,label="Increase of Technologies")
    ax.set(xlim=(0,.4),ylim=(20,23),xticks=np.arange(9)*.05)
    if faithful:
        ax.legend(loc="upper right",bbox_to_anchor=(.94,.95),fancybox=False,edgecolor="#343434",fontsize=9)
        ax.set(xlabel=r"$\sigma$",ylabel="Days the Model Lasts  /  Day",yticks=np.arange(20,23.1,.5))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:f"{v:g}"))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v,p:f"{v:g}"))
    else:
        ax.set(xlabel="Technology perturbation (%)",ylabel="Supported time (days)",yticks=[20,21,22,23])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda v,p:f"{v*100:.0f}"))
    ax.tick_params(direction="in",right=faithful,top=faithful)
    fig.savefig(HERE/("faithful.pdf" if faithful else "variant.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)
if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf8") as stream: rows=list(csv.DictReader(stream))
    x,y=zip(*[(float(r["technology_perturbation"]),float(r["supported_days"])) for r in rows])
    with plt.rc_context({"pdf.fonttype":42,"font.family":"DejaVu Serif","font.size":9}):
        for faithful in (True,False):draw(x,y,faithful)
