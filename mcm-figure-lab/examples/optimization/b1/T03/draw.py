"""Reconstruct the best-so-far objective in Figure 8 of team 2228168."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter

HERE = Path(__file__).resolve().parent
NATIVE_W, NATIVE_H = 1536, 807
P = 160 / 25.4 * 72 / NATIVE_W


def draw(rows, variant):
    with plt.rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42,
                         "axes.linewidth": P, "axes.axisbelow": True}):
        fig = plt.figure(figsize=(160/25.4, 160/25.4*NATIVE_H/NATIVE_W), facecolor="white")
        ax = fig.add_axes((192/NATIVE_W, (NATIVE_H-718)/NATIVE_H, 1190/NATIVE_W, 621/NATIVE_H))
        generation = [int(row["generation"]) for row in rows]
        values = [float(row["best_value_estimate_1e10_USD"])*1e10 for row in rows]
        ax.plot(generation, values, color="#0000ff", lw=3*P, label="Best-found objective value")
        ax.set_xlim((192-241.86)/4.452, (1382-241.86)/4.452)
        ax.set_ylim((4.6115-(718-674)*.00025/78.55)*1e10,
                    (4.6115+(674-97)*.00025/78.55)*1e10)
        ax.set_xticks(range(0,251,50))
        ax.set_yticks([(4.6115+.00025*i)*1e10 for i in range(8)])
        formatter = ScalarFormatter(useOffset=False)
        formatter.set_scientific(True)
        formatter.set_powerlimits((10,10))
        ax.yaxis.set_major_formatter(formatter)
        ax.yaxis.get_offset_text().set_fontsize(14*P)
        ax.tick_params(labelsize=14*P, width=P, length=4.5*P, pad=4*P)
        ax.set_title("Best Objective Value Trace Plot", fontsize=17.4*P, pad=7*P)
        ax.set_xlabel("Generation Number", fontsize=14*P, labelpad=5.5*P)
        ax.set_ylabel("Objective value (USD)" if variant else "Value", fontsize=14*P, labelpad=5.5*P)
        ax.grid(color="#b0b0b0", lw=P)
        leg = ax.legend(loc="upper left", fontsize=14*P, borderpad=.4, handlelength=2,
                        handletextpad=.7, framealpha=.8)
        leg.get_frame().set_linewidth(P)
        fig.savefig(HERE/("variant.pdf" if variant else "faithful.pdf"),
                    metadata={"CreationDate":None, "ModDate":None})
        plt.close(fig)


if __name__ == "__main__":
    with (HERE/"data.csv").open(encoding="utf8", newline="") as src:
        data = list(csv.DictReader(src))
    assert [int(r["generation"]) for r in data] == list(range(1,245))
    for changed in (False, True):
        draw(data, changed)
