"""Draw forecast densities independently from bin edges and heights."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties


ROOT = Path(__file__).resolve().parent
FONT_DIR = Path(mpl.get_data_path()) / "fonts" / "ttf"
SERIF = FontProperties(fname=FONT_DIR / "cmr10.ttf")
SANS = FontProperties(fname=FONT_DIR / "cmss10.ttf")
MONO = FontProperties(fname=FONT_DIR / "cmtt10.ttf")
CLIP = (74, 67, 558, 223)
PANEL = [
    ("reports", "Number of reports", (125.25,90.44,230.98,195.48), (151.63,213.07),
     [20000,30000], 102.45, [.0,.00005,.00010,.00015,.00020], 5, 23884),
    ("hardmoders", "Number of hardmoders", (290.22,90.44,395.95,195.48), (304.79,350.00),
     [2000,3000,4000], 102.80, [.0,.0005,.0010,.0015], 4, 2683),
    ("hardmode_proportion", "Proportion of hardmoders", (446.74,91.99,551.26,195.83), (479.05,517.45),
     [.10,.15], 93.61, [0,10,20,30], 0, .1125),
]


def render(rows, trial):
    left, top, right, bottom = CLIP
    width, height = right-left, bottom-top
    fig = plt.figure(figsize=(width/72, height/72))
    # The authors put the word itself in typewriter type within the original heading.
    for x, text, font in [(117.09, "Posterior distributions for the numbers of reports and hardmoders for", SERIF),
                          (478.90, "eerie", MONO), (509.66, ".", SERIF)]:
        label = fig.text((x-left)/width, (bottom-80.30)/height, text, ha="left", va="baseline",
                         fontproperties=font, fontsize=11.55)
        if font is SERIF and len(text)>1:
            # Match the source title's measure across Computer Modern optical sizes.
            label.set_fontsize(11.74)
    for j, (key, label, box, xtick_px, xticks, yhigh_px, yticks, decimals, median) in enumerate(PANEL):
        x0, ytop, x1, y0 = box
        ax = fig.add_axes([(x0-left)/width,(bottom-y0)/height,(x1-x0)/width,(y0-ytop)/height])
        units_x = (xticks[1]-xticks[0])/(xtick_px[1]-xtick_px[0])
        ax.set_xlim(xticks[0]+(x0-xtick_px[0])*units_x, xticks[0]+(x1-xtick_px[0])*units_x)
        ax.set_ylim(0, (y0-ytop)*yticks[-1]/(y0-yhigh_px))
        ax.set_xticks(xticks, labels=[f"{x:.2f}" if j == 2 else str(x) for x in xticks])
        ax.set_yticks(yticks, labels=[f"{v:.{decimals}f}" for v in yticks])
        ax.tick_params(direction="in", length=3.3, width=.76, pad=3.3)
        for tick in ax.get_xticklabels()+ax.get_yticklabels():
            tick.set_fontproperties(SERIF)
            tick.set_fontsize(9.44 if j<2 else 9.33)
        for s in ax.spines.values():
            s.set_linewidth(.76)
        ax.set_xlabel(label, fontsize=9.44 if j<2 else 9.33, fontproperties=SANS, labelpad=3.55)
        ax.set_ylabel("density", fontsize=9.44 if j<2 else 9.33, fontproperties=SANS, labelpad=3.55)
        for code, color in [("date_only","black"),("given_eerie","red")]:
            bins = [r for r in rows if r["variable"]==key and r["conditioning"]==code]
            edges = [float(r["left_approx"]) for r in bins]+[float(bins[-1]["right_approx"])]
            heights = [float(r["density_approx"]) for r in bins]
            ax.stairs(heights, edges, baseline=0, color=color, linewidth=.947, fill=False)
        if trial:
            # The paper's Table 1 gives these medians specifically for EERIE.
            ax.plot([median, median], [.005,.058], transform=ax.get_xaxis_transform(),
                    color="red", linewidth=1.05, solid_capstyle="butt")
            value = f"{median:.2%}" if j == 2 else f"{median:,}"
            ax.text(median, .077, value, transform=ax.get_xaxis_transform(), ha="center",
                    va="bottom", fontproperties=SERIF, fontsize=7.7, color="red")
    fig.savefig(ROOT / ("variant.pdf" if trial else "redraw.pdf"),
                metadata={"CreationDate":None, "ModDate":None})
    plt.close(fig)


if __name__ == "__main__":
    with (ROOT / "data.csv").open(encoding="utf-8") as src:
        data = list(csv.DictReader(src))
    with mpl.rc_context({"pdf.fonttype":42, "path.simplify":False, "axes.unicode_minus":False}):
        for trial in (False, True):
            render(data, trial)
