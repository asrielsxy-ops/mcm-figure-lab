"""Reproduce a sensitivity example from its numerical table; original artwork is not required."""
import argparse
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

def framed(ax):
    for side in ax.spines.values():
        side.set(color="black",linewidth=.7)
    ax.tick_params(length=3,width=.6)

def topkey(ax,columns):
    ax.legend(loc="lower center",bbox_to_anchor=(.5,1.01),frameon=False,ncol=columns,
              handlelength=1.6,columnspacing=1.2,fontsize=7.5)

def ordinary(compact=False):
    fig,ax=plt.subplots(figsize=(160/25.4,(82 if compact else 91)/25.4))
    fig.subplots_adjust(left=.105,right=.97,top=.86,bottom=.17)
    return fig,ax

def temperature(rows,faithful):
    fig,ax=ordinary()
    x=[float(r["temperature_C"]) for r in rows];y=[float(r["time_effect_pct"]) for r in rows]
    ax.plot(x,y,color="#fa470b",lw=1.25)
    colors=list(plt.get_cmap("tab10").colors)
    ax.scatter(x,y,c=[colors[i%10] for i in range(len(x))],s=22 if faithful else 13)
    if not faithful: ax.axhline(0,color="#999999",lw=.65,ls="--",zorder=0)
    ax.set(xlabel="temperature(°C)" if faithful else "Temperature (°C)",ylabel="deviation(%)" if faithful else "Time effect (%)",ylim=(-.18,.165),xlim=(14.5,25.5),xticks=[16,18,20,22,24])
    framed(ax);return fig

def water(rows,faithful):
    fig,ax=ordinary(True)
    for label,c in zip(["Population","Agricultural","Industrial"],["#0072BD","#D95319","#EDB120"]):
        group=[r for r in rows if r["factor"]==label]
        for i,run in enumerate(dict.fromkeys(r["visible_segment"] for r in group)):
            subset=[r for r in group if r["visible_segment"]==run]
            ax.plot([float(r["perturbation"]) for r in subset],[float(r["days"]) for r in subset],lw=2,c=c,
                    label=("Perturbation of the "+label if faithful else label) if i==0 else None)
    ax.set(ylim=(19,24),yticks=range(19,25),xlim=(-.2,.2),xticks=np.linspace(-.2,.2,9),xlabel=r"$\sigma$" if faithful else "Demand perturbation (%)",ylabel="Days the Model Lasts / Day" if faithful else "Days without extra water")
    if faithful:ax.legend(loc="upper right",fancybox=False,fontsize=7.2)
    else:
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f"{100*x:.0f}"))
        topkey(ax,3)
    framed(ax);return fig

def light(rows,faithful):
    fig,ax=ordinary()
    for label,c in zip(["L","H","BD","Angle"],["#4472c4","#ed7d31","#a5a5a5","#ffc000"]):
        g=[r for r in rows if r["factor"]==label]
        ax.plot([float(r["perturbation_pct"]) for r in g],[float(r["risk_score"]) for r in g],
                lw=2.4 if faithful else 1.7,c=c,label=label if label!="Angle" else "angle")
    ax.set(xlabel="float percentage" if faithful else "Change from baseline (%)",ylabel="risk score" if faithful else "Risk score",xlim=(-10.5,10.5),xticks=range(-10,11,2),ylim=(1.14,1.345),yticks=np.arange(1.14,1.341,.02))
    ax.grid(axis="y",lw=.6,color="#d5d5d5");ax.set_axisbelow(True)
    if faithful:
        fig.subplots_adjust(bottom=.29,top=.94)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.24),ncol=4,frameon=False)
        for s in ax.spines.values():s.set_visible(False)
        ax.tick_params(length=0)
    else:
        topkey(ax,4);framed(ax)
    return fig

def fairness(rows,faithful):
    fig,ax=ordinary(True)
    for change,color,m in [(0,"#5b9bd5","D"),(5,"#ed7d31","s"),(-5,"#a5a5a5","^")]:
        data=[r for r in rows if int(r["gdp_per_capita_change_pct"])==change]
        ax.plot([int(r["year"]) for r in data],[float(r["fairness_score"]) for r in data],color=color,marker=m,lw=1.6,ms=4,label={0:"The original",5:"Increase by 5% of GDP",-5:"Decrease by 5% of GDP"}[change] if faithful else {0:"Baseline",5:"GDP per capita +5%",-5:"GDP per capita −5%"}[change])
    ax.set(xticks=range(2016,2021),ylabel="FA",yticks=np.arange(.43,.471,.01),ylim=(.43,.47),xlim=(2015.55,2020.45))
    ax.set_axisbelow(True);ax.grid(axis="y",color="#b6b6b6",lw=.55)
    if faithful:
        for side in ["top","right"]:ax.spines[side].set_visible(False)
        fig.subplots_adjust(bottom=.26)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.15),ncol=3,frameon=False,fontsize=7)
    else:
        topkey(ax,3);framed(ax)
    return fig

def word(rows,faithful):
    fig=plt.figure(figsize=(160/25.4,82/25.4))
    ax=fig.add_axes([.076,.20,.32,.60],projection="polar")
    bx=fig.add_axes([.495,.25,.439,.56]);rx=bx.twinx()
    vals=[[float(r[k]) for r in rows] for k in ("original_pct","perturbed_pct","printed_delta_right_scale")]
    cats=[r["result"] for r in rows];angles=np.linspace(0,2*np.pi,7,endpoint=False);ac=np.r_[angles,angles[0]]
    ax.set_theta_offset(np.pi/2);ax.set_theta_direction(-1)
    ax.set_ylim(0,35);ax.set_yticks(range(7,36,7),[f"{y}%" for y in range(7,36,7)],fontsize=5)
    ax.set_xticks(angles,cats,fontsize=6);ax.tick_params(axis="x",pad=1)
    ax.spines["polar"].set(color="#adbaca",linewidth=.5);ax.xaxis.grid(False);ax.yaxis.grid(False)
    for j in range(1,6):
        theta=np.linspace(0,2*np.pi,300);ax.fill_between(theta,(j-1)*7,j*7,color="#f3f6fa" if j%2==0 else "#ffffff",zorder=0)
    colors=["#4472c4","#ed7d31"];labels=["Original","Word frequency + noise"]
    for i,(values,color,label) in enumerate(zip(vals[:2],colors,labels)):
        ax.plot(ac,np.r_[values,values[0]],lw=.85,color=color,label=label)
        bx.bar(np.arange(7)+(i-.5)*.33,values,.33,color=color,label=label)
    rx.plot(range(7),vals[2],color="#777777",lw=1.0,label="Δ (right)")
    bx.set(xticks=range(7),xticklabels=["1","2","3","4","5","6","X"],xlabel="Reported result (tries)",ylim=(0,35),yticks=range(0,36,5))
    bx.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:f"{y:.0f}%"));rx.set_ylim(-3,4);rx.set_yticks(range(-3,5));rx.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:f"{y:.0f}%"))
    bx.tick_params(labelsize=5.8);rx.tick_params(labelsize=5.8);bx.grid(axis="y",color="#d8d8d8",lw=.5);bx.set_axisbelow(True)
    h,l=bx.get_legend_handles_labels();hh,ll=rx.get_legend_handles_labels()
    if faithful:
        ax.legend(loc="lower center",bbox_to_anchor=(.68,1.13),frameon=False,fontsize=6)
        bx.legend(h+hh,["original data","Word Frequency with Gaussian Noise","Δ (R)"],loc="upper center",bbox_to_anchor=(.5,-.18),ncol=3,frameon=False,fontsize=4.4,columnspacing=.6,handlelength=1)
    else:
        fig.legend(h+hh,l+ll,loc="lower center",bbox_to_anchor=(.56,.04),ncol=3,frameon=False,fontsize=7)
    return fig

def reservoir(rows,faithful):
    fig,ax=ordinary()
    for key,c,sty,m in zip("abc",["#f40000","#008000","#0000fb"],["-","--","-."],["o","*","D"]):
        x=np.array([float(r["input_reduction_pct"]) for r in rows]);y=np.array([float(r[key+"_response_pct"]) for r in rows])
        ax.plot(x/(100 if faithful else 1),y/(100 if faithful else 1),color=c,ls=sty,lw=1.5,marker=m,ms=4,label=key)
    ax.set(xlabel="Left variable change rate" if faithful else "Input reduction (%)",ylabel="Right variable change rate" if faithful else "Output change magnitude (%)",ylim=(0,.70 if faithful else 70))
    if faithful:ax.legend(loc="upper left",fontsize=8,fancybox=False)
    else:ax.set_xticks([10,15,20,25,30]);topkey(ax,3)
    framed(ax);return fig

PLOTS=dict(zip(["S01","S02","S03","S04","S05","S06"],[temperature,water,light,fairness,word,reservoir]))
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("case",choices=PLOTS);parser.add_argument("--output",type=Path);args=parser.parse_args()
    path=Path(__file__).resolve().parent/args.case
    out=args.output or path;out.mkdir(parents=True,exist_ok=True)
    with (path/"data.csv").open(encoding="utf-8-sig") as f:rows=list(csv.DictReader(f))
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":8.5,"pdf.fonttype":42,"axes.unicode_minus":False}):
        for name in ["faithful","variant"]:
            fig=PLOTS[args.case](rows,name=="faithful")
            fig.savefig(out/(name+".pdf"),metadata={"CreationDate":None,"ModDate":None});plt.close(fig)
