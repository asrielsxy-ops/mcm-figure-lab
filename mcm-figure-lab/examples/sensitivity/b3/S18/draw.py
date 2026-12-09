"""Reconstruct the weights and published Figure 16 markers of team 2612205."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FormatStrFormatter

HERE=Path(__file__).resolve().parent
rows=list(csv.DictReader((HERE/"data.csv").open(encoding="utf8")))
def values(field):
    return np.asarray([float(r[field]) for r in rows])

def draw(faithful):
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":7.6,
                         "axes.linewidth":.65,"pdf.fonttype":42,"mathtext.fontset":"dejavusans"})
    fig,axes=plt.subplots(1,2,figsize=(160/25.4,(59 if faithful else 68)/25.4))
    fig.subplots_adjust(left=.073,right=.988,bottom=.18,top=.906 if faithful else .943,wspace=.26)
    blue="#2987b0";purple="#9b59b6";red="#e74c3c";bg="#f9fafb"
    fig.set_facecolor(bg)
    x=values("judge_weight");j=values("judge_correlation");f=values("fan_correlation");b=values("balance_score")
    left,right=axes
    for ax in axes:
        ax.set_facecolor(bg);ax.set(xlim=(.15,.85),xticks=np.arange(.2,.81,.1),xlabel="α (Judge Weight)")
        ax.xaxis.set_major_formatter(FormatStrFormatter("%.1f"))
        ax.grid(True,color="#cdd3d8",lw=.45,ls="--",alpha=.72);ax.set_axisbelow(True)
        ax.tick_params(labelsize=6.3,length=0 if faithful else 2,pad=2)
        if faithful:
            for edge in ("top","right"):ax.spines[edge].set_visible(False)
            for edge in ("left","bottom"):ax.spines[edge].set_color("#bbbbbb")
    left.set(ylim=(.55,1.00),yticks=np.arange(.55,1.01,.05),ylabel="Spearman Correlation")
    left.axvspan(.35,.65,color="#ffcd87",alpha=.22,lw=0)
    band=left.axvspan(.40,.60,color="#48c998",alpha=.30,lw=.25,ec="#329b72")
    left.axvline(.50,ls=":",c="#999999",lw=1)
    left.fill_between(x,.55,j,color=blue,alpha=.15,lw=0);left.fill_between(x,.55,f,color=purple,alpha=.15,lw=0)
    linej,=left.plot(x,j,"-o",color=blue,ms=4.4,lw=1.45,mec="white",mew=.65)
    linef,=left.plot(x,f,"-s",color=purple,ms=4.4,lw=1.45,mec="white",mew=.65)
    left.legend([band,linej,linef],["Recommended range","Judge correlation","Fan correlation"],
                loc="center right" if faithful else "lower left",frameon=False,
                fontsize=5.35,labelspacing=.32,handlelength=1.8)
    right.set(ylim=(.70,.95),yticks=np.arange(.70,.951,.05),ylabel=r"Balance score  $B(α)=\sqrt{ρ_J\,ρ_F}$")
    right.fill_between(x,.70,b,color="#75b6e2",alpha=.45,lw=0)
    right.plot(x,b,"-o",color=blue,mec="white",mew=.65,ms=4.4,lw=1.45)
    k=np.argmax(b);right.axvline(x[k],color=red,ls="--",lw=.9,alpha=.70)
    right.scatter([x[k]],[b[k]],marker="*",s=85,facecolor=red,edgecolor="white",lw=.65,zorder=4)
    right.annotate("Optimal α* = 0.35\nBalance = 0.841" if faithful else "α = 0.35,  B = 0.841",
                   (x[k],b[k]),xytext=(.47,.795 if faithful else .88),fontsize=5.8,ha="left",
                   color="#223849",bbox=dict(boxstyle="round,pad=.3",fc="white",ec=red,lw=.6),
                   arrowprops=dict(arrowstyle="->",lw=.8,color=red))
    if faithful:
        left.set_title("(a) Judge vs Fan Correlation Trade-off",fontsize=6.55,color="#165274",weight="bold",pad=4)
        right.set_title("(b) Balance Score Optimization",fontsize=6.55,color="#165274",weight="bold",pad=4)
    fig.savefig(HERE/("faithful.pdf" if faithful else "variant.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)
if __name__=="__main__":
    draw(True);draw(False)
