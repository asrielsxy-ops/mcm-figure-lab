"""Show paired daily prices and a compact annotation of the conditional spread."""
from pathlib import Path
import sys

import numpy as np
from matplotlib.lines import Line2D
from matplotlib.ticker import StrMethodFormatter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chart_style import INK, closed_frame, export, plt, read_table, style


def main():
    style()
    rows=read_table(__file__)
    gold,btc=np.asarray([(float(r["gold_usd_per_troy_oz_pm"]),float(r["bitcoin_usd_per_btc"]))
                         for r in rows if r["gold_usd_per_troy_oz_pm"] and r["bitcoin_usd_per_btc"]]).T
    fig,ax=plt.subplots(figsize=(5.45,3.9))
    fig.subplots_adjust(left=.145,right=.965,bottom=.155,top=.968)
    closed_frame(ax)
    blue,accent="#1F77B4","#974B23"
    ax.scatter(gold,btc,s=8.4,color=blue,alpha=.63,linewidths=0,zorder=2)
    bins=np.floor(gold/100).astype(int)*100
    for low in np.unique(bins):
        ax.hlines(np.median(btc[bins==low]),low+5,low+95,color=INK,linewidth=1.55,zorder=3)
    ax.legend(handles=[Line2D([],[],color=INK,lw=1.55,label="$100-bin median")],
              loc="upper left",handlelength=1.65,borderaxespad=.65)
    low,high=1770,1780
    ix=np.flatnonzero((gold>=low)&(gold<=high))
    ends=ix[[np.argmin(btc[ix]),np.argmax(btc[ix])]]
    lo,hi=btc[ends]
    # Both end marks refer to observations within this narrow window.
    ax.axvspan(low,high,facecolor="#F1E0D0",zorder=1)
    ax.scatter(gold[ends],btc[ends],marker="D",s=19,linewidth=.95,color="white",edgecolor=accent,zorder=4)
    mid=(lo+hi)/2
    ax.annotate(f"Δ ${hi-lo:,.0f}", xy=((low+high)/2,mid),xytext=(1537,mid),
                ha="right",va="center",fontsize=8.7,color=accent,
                arrowprops=dict(arrowstyle="-",color=accent,lw=.75,shrinkB=1.5))
    ax.set(xlim=(1080,2105),ylim=(-2400,68000),xticks=[1200,1400,1600,1800,2000],
           yticks=[0,15000,30000,45000,60000],xlabel="Gold (USD per troy oz)",ylabel="Bitcoin (USD per BTC)")
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    assert (len(gold),len(ix),round(lo,2),round(hi,2),round(hi-lo))==(1255,18,9087.98,63252.63,54165)
    export(fig,__file__,{
        "design":"沿用原图白底、蓝色点云及完整四边框。保留每 100 美元金价箱中位数、窄窗与极差。图内仅留短图例和一个差值标记，样本量与端点读数写在案例记录里。",
        "scatter_color":blue, "median_bin_width_usd_per_troy_oz":100,
        "complete_days":len(gold),"gold_window_usd_per_troy_oz":[low,high],"window_n":len(ix),
        "bitcoin_window_range_usd":[float(lo),float(hi)],"range_difference_usd":round(hi-lo,2),
        "inline_labels":["$100-bin median",f"Δ ${hi-lo:,.0f}"]
    })


if __name__=="__main__":
    main()
