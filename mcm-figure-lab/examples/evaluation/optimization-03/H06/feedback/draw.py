"""Draw the market-to-match-to-window assignment with a fixed scale for all flows."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as RibbonPath


# The six opaque match nodes were sampled from the source figure.
MATCH_COLORS = {
    "TOR": "#DA2050", "GS": "#DAAA20", "NY": "#ADDA20",
    "LAS": "#50DA20", "POR": "#DA4D20", "PHO": "#6EC6FF",
}
MM = 25.4
WIDTH = 160.0
HEIGHT = 88.0
SCALE = 0.667
MARKET_X = 17.5
MARKET_WIDTH = 2.0
MATCH_X = 79.0
MATCH_WIDTH = 2.2
WINDOW_X = 120.5
WINDOW_WIDTH = 1.8
INK = "#222222"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def ribbon(ax, left, right, start, end, depth, color):
    # Equal top and bottom handles keep the ribbons equally thick along their paths.
    reach = (right - left) * 0.45
    vertices = [(left,start), (left+reach,start), (right-reach,end), (right,end),
                (right,end+depth), (right-reach,end+depth), (left+reach,start+depth),
                (left,start+depth), (left,start)]
    path = RibbonPath(vertices, [RibbonPath.MOVETO, *[RibbonPath.CURVE4]*3,
                                 RibbonPath.LINETO, *[RibbonPath.CURVE4]*3, RibbonPath.CLOSEPOLY])
    ax.add_patch(PathPatch(path, facecolor=color, edgecolor="white", linewidth=.20))


def node(ax, x, y, width, height, color):
    ax.add_patch(Rectangle((x,y), width, height, facecolor=color, linewidth=0))


def make_figure(input_dir):
    pairs = read_csv(input_dir/"data.csv")
    assignments = read_csv(input_dir/"assignments.csv")
    markets = list(dict.fromkeys(row["market"] for row in pairs))
    shares = {(r["market"],r["opponent"]): float(r["share_of_all_attention_pct"]) for r in pairs}
    slots = defaultdict(list)
    capacity = {}
    for row in assignments:
        slot = row["assigned_window"]
        slots[slot].append(row["opponent"])
        capacity[slot] = int(row["capacity_matches_per_window"])
    games = [g for matches in slots.values() for g in matches]
    game_totals = {g: sum(shares[m,g] for m in markets) for g in games}
    market_totals = {m: sum(shares[m,g] for g in games) for m in markets}
    slot_totals = {s: sum(game_totals[g] for g in group) for s,group in slots.items()}
    fullest = max(slot_totals, key=slot_totals.get)

    fig = plt.figure(figsize=(WIDTH/MM, HEIGHT/MM))
    ax = fig.add_axes((0,0,1,1), xlim=(0,WIDTH), ylim=(HEIGHT,0))
    ax.set_axis_off()
    top = 3.0
    within, between = 2.25, 4.1
    cursor = top
    game_y, slot_y = {}, {}
    for slot, group in slots.items():
        first = cursor
        for game in group:
            game_y[game] = cursor
            cursor += SCALE*game_totals[game] + within
        cursor -= within
        slot_y[slot] = (first + cursor - SCALE*slot_totals[slot])/2
        cursor += between

    market_gap = (cursor-between-top - SCALE*sum(market_totals.values()))/(len(markets)-1)
    market_y, pair_y = {}, {}
    cursor = top
    for market in markets:
        market_y[market] = cursor
        for game in games:
            pair_y[market,game] = cursor
            cursor += SCALE*shares[market,game]
        cursor += market_gap
    switch_y = dict(game_y)
    for market in markets:
        for game in games:
            depth = SCALE*shares[market,game]
            ribbon(ax, MARKET_X+MARKET_WIDTH, MATCH_X, pair_y[market,game],
                   switch_y[game], depth, MATCH_COLORS[game])
            node(ax, MARKET_X, pair_y[market,game], MARKET_WIDTH, depth, MATCH_COLORS[game])
            switch_y[game] += depth
        ax.text(MARKET_X-1.25, market_y[market]+SCALE*market_totals[market]/2,
                market, ha="right", va="center", size=8.5)

    for slot, group in slots.items():
        target = slot_y[slot]
        for game in group:
            color = MATCH_COLORS[game]
            depth = SCALE*game_totals[game]
            ribbon(ax, MATCH_X+MATCH_WIDTH, WINDOW_X, game_y[game], target, depth,
                   color)
            node(ax, MATCH_X, game_y[game], MATCH_WIDTH, depth, color)
            node(ax, WINDOW_X, target, WINDOW_WIDTH, depth, color)
            ax.text(MATCH_X+MATCH_WIDTH+1.25, game_y[game]+depth/2, game,
                    ha="left", va="center", size=8.5, weight="bold", color="#141414")
            target += depth
        center = slot_y[slot] + SCALE*slot_totals[slot]/2
        label = f"{slot} ({len(group)}/{capacity[slot]})"
        ax.text(WINDOW_X+WINDOW_WIDTH+1.45, center, label, ha="left", va="center", size=8.5)
        if slot == fullest:
            ax.text(WINDOW_X+WINDOW_WIDTH+1.45, center+4.1, f"≈{slot_totals[slot]:.0f}%",
                    ha="left", va="center", size=8.2, color="#333333")
    return fig


def draw(input_dir, output):
    with plt.rc_context({"font.family":"DejaVu Sans", "font.size":8.5,
                         "pdf.fonttype":42, "pdf.use14corefonts":False, "text.color":INK}):
        fig = make_figure(input_dir)
        output.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(output, format="pdf", metadata={"CreationDate":None, "ModDate":None})
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    parser.add_argument("--input", type=Path, default=here.parent/"input")
    parser.add_argument("--output", type=Path, default=here/"chart.pdf")
    args = parser.parse_args()
    draw(args.input, args.output)
