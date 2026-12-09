"""Rebuild the television ownership figure from two supplied source tables."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


BLUE = "#007DB3"
ORANGE = "#BE5100"


def read_table(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def make_axes(height_mm):
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9,
        "axes.labelsize": 10, "axes.labelpad": 7,
        "axes.linewidth": 0.8, "axes.edgecolor": "#000000",
        "xtick.labelsize": 8.4, "ytick.labelsize": 8.4,
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })
    fig, ax = plt.subplots(figsize=(170 / 25.4, height_mm / 25.4))
    fig.subplots_adjust(left=0.112, right=0.975, bottom=0.185, top=0.86)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DEE3E6", linewidth=0.55)
    ax.tick_params(direction="out", width=0.7, length=3.1)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_color("black")
        spine.set_alpha(1)
        spine.set_linestyle("-")
    return fig, ax


def save_figure(fig, output):
    fig.savefig(output / "chart.pdf", metadata={"CreationDate": None, "ModDate": None})
    fig.savefig(output / "chart.png", dpi=300)
    plt.close(fig)


def draw(source, output):
    figrows = read_table(source / "data.csv")
    prose = read_table(source / "text.csv")
    years, shares, records = [], [], []
    year_step = 70 / (789 - 112)
    share_step = 100 / (428 - 86)
    for row in figrows:
        col, py = int(row["column_px"]), int(row["row_px"])
        year = 1940 + (col - 112) * year_step
        share = (428 - py) * share_step
        years.append(year)
        shares.append(share)
        records.append({
            "source": "published figure (estimated)", "feature": row["feature"],
            "column_px": col, "row_px": py, "calendar_year": f"{year:.3f}",
            "us_households_with_tv_percent": f"{share:.3f}",
            "reading_min_year": f"{year - 2 * year_step:.3f}",
            "reading_max_year": f"{year + 2 * year_step:.3f}",
            "reading_min_percent": f"{max(0, share - 2 * share_step):.3f}",
            "reading_max_percent": f"{min(100, share + 2 * share_step):.3f}",
        })
    text_years = [int(r["year"]) for r in prose]
    text_shares = [float(r["reported_households_with_tv_percent"]) for r in prose]
    for year, share in zip(text_years, text_shares):
        records.append({
            "source": "published text", "feature": "prose observation",
            "column_px": "", "row_px": "", "calendar_year": year,
            "us_households_with_tv_percent": share, "reading_min_year": "",
            "reading_max_year": "", "reading_min_percent": "", "reading_max_percent": "",
        })
    write_table(output / "plotted.csv", records)

    fig, ax = make_axes(88)
    curve, = ax.plot(years, shares, color=BLUE, lw=1.7, marker="o", ms=5.7,
                     markeredgecolor="white", markeredgewidth=0.7,
                     label="Published figure (approx.)", zorder=3)
    text_marks = ax.scatter(text_years, text_shares, marker="D", s=68, facecolors="none",
                            edgecolors=ORANGE, linewidths=1.35,
                            label="Published text", zorder=4)
    ax.set(xlim=(1943.5, 2005), ylim=(-6, 103), xlabel="Calendar year",
           ylabel="U.S. households with a TV (%)",
           xticks=[1948, 1958, 1970, 1980, 1990, 2001],
           yticks=[0, 20, 40, 60, 80, 100])
    ax.legend(handles=[curve, text_marks], loc="lower left", bbox_to_anchor=(0, 1.02),
              frameon=False, ncol=2, borderaxespad=0, handlelength=2.0,
              columnspacing=1.8)
    ax.annotate(str(text_years[1]), (text_years[1], text_shares[1]),
                xytext=(-6, 12), textcoords="offset points", ha="right", va="bottom",
                color=ORANGE, size=8.4,
                arrowprops=dict(arrowstyle="-", color=ORANGE, lw=0.65, shrinkB=5))
    ax.annotate(str(round(years[1])), (years[1], shares[1]),
                xytext=(10, -9), textcoords="offset points", ha="left", va="top",
                color=BLUE, size=8.4,
                arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.65, shrinkB=3))
    ax.annotate(str(round(years[2])), (years[2], shares[2]),
                xytext=(2, 8), textcoords="offset points", ha="center", va="bottom",
                color=BLUE, size=8.4)
    save_figure(fig, output)

    rates = [(b - a) / (t - s) for a, b, s, t in
             zip(shares, shares[1:], years, years[1:])]
    early_rate = (shares[2] - shares[0]) / (years[2] - years[0])
    caption = (
        "U.S. household television ownership. Circles mark four observations read "
        "from the published figure. Straight segments show interval-average change. "
        f"Growth slowed from about {rates[0]:.1f} percentage points per year "
        f"in {round(years[0])}–{round(years[1])} to {rates[1]:.1f} in "
        f"{round(years[1])}–{round(years[2])}, then to {rates[2]:.2f} in "
        f"{round(years[2])}–{round(years[3])}. Before the more pronounced slowdown, "
        f"the {round(years[0])}–{round(years[2])} average was about "
        f"{early_rate:.1f} percentage points per year. The prose places "
        f"{text_shares[1]:.1f}% in {text_years[1]} (four years after {text_years[0]}), "
        f"about {round(years[1] - text_years[1])} years earlier than the figure’s "
        f"roughly {shares[1]:.0f}% observation. At the outset, the prose estimate "
        f"of {text_shares[0]:.1f}% is consistent with the figure. Two pixels of "
        f"reading tolerance correspond to about ±{2 * year_step:.2f} year and "
        f"±{2 * share_step:.2f} percentage points per observation. Annual ownership "
        "and exact turning dates are unavailable.\n"
    )
    (output / "caption.md").write_text(caption, encoding="utf-8")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    draw(args.input_dir, args.output_dir)

