"""Reproduce the calibrated, off-axis perspective of Figure 9 from 3-D data."""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np


ROOT = Path(__file__).resolve().parent
WIDTH, HEIGHT = 1242, 675  # Source figure crop in pixels, not the output DPI.
# The homogeneous coordinates keep k, scenario depth and BIC independent.
WORLD_TO_UNIT = np.array([
    [1/15, 0, 0, -1/15],
    [0, 1/2, 0, -.25],
    [0, 0, 1/8000, -13000/8000],
    [0, 0, 0, 1],
])
# The rear plane is narrower. Its left bottom corner is (309.5, 411.5).
DEPTH_SCALE = 847/787 - 1
UNIT_TO_CROP = np.array([
    [847, (1+DEPTH_SCALE)*309.5-189.5, 0, 189.5],
    [0, (1+DEPTH_SCALE)*411.5-549.5, -423, 549.5],
    [0, -.1, 0, -1],
    [0, DEPTH_SCALE, 0, 1],
])
CROP_TO_FIGURE = np.array([
    [1/WIDTH, 0, 0, 0], [0, -1/HEIGHT, 0, 1], [0, 0, 1, 0], [0, 0, 0, 1]
])
CAMERA = CROP_TO_FIGURE @ UNIT_TO_CROP @ WORLD_TO_UNIT


class PaperPerspective(Axes3D):
    """Use the source's three measured vanishing directions for a static camera."""

    def get_proj(self):
        # Axes3D renders Line3D in its own 2-D plane after camera projection.
        # Convert the measured figure-space homogeneous output to that plane.
        affine = (self.get_figure().transFigure + self.transData.inverted()).get_matrix()
        placement = np.eye(4)
        placement[:2, :2] = affine[:2, :2]
        placement[:2, 3] = affine[:2, 2]
        return placement @ CAMERA


def project(point):
    loc = CAMERA @ np.array([*point, 1.0])
    return loc[:2] / loc[3]


def render():
    with (ROOT/"data.csv").open(encoding="utf8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    fig = plt.figure(figsize=(160/25.4, 160/25.4 * HEIGHT/WIDTH))
    ax = PaperPerspective(fig, [0, 0, 1, 1])
    fig.add_axes(ax)
    ax.set_axis_off()

    def segment(a, b, color="black", width=.7):
        ax.plot(*zip(a, b), color=color, lw=width, solid_capstyle="butt", clip_on=False)

    def label(point, text, dx=0, dy=0, **kwargs):
        x, y = project(point)
        fig.text(x+dx/WIDTH, y+dy/HEIGHT, text, **kwargs)

    near, far = .5, 2.5
    bottom, top = 13000, 21000
    for p in (1, 2):
        segment((1,p,bottom),(16,p,bottom),"#cccccc",.48)
    for k in range(1,17):
        segment((k,near,bottom),(k,far,bottom),"#dedede",.42)
    for k in range(1,17):
        segment((k,far,bottom),(k,far,top),"#dedede",.42)
    for z in (14000,16000,18000,20000):
        segment((1,far,z),(16,far,z),"#cdcdcd",.48)
        segment((1,near,z),(1,far,z),"#dedede",.42)
    for a,b in [
        ((1,far,bottom),(16,far,bottom)),((1,far,top),(16,far,top)),
        ((1,far,bottom),(1,far,top)),((16,far,bottom),(16,far,top)),
        ((1,near,top),(1,far,top)),((1,near,bottom),(1,far,bottom)),
        ((16,near,bottom),(16,far,bottom)),((1,near,bottom),(16,near,bottom)),
        ((1,near,bottom),(1,near,top)),
    ]:
        segment(a,b)
    for k in range(1,17):
        segment((k,near,bottom),(k,near,bottom-285))
        label((k,near,bottom),str(k),dy=-32,ha="center",va="top",fontsize=13.6)
    for z in range(bottom,top+1,1000):
        major = z in (14000,16000,18000,20000)
        segment((1,near,z),(1-(.30 if major else .15),near,z))
        if major:
            label((1,near,z),str(z),dx=-21,ha="right",va="center",fontsize=14.1)
    for p in (1,2):
        segment((16,p,bottom),(16.27,p,bottom))
        label((16,p,bottom),f"{p} person" if p==1 else "2 person",dx=29,
              ha="left",va="center",fontsize=13.3)
    label((8.5,near,bottom),"k",dy=-101,ha="center",va="center",fontsize=15.6)
    label((1,near,17000),"BIC Scores",dx=-151,ha="center",va="center",
          rotation=90,fontsize=15.2)
    orders = [int(r["k"]) for r in rows]
    for p,field,color in [(2,"BIC_two_people_approx","#4087bb"),
                          (1,"BIC_one_person_approx","#c94345")]:
        values = [int(r[field]) for r in rows]
        ax.plot(orders,[p]*len(orders),values,color=color,marker="s",
                ms=4.55,lw=1.15,markeredgewidth=0,clip_on=False)
    fig.savefig(ROOT/"chart.pdf",metadata={"CreationDate":None,"ModDate":None})
    plt.close(fig)


if __name__=="__main__":
    with plt.rc_context({"font.family":"serif","font.serif":["Times New Roman",
                         "Liberation Serif","DejaVu Serif"],"pdf.fonttype":42}):
        render()
