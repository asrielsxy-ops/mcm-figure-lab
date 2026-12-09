"""Render the five-period forest harvesting plan from the published table."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager


HERE = Path(__file__).resolve().parent
GREEN = (0.537, 0.647, 0.306)
PALE_GREEN = (0.725, 0.804, 0.588)


def render(records, revised):
    width = 160 / 25.4
    fig = plt.figure(figsize=(width, width * 207 / 356))
    bounds = (.098, .185, .782, .772) if revised else (.09146, .185, .7891, .772)
    left = fig.add_axes(bounds)
    right = left.twinx()
    areas = [float(r['harvested_area_m2']) for r in records]
    volumes = [float(r['harvested_stock_m3']) for r in records]
    stages = [f"{r['start_year']}-{r['end_year']}" for r in records]
    if not revised:
        # Figure 8 prints this date; Table 9 specifies 2021–2040.
        stages[0] = '2010-2040'
    positions = range(len(stages))
    area, = left.plot(positions, areas, color=GREEN, lw=2.55, solid_capstyle='round')
    stock, = right.plot(positions, volumes, color=PALE_GREEN, lw=2.55, solid_capstyle='round')
    left.set(xlim=(-.5, len(stages)-.5), ylim=(0, 3000), yticks=range(0,3001,500))
    right.set(ylim=(0, 800000), yticks=range(0,800001,100000))
    left.set_xticks(positions, stages)
    left.tick_params(axis='x', length=0, pad=4.5, labelsize=9.7 if revised else 11)
    for ax in (left, right):
        ax.tick_params(axis='y', length=0, pad=5.8, labelsize=10.2 if revised else 11)
        for side, spine in ax.spines.items():
            spine.set(visible=ax is left and (revised or side=='bottom'),
                      color='#000000', alpha=1.0, linestyle='-', linewidth=.85)
    if revised:
        for ax, values, color in [(left,areas,GREEN),(right,volumes,PALE_GREEN)]:
            idx = values.index(max(values))
            ax.scatter([idx],[values[idx]],s=26,facecolor=color,edgecolor='white',
                       linewidth=.55,zorder=4)
    labels = (['Harvested area (m², left)','Harvested stock volume (m³, right)'] if revised
              else ['Harvested Area(m²)','Harvested Stock Volume(m³)'])
    fig.legend([area,stock],labels,loc='center',bbox_to_anchor=(.501,.0405),ncols=2,frameon=False,
               handlelength=2.1,handletextpad=.25,columnspacing=1.6,fontsize=10.8)
    fig.savefig(HERE/('variant.pdf' if revised else 'faithful.pdf'),
                metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)


if __name__=='__main__':
    with (HERE/'data.csv').open(encoding='utf8',newline='') as stream:
        data=list(csv.DictReader(stream))
    family=next(f for f in ['Cambria','DejaVu Serif'] if f in font_manager.get_font_names())
    with plt.rc_context({'font.family':family,'pdf.fonttype':42,
                         'xtick.color':'#494949','ytick.color':'#494949','text.color':'#494949'}):
        render(data,False)
        render(data,True)
