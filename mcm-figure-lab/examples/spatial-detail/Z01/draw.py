from pathlib import Path
import numpy as np
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import ConnectionPatch, Rectangle

ROOT=Path(__file__).resolve().parent
COLORS=["#1f77b4","#ff7f0e","#2ca02c"]
LABELS=["Actual","GM(1,1) PDF","GM(2,1) PDF"]

def time_series(ax,day,values):
    for data,label,color in zip(values,LABELS,COLORS):
        ax.plot(day,data,color=color,lw=.75,label=label,solid_capstyle="round")
    for spine in ax.spines.values():
        spine.set(color="#000000",linewidth=.66,linestyle="-",alpha=1)
    ax.tick_params(length=2,width=.55,pad=1.8)

def main():
    with (ROOT/"data.csv").open(encoding="utf8",newline="") as f:
        records=list(csv.DictReader(f))
    def field(name):
        return np.array([float(r[name]) if r[name] else np.nan for r in records])
    day=field("day");prices=[field(n) for n in ("actual","gm11","gm21")]
    fig=plt.figure(figsize=(160/25.4,83/25.4))
    ax=fig.add_axes([.095,.14,.886,.833])
    time_series(ax,day,prices)
    ax.set(xlim=(-92,1918),ylim=(1038,2116),xticks=np.arange(0,1800,250),
           yticks=[1200,1400,1600,1800,2000],xlabel="Day",ylabel="Gold price")
    ax.set_axisbelow(True)
    ax.legend(loc="upper right",frameon=True,framealpha=1,fontsize=6.1,
              labelspacing=.22,borderpad=.3,handlelength=1.35,handletextpad=.4)
    rect=Rectangle((0,1108),100,250,facecolor="none",edgecolor="#777777",linewidth=.62)
    ax.add_patch(rect)
    inset=fig.add_axes([.169,.488,.391,.443])
    time_series(inset,day,prices)
    inset.set(xlim=(0,100),ylim=(1108,1358),xticks=range(0,101,20),yticks=[1150,1200,1250,1300,1350])
    inset.tick_params(labelsize=6.7)
    # The same records drive both axes. Attach the two guides to the corners of the same source window.
    for source,detail in [((0,1358),(0,0)),((100,1108),(1,0))]:
        guide=ConnectionPatch(xyA=source,coordsA=ax.transData,xyB=detail,
                              coordsB=inset.transAxes,color="#999999",linewidth=.55,zorder=.2)
        fig.add_artist(guide)
    err=fig.add_axes([.633,.199,.326,.211])
    for name,color in zip(("error_gm11","error_gm21"),COLORS[1:]):
        err.plot(day,field(name),color=color,lw=.65)
    err.set(xlim=(-88,1918),ylim=(-.239,.126),xticks=[0,500,1000,1500],yticks=[-.2,-.1,0,.1])
    err.text(.035,.06,"Error rate",transform=err.transAxes,fontsize=6.1)
    err.tick_params(labelsize=6.1,length=1.6,width=.5,pad=1)
    for spine in err.spines.values():
        spine.set(color="black",linewidth=.6,alpha=1,linestyle="-")
    fig.savefig(ROOT/"chart.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

if __name__=="__main__":
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":8,"pdf.fonttype":42}):
        main()
