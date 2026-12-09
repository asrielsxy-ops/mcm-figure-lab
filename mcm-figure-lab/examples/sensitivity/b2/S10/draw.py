"""Render the observed trading-fee surface only. All inputs are in data.csv."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.cm import ScalarMappable
import numpy as np

HERE=Path(__file__).resolve().parent
with (HERE/"data.csv").open(encoding="utf-8-sig") as stream:
    rows=list(csv.DictReader(stream))
gold=np.array(sorted({float(r["gold_fee"]) for r in rows}))
btc=np.array(sorted({float(r["bitcoin_fee"]) for r in rows}))
observed={(float(r["gold_fee"]),float(r["bitcoin_fee"])):float(r["final_profit"])/1000 for r in rows}
Z=np.array([[observed[g,b] for b in btc] for g in gold])
# Seven perspective-box control points on the source were fitted during digitization.
camera=np.array([[457.60635,577.23071,-38.62057,167.63326],
                 [54.68740,-62.66415,-726.97742,887.38993],
                 [-.1393523,.1634864,-.0605326,1.]])
palette=["#6c106c","#821aa5","#7b00c6","#6300f3","#2800f7","#003dfc","#048ef3",
         "#00bdfd","#00f7ef","#00ff7b","#18fc00","#52fc00","#8af700","#b5f700","#def700",
         "#f7f700","#f7d600","#ffa500","#f56d05","#f73900","#f70000","#f70000","#f70000",
         "#f70000","#f70000","#ea0000","#ce0000","#b50000","#980000","#7b0000","#621010"]
cmap=LinearSegmentedColormap.from_list("printed_profit_scale",palette)
norm=Normalize(274,289,clip=True)


def proj(g,b,z):
    g,b,z=np.broadcast_arrays(g,b,z)
    xyz=np.stack(((g-.000045)/.002953,(b-.000088)/.002906,(z-272)/18,np.ones(g.shape)),axis=-1)
    view=xyz@camera.T
    return view[...,:2]/view[...,2:3],view[...,2]


def surface(ax,compact):
    gmin,gmax=.000045,.002998
    bmin,bmax=.000088,.002994
    ax.axis("off")
    ax.set_xlim(2 if compact else -15,1285 if compact else 1305)
    ax.set_ylim(1137,-3 if compact else 15)
    ax.set_aspect("equal")
    def line(g,b,z,color="#bcbcbc",lw=.34,zo=1):
        pts,_=proj(g,b,z)
        ax.plot(pts[:,0],pts[:,1],color=color,lw=lw,zorder=zo)
    def label(g,b,z,txt,dx=0,dy=0,rot=0,size=7,ha="center"):
        co,_=proj(g,b,z)
        ax.annotate(txt,co,xytext=(dx,dy),textcoords="offset points",size=size,
                    ha=ha,va="center",rotation=rot,annotation_clip=False,zorder=7)
    fees=np.arange(.0005,.0031,.0005)
    profit_ticks=range(272,291,2)
    for g in fees:
        line(g,[bmin,bmax],272); line(g,bmax,[272,290])
    for b in fees:
        line([gmin,gmax],b,272); line(gmin,b,[272,290])
    for z in profit_ticks:
        line(gmin,[bmin,bmax],z); line([gmin,gmax],bmax,z)
    for g,b in [(gmin,bmin),(gmin,bmax),(gmax,bmax)]:
        line(g,b,[272,290],"#3e3e3e",.55)
    for z in [272,290]:
        line(gmin,[bmin,bmax],z,"#444444",.45)
        line([gmin,gmax],bmax,z,"#444444",.45)
    line([gmin,gmax],bmin,272,"#111111",.85);line(gmax,[bmin,bmax],272,"#111111",.85)
    for i,f in enumerate(fees):
        if compact and i not in [1,3,5]: continue
        shown=f"{f*100:.1f}" if compact else f"{f:.4f}"
        label(f,bmin,272,shown,-2 if compact else -8,-5 if compact else -6.5,15,6 if compact else 7)
        label(gmax,f,272,shown,3,-5 if compact else -8,-13,6 if compact else 7,"left")
    for z in profit_ticks:
        if compact and z not in (274,278,282,286,290): continue
        label(gmin,bmin,z,f"{z}k", -3,0,3,6 if compact else 8,"right")
    label(.0015,bmin,272,"Gold fee (%)" if compact else "Gold Transaction Cost",-5 if compact else -15,-15 if compact else -24,-20,7 if compact else 9)
    label(gmax,.0016,272,"Bitcoin fee (%)" if compact else "Bitcoin Transaction Cost",11 if compact else 20,-16 if compact else -26,26,7 if compact else 9)
    label(gmin,bmin,281,"Final profit" if compact else "Final Profit",-21 if compact else -28,0,-87,7 if compact else 10)
    # Fine cells approximate the continuous tone field without adding observations.
    # Sparse mesh curves on top preserve the legibility of the sharp transition.
    segs=[np.linspace(a,b,max(4,int(np.ceil(np.abs(Z[:,i+1]-Z[:,i]).max()/.095))+1))
          for i,(a,b) in enumerate(zip(btc,btc[1:]))]
    bplot=np.unique(np.concatenate(segs))
    gplot=np.linspace(gold.min(),gold.max(),25)
    z_b=np.array([np.interp(bplot,btc,z) for z in Z])
    heights=np.array([np.interp(gplot,gold,z) for z in z_b.T]).T
    G,B=np.meshgrid(gplot,bplot,indexing="ij")
    xy,depth=proj(G,B,heights)
    def tiles(x):
        return np.stack((x[:-1,:-1],x[1:,:-1],x[1:,1:],x[:-1,1:]),axis=2)
    vertices=tiles(xy).reshape(-1,4,2)
    ordered=np.argsort(tiles(depth).mean(2).ravel())[::-1]
    colors=cmap(norm(tiles(heights).mean(2).ravel()))[ordered]
    ax.add_collection(PolyCollection(vertices[ordered],facecolors=colors,edgecolors=colors,
                                     linewidths=.20,antialiaseds=True,zorder=3))
    for i in range(0,len(gplot),2):
        line(G[i],B[i],heights[i],(0,0,0,.14),.20,4)
    for b in np.linspace(btc[0],btc[-1],17):
        zcurve=[np.interp(b,bplot,v) for v in heights]
        line(gplot,b,zcurve,(0,0,0,.22),.25,4)


def bar(fig,rect,compact):
    ax=fig.add_axes(rect)
    ticks=[274,277,280,283,286,289] if compact else np.linspace(274,289,11)
    cb=fig.colorbar(ScalarMappable(cmap=cmap,norm=norm),cax=ax,ticks=ticks)
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor("face")
    cb.solids.set_linewidth(.28)
    printed=ticks if compact else [274,275,277,278,280,281,283,285,286,288,289]
    ax.set_yticklabels([f"{int(t)}k" for t in printed])
    ax.tick_params(length=2.4,width=.6,pad=2,labelsize=6.5 if compact else 9)
    if compact:
        ax.yaxis.tick_left()
        ax.set_title("Profit",fontsize=7,pad=4)


def draw(mode):
    fig=plt.figure(figsize=(160/25.4,118/25.4))
    surface(fig.add_axes([.006,-.005,.858,1.007]),False)
    bar(fig,[.884,.235,.040,.575],False)
    fig.savefig(HERE/f"{mode}.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with plt.rc_context({"font.family":["Arial","DejaVu Sans"],"font.size":8,"pdf.fonttype":42,
                         "axes.edgecolor":"#161616","axes.linewidth":.72}):
        for version in ["faithful","variant"]:draw(version)
