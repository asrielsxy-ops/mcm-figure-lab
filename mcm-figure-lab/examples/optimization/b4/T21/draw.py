"""Compare three segment power schedules on a common distance scale."""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
with (HERE/"data.csv").open(encoding="utf-8-sig") as stream:
    table = [{name:float(v) for name,v in r.items()} for r in csv.DictReader(stream)]
assert all(a["to_km"] == b["from_km"] for a,b in zip(table,table[1:]))
roles = [("sprinter_w","Sprinter","#0072bd"),
         ("time_specialist_w","Time Specialist","#d95319"),
         ("female_w","Female bicyclist","#edb120")]


def transition_path(column, ramp_width):
    x,y = [table[0]["from_km"]],[table[0][column]]
    for a,b in zip(table,table[1:]):
        edge = a["to_km"]
        x.extend([edge-ramp_width/2,edge+ramp_width/2])
        y.extend([a[column],b[column]])
    return x+[table[-1]["to_km"]],y+[table[-1][column]]


def draw(mode):
    faithful = mode=="faithful"
    fig,ax = plt.subplots(figsize=(160/25.4,(77 if faithful else 74)/25.4))
    fig.subplots_adjust(left=.127 if faithful else .102,right=.925 if faithful else .972,
                        bottom=.162 if faithful else .18,top=.9 if faithful else .858)
    for name,label,color in roles:
        x,y = transition_path(name,.1 if faithful else 0.)
        if not faithful and name=="time_specialist_w":
            label="Time-trial specialist"
        if not faithful and name=="female_w":
            label="Female cyclist"
        ax.plot(x,y,label=label,color=color,lw=1.15,solid_capstyle="butt")
    ax.set(xlim=(0,45),ylim=(150,600),xticks=np.arange(0,46,5),yticks=np.arange(150,601,50))
    ax.set_xlabel("distance / km" if faithful else "Distance (km)",labelpad=1.5)
    ax.set_ylabel("Power / W" if faithful else "Power (W)",labelpad=2.3)
    ax.tick_params(direction="in",length=4 if faithful else 2.8,width=.8,pad=3)
    if faithful:
        ax.spines[["top","right"]].set_visible(False)
        ax.set_title("Power-distance",fontsize=14,pad=1)
        ax.legend(loc="upper right",bbox_to_anchor=(.954,1.075),frameon=True,fancybox=False,
                  edgecolor="#151515",framealpha=1,borderpad=.18,labelspacing=.10,
                  handlelength=1.5,handletextpad=.25,fontsize=9.3)
    else:
        fig.legend(*ax.get_legend_handles_labels(),loc="upper center",bbox_to_anchor=(.538,.992),
                   ncols=3,frameon=False,columnspacing=1.6,handlelength=1.7,fontsize=8.5)
        high = [r for r in table if r["sprinter_w"]>r["time_specialist_w"]]
        seen = set()
        for row in high:
            power=row["sprinter_w"]
            if power in seen:
                continue
            seen.add(power)
            mid=(row["to_km"]+row["from_km"])/2
            ax.annotate(f"≈{round(power/10)*10} W",(mid,power),xytext=(0,4),
                        textcoords="offset points",ha="center",va="bottom",
                        fontsize=8.2,color=roles[0][2])
    fig.savefig(HERE/f"{mode}.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with plt.rc_context({"font.family":["Times New Roman","DejaVu Serif"],"pdf.fonttype":42,
                         "font.size":10,"axes.edgecolor":"#161616","axes.linewidth":.85}):
        for version in ["faithful","variant"]:
            draw(version)
