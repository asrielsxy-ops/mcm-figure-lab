"""Rebuild the six first attempts from the neutral CSVs next to this folder."""
import csv
from decimal import Decimal
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colors
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
import numpy as np


HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "neutral"
INK = "#24313B"
FRAME = "#829097"
GRID = "#DCE2E4"
BLUE = "#17648B"
TEAL = "#087866"
ORANGE = "#B85218"
GOLD = "#F3BB55"
GREEN = "#71C9AD"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9,
    "text.color": INK, "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK,
    "pdf.fonttype": 42, "ps.fonttype": 42,
    "axes.unicode_minus": True, "figure.facecolor": "white",
})


def rows(case):
    with (DATA / case / "data.csv").open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def frame(ax, grid=True):
    ax.set_facecolor("white")
    for spine in ax.spines.values():
        spine.set_color(FRAME)
        spine.set_linewidth(0.65)
    ax.tick_params(length=3.0, width=0.6, pad=4)
    ax.tick_params(axis="y", length=0.0)
    ax.set_axisbelow(True)
    if grid:
        ax.grid(axis="x", color=GRID, linewidth=0.55)


def save(fig, case):
    fig.savefig(HERE / f"{case}.pdf", format="pdf",
                metadata={"Title": case, "Creator": "draw_first.py", "CreationDate": None})
    plt.close(fig)


def marker(color, shape, label, hollow=False):
    return Line2D([], [], color=color, linestyle="none", marker=shape,
                  markeredgecolor=color, markerfacecolor="white" if hollow else color,
                  markeredgewidth=1.3, markersize=6, label=label)


def label_inside(ax, x, y, text, color):
    ax.text(x, y, text, ha="center", va="center", color=color, fontsize=8.6,
            fontweight="bold")


def plot_c07():
    data = rows("C07")
    years = list(dict.fromkeys(r["year"] for r in data))
    species = list(dict.fromkeys(r["species"] for r in data))
    palette = [BLUE, GOLD, GREEN]
    fig = plt.figure(figsize=(7.05, 3.45))
    ax = fig.add_axes((0.105, 0.19, 0.704, 0.755))
    frame(ax, grid=False)
    for k, year in enumerate(years):
        values = {r["species"]: r["share_percent"] for r in data if r["year"] == year}
        total = sum(float(v) for v in values.values())
        left = 0
        for j, sp in enumerate(species):
            raw = values[sp]
            width = 100 * float(raw) / total
            ax.barh(k, width, left=left, height=0.66, color=palette[j],
                    edgecolor="white", linewidth=0.6)
            label_inside(ax, left + width / 2, k, raw + "%", "white" if j == 0 else INK)
            left += width
    ax.set(xlim=(0, 100), ylim=(len(years) - 0.48, -0.48))
    ax.set_yticks(range(len(years)), years)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("Share of total niche breadth (%)", labelpad=6)
    ax.set_ylabel("Simulation year", labelpad=6)
    handles = [Patch(facecolor=col, edgecolor="none", label=sp.replace("Species", "Species "))
               for sp, col in zip(species, palette)]
    ax.legend(handles=handles, loc="center left", bbox_to_anchor=(1.014, 0.5),
              frameon=False, fontsize=8.6, handlelength=0.9, handletextpad=0.5)
    save(fig, "C07")


def plot_c08():
    data = rows("C08")
    groups = list(dict.fromkeys(r["measure"] for r in data))
    forest_types = list(dict.fromkeys(r["forest_type"] for r in data))
    palette = dict(zip(forest_types, [BLUE, "#F3A761", GREEN]))
    fig = plt.figure(figsize=(6.8, 3.6))
    for i, group in enumerate(groups):
        g = [r for r in data if r["measure"] == group]
        ax = fig.add_axes((0.045 + 0.49 * i, 0.29, 0.42, 0.59))
        wedges = ax.pie(
            [float(r["share_percent"]) for r in g], startangle=90, counterclock=False,
            colors=[palette[r["forest_type"]] for r in g], radius=1,
            wedgeprops={"width": 0.40, "edgecolor": "white", "linewidth": 1.2})[0]
        for row, wedge in zip(g, wedges):
            a = np.radians((wedge.theta1 + wedge.theta2) / 2)
            label_inside(ax, 0.80 * np.cos(a), 0.80 * np.sin(a), row["share_percent"] + "%",
                         "white" if row["forest_type"] == forest_types[0] else INK)
        number = g[0]["total"]
        unit = {"million hectares": "million ha", "billion cubic meters": "billion m³"}[g[0]["unit"]]
        ax.text(0, 0.105, number, ha="center", va="center", fontsize=19, fontweight="bold")
        ax.text(0, -0.16, unit, ha="center", va="center", fontsize=8.9)
        fig.text(0.255 + 0.49 * i, 0.915, "Forest area" if i == 0 else "Wood stock",
                 ha="center", va="center", fontsize=11, fontweight="bold")
        ax.set(xlim=(-1.03, 1.03), ylim=(-1.03, 1.03))
    fig.text(0.03, 0.114, "Stock − area\n(pp)", va="center", fontsize=8.7)
    shares = {(r["measure"], r["forest_type"]): int(r["share_percent"]) for r in data}
    for x, forest in zip([0.35, 0.60, 0.84], forest_types):
        fig.add_artist(Rectangle((x - 0.073, 0.167), 0.013, 0.025, color=palette[forest],
                                 transform=fig.transFigure, linewidth=0))
        fig.text(x - 0.049, 0.18, forest.replace(" forest", ""), va="center", fontsize=9)
        area, stock = [shares.get((group, forest)) for group in groups]
        diff = f"{stock - area:+d}" if stock is not None and area is not None else "n/a"
        fig.text(x, 0.075, diff, ha="center", va="center", fontsize=10.5, fontweight="bold")
    save(fig, "C08")


def plot_c09():
    data = rows("C09")
    ids = [r["match_id"] for r in data]
    a = np.array([float(r["momentum_based_accuracy_estimate"]) * 100 for r in data])
    b = np.array([float(r["stochastic_accuracy_estimate"]) * 100 for r in data])
    best = int(np.argmax(a - b))
    fig = plt.figure(figsize=(6.45, 4.15))
    ax = fig.add_axes((0.13, 0.145, 0.845, 0.68))
    frame(ax)
    y = np.arange(len(ids))
    ax.hlines(y, b, a, color="#9DAEB3", lw=1.5, zorder=2)
    ax.scatter(a, y, s=34, c=BLUE, marker="o", zorder=3)
    ax.scatter(b, y, s=29, c=ORANGE, marker="D", zorder=3)
    middle = (a[best] + b[best]) / 2
    ax.text(middle, best, f"≈{a[best] - b[best]:.2f} pp", ha="center", va="center",
            fontsize=8.5, fontweight="bold", bbox={"facecolor": "white", "edgecolor": "none", "pad": 2})
    ax.set(xlim=(55, 100), ylim=(len(ids)-0.47, -0.47), xlabel="Estimated match accuracy (%)", ylabel="Match")
    ax.set_xticks(range(60, 101, 10))
    ax.set_yticks(y, ids)
    handles = [marker(BLUE, "o", "Momentum   94.229%"), marker(ORANGE, "D", "Stochastic   67.776%")]
    fig.legend(handles=handles, title="Reported overall accuracy", loc="upper center",
               bbox_to_anchor=(0.54, 0.993), ncol=2, frameon=False, fontsize=9,
               title_fontsize=9, columnspacing=2.0, handletextpad=0.5)
    save(fig, "C09")


def plot_c10():
    data = rows("C10")
    fields = list(dict.fromkeys(var for row in data for var in (row["variable_2"], row["variable_1"])))
    positions = {v: i for i, v in enumerate(fields)}
    matrix = np.full((len(fields)-1, len(fields)-1), np.nan)
    for r in data:
        matrix[positions[r["variable_1"]] - 1, positions[r["variable_2"]]] = float(r["reported_correlation"])
    fig = plt.figure(figsize=(6.15, 5.1))
    ax = fig.add_axes((0.13, 0.045, 0.705, 0.87))
    cmap = colors.LinearSegmentedColormap.from_list("correlation", ["#A74415", "#FAFAF8", "#034C73"])
    norm = colors.Normalize(-1, 1)
    im = ax.imshow(matrix, norm=norm, cmap=cmap, interpolation="none", rasterized=False, visible=False)
    for i, j in np.argwhere(np.isfinite(matrix)):
        v = matrix[i, j]
        face = cmap(norm(v))
        ax.add_patch(Rectangle((j - 0.5, i - 0.5), 1, 1, linewidth=0.65,
                               facecolor=face, edgecolor="white"))
        luminance = sum(w * c for w, c in zip([0.2126, 0.7152, 0.0722], face[:3]))
        ax.text(j, i, f"{v:.2f}".replace("-", "−"), ha="center", va="center", fontsize=8.5,
                color="white" if luminance < 0.52 else INK)
    # Outline each cell needed for the three comparisons posed in the prompt.
    features = fields[:6]
    selected = []
    for target in ["N_G", "Total"]:
        i = positions[target] - 1
        j = max((positions[f] for f in features), key=lambda k: abs(matrix[i, k]))
        selected.append((i, j))
    selected.append(np.unravel_index(np.nanargmin(matrix), matrix.shape))
    for i, j in selected:
        ax.add_patch(Rectangle((j-0.475, i-0.475), 0.95, 0.95, fill=False, linewidth=1.45, edgecolor=INK))
    ax.set_xticks(np.arange(len(fields)-1), fields[:-1], fontsize=8.4)
    ax.set_yticks(np.arange(len(fields)-1), fields[1:], fontsize=8.4)
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=4)
    for spine in ax.spines.values():
        spine.set_visible(False)
    cb = fig.colorbar(im, cax=fig.add_axes((0.878, 0.255, 0.022, 0.47)),
                      ticks=[-1, -.5, 0, .5, 1], drawedges=False)
    if cb.solids is not None:
        cb.solids.set_rasterized(False)
        cb.solids.set_edgecolor("face")
    cb.ax.tick_params(labelsize=8, length=2.5)
    cb.set_label("Correlation", labelpad=4, fontsize=9)
    cb.outline.set_linewidth(0.5)
    save(fig, "C10")


def plot_c11():
    data = rows("C11")
    regions = list(dict.fromkeys(r["region"] for r in data))
    indicators = list(dict.fromkeys(r["indicator"] for r in data))
    fig = plt.figure(figsize=(7.15, 5.35))
    for idx, region in enumerate(regions):
        x0 = 0.208 + (idx % 2) * 0.402
        y0 = 0.56 - (idx // 2) * 0.425
        ax = fig.add_axes((x0, y0, 0.353, 0.32))
        frame(ax)
        ax.set_title(region, fontsize=10.2, fontweight="bold", pad=5)
        known = {}
        for row in (a for a in data if a["region"] == region):
            k = indicators.index(row["indicator"])
            avg, tgt = [float(row[key]) if row[key] else np.nan for key in ("average_approx", "expected_approx")]
            known[k] = (avg, tgt)
            if np.isfinite(avg) and np.isfinite(tgt):
                ax.plot([tgt, avg], [k, k], c="#94A5A9", lw=1.35, zorder=2)
            if np.isfinite(avg):
                ax.scatter(avg, k, s=21, color=TEAL, zorder=3, clip_on=False)
            if np.isfinite(tgt):
                ax.scatter(tgt, k, s=20, color="white", marker="D", edgecolor=ORANGE, linewidth=1.1,
                           zorder=4, clip_on=False)
        if idx in (0, 2):
            k = max((k for k in known if np.isfinite(known[k][0])), key=lambda k: known[k][0])
            value = known[k][0]
            ax.annotate(f"{value:.3f}", (value, k), xytext=(5, 0), textcoords="offset points",
                        va="center", fontsize=8, color=TEAL, fontweight="bold")
        elif idx == 3:
            k = max((k for k in known if all(np.isfinite(known[k]))),
                    key=lambda k: known[k][0]-known[k][1])
            avg, tgt = known[k]
            ax.annotate(f"−{avg-tgt:.3f}", (avg, k), xytext=(5, 0), textcoords="offset points",
                        va="center", fontsize=8, fontweight="bold")
        ax.set(xlim=(0, 1), ylim=(len(indicators)-0.43, -0.43))
        ax.set_xticks([0, .25, .5, .75, 1], ["0", ".25", ".50", ".75", "1"])
        ax.set_yticks(np.arange(len(indicators)), indicators if idx % 2 == 0 else [""]*len(indicators))
        ax.tick_params(labelsize=7.7, pad=4)
    fig.legend(handles=[marker(TEAL, "o", "Average"), marker(ORANGE, "D", "Intervention target", True)],
               loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.57, 1.012), fontsize=9)
    fig.text(0.585, 0.044, "Indicator level (approx.)", ha="center", va="center", fontsize=9)
    save(fig, "C11")


def plot_c12():
    data = rows("C12")
    for row in data:
        row["change"] = Decimal(row["after_AHP"]) - Decimal(row["before_AHP"])
    data.sort(key=lambda r: -r["change"])
    labels = {"total investment": "Total investment", "local land use": "Local land use",
              "environmental cost": "Environmental cost", "numerical change of tourism": "Change in tourism",
              "numerical growth of people doing sports": "Growth in sports participation",
              "growth rate of the sports industry": "Sports industry growth rate",
              "traffic congestion period": "Traffic congestion period",
              "investment in the Olympic Village": "Olympic Village investment",
              "investment in the venues": "Venue investment"}
    fig = plt.figure(figsize=(6.9, 4.15))
    ax = fig.add_axes((0.36, 0.15, 0.495, 0.705))
    frame(ax)
    for i, row in enumerate(data):
        before, after = float(row["before_AHP"]), float(row["after_AHP"])
        ax.plot([before, after], [i, i], c="#93A4AA", linewidth=1.9, zorder=2)
        # Draw the larger open marker behind the filled one so close pairs remain identifiable.
        ax.scatter(before, i, s=47, marker="D", facecolor="white", edgecolor=ORANGE,
                   linewidth=1.25, zorder=3)
        ax.scatter(after, i, s=21, c=BLUE, marker="o", zorder=4)
        change = f"{row['change']:+.3f}".replace("-", "−")
        ax.text(1.12, i, change, transform=ax.get_yaxis_transform(), ha="center", va="center",
                color=INK, fontsize=8.7, fontweight="bold" if i in (0, len(data)-1) else "normal")
    ax.text(1.12, 1.028, "Change", transform=ax.transAxes, ha="center", va="bottom",
            fontsize=8.8, fontweight="bold")
    ax.set(xlim=(0, .34), ylim=(len(data)-0.48, -0.48), xlabel="Indicator weight")
    ax.set_xticks([0, .05, .10, .15, .20, .25, .30], ["0", ".05", ".10", ".15", ".20", ".25", ".30"])
    ax.set_yticks(range(len(data)), [labels[r["indicator"]] for r in data])
    ax.tick_params(labelsize=8.4)
    fig.legend(handles=[marker(ORANGE, "D", "Before AHP", True), marker(BLUE, "o", "After AHP")],
               loc="upper center", bbox_to_anchor=(0.59, .995), ncol=2, frameon=False, fontsize=9)
    save(fig, "C12")


if __name__ == "__main__":
    for plot in [plot_c07, plot_c08, plot_c09, plot_c10, plot_c11, plot_c12]:
        plot()

