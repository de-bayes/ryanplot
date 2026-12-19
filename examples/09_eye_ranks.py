"""Draw a probability distribution over ranks for each team."""

from pathlib import Path

import matplotlib.lines as mlines
import numpy as np

import ryanplot as rp

rp.use()
rng = np.random.default_rng(13)
teams = [
    "Finches",
    "Wrens",
    "Robins",
    "Pipits",
    "Jays",
    "Crows",
    "Rooks",
    "Owls",
    "Kites",
    "Swifts",
    "Hawks",
    "Starlings",
]
n = len(teams)
ranks = np.arange(1, n + 1)
# Each simulation produces a score and a unique rank for every team.
strength = [17, 15, 13, 11, 10, 9, 8, 7.5, 7, 5, 4, 1]
scores = rng.normal(strength, 2.2, size=(100_000, n))
results = (-scores).argsort(axis=1).argsort(axis=1)


def area(p):
    """Show probabilities above 1% on a log scale."""
    return 290 * np.log(np.maximum(p, 0.01) / 0.01) / np.log(60)


fig, ax = rp.frame(
    "Where each team could finish",
    "Rank probabilities in 100,000 simulated seasons",
    source="Illustrative data",
    size=(6.4, 5.4),
    left=0.2,
    right=0.95,
    legend_rows=1,
)
colors = rp.SUNSET_CMAP(np.linspace(0.16, 1, n))
for i, color in enumerate(colors):
    p = np.bincount(results[:, i], minlength=n) / len(results)
    y = np.full(n, n - i)
    ax.scatter(ranks, y, s=4, color=rp.FOG[200], lw=0, zorder=2)
    ax.scatter(
        ranks,
        y,
        s=area(p),
        color=color,
        edgecolors=rp.BRIGHT_EDGE,
        linewidths=0.4,
        zorder=3,
    )
ax.set_yticks(ranks[::-1], teams)
ax.tick_params(axis="y", labelcolor=rp.ink(), labelsize=9.4, length=0)
ax.set_xlim(0.3, n + 0.7)
ax.set_ylim(0.3, n + 0.7)
ax.set_xticks(ranks)
ax.grid(False)
ax.set_xlabel("Rank")

# Keep the size key on the same scale as the plotted dots.
ky = fig._legend_y
fig.text(
    0.035,
    ky,
    "Dot area (log scale above 1%)",
    fontsize=9,
    color=rp.muted(),
    va="center",
)
for x, p in zip([0.38, 0.51, 0.64], [0.05, 0.2, 0.5]):
    fig.add_artist(
        mlines.Line2D(
            [x],
            [ky],
            marker="o",
            ms=np.sqrt(area(p)),
            mfc=rp.FOG[200],
            mec=rp.BRIGHT_EDGE,
            mew=0.4,
            ls="",
            transform=fig.transFigure,
        )
    )
    fig.text(x + 0.035, ky, f"{p:.0%}", fontsize=9, color=rp.ink(), va="center")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "09_eye_ranks.png")
