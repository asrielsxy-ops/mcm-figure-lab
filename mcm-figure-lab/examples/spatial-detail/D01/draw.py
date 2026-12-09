"""Recompute the three surfaces from the published wear formula and mesh."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
import numpy as np

HERE = Path(__file__).resolve().parent

def main():
    with (HERE / "data.csv").open(newline="", encoding="utf8") as f:
        rows = list(csv.DictReader(f))
    fig = plt.figure(figsize=(160/25.4, 105/25.4))
    ax = fig.add_axes([0.01, .07, .80, .90], projection="3d")
    # Independent colour normalization, as in the source; its colour bar is for n=3.
    for row in rows:
        n = int(row["exponent"])
        count = int(row["points_per_axis"])
        v = np.linspace(float(row["volume_min"]), float(row["volume_max"]), count)
        rho = np.linspace(float(row["resistivity_ratio_min"]), float(row["resistivity_ratio_max"]), count)
        V, R = np.meshgrid(v, rho)
        W = float(row["wear_coefficient"]) * V * R ** (-1/n)
        ax.plot_surface(V, R, W, cmap="viridis", alpha=.8, linewidth=0, edgecolor="none",
                        rcount=51, ccount=51, antialiased=False)
    ax.set(xlim=(-.45,10.45),ylim=(.0,1.6),zlim=(0,100),
           xticks=np.arange(0,11,2),yticks=np.arange(0,1.61,.2),zticks=range(0,101,20))
    ax.set_xlabel(r"Total volume $V_{\mathrm{total}}$", labelpad=1)
    ax.set_ylabel(r"Resistivity ratio $\rho/\rho_0$", labelpad=2)
    ax.set_zlabel(r"Wear value $W$", labelpad=1)
    ax.tick_params(labelsize=7.2, pad=0)
    ax.set_box_aspect((1.05,1,.76),zoom=1.09)
    ax.view_init(elev=20,azim=-132)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis.pane.set_facecolor((1,1,1,0))
        axis.pane.set_edgecolor("#d0d0d0")
        axis.line.set(color="black", linestyle="-", linewidth=.75, alpha=1)
        axis._axinfo["grid"].update(color="#bebebe",linewidth=.45)
    cb = fig.colorbar(ScalarMappable(norm=Normalize(W.min(),W.max()),cmap="viridis"),
                      cax=fig.add_axes([.850,.18,.035,.66]))
    cb.solids.set_rasterized(False)
    cb.solids.set_edgecolor("face")
    cb.ax.set_title("W (n=3)", fontsize=8, pad=5)
    cb.set_ticks(np.arange(2.5,20.1,2.5))
    cb.ax.tick_params(labelsize=7.2,length=2,pad=2)
    cb.outline.set(edgecolor="black",linewidth=.7)
    fig.savefig(HERE/"chart.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)

if __name__ == "__main__":
    with plt.rc_context({"font.family":"DejaVu Sans","font.size":8.5,"axes.labelweight":"bold","pdf.fonttype":42}):
        main()
