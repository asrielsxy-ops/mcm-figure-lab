"""Place the original-price histories side by side on their own unit scales."""
from datetime import date
from pathlib import Path
import sys

from matplotlib import dates as mdates
from matplotlib.ticker import StrMethodFormatter
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chart_style import INK, PLOT_PAPER, closed_frame, export, plt, read_table, style


def main():
    style()
    rows = read_table(__file__)
    dates = [date.fromisoformat(r["date"]) for r in rows]
    fig, axes = plt.subplots(1,2,figsize=(7.8,3.08),sharex=True)
    fig.subplots_adjust(left=.09,right=.981,top=.935,bottom=.14,wspace=.32)
    specs = [
        ("bitcoin_usd_per_btc","Bitcoin","USD per BTC","#000000",(0,71000),[0,15000,30000,45000,60000]),
        ("gold_usd_per_troy_oz_pm","Gold","USD per troy oz","#FF0000",(1070,2200),[1200,1400,1600,1800,2000]),
    ]
    peaks = {}
    for ax,(field,name,unit,color,limits,ticks) in zip(axes,specs):
        y=np.array([float(r[field]) if r[field] else np.nan for r in rows])
        closed_frame(ax,background=PLOT_PAPER,grid=True)
        ax.plot(dates,y,color=color,linewidth=.76,label=name,marker=".",markersize=.65,markeredgewidth=0)
        i=int(np.nanargmax(y))
        ax.scatter(dates[i],y[i],edgecolor=color,facecolor="white",s=16,linewidth=.8,zorder=4)
        ax.annotate(f"{dates[i]:%d %b %Y}\n{y[i]:,.2f}",(dates[i],y[i]),xytext=(.55,.90),
                    textcoords="axes fraction",ha="center",va="top",fontsize=7.5,linespacing=1.16,
                    arrowprops=dict(arrowstyle="-",color=INK,lw=.58,shrinkA=2,shrinkB=3))
        ax.legend(loc="upper left",borderaxespad=.55,handlelength=1.55,handletextpad=.5)
        ax.set(xlim=(date(2016,8,15),date(2021,10,20)),ylim=limits,yticks=ticks,ylabel=unit)
        ax.xaxis.set_major_locator(mdates.YearLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
        peaks[name] = [dates[i].isoformat(),float(y[i])]
    assert peaks == {"Bitcoin":["2021-04-14",63554.44],"Gold":["2020-08-06",2067.15]}
    assert axes[0].get_position().x1 < axes[1].get_position().x0
    assert axes[0].get_position().y0 == axes[1].get_position().y0
    export(fig,__file__,{
        "design":"原图左右并排，保留比特币居左黑线、黄金居右红线；同一日历范围、独立纵轴、两幅浅灰紫绘图区和可辨的四边框。标出实际报价最高点。",
        "plot_background":PLOT_PAPER, "grid":"white", "layout":"1 × 2",
        "data_condition":"按日历保留缺报价日，黄金缺值用 NaN 断开，不以前值填充。",
        "observed_peaks":peaks,
    })


if __name__=="__main__":
    main()
