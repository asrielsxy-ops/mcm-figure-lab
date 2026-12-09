"""Combine cluster inertia and mean silhouette at the eight printed candidates."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_hex
import numpy as np


ROSE = "#E76781"
ROSE_INK = "#AA354F"
GRAPHITE = "#353B47"


def read_data(folder):
    with (folder / "data.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = sorted(csv.DictReader(stream), key=lambda row: int(row["clusters_k"]))
    k = np.array([int(row["clusters_k"]) for row in rows])
    inertia = np.array([int(row["inertia"]) for row in rows])
    silhouette = np.array([float(row["silhouette_score"]) for row in rows])
    return k, inertia, silhouette


def mark_change(ax, x, start, end):
    """Place a difference marker in the open gap between the adjacent bars."""
    ax.vlines(x, end, start, colors=ROSE_INK, linewidth=0.67, zorder=2)
    ax.hlines(start, x - .245, x, colors=ROSE_INK, linewidth=.67)
    ax.hlines(end, x, x + .245, colors=ROSE_INK, linewidth=.67)
    label = f"{end - start:+g}".replace("-", "−")
    ax.text(x, (start + end) / 2, label, color=ROSE_INK, fontsize=8.1,
            ha="center", va="center", bbox={"facecolor":"white", "edgecolor":"none", "pad":.4})


def draw(input_dir, output, check=None):
    k, inertia, silhouette = read_data(input_dir)
    if len(k) < 3 or not np.all(np.diff(k) == 1):
        raise ValueError("Consecutive integer candidate counts required for successive reductions.")
    gain = -np.diff(inertia)
    elbow = int(np.argmax(gain[:-1] - gain[1:])) + 1
    peak = int(np.argmax(silhouette))

    fig, left = plt.subplots(figsize=(160 / 25.4, 87 / 25.4))
    fig.subplots_adjust(left=.100, right=.884, top=.950, bottom=.164)
    right = left.twinx()
    left.set_axisbelow(True)
    left.yaxis.grid(color="#E7E3E3", linewidth=.48)
    bars = left.bar(k, inertia, width=.51, color=ROSE, edgecolor="none", zorder=2)
    line, = right.plot(k, silhouette, color=GRAPHITE, lw=1.65, marker="o",
                       markersize=4.2, markerfacecolor="white", markeredgewidth=1.05,
                       solid_capstyle="round", zorder=4)
    right.plot(k[peak], silhouette[peak], color=GRAPHITE, marker="o", ms=5.8,
               markerfacecolor=GRAPHITE, markeredgecolor="white", markeredgewidth=.65, zorder=5)
    right.annotate(f"{silhouette[peak]:.2f}", (k[peak],silhouette[peak]), xytext=(0,5),
                   textcoords="offset points", ha="center", va="bottom", color=GRAPHITE,
                   fontsize=9, fontweight="bold")
    for i in (elbow - 1, elbow):
        mark_change(left, (k[i] + k[i + 1]) / 2, inertia[i], inertia[i + 1])

    left.set(xlim=(k[0] - .58, k[-1] + .58), xticks=k, xlabel="Number of clusters, $k$",
             ylim=(0, 300), yticks=np.arange(0, 301, 50))
    right.set(ylim=(.25,.45), yticks=np.arange(.25,.451,.05))
    right.yaxis.set_major_formatter("{x:.2f}")
    left.set_ylabel("Inertia", color=ROSE_INK, labelpad=6.5)
    right.set_ylabel("Mean silhouette score", color=GRAPHITE, labelpad=7)
    left.tick_params(axis="y", labelcolor=ROSE_INK)
    right.tick_params(axis="y", labelcolor=GRAPHITE)
    left.xaxis.labelpad = 5
    for axis in (left, right):
        axis.tick_params(direction="out", pad=3.4, width=.68, length=3)
    for spine in left.spines.values():
        spine.set(color="black", linewidth=.75)
    for spine in right.spines.values():
        spine.set_visible(False)
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, metadata={"CreationDate":None, "ModDate":None})

    if check is not None:
        import pymupdf
        assert left.get_shared_x_axes().joined(left, right) and left.get_position().bounds == right.get_position().bounds
        assert all(s.get_visible() and to_hex(s.get_edgecolor())=="#000000" for s in left.spines.values())
        assert np.allclose([b.get_x()+b.get_width()/2 for b in bars],k)
        assert np.allclose([b.get_y() for b in bars],0) and np.allclose([b.get_height() for b in bars],inertia)
        assert np.array_equal(line.get_xdata(), k) and np.array_equal(line.get_ydata(), silhouette)
        assert not ((silhouette<right.get_ylim()[0])|(silhouette>right.get_ylim()[1])).any()
        assert max(inertia)<=left.get_ylim()[1]
        with pymupdf.open(output) as doc:
            page = doc[0]
            assert len(doc)==1 and abs(page.rect.width*25.4/72-160)<.01
            assert not page.get_image_info() and page.get_drawings()
            assert page.get_fonts() and all(doc.extract_font(f[0])[3] for f in page.get_fonts())
            words = page.get_text("words",clip=pymupdf.INFINITE_RECT())
            assert all(page.rect.contains(pymupdf.Rect(*w[:4])) for w in words)
            assert all(t in page.get_text() for t in ("Inertia","Mean silhouette score","0.43","−59","−26"))
            details = {"size_mm":[160,87], "vector_paths":len(page.get_drawings()),
                       "raster_images":0, "embedded_fonts":True, "all_text_inside_page":True}
        summary = {"case":"H05","mode":"post-reveal integrated bars and line",
                   "clusters":k.tolist(), "bar_heights_from_zero":inertia.tolist(),
                   "right_axis_line":silhouette.tolist(), "left_limits":list(left.get_ylim()),
                   "right_limits":list(right.get_ylim()), "one_frame_with_two_scales":True,
                   "bar_axis":"left","line_axis":"right","elbow_k":int(k[elbow]), "printed_peak_k":int(k[peak]),
                   "before_after_gains":gain[[elbow-1,elbow]].tolist(), "author_selected_k":3,
                   "source_note":"Figure 6 prints 0.43 at k=4. The paper selected k=3 in its prose.",
                   "data_sha256":hashlib.sha256((input_dir/"data.csv").read_bytes()).hexdigest(), **details}
        check.parent.mkdir(parents=True,exist_ok=True)
        check.write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    plt.close(fig)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--check",type=Path)
    args = parser.parse_args()
    with plt.rc_context({"font.family":"Times New Roman","pdf.fonttype":42,
                         "mathtext.fontset":"stix","font.size":9.3,"axes.labelsize":10.2}):
        draw(args.input,args.output,args.check)
