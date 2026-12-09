"""Render the published row-normalized design and the common-scale comparison."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent
FIELDS = ("investment_billion_USD", "expected_income_billion_USD", "expected_profit_billion_USD")
LABELS = ("Investment", "Expected income", "Expected profit")
COLORS = ("#EE7E2D", "#FFC100", "#70AE45")


def frame(ax):
    for spine in ax.spines.values():
        spine.set(visible=True, color="black", linestyle="-", linewidth=.8, alpha=1)


def draw(records, normalized):
    amounts = np.array([[float(row[f]) for f in FIELDS] for row in records])
    y = np.arange(len(records))
    height = 62 if normalized else 102
    fig, ax = plt.subplots(figsize=(160 / 25.4, height / 25.4))
    fig.subplots_adjust(left=.18, right=.982, top=.82 if normalized else .89,
                        bottom=.045 if normalized else .15)
    ax.set(ylim=(len(records)-.5, -.5), yticks=y,
           yticklabels=[row["candidate"] for row in records])
    ax.tick_params(axis="y", length=0, pad=5)
    frame(ax)
    if normalized:
        widths = amounts / amounts.sum(axis=1, keepdims=True)
        start = np.zeros(len(y))
        for col,(field,label,color) in enumerate(zip(FIELDS, LABELS, COLORS)):
            ax.barh(y, widths[:,col], left=start, height=.64, color=color, label=label)
            for i, row in enumerate(records):
                ax.text(start[i] + widths[i,col]/2, y[i], row[field],
                        ha="center", va="center", fontsize=6.65, color="white")
            start += widths[:,col]
        ax.set(xlim=(0,1), xticks=[])
        for edge in y[:-1]+.5:
            ax.axhline(edge, color="#d7d7d7", lw=.5)
    else:
        for col,(label,color) in enumerate(zip(LABELS,COLORS)):
            ax.barh(y + (col-1)*.22, amounts[:,col], height=.195, color=color,
                    label=label, zorder=2)
        ax.set(xlim=(0,300), xticks=np.arange(0,301,50),
               xlabel="Amount (billion USD)")
        ax.grid(axis="x", color="#e3e3e3", linewidth=.45, zorder=0)
        for cap in (95,100):
            feasible = np.flatnonzero(amounts[:,0] <= cap)
            i = feasible[np.argmax(amounts[feasible,2])]
            ax.annotate(f"{amounts[i,2]:.2f}  (cap {cap})", (amounts[i,2],y[i]+.22),
                        xytext=(3,0),textcoords="offset points",ha="left",va="center",fontsize=7)
    ax.legend(loc="lower left",bbox_to_anchor=(0,1.017),borderaxespad=0,frameon=False,
              ncol=3,fontsize=7.6,handlelength=1.4,handletextpad=.5,columnspacing=1.5)
    fig.savefig(ROOT/("paper-layout.pdf" if normalized else "chart.pdf"),
                metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with (ROOT/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        data=list(csv.DictReader(f))
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":8,"pdf.fonttype":42}):
        draw(data,True)
        draw(data,False)
