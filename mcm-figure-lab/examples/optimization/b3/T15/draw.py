"""Rebuild four distance profiles and compare rider types on common scales."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE = Path(__file__).resolve().parent
COLORS = ["#FF0000","#008000","#0000FF","#FFA500"]
RIDERS = ["tts_male","tts_female","sprinter_male","sprinter_female"]
LABELS = ["TTS (male)","TTS (female)","Sprinter (male)","Sprinter (female)"]


def export(fig, name):
    fig.savefig(HERE/name,metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


def faithful(distance, power):
    fig,axes=plt.subplots(4,1,sharex=True,figsize=(160/25.4,127/25.4))
    fig.subplots_adjust(left=.106,right=.965,top=.79,bottom=.087,hspace=.20)
    bounds=[(5,405),(5,380),(60,455),(50,450)]
    for i,ax in enumerate(axes):
        ax.plot(distance*1000,power[i],color=COLORS[i],lw=1.23)
        ax.set(xlim=(-1050,22200),ylim=bounds[i],yticks=np.arange(100,bounds[i][1],100),
               xticks=[0,5000,10000,15000,20000])
        ax.tick_params(width=.7,length=3.3,labelsize=9.2)
        if i<3:
            ax.tick_params(axis="x",bottom=False,labelbottom=False)
        for spine in ax.spines.values():
            spine.set(color="#000000",linewidth=.68)
    handles=[Line2D([],[],color=color,lw=2,label=name) for color,name in zip(COLORS,LABELS)]
    fig.legend(handles=handles,ncols=1,loc="upper center",bbox_to_anchor=(.5,.99),frameon=False,
               handlelength=13.5,labelspacing=.15,prop={"family":"Times New Roman","size":10})
    export(fig,"faithful.pdf")


def refined(distance,power):
    fig,axes=plt.subplots(1,2,sharey=True,figsize=(160/25.4,71/25.4))
    fig.subplots_adjust(left=.103,right=.979,top=.765,bottom=.21,wspace=.105)
    for ax,(expert,sprinter),name in zip(axes,[(0,2),(1,3)],["Male","Female"]):
        ax.plot(distance,power[expert],color=COLORS[expert],lw=1.3,label="Time trialist")
        ax.plot(distance,power[sprinter],color=COLORS[sprinter],lw=1.35,ls=(0,(4,1.35)),label="Sprinter")
        ax.set(xlim=(-.1,21.6),ylim=(0,460),xticks=[0,5,10,15,20],yticks=[0,100,200,300,400])
        ax.text(0,1.165,name,transform=ax.transAxes,ha="left",va="bottom",weight="bold",fontsize=9.4)
        ax.legend(loc="lower left",bbox_to_anchor=(0,1.018),ncol=2,fontsize=7.4,
                  frameon=False,borderpad=0,handlelength=1.7,columnspacing=.9)
        ax.grid(axis="y",color="#DEDCDC",lw=.5,ls=(0,(2,2)))
        ax.set_axisbelow(True)
        ax.tick_params(width=.7,length=3,labelsize=7.8)
        for spine in ax.spines.values():
            spine.set(color="#000000",linewidth=.76)
    axes[0].set_ylabel("Power (W)",fontsize=9)
    fig.supxlabel("Distance (km)",fontsize=9,y=.035)
    export(fig,"variant.pdf")


if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf-8",newline="") as stream:
        rows=list(csv.DictReader(stream))
    distance=np.array([float(row["distance_km"]) for row in rows])
    power=np.array([[float(row[field+"_power_w_approx"]) for row in rows] for field in RIDERS])
    with plt.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42,"font.size":9}):
        faithful(distance,power)
        refined(distance,power)
