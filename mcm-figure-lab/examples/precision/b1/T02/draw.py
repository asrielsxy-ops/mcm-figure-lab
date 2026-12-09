"""Plot the digitized reference and independently tabulated Wordle position shares."""
import argparse
import csv
from pathlib import Path
import string
import unicodedata

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

POSITIONS=("first","second","third","fourth","fifth")
COLORS=("#ED7D31","#FFC000","#70AD47","#9E480E","#997300")
OUTCOMES=("try1","try2","try3","try4","try5","try6","X")


def table(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def count_positions(rows):
    counts=np.zeros((26,5),dtype=int)
    for row in rows:
        word=row["word"]
        if len(word)!=5 or sum(int(row[k]) for k in OUTCOMES)!=100:
            continue
        # The paper displays the 26 Latin letters; the worksheet spells contest 540 "naïve".
        word="".join(c for c in unicodedata.normalize("NFD",word) if not unicodedata.combining(c))
        for position,letter in enumerate(word):
            counts[string.ascii_lowercase.index(letter),position]+=1
    return counts


def render(values,out,faithful):
    fig,ax=plt.subplots(figsize=(7.8,4.14))
    fig.subplots_adjust(left=.116,right=.991,bottom=.23,top=.972)
    x=np.arange(26)
    bottoms=np.zeros(len(x))
    for idx,(position,color) in enumerate(zip(POSITIONS,COLORS)):
        bars=ax.bar(x,values[:,idx],bottom=bottoms,width=.40 if faithful else .61,
                    color=color,edgecolor="#fff9" if faithful else "white",
                    linewidth=.25 if faithful else .55,label=position,
                    hatch="------" if faithful else None)
        bottoms+=values[:,idx]
    ax.set(ylim=(0,100),xlim=(-.52,25.52),xticks=x,xticklabels=list(string.ascii_lowercase),
           yticks=np.arange(0,101,10 if faithful else 20))
    ax.set_ylabel("The ratio of each position" if faithful else "Share of occurrences",weight="bold")
    ax.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    if faithful:
        for side in ("top","left","right"): ax.spines[side].set_visible(False)
        ax.spines["bottom"].set(color="#BFBFBF",linewidth=1.2)
    else:
        for s in ax.spines.values(): s.set(color="black",linewidth=.72)
        ax.grid(axis="y",color="#D9D9D9",lw=.45,ls="--")
        ax.set_axisbelow(True)
    ax.tick_params(axis="both",length=0,pad=5)
    ax.legend(ncols=5,loc="upper center",bbox_to_anchor=(.5,-.142),frameon=False,
              handlelength=.9,columnspacing=.85,handletextpad=.28)
    name="faithful" if faithful else "improved"
    fig.savefig(out/(name+".pdf"))
    fig.savefig(out/(name+".png"),dpi=260)
    plt.close(fig)


def main(source,out):
    out.mkdir(parents=True,exist_ok=True)
    trace=table(source/"trace.csv")
    heights=np.array([[int(row[p+"_height_px"]) for p in POSITIONS] for row in trace])
    assert [r["letter"] for r in trace]==list(string.ascii_lowercase)
    assert np.all(heights.sum(axis=1)==294)
    counted=count_positions(table(source/"data.csv"))
    assert counted.sum()==176*5 and (counted.sum(axis=1)>0).all()
    plt.rcParams.update({"font.family":"DejaVu Serif","font.size":10,"pdf.fonttype":42,
                         "hatch.linewidth":.30})
    render(100*heights/294,out,True)
    render(100*counted/counted.sum(axis=1)[:,None],out,False)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    main(args.input,args.output)
