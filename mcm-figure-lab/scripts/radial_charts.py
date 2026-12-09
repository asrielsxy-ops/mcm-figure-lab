"""Matplotlib primitives for comparable profiles and verified part-to-whole data."""
import math

import numpy as np


def scale_profile(values, lower, upper, lower_is_better=None):
    """Map a profile to a common 0..1 scale with fixed per-axis bounds."""
    raw = np.asarray(values, dtype=float)
    lo, hi = np.asarray(lower, dtype=float), np.asarray(upper, dtype=float)
    if raw.ndim != 1 or lo.shape != raw.shape or hi.shape != raw.shape:
        raise ValueError("Supply one lower and upper bound per axis.")
    if not (np.isfinite(lo).all() and np.isfinite(hi).all() and (hi > lo).all()):
        raise ValueError("Each scale needs distinct finite bounds.")
    if np.isinf(raw).any() or np.any((raw < lo) | (raw > hi)):
        raise ValueError("An observation is outside the declared scale.")
    result = (raw - lo) / (hi - lo)
    if lower_is_better is not None:
        reverse = np.asarray(lower_is_better)
        if reverse.shape != raw.shape or reverse.dtype.kind != "b":
            raise ValueError("Specify a boolean direction for each axis.")
        result = np.where(reverse, 1 - result, result)
    return result


def configure_radar(ax, labels, *, maximum=1, start_degrees=90, clockwise=True,
                    grid_shape="circle", radial_ticks=None, grid_color="#D0D0D0"):
    """Configure a polar axes once; reuse the returned angles for every series."""
    if ax.name != "polar" or len(labels) < 3 or len(set(labels)) != len(labels):
        raise ValueError("Radar profiles need a polar axes and at least three distinct axes.")
    if not math.isfinite(maximum) or maximum <= 0:
        raise ValueError("The shared axis maximum must be positive.")
    if grid_shape not in {"circle","polygon"}:
        raise ValueError("Choose a circular or polygonal grid.")
    angles = np.linspace(0, 2*np.pi, len(labels), endpoint=False)
    ax.set_theta_offset(np.deg2rad(start_degrees))
    ax.set_theta_direction(-1 if clockwise else 1)
    ax.set_xticks(angles, labels)
    ax.set_ylim(0, maximum)
    if radial_ticks is not None:
        ticks=np.asarray(radial_ticks,dtype=float)
        if ticks.ndim!=1 or not np.isfinite(ticks).all() or np.any((ticks<0)|(ticks>maximum)):
            raise ValueError("Place radial ticks inside the declared bounds.")
        ax.set_yticks(ticks)
    if grid_shape=="polygon":
        ax.yaxis.grid(False)
        ax.spines["polar"].set_visible(False)
        ax.xaxis.grid(True,color=grid_color,linewidth=.6)
        closed_angles=np.r_[angles,angles[0]]
        levels=sorted({t for t in ax.get_yticks() if 0<t<=maximum}|{maximum})
        for level in levels:
            ax.plot(closed_angles,np.full(len(closed_angles),level),color=grid_color,
                    linewidth=.6,zorder=0,label="_nolegend_")
    return angles


def plot_profile(ax, angles, values, *, color, label=None, alpha=0.10, **line_options):
    """Close complete profiles; keep unobserved axes as gaps and skip their fill."""
    values = np.asarray(values, dtype=float)
    angles = np.asarray(angles, dtype=float)
    if values.ndim != 1 or values.shape != angles.shape or len(angles) < 3:
        raise ValueError("Provide a value for each configured axis, using NaN for missing.")
    lower, upper = ax.get_ylim()
    if np.isinf(values).any() or np.any((values < lower) | (values > upper)):
        raise ValueError("A radius exceeds the configured axis bounds.")
    theta, radii = np.r_[angles, angles[0]], np.r_[values, values[0]]
    if not np.isfinite(values).all():
        line_options.setdefault("marker", "o")
    line, = ax.plot(theta, radii, color=color, label=label, **line_options)
    if alpha > 0 and np.isfinite(values).all():
        ax.fill(theta, radii, color=color, alpha=alpha)
    return line


def _amounts(values, expected_total, tolerance):
    amounts = np.asarray(values, dtype=float)
    if amounts.ndim != 1 or amounts.size == 0 or not np.isfinite(amounts).all() or (amounts < 0).any():
        raise ValueError("Shares require finite non-negative values.")
    total = math.fsum(amounts)
    if total <= 0 or not math.isfinite(expected_total) or expected_total <= 0:
        raise ValueError("Provide a positive, known total.")
    if not math.isfinite(tolerance) or tolerance < 0 or abs(total - expected_total) > tolerance + 1e-12*expected_total:
        raise ValueError("The category sum disagrees with the stated denominator.")
    return amounts


def draw_composition(ax, values, *, total, colors, hole=0, start_degrees=90,
                     clockwise=True, rounding_tolerance=0, edgecolor="white"):
    """Draw a pie or single ring. Pass the true denominator or an explicit rounding tolerance."""
    amounts = _amounts(values, total, rounding_tolerance)
    if len(colors) != len(amounts) or not 0 <= hole < 1:
        raise ValueError("Use one color per category and a hole radius in [0,1).")
    wedges, _ = ax.pie(amounts, colors=colors, startangle=start_degrees,
                       counterclock=not clockwise, normalize=True,
                       wedgeprops={"width":1-hole, "edgecolor":edgecolor, "linewidth":.65})
    ax.set_aspect("equal")
    return wedges


def draw_hierarchy(ax, parents, children, *, total, parent_colors, child_colors,
                   hole=0.22, split=0.60, start_degrees=90, clockwise=True,
                   rounding_tolerance=0):
    """Two aligned rings. Children are global amounts grouped in parent order.

    Keep original published values for labels. If rounded children are accepted,
    scale only their geometry *within that parent* to match the parent's extent.
    """
    from matplotlib.patches import Wedge
    parent_values = _amounts(parents, total, rounding_tolerance)
    if not (0 <= hole < split < 1 and len(children)==len(parent_values)==len(parent_colors)==len(child_colors)):
        raise ValueError("Check ring radii and parent groups.")
    groups = []
    for value, row, shades in zip(parent_values, children, child_colors):
        if value == 0:
            if len(row)!=len(shades) or any(float(v)!=0 for v in row):
                raise ValueError("A zero-size parent may have only zero-size children.")
            groups.append(np.asarray(row,dtype=float))
        else:
            amounts = _amounts(row, value, rounding_tolerance)
            if len(shades)!=len(amounts):
                raise ValueError("Use one color per child.")
            groups.append(amounts)
    sign = -1 if clockwise else 1
    cursor = start_degrees
    parent_wedges, child_wedges = [], []
    def wedge(start,end,radius,width,face):
        item = Wedge((0,0),radius,min(start,end),max(start,end),width=width,
                     facecolor=face,edgecolor="white",linewidth=.65)
        ax.add_patch(item)
        return item
    for value, color, amounts, shades in zip(parent_values,parent_colors,groups,child_colors):
        end = cursor + sign*360*value/math.fsum(parent_values)
        parent_wedges.append(wedge(cursor,end,split,split-hole,color))
        position = cursor
        subtotal = math.fsum(amounts)
        for amount, shade in zip(amounts,shades):
            next_position = position+(end-cursor)*amount/subtotal if subtotal else position
            child_wedges.append(wedge(position,next_position,1,1-split,shade))
            position = next_position
        cursor = end
    ax.set(xlim=(-1.08,1.08),ylim=(-1.08,1.08),aspect="equal")
    ax.set_axis_off()
    return parent_wedges,child_wedges
