"""Retain the four seasonal target intervals and directly mark the observed exception."""
from calendar import month_abbr
from itertools import groupby
from pathlib import Path
import sys

import numpy as np
from matplotlib.patches import Patch, Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chart_style import PLOT_PAPER, closed_frame, export, plt, read_table, style


def main():
    style()
    rows=read_table(__file__)
    month=np.asarray([int(r["month"]) for r in rows])
    level=np.asarray([float(r["recorded_water_level_m"]) for r in rows])
    lower=np.asarray([float(r["seasonal_lower_m"]) for r in rows])
    upper=np.asarray([float(r["seasonal_upper_m"]) for r in rows])
    fills={"winter":"#BBE1F4","spring":"#BBEEC1","summer":"#EECFCF","autumn":"#EEE6C1"}
    fig,ax=plt.subplots(figsize=(6.7,3.6))
    fig.subplots_adjust(left=.105,right=.981,bottom=.13,top=.86)
    closed_frame(ax,PLOT_PAPER,grid=True)
    blocks=[]
    for season,group in groupby(range(len(rows)),key=lambda i: rows[i]["season"]):
        ix=list(group)
        assert np.all(lower[ix]==lower[ix[0]]) and np.all(upper[ix]==upper[ix[0]])
        band=Rectangle((month[ix[0]]-.5,lower[ix[0]]),len(ix),upper[ix[0]]-lower[ix[0]],
                       facecolor=fills[season],edgecolor="none",zorder=.1)
        ax.add_patch(band)
        blocks.append([season,int(month[ix[0]]),int(month[ix[-1]])])
    blue="#000080"
    ax.plot(month,level,"o-",color=blue,mec=blue,ms=3.6,mew=.25,lw=1.55,zorder=3)
    outside=np.flatnonzero((level<lower)|(level>upper))
    deviations={}
    for i in outside:
        limit=lower[i] if level[i]<lower[i] else upper[i]
        delta=level[i]-limit
        ax.vlines(month[i],min(level[i],limit),max(level[i],limit),color=blue,lw=.75,zorder=4)
        ax.hlines(limit,month[i]-.09,month[i]+.09,color=blue,lw=.7,zorder=4)
        ax.scatter(month[i],level[i],s=25,facecolor="white",edgecolor=blue,lw=1.1,zorder=5)
        ax.annotate(f"{delta:+.2f} m".replace("-","−"),xy=(month[i],level[i]),xytext=(9,-11),
                    textcoords="offset points",ha="left",va="top",fontsize=8.7,color=blue,
                    arrowprops=dict(arrowstyle="-",color=blue,lw=.6,shrinkB=4))
        deviations[int(month[i])]=round(float(delta),2)
    ax.set(xlim=(.5,12.5),ylim=(74.545,75.195),xticks=month,xticklabels=[month_abbr[i] for i in month],
           yticks=[74.6,74.7,74.8,74.9,75.0,75.1],ylabel="Water level (m)")
    ax.text(.0,1.055,"Target range",va="center",ha="left",transform=ax.transAxes,fontsize=8.2)
    handles=[Patch(facecolor=c,edgecolor="none",label=s.capitalize()) for s,c in fills.items()]
    ax.legend(handles=handles,ncol=4,loc="center left",bbox_to_anchor=(.17,1.055),
              borderaxespad=0,borderpad=0,handlelength=1.4,handletextpad=.4,columnspacing=1.25)
    assert deviations=={4:-.03}
    assert blocks==[["winter",1,2],["spring",3,5],["summer",6,8],["autumn",9,11],["winter",12,12]]
    export(fig,__file__,{
        "design":"闭合图框与原稿浅灰紫底；四季目标区间使用原有浅色，水位线为原稿海军蓝。冬季分年初与年末，4 月用同色空心点和短差标明水位低于下界。",
        "plot_background":PLOT_PAPER,"season_target_fill":fills,"level_color":blue,
        "months_in_band":len(month)-len(outside),"departures_m":deviations,"season_blocks":blocks,
        "evidence":"沿用盲测输入对原图的近似测读，保留至 0.01 m；季节色块为管理方案的目标上下限。"
    })


if __name__=="__main__":
    main()
