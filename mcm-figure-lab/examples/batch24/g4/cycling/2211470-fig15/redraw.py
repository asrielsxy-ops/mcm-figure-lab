"""Rebuild the figure from seven wind perturbations recovered from the PDF line."""
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import numpy as np
import pymupdf

HERE = Path(__file__).resolve().parent
SCENARIOS = np.genfromtxt(HERE/"time-scenarios.csv", names=True, delimiter=",")
X = SCENARIOS["wind_velocity_change_pct"]
T = SCENARIOS["total_time_change_pct"]


def face(preferred, fallback="DejaVu Sans"):
    return preferred if preferred in {item.name for item in fm.fontManager.ttflist} else fallback


def baseline():
    # All dimensions below are page points relative to crop [152,364,435,474].
    fig = plt.figure(figsize=(283/72, 110/72))
    ax = fig.add_axes([(169.7358-152)/283,(474-456.4627)/110,260.3279/283,87.5528/110])
    ax.set(xlim=(-25,25),ylim=(-1,1),xticks=np.arange(-25,26,5),yticks=[-1,-.5,0,.5,1])
    ax.set_yticklabels(["-1","-0.5","0","0.5","1"])
    ax.tick_params(direction="in",top=True,right=True,color="#262626",labelcolor="#262626",
                   length=2.6,width=.3,pad=1.35,labelsize=4.82)
    ax.tick_params(axis="x",pad=2.70)
    for spine in ax.spines.values():
        spine.set(color="#262626",linewidth=.3)
    ax.plot(X,T,marker="s",ms=2.88,mfc="none",mec="#0073BD",mew=1.2,clip_on=False,
            color="#0073BD", lw=1.2, solid_capstyle="butt")
    # The two Δ symbols are tiny filled outlines in the paper; the other glyphs
    # are Helvetica text. Preserve the printed subscript baselines by placing runs.
    def text_at(x, y, text, size, rotation=0):
        fig.text((x-152)/283,(474-y)/110,text,size=size,color="#262626",
                 va="baseline",ha="left",rotation=rotation,rotation_mode="anchor")
    def delta_outline(corners):
        coords=corners+[corners[0]]
        fig.add_artist(plt.Line2D([(x-152)/283 for x,y in coords],
                                 [(474-y)/110 for x,y in coords],
                                 transform=fig.transFigure,lw=.32,color="#262626"))
    for x,y,text,size in [(290.00,469.073,"V",5.30),(293.60,471.595,"w",4.24),
                          (296.84,469.073,"/V",5.30),(301.88,471.595,"w",4.24),
                          (305.12,469.073," (%)",5.30)]:
        text_at(x,y,text,size)
    delta_outline([(285.76,468.92),(287.56,465.38),(289.36,468.92)])
    delta_outline([(158.41,421.78),(154.88,419.98),(158.41,418.18)])
    text_at(158.574,417.550,"t/t (%)",5.30,90)
    fig.savefig(HERE/"redraw.pdf")
    plt.close(fig)


def variant():
    # The seven points and their full plotting frame come from the accepted redraw.
    # Only the two extreme wind perturbations receive a numeric label.
    with pymupdf.open(HERE / "redraw.pdf") as document:
        page = document[0]
        fontfile = fm.findfont(face("Arial", "Liberation Sans"))
        page.insert_font(fontname="Endpoint", fontfile=str(fontfile))
        blue = (0, 115/255, 189/255)
        for value, origin in [(T[0], (25.8, 72.5)), (T[-1], (247, 38.2))]:
            label = f"≈{value:+.2f}%".replace("-", "−")
            page.insert_text(origin, label, fontname="Endpoint", fontsize=6.8, color=blue)
        document.subset_fonts()
        document.save(HERE / "variant.pdf", garbage=4, deflate=True)


if __name__=="__main__":
    font=face("Arial","Liberation Sans")
    with mpl.rc_context({"pdf.fonttype":42,"font.family":font,"axes.unicode_minus":False,
                         "mathtext.fontset":"custom","mathtext.rm":font,
                         "mathtext.it":font+":italic","mathtext.bf":font+":bold"}):
        baseline()
        variant()

