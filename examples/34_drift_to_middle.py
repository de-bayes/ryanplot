"""Compare scores on two independent attempts with fading trails."""

from pathlib import Path

import numpy as np
from matplotlib.collections import LineCollection

import ryanplot as rp

rp.use()
rng = np.random.default_rng(11)
# Sort by the first attempt, then keep exactly those groups for the second.
before, after = rng.uniform(0, 1, (2, 5000))
groups = np.array_split(np.argsort(before), 10)
x = before[groups].mean(axis=1)
y = after[groups].mean(axis=1)
fig, ax = rp.frame(
    "Drift toward the middle",
    "Average scores in two independent draws, grouped by the first score",
    size=(6.4, 4.6),
    left=0.09,
    right=0.95,
    source="Illustrative data",
)
ax.plot([0, 1], [0, 1], color=rp.FOG[400], lw=1.4, zorder=1)
ax.text(0.8, 0.88, "First draw", fontsize=9.6, color=rp.MUTED, ha="right")
for xi, yi in zip(x, y):
    points = np.column_stack([np.full(90, xi), np.linspace(xi, yi, 90)])
    segments = np.stack([points[:-1], points[1:]], axis=1)
    trail = LineCollection(
        segments,
        colors=rp.LAGOON[500],
        alpha=np.linspace(0.08, 0.88, len(segments)),
        lw=5,
        zorder=2,
    )
    ax.add_collection(trail)
    ax.plot(xi, xi, "o", ms=7, color="white", mec=rp.FOG[500], mew=1.4, zorder=3)
    ax.plot(xi, yi, "o", ms=11, color=rp.LAGOON[500], mec="white", mew=1.4, zorder=4)
ax.text(
    0.015, 0.6, "Second draw", fontsize=9.6, color=rp.LAGOON[500], fontweight="bold"
)
ticks = np.linspace(0, 1, 5)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)
ax.set_xticks(ticks, [f"{v:.0%}" for v in ticks])
ax.set_yticks(ticks, [f"{v:.0%}" for v in ticks])
ax.set_xlabel("First score")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "34_drift_to_middle.png")
