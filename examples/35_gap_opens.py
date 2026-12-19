"""Label the final reading on each of two cumulative lines."""

from itertools import pairwise
from pathlib import Path
from statistics import harmonic_mean

import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path as Curve

import ryanplot as rp


def hourly_curve(total):
    """Join hourly totals smoothly without overshooting any reading."""
    rates = np.diff(total).tolist()
    # Adjacent hours share a tangent. A dry hour makes it horizontal.
    slope = [rates[0], *map(harmonic_mean, pairwise(rates)), rates[-1]]
    points = [(0, total[0])]
    for h, (start, end) in enumerate(pairwise(total)):
        points.append((h + 1 / 3, start + slope[h] / 3))
        points.append((h + 2 / 3, end - slope[h + 1] / 3))
        points.append((h + 1, end))
    return Curve(points, [Curve.MOVETO] + [Curve.CURVE4] * (len(points) - 1))


rp.use()
hours = np.arange(9)
kitchen = np.cumsum([0, 20, 12, 10, 8, 10, 14, 12, 11])
garden = np.cumsum([0, 30, 54, 40, 58, 45, 20, 66, 17])

fig, ax = rp.frame(
    "Water use over eight hours",
    "Running total in liters at the end of each hour",
    size=(6.4, 3.9),
    left=0.095,
    right=0.79,
    source="Illustrative data",
)
ax.spines["bottom"].set_visible(False)
ax.set_xlim(hours[0], hours[-1])
ax.set_xticks(hours)
ax.set_xlabel("Hours elapsed")
ax.set_ylim(0, 400)
ax.set_yticks([0, 100, 200, 300, 400])

for name, total, color in (
    ("Garden", garden, rp.LAGOON[600]),
    ("Kitchen", kitchen, rp.FOG[700]),
):
    ax.add_patch(
        PathPatch(
            hourly_curve(total),
            fill=False,
            edgecolor=color,
            lw=2,
            capstyle="round",
            clip_on=False,
            zorder=2,
        )
    )
    end = hours[-1], total[-1]
    ax.plot(*end, "o", ms=6, color=color, mec="white", mew=1, clip_on=False, zorder=3)
    ax.annotate(
        f"{name}  {total[-1]} L",
        end,
        xytext=(9, 0),
        textcoords="offset points",
        va="center",
        fontsize=9.6,
        weight="bold",
        color=color,
    )

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "35_gap_opens.png")
