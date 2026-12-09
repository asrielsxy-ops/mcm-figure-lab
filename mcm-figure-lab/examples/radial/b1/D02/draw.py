"""Rebuild Figure 8 using measured parent angles and printed within-state percentages."""
import csv
import math
from pathlib import Path
from itertools import groupby
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Wedge, Circle

HERE = Path(__file__).resolve().parent
CX,CY,R,INNER = 513.5,394,312.5,204.5
# Text baselines and leader elbows in native source-image coordinates, ordered
# residential/agriculture/industry within each state.
LABELS = {
    "California":[(246,708,260,708,"right"),(215,229,103,229,"right"),(278,83,285,81,"right")],
    "New Mexico":[(856,165,843,164,"left"),(884,236,864,235,"left"),(889,299,875,298,"left")],
    "Colorado":[(920,363,914,363,"left"),(902,412,894,412,"left"),(893,453,887,453,"left")],
    "Arizona":[(893,521,881,520,"left"),(872,574,860,573,"left"),(832,632,820,630,"left")],
    "Wyoming":[(842,683,829,683,"left"),(849,739,843,739,"left"),(814,745,720,721,"right")],
}
STATE_LABELS = {"California":(435,381),"New Mexico":(641,338),"Colorado":(662,390),
                "Arizona":(642,451),"Wyoming":(606,516)}
# Short columns keep each state and its three source values adjacent.
GROUP_LABELS = {"New Mexico":(868,30),"Colorado":(892,213),"Arizona":(888,397),
                "Wyoming":(856,591),"California":(6,70)}


def point(angle, radius):
    t=math.radians(angle)
    return CX+radius*math.cos(t),CY+radius*math.sin(t)


def groups_from(rows):
    groups=[(key,list(group)) for key,group in groupby(rows,lambda r:r["state"])]
    assert len(groups)==5
    for name,group in groups:
        assert len(group)==3 and abs(sum(float(r["within_parent_printed_percent"]) for r in group)-100)<.001
        assert abs(float(group[0]["parent_start_deg"])-float(group[0]["child_start_deg"])) < .0002
        assert abs(float(group[-1]["parent_end_deg"])-float(group[-1]["child_end_deg"])) < .0002
    assert abs(sum(float(g[0]["parent_end_deg"])-float(g[0]["parent_start_deg"]) for _,g in groups)-360)<.001
    return groups


def draw(rows, enhanced):
    groups=groups_from(rows)
    fig=plt.figure(figsize=(8,8*784/1168))
    ax=fig.add_axes([0,0,1,1]);ax.set(xlim=(0,1168),ylim=(784,0),aspect="equal")
    ax.axis("off")
    dark="#414141"
    def line(xy,color="#9d9d9d",width=.65):
        x,y=zip(*xy);ax.plot(x,y,color=color,lw=width,zorder=3)
    if not enhanced:
        ax.add_patch(Circle((CX+2,CY+4),R,color="#dfdfdf",lw=0))
    for name,group in groups:
        a,b=(float(group[0][k]) for k in ["parent_start_deg","parent_end_deg"])
        for row in group:
            c,d=(float(row[k]) for k in ["child_start_deg","child_end_deg"])
            ax.add_patch(Wedge((CX,CY),R,c,d,width=R-INNER+.4,fc=row["source_child_fill"],ec="none",lw=0))
        ax.add_patch(Wedge((CX,CY),INNER,a,b,fc=group[0]["source_parent_fill"],ec="none",lw=0))
    if not enhanced:
        for name,group in groups:
            ax.text(*STATE_LABELS[name],name,ha="center",va="center",fontsize=15.0,
                    weight="bold",color=dark)
            for row,(x,y,ex,ey,align) in zip(group,LABELS[name]):
                mid=(float(row["child_start_deg"])+float(row["child_end_deg"]))/2
                anchor=point(mid,R)
                if name=="California" and row["sector"]=="Agriculture":
                    line([anchor,(112,250)])
                elif name=="Wyoming" and row["sector"]=="Industry":
                    line([anchor,(720,721)])
                else:
                    tip=(x-6 if align=="left" else x+6,y)
                    line([anchor,(ex,ey),tip])
                sector="Residental" if row["sector"]=="Residential" else row["sector"]
                ax.text(x,y,f"{sector} {float(row['within_parent_printed_percent']):.1f}%",
                        ha=align,va="center",fontsize=15.1,color=dark)
    else:
        for name,group in groups:
            a,b=(float(group[0][k]) for k in ["parent_start_deg","parent_end_deg"])
            pct=float(group[0]["parent_share_approx_percent"])
            x,y=GROUP_LABELS[name]; mid=(a+b)/2
            head=f"{name}  ≈{pct:.1f}%"
            ax.text(x,y,head,weight="bold",ha="left",va="center",color=dark,fontsize=12.3)
            for i,row in enumerate(group):
                ax.text(x,y+34+i*28,row["sector"],ha="left",va="center",fontsize=10.7,color=dark)
                ax.text(x+231,y+34+i*28,f"{float(row['within_parent_printed_percent']):.1f}%",
                        ha="right",va="center",fontsize=10.7,color=dark)
            if name=="California":
                line([point(mid,R), (190,178), (174,178)])
            else:
                anchor=point(mid,R)
                line([anchor,(x-29,y), (x-9,y)])
        ax.text(CX-57,CY,"California",ha="center",va="center",weight="bold",fontsize=13.0,color="#2e443b")
    fig.savefig(HERE/("variant.pdf" if enhanced else "faithful.pdf"),
                metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        data=list(csv.DictReader(f))
    with plt.rc_context({"font.family":["Calibri","DejaVu Sans"],"pdf.fonttype":42}):
        draw(data,False)
        draw(data,True)
