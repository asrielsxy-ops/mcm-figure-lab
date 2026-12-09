"""Render Morris sensitivity indices with a temperature profile and a cold-index comparison."""
import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


HERE = Path(__file__).resolve().parent
PARAMETERS = [
    ("DC-DC efficiency", r"$\xi$", "DC–DC\nefficiency"),
    ("Ohmic activation energy", r"$E_{a,R0}$", "Ohmic\nactivation"),
    ("Baseline internal resistance", r"$R_{\rm ref}$", "Baseline\nresistance"),
    ("Peukert coefficient", r"$\beta$", "Peukert\ncoefficient"),
    ("Ambient thermal resistance", r"$R_{\rm th,ba}$", "Thermal\nresistance"),
]


def draw(input_folder, output):
    with (input_folder / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        records = {row["parameter"]: row for row in csv.DictReader(stream)}
    ordered = [records[name] for name, _, _ in PARAMETERS]
    cold, room, spread = ([float(row[key]) for row in ordered]
                          for key in ("mu_star_cold", "mu_star_room", "sigma_cold"))
    symbols = [symbol for _, symbol, _ in PARAMETERS]
    angle = np.linspace(0, 2 * np.pi, len(ordered), endpoint=False)
    theta = np.r_[angle, angle[0]]
    red, blue = "#C33728", "#2C89C8"
    fig = plt.figure(figsize=(160/25.4, 85/25.4))
    radar = fig.add_axes([.048, .160, .397, .682], projection="polar")
    radar.set_theta_zero_location("N")
    radar.set_theta_direction(-1)
    radar.set_xticks(angle, labels=symbols, fontsize=9)
    radar.tick_params(axis="x", pad=2)
    radar.set_ylim(0, 1.4)
    radar.set_yticks([.4, .8, 1.2], labels=["0.4", "0.8", "1.2"], fontsize=6.8)
    radar.set_rlabel_position(142)
    radar.grid(color="#ACACAC", linewidth=.65)
    radar.spines["polar"].set(linewidth=.8, color="black")
    radar.fill(theta, [*cold, cold[0]], facecolor=red, alpha=.105, zorder=1)
    for values, color, marker, line, label in [
        (cold, red, "o", "-",  r"−10 °C  $\mu^*$"),
        (room, blue, "s", "--", r"25 °C  $\mu^*$"),
    ]:
        radar.plot(theta, [*values, values[0]], color=color, marker=marker, ls=line,
                   lw=1.3, ms=3.2, label=label, zorder=3)
    radar.legend(loc="lower center", bbox_to_anchor=(.50, 1.09), ncol=2,
                 handlelength=1.7, columnspacing=1.15, borderpad=.25,
                 handletextpad=.36, frameon=False)

    bars = fig.add_axes([.558, .207, .423, .652])
    locations = np.arange(len(ordered))
    width = .34
    bars.bar(locations-width/2, cold, width, color="#F1B1A9", edgecolor=red,
             linewidth=.8, hatch="///", label=r"Mean effect ($\mu^*$)", zorder=2)
    bars.bar(locations+width/2, spread, width, color="#AC382A", edgecolor="#7D271C",
             linewidth=.65, label=r"Spread ($\sigma$)", zorder=2)
    bars.set(xlim=(-.51, len(ordered)-.49), ylim=(0,1.4),
             ylabel="Morris index at −10 °C")
    bars.set_yticks(np.arange(0,1.41,.2))
    bars.set_xticks(locations, labels=[symbol+"\n"+name for _,symbol,name in PARAMETERS],
                    fontsize=6.8, linespacing=1.07)
    bars.tick_params(axis="x", length=2.5, pad=3)
    bars.tick_params(axis="y", length=2.8, pad=2)
    bars.spines[["right","top"]].set_visible(False)
    bars.grid(axis="y", linewidth=.5, linestyle="--", color="#DCDCDC")
    bars.set_axisbelow(True)
    bars.legend(loc="upper right", borderpad=.2, frameon=False, handlelength=1.5,
                handletextpad=.45, labelspacing=.23)
    output.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(output, metadata={"CreationDate":None, "ModDate":None,
                                  "Title":"Temperature dependence of Morris indices"})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE)
    parser.add_argument("--output", type=Path, default=HERE / "reviewed.pdf")
    args = parser.parse_args()
    with plt.rc_context({"font.family":"DejaVu Serif", "font.size":8,
                         "mathtext.fontset":"dejavuserif","pdf.fonttype":42,
                         "legend.fontsize":7.5,"axes.linewidth":.72,
                         "axes.edgecolor":"black","hatch.linewidth":.7}):
        draw(args.input, args.output)
