"""Reproduce the tennis model input-removal figure using its digitized readings."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
import numpy as np
from scipy.interpolate import PchipInterpolator

HERE=Path(__file__).resolve().parent
rows=list(csv.DictReader((HERE/"data.csv").open(encoding="utf8")))
def series(field):
    return np.array([float(r[field]) for r in rows])

def draw(faithful):
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":7.4,
                         "axes.linewidth":.66,"pdf.fonttype":42})
    fig=plt.figure(figsize=(160/25.4,(54 if faithful else 66)/25.4))
    x=series("number_of_factors")
    # Interpolate the paper's curved RGC reference within the five read settings.
    grid=np.linspace(x.min(),x.max(),121)
    rgc=PchipInterpolator(x,series("remaining_gradient_contribution"))(grid)
    for i,(field,caption,limits,ticks) in enumerate([
            ("accuracy","Accuracy",(.8265,.934),[.84,.86,.88,.90,.92]),
            ("test_loss","Test Loss",(.0515,.1585),[.06,.08,.10,.12,.14])]):
        ax=fig.add_axes([.069+i*.497,.205,.355,.742])
        right=ax.twinx()
        red="#a52a2a";orange="#f3a058"
        ref,=ax.plot(grid,rgc,"--",color=red,lw=.85)
        trace,=right.plot(x,series(field),color=orange,lw=1.05,
                         marker=None if faithful else "o",ms=2.5)
        ax.set(xlim=(20.8,25.2),ylim=(.247,.836),xticks=x,yticks=np.arange(.3,.81,.1),
               xlabel="Number of Factors",ylabel="Remaining Gradient Contribution" if faithful else "Remaining gradient contribution")
        right.set(ylim=limits,yticks=ticks,ylabel=caption)
        ax.tick_params(length=2,pad=1.4,labelsize=7)
        right.tick_params(length=2,pad=1.4,labelsize=7,
                          labelcolor="black" if faithful else "#9f5014")
        right.yaxis.label.set_color("black" if faithful else "#9f5014")
        right.yaxis.set_major_formatter(FormatStrFormatter("%.2f"))
        # Same upper-right legend as the paper, clear of the populated loss peak.
        if faithful:
            ax.legend([ref,trace],["RGC Curve","LSTM "+("Accuracy" if i==0 else "Loss")],
                      loc="upper right",fontsize=4.8,frameon=True,handlelength=1.75,
                      borderpad=.38,labelspacing=.28)
        else:
            ax.legend([ref,trace],["RGC","Accuracy" if i==0 else "Loss"],
                      bbox_to_anchor=(.50,1.02),loc="lower center",frameon=False,
                      ncol=2,fontsize=6,handlelength=2,columnspacing=1.3)
    if not faithful:
        # Provide the slim shared legend band while retaining near-square plot frames.
        for ax in fig.axes:
            pos=ax.get_position();ax.set_position([pos.x0,.168,pos.width,.710])
    name="faithful" if faithful else "variant"
    fig.savefig(HERE/f"{name}.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

if __name__=="__main__":
    draw(True);draw(False)
