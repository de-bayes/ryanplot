"""Show each interval at the end of a horizontal bar."""

from pathlib import Path

import numpy as np

import ryanplot as rp

rp.use()
ROWS = [
    "Keyword rules",
    "Small model",
    "Finch (ours)",
    "Finch, 1 pass",
    "Finch, 2 passes",
    "Finch, 3 passes",
]
A = np.array([0.25, 0.21, 0.097, 0.106, 0.08, 0.072])  # Text only
B = np.array([0.15, 0.12, 0.053, 0.068, 0.049, 0.038])  # Text and image

PALE, GREY = rp.LAGOON[300], rp.FOG[300]

fig, ax = rp.frame(
    "Duplicate listings",
    "Share missed by each method in a test of 1,000 duplicates",
    size=(6.4, 4.8),
    legend_rows=1,
    left=0.3,
    source="Illustrative data",
)
rp.legend(
    fig,
    [
        ("Text only", PALE, "box"),
        ("Text and image", GREY, "box"),
        ("95% interval", rp.INK, "line"),
    ],
)
n = len(ROWS)
h = 0.26
for i in range(n):
    y = n - 1 - i
    for dy, p, c in ((0.19, A[i], PALE), (-0.19, B[i], GREY)):
        # Convert the rate and its approximate binomial interval to percentage points.
        err = 1.96 * np.sqrt(p * (1 - p) / 1000)
        v, lo, hi = 100 * p, 100 * (p - err), 100 * (p + err)
        rp.rbar(ax, y + dy, v, width=h, color=c, horizontal=True)
        rp.interval(ax, y + dy, v, lo, hi, color=rp.INK, horizontal=True, w=2.4)
        ax.text(hi + 0.6, y + dy, f"{v:.1f}%", va="center", fontsize=8.2, color=rp.INK)
ax.set_yticks(range(n - 1, -1, -1), ROWS)
for t, r in zip(ax.get_yticklabels(), ROWS):
    if "ours" in r:
        t.set_fontweight("bold")
ax.set_ylim(-0.5, n - 0.5)
ax.tick_params(axis="x", length=0)
ax.tick_params(axis="y", length=0)
ax.grid(axis="x", color=rp.GRID, lw=0.8)
ax.grid(axis="y", visible=False)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
rp.pct(ax, axis="x")
ax.set_xlim(0, 35)
ax.set_xticks(np.arange(0, 36, 5))

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "30_paired_intervals.png")
