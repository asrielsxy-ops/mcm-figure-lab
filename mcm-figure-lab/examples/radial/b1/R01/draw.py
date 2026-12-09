"""Figure 7. Radar thresholds from Table 7, with separately recoverable published path radii."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Polygon, Rectangle
import numpy as np

HERE=Path(__file__).resolve().parent
OUTER=np.array([[425.58,99.45],[485.36,142.86],[462.54,213.13],[388.68,213.13],[365.83,142.86]])
CENTER=OUTER.mean(axis=0)
COLORS={"upper":"#E46C0A","lower":"#FFC000"}
NUMBERS={"upper":[(428.16,113.25),(467.03,140.62),(466.13,200.82),(370.75,205.94),(373.66,136.24)],
         "lower":[(416.75,133.29),(450.96,152.84),(439.23,191.53),(398.16,195.48),(383.42,154.76)]}
LABELS=[("Economy",405.48,94.11),("Society",487.75,145.36),("Environm",464.01,212.39),
        ("ent",478.60,224.47),("Politics",355.69,218.43),("OFI",346.53,145.36)]


def render(table,refined):
    x0,y0,x1,y1=(338,79,544,246) if refined else (340,80,526,244)
    fig=plt.figure(figsize=((x1-x0)/72,(y1-y0)/72))
    ax=fig.add_axes([0,0,1,1],xlim=(x0,x1),ylim=(y1,y0),aspect="equal")
    ax.axis("off")
    for ring in (.25,.50,.75,1.0):
        ax.add_patch(Polygon(CENTER+ring*(OUTER-CENTER),fill=False,edgecolor="#DADADA",lw=.75))
    for name,rows in table.items():
        ratio=np.array([float(row["published_value"])/.8 if refined else float(row["radius_outer_fraction"]) for row in rows])
        points=CENTER+ratio[:,None]*(OUTER-CENTER)
        ax.add_patch(Polygon(points,fill=False,edgecolor=COLORS[name],lw=2,joinstyle="round"))
        for i,(row,xy) in enumerate(zip(rows,NUMBERS[name],strict=True)):
            x,y=xy
            if refined and i==4 and name=="upper":
                x,y=368.5,134.5
            if refined and name=="lower":
                x,y=[(416.8,136.7),(430.8,159.2),(426.5,176.5),(407.4,183.5),(399.9,159.2)][i]
            ax.text(x,y,row["published_value"],fontsize=10.02,color="#3E3E3E",weight="bold")
    if not refined:
        ax.plot([376.3,382.5],[146.3,141.1],color="#AAA",lw=.75)
    for label,x,y in LABELS:
        if refined and label=="ent":continue
        if refined and label=="Environm":label,x,y="Environment",458.5,219.1
        ax.text(x,y,label,fontsize=10.5,color="#585958")
    legends=[("upper","General",379.9,387.41),("lower","Excellent",430.8,438.26)]
    if refined:
        legends=[("upper","Level 2 / 3",359,367),("lower","Level 1 / 2",439,447)]
    for name,word,bx,tx in legends:
        ax.add_patch(Rectangle((bx,234.1),5.25,5.2,fill=False,edgecolor=COLORS[name],lw=2,joinstyle="round"))
        ax.text(tx,239.96,word,fontsize=10.5,color="#585958")
    fig.savefig(HERE/("variant.pdf" if refined else "faithful.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as inp:
        source=list(csv.DictReader(inp))
    groups={name:sorted((r for r in source if r["series"]==name),key=lambda r:int(r["clockwise_axis"]))
            for name in ("upper","lower")}
    for rows in groups.values():
        assert [r["axis_name"] for r in rows]==["Economy","Society","Environment","Politics","OFI"]
    with plt.rc_context({"font.family":["Times New Roman","STIXGeneral"],"pdf.fonttype":42}):
        render(groups,False)
        render(groups,True)
