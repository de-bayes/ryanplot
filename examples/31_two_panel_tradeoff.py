"""Name related series at their endpoints in two panels."""

from pathlib import Path

import numpy as np

import ryanplot as rp

rp.use()
x = np.linspace(0, 490, 120)
rng = np.random.default_rng(2)
COLS = [rp.LAGOON[s] for s in (300, 500, 700)]
NAMES = ["Rank 32", "Rank 128", "Full model"]


def walk(base, scale):
    """Smooth noisy curve: base plus a little random walk."""
    return base + np.cumsum(rng.normal(0, scale, x.size)) * 0.15


know = [
    18 + 18 * (1 - np.exp(-x / 120)),
    18 + 21 * (1 - np.exp(-x / 110)),
    18 + 26 * (1 - np.exp(-x / 60)),
]
chat = [
    85 - 20 * (1 - np.exp(-x / 400)),
    85 - 22 * (1 - np.exp(-x / 330)),
    85 - 26 * (1 - np.exp(-x / 90)),
]

fig, axes = rp.frame(
    "Fine-tuning on technical manuals",
    "Accuracy on two tasks at each stage of training",
    size=(6.4, 4.4),
    ncols=2,
    legend_rows=1,
    wspace=0.62,
    right=0.84,
    source="Illustrative data",
)
for ax, curves, name, lim in (
    (axes[0], know, "Technical questions", (15, 50)),
    (axes[1], chat, "Following instructions", (55, 90)),
):
    ends = []
    for y, c, nm in zip(curves, COLS, NAMES):
        y = walk(y, 0.9)
        ends.append([y[-1], nm])
        ax.plot(x, y, color=c, lw=2, zorder=3)
        ax.plot(x[-1], y[-1], "o", ms=6, color=c, mec=rp.BRIGHT_EDGE, mew=0.5, zorder=4)
        ax.plot(
            x[0], y[0], "o", ms=6, color=COLS[-1], mec=rp.BRIGHT_EDGE, mew=0.5, zorder=4
        )
    ends.sort()  # push end labels apart so each keeps its own line, at least 2.6 points of accuracy apart
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 2.6)
    for yl, nm in ends:
        ax.annotate(
            nm,
            (x[-1], yl),
            xytext=(7, 0),
            textcoords="offset points",
            va="center",
            fontsize=8.6,
            color=rp.INK,
            annotation_clip=False,
        )
    ax.set_title(name, loc="left", fontsize=10, color=rp.INK, pad=8)
    ax.set_xlim(-15, 505)
    ax.set_xticks([0, 250, 500], ["0", "250M", "500M"])
    ax.set_ylim(*lim)
    rp.pct(ax)
    ax.set_xlabel("Training tokens")
axes[0].set_ylabel("Accuracy")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "31_two_panel_tradeoff.png")
