"""Replot the dependence on natural tree longevity in the Amazon case."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np


HERE = Path(__file__).resolve().parent
BLUE = '#0072BD'


def render(data, revised):
    lifespan = [float(r['species_longevity_years']) for r in data]
    carbon = [float(r['modeled_total_carbon_plot_units']) for r in data]
    x_peak, y_peak = next((x,y) for x,y,r in zip(lifespan,carbon,data)
                          if r['value_source']=='printed_peak')
    # Reduce rounding stair-steps only where the source trace changes slowly.
    # The exact printed optimum, steep right tail and endpoints remain anchored.
    display = np.asarray(carbon, dtype=float)
    for i, age in enumerate(lifespan):
        if 2 <= i < len(lifespan)-2 and age < 236 and abs(age-x_peak)>1:
            display[i] = np.average(carbon[i-2:i+3],weights=[1,2,3,2,1])
    w = 160/25.4
    fig=plt.figure(figsize=(w,w*.75))
    ax=fig.add_axes([109/840,70/630,650/840,513/630])
    ax.set(xlim=(180,240),ylim=(200,900),xticks=range(180,241,10),yticks=range(200,901,100))
    ax.tick_params(which='major',direction='in',top=True,right=True,length=3.3,
                   width=.48,pad=4.5,labelsize=10.8,colors='#242424')
    for spine in ax.spines.values():
        spine.set(color='#000000',alpha=1,linestyle='-',linewidth=.85)
    ax.set_xlabel('Longevity of the harvested trees',fontsize=12,labelpad=3)
    ylabel=('Total carbon sequestration of forests and products' if revised else
            'Total carbon sequestration of forestsand products')
    ax.set_ylabel(ylabel,fontsize=11.6,labelpad=3)
    ax.plot(lifespan,display,color=BLUE,lw=1.1 if revised else .67,solid_capstyle='round')
    ax.vlines(x_peak,200,y_peak,color='#EDB120',linewidth=.58)
    ax.scatter([x_peak],[y_peak],s=34,facecolor='#F00000',edgecolor='none',zorder=3)
    label=f'[{x_peak:g},{y_peak:.3f}]'
    ax.text(229.4 if revised else 227.7,738 if revised else 739,label,
            ha='right' if revised else 'center',va='center',fontsize=11,color='#101010')
    fig.savefig(HERE/('variant.pdf' if revised else 'faithful.pdf'),
                metadata={'CreationDate':None,'ModDate':None})
    plt.close(fig)


if __name__=='__main__':
    with (HERE/'data.csv').open(encoding='utf8',newline='') as stream:
        data=list(csv.DictReader(stream))
    family=next(f for f in ['Arial','Liberation Sans','DejaVu Sans'] if f in font_manager.get_font_names())
    with plt.rc_context({'font.family':family,'pdf.fonttype':42}):
        render(data,False)
        render(data,True)
