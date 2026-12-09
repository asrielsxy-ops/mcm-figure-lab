"""Reconstruct the published course-time history of one annealing run."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

HERE = Path(__file__).resolve().parent
INK = "#262626"
BLUE = "#0072BD"
WIDTH_IN = 5.45
S = WIDTH_IN * 72 / 840
FONT = next(f for f in ("Arial","Liberation Sans","DejaVu Sans")
            if f in font_manager.get_font_names())


def draw(steps, times, revised):
    with plt.rc_context({"font.family":FONT, "pdf.fonttype":42, "axes.labelcolor":INK,
                         "text.color":INK, "xtick.color":INK, "ytick.color":INK}):
        fig=plt.figure(figsize=(WIDTH_IN,WIDTH_IN*630/840))
        ax=fig.add_axes((109/840,70/630,650/840,514/630))
        ax.set_xlim(0,100)
        ax.set_ylim(4200,6200)
        ax.set_xticks(range(0,101,20))
        ax.set_yticks(range(4200,6201,200))
        ax.tick_params(direction="in",top=True,right=True,length=6.3*S,width=.85*S,
                       pad=9*S,labelsize=20*S)
        for spine in ax.spines.values():
            spine.set_linewidth(.9*S)
            spine.set_color(INK)
        fig.text(434/840,1-613/630,"Number of iterations",fontsize=22*S,
                 ha="center",va="center")
        fig.text(38/840,1-303/630,"Time/s",fontsize=22*S,
                 ha="center",va="center",rotation=90)
        ax.plot(steps,times,color=BLUE,linewidth=1.05*S,solid_capstyle="round")
        if revised:
            # The first recorded point within digitization error of the terminal time.
            index=next(i for i,t in enumerate(times) if abs(t-times[-1])<=4)
            ax.plot(steps[index],times[index],marker="o",ms=6.3*S,color=BLUE,
                    markeredgewidth=0,clip_on=True)
        name="variant.pdf" if revised else "faithful.pdf"
        fig.savefig(HERE/name,metadata={"CreationDate":None,"ModDate":None})
        plt.close(fig)


if __name__=="__main__":
    with (HERE/"data.csv").open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    steps=[int(r["iteration"]) for r in rows]
    times=[int(r["approx_course_time_s"]) for r in rows]
    if steps!=list(range(1,101)):
        raise ValueError("Expected one digitized time for each of 100 iterations")
    draw(steps,times,False)
    draw(steps,times,True)
