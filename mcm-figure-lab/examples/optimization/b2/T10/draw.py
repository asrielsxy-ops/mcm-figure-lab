"""Reproduce the five annual values per variable reported in Table 3."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter, FixedLocator
import numpy as np

HERE=Path(__file__).resolve().parent
PURPLE="#A642FE"
REVENUE="#7ED321"
BLUE="#4A90E2"
TURQUOISE="#50E3C2"
LIME="#B8E986"


def draw(improved):
    with (HERE/"data.csv").open(encoding="utf8",newline="") as f:
        records=list(csv.DictReader(f))
    val=lambda key: [float(row[key]) for row in records]
    year=val("year")
    crop_top = 54 if improved else 0
    height = 833 - crop_top
    fig=plt.figure(figsize=(160/25.4,160/25.4*height/1033))
    positions=[(91,90),(607,90),(91,474),(607,474)]
    axes=[]
    for x,y in positions:
        ax=fig.add_axes([x/1033,1-(y-crop_top+313)/height,410/1033,313/height])
        axes.append(ax)
        ax.set_xlabel("Year",fontsize=6.1,labelpad=1)
        ax.set_axisbelow(True)
        ax.grid(color="#aeaeae",alpha=.42,lw=.42)
        ax.tick_params(length=2,width=.45,labelsize=5.1,pad=1.6)
        for spine in ax.spines.values():
            spine.set(visible=True,color="black",alpha=1,linewidth=.65,linestyle="-")
    policy,visitors,environment,residents=axes
    if not improved:
        fig.suptitle("Predicted Results for Juneau Over 5 Years",y=.99,fontsize=9.6,fontweight="bold")
    for ax,title in zip(axes,("Tax Rate and Government Revenue","Tourist Numbers","Environmental Index","Resident Satisfaction Index")):
        if not improved or ax is policy:
            ax.set_title(title,fontsize=7.5,fontweight="bold",pad=2.5)
    for ax,label in zip(axes,("Tax Rate (%)","Tourists (10,000 people)" if improved else "Tourists (thousands)",
                                   "Environmental Index","Resident Satisfaction")):
        ax.set_ylabel(label,fontsize=6.1,labelpad=1.7)
    policy.set(xlim=(.58,5.42),ylim=(0,5.24),xticks=year,yticks=range(0,6))
    colorbar=policy.bar(year,val("tax_rate_pct"),width=.4,color=PURPLE,label="Tax Rate (%)")
    revenue=policy.twinx()
    # The primary axes already draw the rectangular frame.
    for spine in revenue.spines.values():
        spine.set_visible(False)
    revenue.set(ylim=(11.45,16.85),yticks=range(12,17))
    revenue.tick_params(length=2,width=.45,labelsize=5.1,pad=1.6)
    revenue.set_ylabel("Gov Revenue (Million $)",fontsize=6.1,labelpad=1)
    line,=revenue.plot(year,val("government_revenue_million_usd"),"o-",color=REVENUE,lw=.83,ms=3.1)
    legend_style={"fontsize":4.7,"framealpha":.9,"fancybox":False,"handlelength":1.8,
                  "borderpad":.26,"borderaxespad":.4,"handletextpad":.45}
    policy.legend([colorbar],["Tax Rate (%)"],loc="upper left",**legend_style)
    revenue.legend([line],["Gov Revenue (Million $)"],loc="upper right",**legend_style)
    for ax in (visitors,residents):
        ax.set_xlim(.8,5.2)
        ax.xaxis.set_major_locator(FixedLocator(year if improved else np.arange(1,5.1,.5)))
        if not improved:
            ax.xaxis.set_major_formatter(FormatStrFormatter("%.1f"))
    visitors.set(ylim=(151.4,169.2),yticks=range(152,169,2))
    visitors.plot(year,val("tourists_ten_thousands"),"o-",color="#237DDE" if improved else BLUE,
                  lw=1.5 if improved else .83,ms=3.6 if improved else 3.1,label="Tourists (thousands)")
    environment.set(xlim=(.48,5.51),ylim=(0,.20),yticks=np.linspace(0,.20,9),xticks=year)
    environment.yaxis.set_major_formatter(FormatStrFormatter("%.3f"))
    environment.bar(year,val("environmental_index"),width=.5,color=TURQUOISE,label="Env Index")
    residents.set(ylim=(.8,1.0),yticks=np.linspace(.8,1.,9))
    residents.yaxis.set_major_formatter(FormatStrFormatter("%.3f"))
    residents.plot(year,val("resident_satisfaction"),"o-",color="#78BC32" if improved else LIME,
                   lw=1.6 if improved else .83,ms=3.6 if improved else 3.1,label="Resident Satisfaction")
    if not improved:
        for ax,position in [(visitors,"upper left"),(environment,"upper right"),(residents,"upper right")]:
            ax.legend(loc=position,**legend_style)
    fig.savefig(HERE/("variant.pdf" if improved else "faithful.pdf"),metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with plt.rc_context({"font.family":"DejaVu Sans","pdf.fonttype":42,"axes.unicode_minus":True}):
        draw(False);draw(True)
