from csv import DictReader
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent
with (ROOT / "input" / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
    candidates = [
        (row["candidate"], float(row["investment_billion_USD"]), float(row["expected_profit_billion_USD"]))
        for row in DictReader(stream)
    ]

caps = (95, 100)
winners = [max((row for row in candidates if row[1] <= cap), key=lambda row: row[2]) for cap in caps]
colors = ("#0877c0", "#ce5310")
winner_colors = {winner[0]: color for winner, color in zip(winners, colors)}
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.labelsize": 9.4,
    "pdf.fonttype": 42, "axes.linewidth": 0.8, "xtick.direction": "out", "ytick.direction": "out",
})
fig, ax = plt.subplots(figsize=(160 / 25.4, 93 / 25.4))
fig.subplots_adjust(left=0.115, right=0.979, bottom=0.161, top=0.905)
ax.set(xlim=(0, 133), ylim=(0, 205), xlabel="Investment (billion USD)",
       ylabel="Expected profit (billion USD)")
ax.set_xticks(range(0, 121, 20))
ax.set_yticks(range(0, 201, 40))
ax.grid(axis="y", color="#e2e5e8", linewidth=0.55, zorder=0)
ax.set_axisbelow(True)
ax.tick_params(length=3, width=0.7, pad=4)

for cap, color, align in zip(caps, colors, ("right", "left")):
    ax.axvline(cap, linewidth=1, color=color, dashes=(3, 3), alpha=0.72, zorder=1)
    ax.text(cap, 1.025, f"Cap {cap}", transform=ax.get_xaxis_transform(),
            ha=align, va="bottom", color=color, weight="bold")

bracket_x = 49
low, high = winners
for _, investment, profit in winners:
    ax.plot((bracket_x, investment), (profit, profit), color="#92979c",
            lw=0.75, solid_capstyle="butt", zorder=1)
ax.annotate("", xy=(bracket_x, high[2]), xytext=(bracket_x, low[2]),
            arrowprops=dict(arrowstyle="<->", color="#535960", lw=0.9, shrinkA=0, shrinkB=0))
gain = high[2] - low[2]
ax.annotate(f"Profit gain\n+{gain:.2f}", (bracket_x, (high[2] + low[2]) / 2),
            xytext=(-6, 0), textcoords="offset points", ha="right", va="center",
            color="#333a40", linespacing=1.4)

offsets = {"WCS": (0, 7, "center"), "TRAFFIC": (3, 7, "left"),
           "SAGA FUR": (-14, 6, "right"), "TANZANIA": (-5, 6, "right"),
           "SOUTH AFRICA": (-18, -8, "right"), "LVMH": (0, 7, "center")}
for name, investment, profit in candidates:
    color = winner_colors.get(name, "#474e56")
    won = name in winner_colors
    if won:
        ax.scatter(investment, profit, s=67, facecolor="white", edgecolor=color, lw=1.15, zorder=3)
    ax.scatter(investment, profit, s=17 if won else 24, facecolor=color,
               edgecolor="white" if not won else color, lw=0.5, zorder=4)
    dx, dy, align = offsets[name]
    label = f"{name}  {profit:.2f}" if won else name
    ax.annotate(label, (investment, profit), (dx, dy), textcoords="offset points",
                ha=align, va="bottom" if dy > 0 else "top", color=color,
                fontsize=8.1 if won else 7.4, weight="bold" if won else "normal")

for spine in ax.spines.values():
    spine.set(visible=True, color="#000000", linewidth=0.8, linestyle="-", alpha=1)
fig.savefig(ROOT / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
plt.close(fig)
