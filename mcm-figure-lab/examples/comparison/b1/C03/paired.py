"""Use the same C03 observations to rank within-condition finish-time ranges."""
import csv
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.transforms import blended_transform_factory


ROOT = Path(__file__).resolve().parent
SERIES = {
    "Olympic": ("#4d85bd", "o"),
    "UCI": ("#59a95a", "s"),
    "Own design": ("#f7903d", "D"),
}


def ranking():
    grouped = defaultdict(dict)
    with (ROOT/"data.csv").open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            courses = grouped[row["rider_condition"]]
            assert row["course"] not in courses
            courses[row["course"]] = int(row["minimum_time_s"])
    ranges = []
    for rider, times in grouped.items():
        assert times.keys() == SERIES.keys()
        fast, slow = min(times.values()), max(times.values())
        ranges.append({
            "rider": rider,
            "fastest": [course for course,t in times.items() if t == fast],
            "slowest": [course for course,t in times.items() if t == slow],
            "fastest_s": fast, "slowest_s": slow, "gap_s": slow - fast,
        })
    return sorted(ranges, key=lambda record: record["gap_s"])


def plot(records):
    with plt.rc_context({
        "font.family":"serif", "font.serif":["Times New Roman","STIXGeneral","DejaVu Serif"],
        "pdf.fonttype":42, "font.size":10.6, "figure.facecolor":"white",
        "axes.linewidth":.65,"axes.edgecolor":"#43474b", "axes.axisbelow":True,
    }):
        fig = plt.figure(figsize=(7.18,2.95))
        ax = fig.add_axes([.226,.185,.644,.61])
        ax.set_facecolor("#f1f5fa")
        ax.set_xlim(2150,4550)
        ax.set_ylim(len(records)-.52,-.48)
        ax.grid(axis="x", linestyle=(0,(3,3)), color="#bfc5cb", linewidth=.60)
        ax.tick_params(axis="x", direction="in", top=True, length=3)
        ax.tick_params(axis="y", left=False, length=0, pad=7)
        ax.set_yticks(range(len(records)), [r["rider"] for r in records])
        ax.set_xticks([2250,2750,3250,3750,4250])
        ax.set_xlabel("Finish time (s)",labelpad=4)
        legend = [
            Line2D([],[],color="none",marker=m,markerfacecolor=col,markeredgecolor="#304552",
                   markeredgewidth=.5,markersize=7,label=name)
            for name,(col,m) in SERIES.items()
        ]
        ax.legend(handles=legend,ncols=len(legend),loc="lower left",bbox_to_anchor=(0,1.055),
                  frameon=False, borderpad=0, borderaxespad=0, columnspacing=1.3,handlelength=.8,
                  handletextpad=.40)
        ax.text(1.097,1.081,"Gap (s)",transform=ax.transAxes,ha="center",va="bottom")
        at_row = blended_transform_factory(ax.transAxes, ax.transData)
        for row, record in enumerate(records):
            ax.hlines(row,record["fastest_s"],record["slowest_s"],colors="#657587",linewidth=1.5)
            for key in ("fastest","slowest"):
                # Each end of each of the four actual rows identifies one unique course.
                course, = record[key]
                fill, mark = SERIES[course]
                ax.plot(record[key+"_s"],row,linestyle="none",marker=mark,markersize=7.3,
                        markerfacecolor=fill,markeredgecolor="#304552",markeredgewidth=.55)
            ax.text(1.097,row,f"{record['gap_s']:,}",transform=at_row, ha="center",va="center",
                    fontweight="bold" if record["gap_s"] == records[0]["gap_s"] else "regular")
        fig.savefig(ROOT/"paired.pdf", metadata={"CreationDate":None,"ModDate":None})
        plt.close(fig)


if __name__ == "__main__":
    rows = ranking()
    assert [r["gap_s"] for r in rows] == [718,878,880,1994]
    plot(rows)
    report = {
        "question":"四个骑手条件中，最快与最慢的赛道相差多少，哪个条件差距最小？",
        "data":"data.csv", "data_sha256":sha256((ROOT/"data.csv").read_bytes()).hexdigest(),
        "mapping":"每行一个骑手条件，左端为其三条赛道中最快的用时，右端为最慢的用时。水平距离编码极差；行按极差由小到大排列。点形和原系列色共同指向赛道，右列标出极差的秒数。",
        "choice":"横向极差图既能显示极差排序，又保留最快与最慢对象和它们在共同秒数轴上的位置。两组只差 2 秒，右列数字使它们能精确区分。原题的 12 个数保留在同一张源表。",
        "results":rows,
        "reading":"计时赛专家最小（718 s）；男子组 878 s、冲刺型 880 s，二者只差 2 s；女子组最大（1994 s）。",
        "counting":"同一 C03 训练原图的换问练习，新增独立原图数为零。",
    }
    (ROOT/"paired.json").write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
