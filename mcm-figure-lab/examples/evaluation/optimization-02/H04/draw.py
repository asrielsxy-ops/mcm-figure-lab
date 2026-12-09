from csv import DictReader
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch


ROOT = Path(__file__).resolve().parent
with (ROOT / "input" / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
    rows = sorted(DictReader(stream), key=lambda row: int(row["k"]))
orders = [int(row["k"]) for row in rows]
series = (("delta_BIC_one_person", "One person", "#087ac2", "o", "-"),
          ("delta_BIC_two_people", "Two people", "#d05a15", "s", "--"))
read_precision = 60

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.labelsize": 9,
    "pdf.fonttype": 42, "axes.linewidth": 0.8, "xtick.direction": "out", "ytick.direction": "out",
})
fig, (full, detail) = plt.subplots(1, 2, figsize=(160 / 25.4, 82 / 25.4))
fig.subplots_adjust(left=0.113, right=0.982, top=0.779, bottom=0.166, wspace=0.232)
full.set(xlim=(0.45, 16.55), ylim=(-185, 4550), ylabel="ΔBIC from scenario minimum")
full.set_xticks([1, 4, 8, 12, 16])
full.set_yticks([0, 1000, 2000, 3000, 4000])
detail.set(xlim=(2.75, 10.25), ylim=(-38, 215))
detail.set_xticks(range(3, 11))
detail.set_yticks([0, 60, 120, 180])
band = "#e8e5de"
detail.axhspan(0, read_precision, facecolor=band, zorder=0)
detail.axhline(read_precision, color="#888479", dashes=(2.5, 2), lw=0.7)
for title, ax in zip(("Full range", "Near the minima"), (full, detail)):
    ax.set_title(title, loc="left", fontsize=9, weight="bold", pad=6)
    ax.set_xlabel("Model order, k")
    ax.tick_params(length=3, width=0.7, pad=3.5)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#d7dade", linewidth=0.55)
    for spine in ax.spines.values():
        spine.set(visible=True, color="#000000", linewidth=0.8, linestyle="-", alpha=1)

handles = []
for field, label, color, marker, style in series:
    values = [float(row[field]) for row in rows]
    best = values.index(min(values))
    for ax in (full, detail):
        line, = ax.plot(orders, values, marker=marker, ls=style, ms=3.25, color=color,
                        lw=1.35, label=label, clip_on=True, zorder=3)
        ax.scatter(orders[best], values[best], marker=marker, s=50, linewidth=1.15,
                   edgecolor=color, facecolor="white", zorder=4)
    handles.append(line)
    detail.annotate(f"k = {orders[best]}", (orders[best], values[best]), xytext=(0, -7),
                    textcoords="offset points", ha="center", va="top", color=color,
                    fontsize=7.6, weight="bold")
    next_value = values[best + 1]
    offset = (-1, 6) if marker == "o" else (5, -6)
    detail.annotate(f"≈{next_value:.0f}", (orders[best + 1], next_value), xytext=offset,
                    textcoords="offset points", ha="center" if marker == "o" else "left",
                    va="bottom" if marker == "o" else "top", fontsize=7.6, color=color)

handles.append(Patch(facecolor=band, edgecolor="#888479", lw=0.6, label="≈60-unit read-off precision"))
fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.53, 0.984), ncol=3,
           frameon=False, columnspacing=1.9, handlelength=2.3, handletextpad=0.55)
fig.savefig(ROOT / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
plt.close(fig)
