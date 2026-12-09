"""Build a paper figure from the matched freeway simulation export."""
import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from scipy.stats import t


DENSITY = "density_veh_km_lane"
POLICIES = ["keep_home_except_to_pass", "symmetric_passing"]
CONTROLS = ["human", "automated"]
MIXES = ["uniform", "mixed"]
SEED = "seed"
FACTORS = [DENSITY, "policy", "control", "speed_mix", SEED]
METRICS = {
    "flow": ("Flow", "vehicles/h/lane"),
    "slowdowns": ("Gap-forced slowdowns", "events/1,000 vehicle-s"),
    "changes": ("Lane changes", "events/1,000 vehicle-s"),
}
POLICY_STYLE = {
    POLICIES[0]: ("Keep right except to pass", "#0075C8", "o"),
    POLICIES[1]: ("Symmetric passing", "#D95808", "s"),
}
MIX_STYLE = {
    "uniform": ("Uniform desired speed", "#00816C", "o"),
    "mixed": ("Mixed desired speeds", "#9C41AF", "D"),
}
WIDTH = 170 / 25.4
RC = {
    "font.family": "DejaVu Sans", "font.size": 8.5,
    "axes.labelsize": 8.7, "axes.titlesize": 9, "axes.titleweight": "normal",
    "axes.edgecolor": "#000000", "axes.linewidth": 0.65, "axes.axisbelow": True,
    "xtick.labelsize": 8, "ytick.labelsize": 8,
    "xtick.major.size": 3, "ytick.major.size": 3,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.unicode_minus": True, "pdf.fonttype": 42, "ps.fonttype": 42,
    "figure.facecolor": "white", "axes.facecolor": "white",
}

CAPTIONS = {
    "F01": (
        "**Figure 1. Simulated flow across the three specified densities under human control.** "
        "Each point is the mean of eight right-hand-traffic runs. Whiskers show pointwise 95% "
        "Student’s t intervals across seeds and can be smaller than a marker. Flow is total "
        "vehicle-distance per unit of observation time and per lane-kilometre. Lines join the "
        "tested densities only. For the keep-right rule, the largest simulated mean occurs at "
        "20 vehicles/km/lane with uniform desired speed and at 36 with mixed desired speeds. "
        "The density grid limits inference about peak capacity."
    ),
    "F02": (
        "**Figure 2. Effect of replacing the keep-right rule with symmetric passing.** "
        "Points show symmetric passing minus keep right in the same seed, density, controller "
        "and desired-speed mix, averaged over eight right-hand-traffic pairs. Whiskers are "
        "pointwise 95% t intervals for the paired mean differences. Positive values indicate "
        "higher flow or higher event rates under symmetric passing. The event denominator is "
        "1,000 vehicle-seconds. At density 20 under human control, uniform desired speed gives "
        "a flow gain of 20.1 vehicles/h/lane and 6.1 fewer gap-forced slowdowns per "
        "1,000 vehicle-seconds. With mixed desired speeds, flow falls by 71.3 and the slowdown "
        "rate rises by 13.8. Lane changes fall in both settings. At 36 vehicles/km/lane, all four "
        "flow-difference intervals include zero. Establishing equivalence would require a specified "
        "margin and an equivalence test. A gap-forced slowdown records "
        "a forward gap shorter than the previous speed in cells per tick. It is a braking-exposure proxy."
    ),
    "F03": (
        "**Figure 3. Effect of the automated local controller relative to the human controller.** "
        "Each point averages automated minus human outcomes over eight seeds matched on policy, "
        "density and speed mix under right-hand traffic. Whiskers indicate pointwise 95% t "
        "intervals for paired mean differences. At 36 vehicles/km/lane, mean flow increases by "
        "627–645 vehicles/h/lane across all four policy–mix combinations. The gap-forced slowdown "
        "rate increases for uniform desired speed and decreases for mixed desired speeds. "
        "The automated controller jointly increases acceptance of eligible lane changes and "
        "reduces random braking. The experiment estimates their combined effect."
    ),
}


def load_runs(input_dir):
    data = pd.read_csv(input_dir / "raw_runs.csv")
    cols = FACTORS + ["driving_side"]
    if data[cols].duplicated().any() or data.isna().any().any():
        raise ValueError("Run identifiers must be unique and all inputs complete.")
    right = data.loc[data.driving_side.eq("right")].copy()
    if len(right) != 192 or not right.vehicle_ticks.eq(right.vehicles * right.observed_ticks).all():
        raise ValueError("Unexpected exposure or factorial design.")
    right["flow"] = right[DENSITY] * 27.0 * right.distance_cells / right.vehicle_ticks
    right["slowdowns"] = 1000.0 * right.gap_forced_slowdowns / right.vehicle_ticks
    right["changes"] = 1000.0 * right.lane_changes / right.vehicle_ticks
    return right


def summarize(runs, metrics, contrast=None):
    keys = list(FACTORS)
    runs = runs.set_index(keys)[metrics]
    if contrast:
        factor, high, low = contrast
        high_runs = runs.xs(high, level=factor).sort_index()
        low_runs = runs.xs(low, level=factor).sort_index()
        if not high_runs.index.equals(low_runs.index):
            raise ValueError("Incomplete seed match for the requested contrast.")
        runs = high_runs - low_runs
        keys.remove(factor)
    keys.remove(SEED)
    rows = []
    for category, group in runs.groupby(level=keys, sort=True):
        n = len(group)
        if n != 8 or group.index.get_level_values(SEED).nunique() != n:
            raise ValueError("Each setting must contain eight distinct seeds.")
        for metric in metrics:
            values = group[metric]
            mean = values.mean()
            se = values.std(ddof=1) / np.sqrt(n)
            half_width = t.ppf(.975, df=n - 1) * se
            rows.append(dict(
                zip(keys, category), metric=metric, unit=METRICS[metric][1],
                n_seeds=n, estimate=mean, standard_error=se,
                ci95_low=mean-half_width, ci95_high=mean+half_width,
                comparison=f"{contrast[1]} minus {contrast[2]}" if contrast else "absolute",
                driving_side="right",
            ))
    return pd.DataFrame(rows)


def role_legend(fig, styles, y):
    handles = [Line2D([], [], linestyle="none", color=col, marker=mark,
                      markersize=5, label=label) for label, col, mark in styles.values()]
    fig.legend(handles=handles, loc="center", bbox_to_anchor=(.53, y), ncol=2,
               frameon=False, handlelength=.85, handletextpad=.45, columnspacing=2.1)


def grid(ax, axis):
    ax.grid(axis=axis, color="#DCE1E5", linewidth=.5)
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(.65)
        spine.set_color("#000000")
        spine.set_linestyle("-")


def hinterval(ax, row, y, style):
    _, color, marker = style
    ax.errorbar(row.estimate, y,
                xerr=[[row.estimate-row.ci95_low], [row.ci95_high-row.estimate]],
                fmt=marker, color=color, elinewidth=1.05, capsize=2.1, capthick=.85,
                markeredgecolor="white", markeredgewidth=.48, markersize=5.1, zorder=4)


def baseline(runs):
    table = summarize(runs[runs.control.eq("human")], ["flow"])
    fig, axes = plt.subplots(1, 2, figsize=(WIDTH, 3.05), sharex=True, sharey=True)
    fig.subplots_adjust(left=.103, right=.983, top=.779, bottom=.202, wspace=.14)
    for ax, mix, tag in zip(axes, MIXES, ["(a)", "(b)"]):
        ax.set_title(f"{tag}  {MIX_STYLE[mix][0]}", loc="left", pad=5)
        for policy in POLICIES:
            sub = table[table.policy.eq(policy) & table.speed_mix.eq(mix)].sort_values(DENSITY)
            _, color, marker = POLICY_STYLE[policy]
            x = sub[DENSITY].to_numpy()
            y = sub.estimate.to_numpy()
            ax.plot(x, y, color=color, lw=1.35,
                    linestyle="-" if policy == POLICIES[0] else (0, (4, 2)), zorder=2)
            # A hollow square lets the blue circle remain visible at near-equal flow.
            outer = policy == POLICIES[1]
            ax.errorbar(x, y, yerr=np.array([y-sub.ci95_low, sub.ci95_high-y]),
                        fmt=marker, color=color, capsize=2.2, capthick=.8, elinewidth=.9,
                        markersize=6.5 if outer else 4.0,
                        markerfacecolor="none" if outer else color,
                        markeredgewidth=1.0, zorder=3)
        grid(ax, "y")
        ax.set_xlim(5.5,38.5)
        ax.set_xticks([8,20,36])
        ax.set_ylim(530,2120)
        ax.set_yticks([600,900,1200,1500,1800,2100])
    axes[0].set_ylabel("Flow (vehicles/h/lane)")
    fig.supxlabel("Density (vehicles/km/lane)", x=.54, y=.025, fontsize=8.7)
    handles = [Line2D([], [], color=POLICY_STYLE[p][1], marker=POLICY_STYLE[p][2],
                      linestyle="-" if i == 0 else (0,(4,2)), markersize=4.5,
                      markerfacecolor="none" if i else POLICY_STYLE[p][1], linewidth=1.25,
                      label=POLICY_STYLE[p][0]) for i,p in enumerate(POLICIES)]
    fig.legend(handles=handles, loc="center", bbox_to_anchor=(.52,.95), ncol=2, frameon=False,
               columnspacing=1.8, handlelength=2.4, handletextpad=.6)
    return fig, table


def policy_effects(runs):
    metrics = ["flow", "slowdowns", "changes"]
    table = summarize(runs, metrics, ("policy", POLICIES[1], POLICIES[0]))
    fig, axs = plt.subplots(2,3, figsize=(WIDTH, 4.32), sharex="col", sharey=True)
    fig.subplots_adjust(left=.096, right=.984, top=.794, bottom=.148, wspace=.16, hspace=.46)
    bounds = [(-125,55), (-32,83), (-34,4)]
    ticks = [[-100,-50,0,50], [-25,0,25,50,75], [-30,-20,-10,0]]
    for row, control in enumerate(CONTROLS):
        for col, metric in enumerate(metrics):
            ax = axs[row,col]
            for v in table[table.control.eq(control)&table.metric.eq(metric)].itertuples():
                y = {8:2,20:1,36:0}[getattr(v,DENSITY)] + (.125 if v.speed_mix=="uniform" else -.125)
                hinterval(ax,v,y,MIX_STYLE[v.speed_mix])
            grid(ax, "x")
            ax.axvline(0, color="#606A73", linewidth=.85, linestyle=(0,(3,2)), zorder=1)
            ax.set_xlim(*bounds[col])
            ax.set_xticks(ticks[col])
            ax.set_ylim(-.44,2.44)
            ax.set_yticks([2,1,0], labels=["8","20","36"])
            if row == 0:
                ax.tick_params(axis="x", labelbottom=True)
                ax.set_title(METRICS[metric][0], pad=5)
            if row == 1:
                ax.set_xlabel(METRICS[metric][1], labelpad=4)
        control_label = "(a)  Human control" if row==0 else "(b)  Automated control"
        box = axs[row,0].get_position()
        fig.text(.096, box.y1+(.079 if row==0 else .038), control_label,
                 fontsize=9.2, fontweight="bold", va="center")
    fig.text(.017,.465,"Density (vehicles/km/lane)",rotation=90,ha="center",va="center",fontsize=8.7)
    fig.text(.54,.025,"Paired difference (symmetric passing − keep right)",ha="center",fontsize=8.7)
    role_legend(fig,MIX_STYLE,.968)
    return fig, table


def controller_effects(runs):
    table = summarize(runs, ["flow","slowdowns"], ("control","automated","human"))
    fig, axs = plt.subplots(1,2,figsize=(WIDTH, 3.85),sharey=True)
    fig.subplots_adjust(left=.213, right=.982, top=.813, bottom=.181,wspace=.17)
    rows = {(d,m):5-2.45*i-j for i,d in enumerate([8,20,36]) for j,m in enumerate(MIXES)}
    for ax, metric, limits, ticks, tag in zip(
            axs, ["flow","slowdowns"], [(-105,700),(-74,55)], [[0,200,400,600],[-60,-30,0,30]],
            ["(a)", "(b)"]):
        for v in table[table.metric.eq(metric)].itertuples():
            y = rows[getattr(v,DENSITY),v.speed_mix] + (.14 if v.policy==POLICIES[0] else -.14)
            hinterval(ax,v,y,POLICY_STYLE[v.policy])
        for y_line in [3.25,.8]:
            ax.axhline(y_line,color="#DCE1E5",linewidth=.6)
        grid(ax, "x")
        ax.axvline(0,color="#606A73",linewidth=.85,linestyle=(0,(3,2)),zorder=1)
        ax.set_xlim(*limits)
        ax.set_xticks(ticks)
        ax.set_ylim(-1.46,5.65)
        ax.set_yticks(list(rows.values()), ["Uniform","Mixed"]*3)
        ax.set_title(f"{tag}  {METRICS[metric][0]}",loc="left",pad=6)
        ax.set_xlabel(METRICS[metric][1], labelpad=4)
    # Density headers sit beside each pair of desired-speed rows.
    ax = axs[0]
    for d in [8,20,36]:
        ycenter=(rows[d,"uniform"]+rows[d,"mixed"])/2
        ax.text(-.423,ycenter,str(d),transform=ax.get_yaxis_transform(),ha="center",
                va="center",fontweight="bold",fontsize=9,clip_on=False)
    box=ax.get_position()
    fig.text(.063,box.y1+.04,"Density",ha="center",fontsize=8.3)
    fig.text(.063,box.y1+.003,"(veh/km/lane)",ha="center",fontsize=7.1)
    fig.text(.15,box.y1+.027,"Speed mix",ha="center",fontsize=8.3)
    fig.text(.60,.032,"Paired difference (automated − human)",ha="center",fontsize=8.7)
    role_legend(fig,POLICY_STYLE,.955)
    return fig, table


def main(figure_id):
    parser = argparse.ArgumentParser()
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    runs=load_runs(args.input_dir)
    builders = {"F01":baseline, "F02":policy_effects, "F03":controller_effects}
    with plt.rc_context(RC):
        fig, table = builders[figure_id](runs)
        args.output_dir.mkdir(parents=True, exist_ok=True)
        table.to_csv(args.output_dir / "plotted.csv", index=False, float_format="%.10g")
        fig.savefig(args.output_dir / "chart.pdf")
        fig.savefig(args.output_dir / "chart.png", dpi=250)
        plt.close(fig)
        (args.output_dir / "caption.md").write_text(CAPTIONS[figure_id]+"\n",encoding="utf-8")

