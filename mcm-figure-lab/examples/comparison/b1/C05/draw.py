"""Redraw Figure 13 from the four counts printed in the paper, preserving axis order."""
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent
LABELS = ["1.0", "0.0"]


def render(rows, enhanced):
    fig = plt.figure(figsize=(4.75, 4.09))
    ax = fig.add_axes([.100, .196, .865, .756])
    ax.set(xlim=(0, 2), ylim=(2, 0), xticks=(.5, 1.5), yticks=(.5, 1.5),
           xticklabels=LABELS, yticklabels=LABELS)
    for spine in ax.spines.values():
        spine.set_color("#aaa8a0")
        spine.set_linewidth(.35)
    ax.tick_params(length=0, pad=4, colors="#4e4d47", labelsize=11)
    for row in rows:
        x, y = LABELS.index(row["column_class"]), LABELS.index(row["row_class"])
        color, n = row["source_rgb"], int(row["count"])
        ax.add_patch(Rectangle((x, y), 1, 1, facecolor=color, linewidth=0))
        if enhanced and x != y:
            ax.add_patch(Rectangle((x+.025, y+.032), .95, .936, fill=False,
                                   edgecolor="#9c4548", linewidth=.85))
        ax.text(x+.5, y+.5, str(n), ha="center", va="center", fontsize=12,
                fontweight="bold" if enhanced and x != y else "normal",
                color="white" if n == 1663 else "#483732")
    # The source uses a short continuous horizontal key below the matrix.
    key = fig.add_axes([.44, .026, .255, .052])
    key.set(xlim=(0, 1), ylim=(0, 1), xticks=(0, 1), xticklabels=("136", "1663"), yticks=[])
    key.xaxis.tick_top()
    key.tick_params(axis="x", labelsize=10, length=0, pad=3, colors="#4e4d47")
    for spine in key.spines.values():
        spine.set_visible(False)
    cmap = LinearSegmentedColormap.from_list("source_key", ["#f4f0b0", "#cf8e76", "#b25051"])
    for i in range(127, -1, -1):
        key.add_patch(Rectangle((0, 0), (i+1)/128, 1, facecolor=cmap(i/127), linewidth=0))
    fig.savefig(ROOT/("variant.pdf" if enhanced else "faithful.pdf"),
                metadata={"CreationDate":None, "ModDate":None})
    plt.close(fig)


def main():
    with (ROOT/"data.csv").open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))
    assert {(r["row_class"], r["column_class"]) for r in rows} == {(a,b) for a in LABELS for b in LABELS}
    assert sum(int(r["count"]) for r in rows) == 3201
    assert sum(int(r["count"]) for r in rows if r["row_class"] != r["column_class"]) == 509
    with plt.rc_context({"font.family":"STIXGeneral", "pdf.fonttype":42}):
        for enhanced in (False, True):
            render(rows, enhanced)


if __name__ == "__main__":
    main()
