"""Draw two forest decision grids as PDF vector patches and real text."""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent
with (HERE/"data.csv").open(encoding="utf-8-sig") as stream:
    rows = list(csv.DictReader(stream))
cells = {(r["forest"],int(r["cut_pct"]),int(r["rotation_years"])): r["score"] for r in rows}
forests = ["Ornamental", "Economic"]
cuts = sorted({key[1] for key in cells})
years = sorted({key[2] for key in cells})
assert len(cells) == len(forests)*len(cuts)*len(years)
cmap = plt.get_cmap("YlGn")


def legend(fig, rect, norm, ticks, shared=False):
    bar = fig.add_axes(rect)
    scale = fig.colorbar(ScalarMappable(norm=norm,cmap=cmap),cax=bar,ticks=ticks)
    # Keep the continuous legend itself vector-based on PDF export.
    scale.solids.set_rasterized(False)
    scale.solids.set_edgecolor("face")
    scale.solids.set_linewidth(.32)
    scale.outline.set_linewidth(.5)
    bar.tick_params(length=2,width=.55,pad=2,labelsize=6.8 if shared else 6.3)
    if shared:
        bar.yaxis.tick_right()
        bar.set_title("Score",fontsize=7.4,pad=5)


def draw(mode):
    faithful = mode == "faithful"
    fig = plt.figure(figsize=(160/25.4,(89 if faithful else 81)/25.4))
    rects = ([.075,.082,.326,.84],[.567,.082,.326,.84]) if faithful else ([.104,.148,.35,.765],[.521,.148,.35,.765])
    for panel,(group,rect) in enumerate(zip(forests,rects)):
        ax = fig.add_axes(rect)
        entries = {(c,y): cells[group,c,y] for c in cuts for y in years}
        scores = [float(v) for v in entries.values()]
        norm = Normalize(min(scores),max(scores)) if faithful else Normalize(0,80)
        winner = max(entries,key=lambda key:float(entries[key]))
        for i,cut in enumerate(cuts):
            for j,year in enumerate(years):
                label = entries[cut,year]
                color = cmap(norm(float(label)))
                ax.add_patch(Rectangle((j-.5,i-.5),1,1,facecolor=color,lw=0))
                if faithful:
                    ink = "#ffffff" if (cut,year)==winner else "#111111"
                else:
                    # Choose a legible ink on the actual cell background.
                    lin = [c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in color[:3]]
                    L = sum(a*b for a,b in zip(lin,(.2126,.7152,.0722)))
                    ink = "white" if L < .179 else "#111111"
                    if (cut,year)==winner:
                        ax.add_patch(Rectangle((j-.455,i-.455),.91,.91,facecolor="none",
                                               edgecolor="white",lw=1.4,zorder=2))
                ax.text(j,i,label,ha="center",va="center",color=ink,
                        fontsize=8.1 if faithful else 8.9,
                        weight="bold" if not faithful and (cut,year)==winner else "normal")
        ax.set_xlim(-.5,len(years)-.5)
        ax.set_ylim(len(cuts)-.5,-.5)
        ax.set_xticks(range(len(years)),[f"{y} years" if faithful else str(y) for y in years])
        ax.set_yticks(range(len(cuts)),[f"{c}%" for c in cuts])
        ax.tick_params(length=2 if faithful else 0,width=.5,pad=2, labelsize=7.5 if faithful else 8)
        ax.set_title(f"{group} Forest" if faithful else f"{group} forest",fontsize=9.2,pad=4.4)
        if faithful:
            cax = ([.450,.082,.024,.84],[.94,.082,.024,.84])[panel]
            ticks = [s for s in range(10,80,10) if norm.vmin<=s<=norm.vmax]
            legend(fig,cax,norm,ticks)
        else:
            ax.set_xlabel("Rotation (years)",labelpad=3)
            if panel==0:
                ax.set_ylabel("Harvest share",labelpad=2)
    if not faithful:
        legend(fig,[.913,.149,.021,.764],Normalize(0,80),range(0,81,20),shared=True)
    fig.savefig(HERE/f"{mode}.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with plt.rc_context({"font.family":["Arial","DejaVu Sans"],"font.size":8,
                         "pdf.fonttype":42,"axes.linewidth":.7,"axes.edgecolor":"#151515"}):
        for version in ["faithful","variant"]:
            draw(version)
