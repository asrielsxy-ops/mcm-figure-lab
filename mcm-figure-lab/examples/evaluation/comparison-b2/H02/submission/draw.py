import csv
from decimal import Decimal
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "input" / "data.csv"


def read_estimates():
    estimates = {}
    settings = []
    with INPUT.open(encoding="utf-8-sig", newline="") as stream:
        for record in csv.DictReader(stream):
            setting = (Decimal(record["r_w_c"]), Decimal(record["r_c_w"]))
            if setting not in settings:
                settings.append(setting)
            values = estimates.setdefault(record["management"], {})
            if setting in values:
                raise ValueError(f"Duplicate setting in {record['management']}: {setting}")
            values[setting] = int(record["approx_yield"])
    if len(estimates) != 3 or len(settings) != 3:
        raise ValueError("Expected three management scenarios and three settings.")
    rows = []
    for name, values in estimates.items():
        if values.keys() != set(settings):
            raise ValueError(f"Incomplete coefficient grid for {name}")
        yields = [values[setting] for setting in settings]
        rows.append((name, yields, max(yields) - min(yields)))
    return settings, sorted(rows, key=lambda row: row[2], reverse=True)


def draw():
    settings, rows = read_estimates()
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 9.4,
        "mathtext.fontset": "dejavusans",
        "pdf.fonttype": 42,
    })
    width, height = 178, 52  # millimetres
    fig = plt.figure(figsize=(width / 25.4, height / 25.4), facecolor="white")
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0, width), ylim=(0, height))
    ax.set_axis_off()

    ink = "#202B30"
    secondary = "#425057"
    accent = "#006E65"
    grid = "#DFE4E4"

    def label(x, y, value, **style):
        defaults = {"ha": "center", "va": "center", "color": ink}
        ax.text(x, y, value, **(defaults | style))

    columns = (49.5, 77.5, 105.5)
    label(77.5, 46.2, r"Estimated crop organic nitrogen yield $H(t)$ by $(r_{w,c},\,r_{c,w})$",
          fontsize=9.2)
    label(146.8, 46.2, "Yield range", fontsize=9.2)
    label(2, 37.8, "Management", ha="left", fontweight="bold", fontsize=9)
    for x, (r_w_c, r_c_w) in zip(columns, settings):
        label(x, 37.8, f"({r_w_c}, {r_c_w})", fontsize=8.6)
    label(146.8, 37.8, "max − min", color=secondary, fontsize=8.6)
    ax.hlines(42.4, 34.5, 120.5, color=grid, linewidth=.65)
    ax.hlines(42.4, 124.0, 175.7, color=grid, linewidth=.65)
    ax.hlines(33.6, 2.0, 175.7, color="#8D999C", linewidth=.8)
    ax.hlines([24.6, 15.6, 6.6], 2.0, 175.7, color=grid, linewidth=.55)

    bar_origin = 125.0
    bar_width = 41.5
    largest_range = rows[0][2]
    step = max(1, 10 * ((largest_range + 29) // 30))
    axis_max = 3 * step
    for tick in range(0, axis_max + 1, step):
        x = bar_origin + tick / axis_max * bar_width
        ax.vlines(x, 6.6, 33.6, color=grid, linewidth=.55, zorder=0)
        label(x, 3.6, str(tick), color=secondary, fontsize=7.7)
    for y, (name, yields, spread) in zip((29.1, 20.1, 11.1), rows):
        label(2.0, y, name, ha="left", fontsize=9.7)
        for x, value in zip(columns, yields):
            label(x, y, str(value), fontsize=10.1)
        color = accent if spread == largest_range else "#7B888C"
        length = spread / axis_max * bar_width
        ax.barh(y, length, left=bar_origin, height=2.8, color=color,
                edgecolor="none", zorder=2)
        label(bar_origin + length + 1.3, y, f"≈{spread}", ha="left", fontsize=8.7,
              color=accent if spread == largest_range else secondary,
              fontweight="bold" if spread == largest_range else "normal")

    fig.savefig(HERE / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)


if __name__ == "__main__":
    draw()
