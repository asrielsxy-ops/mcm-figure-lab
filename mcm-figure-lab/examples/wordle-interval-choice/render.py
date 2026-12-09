"""Build two views of the same seven predictions, with and without intervals."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
PAPER = "https://reformship.github.io/pages/3competition/4mcm/MCM%20Outstanding/2023/C/2307166.pdf#page=20"
INK = "#1A3443"
MUTED = "#4F646C"
POINT = "#076D73"
INTERVAL = "#288C91"


def read_estimates(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if [r["tries"] for r in rows] != ["1","2","3","4","5","6","X"]:
        raise ValueError("Expected the seven ordered outcome categories 1 to 6, then X.")
    cols = [[float(r[key]) for r in rows] for key in ("bar_pct","lower95_pct","upper95_pct")]
    if not all(0 <= a <= b <= c <= 100 for b,a,c in zip(*cols)):
        raise ValueError("Every point must lie between its lower and upper endpoints.")
    return [r["tries"] for r in rows], *cols


def render(data, dest, preview=None, english=True):
    labels, center, low, high = read_estimates(data)
    available = {f.name for f in font_manager.fontManager.ttflist}
    cjk = next((name for name in ["Microsoft YaHei","Noto Sans CJK SC","Source Han Sans SC","PingFang SC","SimHei"]
                if name in available), None)
    if not english and not cjk:
        raise ValueError("Chinese output requires an installed Chinese font.")
    use_cn = not english
    def tr(cn, en):
        return cn if use_cn else en
    peak=max(range(len(labels)),key=center.__getitem__)
    outcome=labels[peak]
    peak_cn="未在六次内猜中" if outcome=="X" else f"{outcome} 次猜中"
    peak_en="Not solved" if outcome=="X" else f"{outcome} guesses"
    fonts = [cjk, "DejaVu Sans"] if use_cn else ["DejaVu Sans"]
    parameters = {"font.family":fonts,"font.size":10,"pdf.fonttype":42,
                  "text.color":INK,"axes.labelcolor":MUTED,"xtick.color":MUTED,"ytick.color":INK}
    with plt.rc_context(parameters):
        fig = plt.figure(figsize=(11.0,7.3),facecolor="white")
        def text(x,y,s,sz=10,color=INK,weight="normal"):
            fig.text(x,y,s,fontsize=sz,color=color,fontweight=weight,va="top")
        def rule(y):
            fig.add_artist(Line2D([.066,.95],[y,y],color="#C6D5D9",lw=.8,transform=fig.transFigure))

        text(.066,.956,tr("哪一档最常见？预测有多不确定？",
                         "Which outcome is most likely? How uncertain is it?"),20,weight="bold")
        text(.066,.894,tr("Wordle 目标词 EERIE。两图使用相同的七个预测占比，右图为每个估计值加上区间。",
                         "For EERIE, both views show the same seven predicted shares. The right view adds an interval to each estimate."),10.7,MUTED)
        rule(.852)
        text(.066,.817,tr("A   比较点预测","A   Compare point estimates"),14,weight="bold")
        text(.536,.817,tr("B   查看预测区间","B   Inspect the intervals"),14,weight="bold")
        axes = [fig.add_axes([x,.350,.361,.390]) for x in (.117,.587)]
        for i,ax in enumerate(axes):
            ax.set_axisbelow(True)
            ax.xaxis.grid(True,color="#D4E0E3",linewidth=.65)
            ax.yaxis.grid(False)
            ax.set_xticks([0,10,20,30,40])
            ax.set_yticks(range(7),labels)
            ax.set_xlim(-.8,40.4)
            ax.set_ylim(6.45,-.55)
            ax.set_xlabel(tr("报告占比（%）","Share of reported outcomes (%)"),labelpad=5,fontsize=9)
            ax.tick_params(axis="y",length=0,pad=7)
            ax.tick_params(axis="x",length=0,pad=6)
            for spine in ax.spines.values():
                spine.set_visible(False)
            if i==1:
                for y,(a,b) in enumerate(zip(low,high)):
                    ax.hlines(y,a,b,color=INTERVAL,linewidth=2,zorder=2)
                    ax.vlines([a,b],y-.10,y+.10,color=INTERVAL,linewidth=1,zorder=2)
            ax.scatter(center,range(7),s=44,facecolor=POINT,edgecolor="white",linewidth=.75,zorder=3)
        text(.066,.260,tr(f"{peak_cn}占比最高，点预测约为 {center[peak]:.1f}%。",
                         f"{peak_en} has the largest point estimate, about {center[peak]:.1f}%."),9.6)
        text(.536,.260,tr(f"{peak_cn}的点估计相同，区间约为 {low[peak]:.1f}%–{high[peak]:.1f}%。",
                         f"At {peak_en.lower()}, the interval extends from {low[peak]:.1f}% to {high[peak]:.1f}%."),9.6)
        text(.066,.213,tr("1–6 表示猜中所用次数；X 表示六次内未猜中。",
                         "1–6 denotes guesses to solve. X means not solved within six tries."),8.8,MUTED)
        rule(.171)
        text(.066,.146,tr("数字按原图独立读数。点和线段的端点均近似至 0.1 个百分点；原图 1 像素约为 0.075 个百分点。",
                         "Points and endpoints were digitized, then rounded to 0.1 percentage point. One source pixel corresponds to ~0.075 point."),8.5,MUTED)
        text(.066,.108,tr("右图的线段表示作者报告的 bootstrap 95% 区间。读图精度描述的是从图像提取数值时的分辨率。",
                         "Segments show the authors’ bootstrap 95% intervals. Digitization precision describes the resolution of reading the source image."),8.5,MUTED)
        src = tr("依据 2023 MCM C 题 2307166 队图 11（文内第 19 页，PDF 第 20 页）。本页为重新设计的选图示范。",
                 "Source: 2023 MCM C, Team 2307166, Fig. 11 (printed p. 19, PDF p. 20). This page is an original chart-choice demonstration.")
        link=fig.text(.066,.057,src,fontsize=8.0,color=MUTED,va="top")
        link.set_url(PAPER)
        dest.parent.mkdir(parents=True,exist_ok=True)
        fig.savefig(dest,metadata={"Title":"EERIE: point estimates and intervals for the same predictions","Subject":"Original chart comparison using digitized estimates"})
        if preview:
            preview.parent.mkdir(parents=True,exist_ok=True)
            fig.savefig(preview,dpi=145,facecolor="white")
        plt.close(fig)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=HERE/"estimates.csv")
    p.add_argument("--output",type=Path,default=HERE/"matched-evidence.pdf")
    p.add_argument("--preview",type=Path)
    language=p.add_mutually_exclusive_group()
    language.add_argument("--english",dest="english",action="store_true",help="Use English (default).")
    language.add_argument("--chinese",dest="english",action="store_false",help="Use Chinese for a Chinese teaching sheet.")
    p.set_defaults(english=True)
    args=p.parse_args()
    render(args.data,args.output,args.preview,args.english)
