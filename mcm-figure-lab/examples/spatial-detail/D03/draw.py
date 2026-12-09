"""Draw equal-Euclidean-norm shells in the nonnegative indicator cube."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE=Path(__file__).resolve().parent
COLORS=["#19cbd7","#ef68ec","#393939"]

def main():
    with (HERE/"data.csv").open(newline="",encoding="utf8") as f:
        rows=list(csv.DictReader(f))
    vectors=np.array([[float(row[key]) for key in ("EV","CS","EP")] for row in rows])
    fig=plt.figure(figsize=(160/25.4,148/25.4))
    ax=fig.add_axes([.06,.18,.90,.79],projection="3d",computed_zorder=False,proj_type="persp")
    angle,latitude=np.meshgrid(np.linspace(0,np.pi/2,65),np.linspace(0,np.pi/2,65))
    for i,v in enumerate(vectors[1:]):
        radius=np.linalg.norm(v)
        x=radius*np.cos(latitude)*np.cos(angle)
        y=radius*np.cos(latitude)*np.sin(angle)
        z=radius*np.sin(latitude)
        rgba=plt.colormaps["jet_r"](.02+.90*z)
        if i==1:
            rgba[:,:,:3]=.64+.36*rgba[:,:,:3]
        ax.plot_surface(x,y,z,facecolors=rgba,linewidth=0,shade=False,
                        alpha=.80 if i==0 else .68,
                        rstride=2,cstride=1,antialiased=False,zorder=2+i)
    for i,(v,c) in enumerate(zip(vectors,COLORS)):
        # The dashed portions are the published visual comparisons to the common ideal.
        if i:
            ax.plot(*np.vstack((v,vectors[0])).T,linestyle=(0,(3,3)),color=c,lw=.9,zorder=4)
        ax.quiver(0,0,0,*v,color=c,arrow_length_ratio=.055,linewidth=1.35,zorder=5)
    for v, label, theta, phi in [(vectors[1],r"$\gamma$",.58,1.26),
                                  (vectors[2],r"$\eta$",.61,.83)]:
        r=np.linalg.norm(v)
        ax.text(r*np.cos(phi)*np.cos(theta),r*np.cos(phi)*np.sin(theta),
                r*np.sin(phi),label,fontsize=12,zorder=6)
    ax.text(.76,.77,.75,r"$C_0$",fontsize=8,zorder=6)
    ax.text(.60,.62,.46,r"$C_{2020}$",fontsize=8,zorder=6)
    ax.text(.42,.28,.29,r"$C_{2025}$",fontsize=8,zorder=6)
    ticks=np.arange(0,1.01,.2)
    ax.set(xlim=(1.02,0),ylim=(0,1.02),zlim=(0,1.02),xticks=ticks,yticks=[.2,.6,1],zticks=ticks)
    ax.set_xlabel("EV",labelpad=1);ax.set_ylabel("CS",labelpad=3)
    ax.set_zlabel("EP",labelpad=1)
    ax.tick_params(pad=0,labelsize=7)
    ax.set_box_aspect((1,1,.86),zoom=1.08)
    ax.view_init(elev=22,azim=-97)
    for axis in (ax.xaxis,ax.yaxis,ax.zaxis):
        axis.line.set(color="black",linestyle="-",alpha=1,linewidth=.7)
        axis.pane.set(facecolor=(1,1,1),edgecolor="#aaaaaa",alpha=.98)
        axis._axinfo["grid"].update(color="#d1d1d1",linewidth=.45)
    keys=[]
    for row,c in zip(rows,COLORS):
        values = [row[key] for key in ("CS", "EV", "EP")]
        if row["scheme"] != "Ideal":
            values = [f"{float(value):.4f}" for value in values]
        label = f"{row['scheme']}  ({', '.join(values)})"
        keys.append(Line2D([],[],color=c,lw=1.6,marker=">",markevery=[1],label=label))
    fig.legend(handles=keys,loc="lower center",bbox_to_anchor=(.5,.002),
               frameon=False,fontsize=10,handlelength=2.8,
               labelspacing=.28)
    fig.savefig(HERE/"chart.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

if __name__=="__main__":
    with plt.rc_context({"font.family":"DejaVu Serif","font.size":9,"pdf.fonttype":42}):
        main()
