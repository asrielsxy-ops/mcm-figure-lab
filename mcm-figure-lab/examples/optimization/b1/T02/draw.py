"""Reconstruct the piecewise power prescription for the custom time-trial course."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
WIDTH_IN = 5.60
S = WIDTH_IN*72/1057
FONT = next(f for f in ("Arial","Liberation Sans","DejaVu Sans")
            if f in font_manager.get_font_names())


def abscissa(t):
    return 142+(878.5-142)*t/2500


def ordinate(power):
    return 534-(power-3)*(534-178)/3


def draw(rows, revised):
    with plt.rc_context({"font.family":FONT,"pdf.fonttype":42,"mathtext.fontset":"dejavusans"}):
        fig=plt.figure(figsize=(WIDTH_IN, WIDTH_IN*647/1057))
        ax=fig.add_axes((0,0,1,1),xlim=(0,1057),ylim=(647,0))
        ax.axis("off")
        neutral="#666666"
        ax.plot([124,982],[595,595],lw=1.65*S,color=neutral)
        ax.plot([142,142],[93,622],lw=1.65*S,color=neutral)
        for t in range(100,2801,100):
            px=abscissa(t)
            major=t%500==0
            ax.plot([px,px],[595,595-(10 if major else 6)],lw=1.6*S,color=neutral)
            if major:
                ax.text(px,618,str(t),ha="center",va="center",fontsize=26*S)
        for increment in range(12,34):
            value=increment/5
            py=ordinate(value)
            major=increment%5==0
            ax.plot([142,142+(10 if major else 5)],[py,py],lw=1.6*S,color=neutral)
            if major:
                ax.text(132,py,str(int(value)),ha="right",va="center",fontsize=26*S)
        ax.text(68,57,r"$P_{\mathrm{out}}$ (W/kg)",ha="left",va="center",fontsize=27*S)
        ax.text(1000,595,r"$t$ (s)",ha="left",va="center",fontsize=27*S)
        starts=[int(row["approx_start_s"]) for row in rows]
        stops=[int(row["approx_end_s"]) for row in rows]
        if starts[1:]!=stops[:-1]:
            raise ValueError("Each strategy interval must meet the following one")
        power=[float(row["power_w_per_kg"]) for row in rows]
        x=[abscissa(t) for t in starts+[stops[-1]]]
        y=[ordinate(p) for p in power+[power[-1]]]
        ax.step(x,y,where="post",color="#5A7DB2",lw=3.4*S,
                solid_capstyle="butt",solid_joinstyle="miter")
        labels={"Uphill":(317,198),"D":(500,547),"C":(559,343),
                "A":(768,471),"Downhill":(853,317)}
        for name,(x,y) in labels.items():
            ax.text(x,y,name,ha="center",va="center",fontsize=30*S,
                    fontweight="bold" if revised and name=="A" else "normal")
        fig.savefig(HERE/("variant.pdf" if revised else "faithful.pdf"),
                    metadata={"CreationDate":None,"ModDate":None})
        plt.close(fig)


if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        data=list(csv.DictReader(f))
    draw(data,False)
    draw(data,True)
