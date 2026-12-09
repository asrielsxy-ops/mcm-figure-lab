"""Rebuild the four-panel sensitivity figure from data.csv in the same directory."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_hex, to_rgb
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter
from matplotlib.offsetbox import AnnotationBbox, HPacker, TextArea, VPacker

HERE = Path(__file__).resolve().parent
META = {"CreationDate": None, "ModDate": None}
PANELS = [10,20,50,100]


def read():
    with (HERE/"data.csv").open(encoding="utf-8-sig") as f:
        all_rows=list(csv.DictReader(f))
    return {p:[r for r in all_rows if int(r["disturbance_setting_pct"])==p] for p in PANELS}


def series(ax,rows):
    xs=np.array([int(r["trial"]) for r in rows])
    ys=np.array([float(r["terminal_value_usd"]) if r["terminal_value_usd"] else np.nan for r in rows])/10000
    ref=float(rows[0]["reference_usd"])/10000
    ink="#71ACCF"
    orange="#DE987E"
    ax.plot([1,50],[ref,ref], color=orange, lw=.51,zorder=1)
    ax.plot(xs,ys,color=ink,lw=.53,zorder=2)
    for row in rows:
        for (x1,y1),(x2,y2) in json.loads(row["visible_transition_endpoints"] or "[]"):
            ax.plot([x1,x2],[y1/10000,y2/10000],lw=.53,color=ink,zorder=2)


def frame(ax,source=False):
    for spine in ax.spines.values():
        spine.set_color("#353535" if source else "#202020")
        spine.set_linewidth(.48 if source else .72)
    ax.tick_params(direction="in",length=2.2, width=.48, labelsize=6.45 if source else 7.3,
                   pad=2,top=True,right=True)
    ax.set_facecolor("white")


def source_cursor(ax,x,y,display,box_xy):
    def label(word,number):
        return HPacker(children=[TextArea(word+" ",textprops={"size":5.25,"color":"#333333"}),
                                  TextArea(number,textprops={"size":5.25,"color":"#157DAE","weight":"bold"})],
                       align="baseline",pad=0,sep=0)
    text=VPacker(children=[label("X",str(x)),label("Y",display)],align="left",pad=0,sep=.6)
    # The source attaches the tip box to a cursor. The horizontal-line cursor
    # identifies the reference line, which can differ from that trial's response.
    box=AnnotationBbox(text,box_xy,xycoords="axes fraction",box_alignment=(0,1),
                       pad=.19,frameon=True,annotation_clip=False,
                       bboxprops={"boxstyle":"square,pad=.18","facecolor":"#F9F9FB",
                                  "edgecolor":"#A5A6A8","linewidth":.45},zorder=4)
    ax.add_artist(box)
    ax.scatter([x],[y],s=5.9,facecolor="#161510",edgecolor="#B9AA7F",linewidth=.25,zorder=5,clip_on=False)


def render(data):
    fig=plt.figure(figsize=(160/25.4,132/25.4),facecolor="white")
    top=np.array(to_rgb("#7931B0"));bottom=np.array(to_rgb("#582380"))
    # The PDF's purple outer frame is shaded. These adjacent vector strips retain
    # that appearance without adding a raster layer to the deliverable.
    fig.add_artist(Rectangle((.005,.006),.990,.988,transform=fig.transFigure,
                             facecolor=to_hex(bottom),edgecolor="none",zorder=0))
    for i in range(60):
        c=to_hex(bottom+(top-bottom)*i/59)
        fig.add_artist(Rectangle((.005,.006+i*.01646),.990,min(.021,.988-i*.01646),transform=fig.transFigure,
                                 facecolor=c,edgecolor="none",zorder=0))
    fig.add_artist(Rectangle((.050,.052),.909,.894,transform=fig.transFigure,
                             facecolor="#F0F0F0",edgecolor="none",zorder=.5))
    geometry=[(.084,.534,.410,.383),(.529,.533,.402,.385),
              (.088,.092,.402,.380),(.532,.094,.398,.382)]
    # Tag coordinates are in each subplot's axes fraction, independent of trial values.
    boxes={10:{6:(.130,.215),31:(.627,.972),42:(.672,.530)},
           20:{10:(.203,.985),26:(.525,.141),45:(.734,.777)},
           50:{20:(.409,.870),22:(.450,.235),42:(.675,.746)},
           100:{7:(.147,.870),29:(.591,.168),25:(.513,.644)}}
    for p,position in zip(PANELS,geometry):
        rows=data[p];ax=fig.add_axes(position,zorder=1)
        lo=float(rows[0]["source_window_low_usd"])/10000
        hi=float(rows[0]["source_window_high_usd"])/10000
        tick_gap={10:.05,20:.2,50:.5,100:.5}[p]
        ax.set(xlim=(0,50),ylim=(lo,hi),xticks=range(0,51,5),yticks=np.arange(lo,hi+tick_gap/2,tick_gap))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f"{v:.2f}".rstrip("0").rstrip(".")))
        ax.text(.0,1.006,"×10⁴",transform=ax.transAxes,va="bottom",fontsize=6.2)
        frame(ax,True);series(ax,rows)
        right=p in [20,100]
        ax.text(.978 if right else .043,.937,f"{p}%",transform=ax.transAxes,fontsize=9.1,
                weight="bold",ha="right" if right else "left",va="top",zorder=5)
        for r in rows:
            if r["source_mark"]:
                x=int(r["trial"])
                raw=r["reference_usd"] if r["source_mark"]=="reference" else r["terminal_value_usd"]
                value=float(raw)
                source_cursor(ax,x,value/10000,f"{value:.2f}".rstrip("0").rstrip("."),boxes[p][x])
    fig.text(.026,.534,"Price/U.S.dallors",rotation=90,ha="center",va="center",color="white",weight="bold",size=9.5)
    fig.text(.505,.018,"Time/freq",ha="center",va="bottom",color="white",weight="bold",size=9.5)
    for filename in ["faithful.pdf", "variant.pdf"]:
        fig.savefig(HERE/filename, metadata=META)
    plt.close(fig)


if __name__=="__main__":
    with plt.rc_context({"pdf.fonttype":42,"font.family":"Arial","font.size":8}):
        observations=read()
        render(observations)
