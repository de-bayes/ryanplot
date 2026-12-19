"""Nest the baseline inside each bar where both scores are available."""

from pathlib import Path

import ryanplot as rp
from ryanplot import charts as C

rp.use()
fig, ax = C.with_without_bars(
    [
        "Ours\n(tools)",
        "Ours\n(no tools)",
        "Model A\n(tools)",
        "Model A\n(no tools)",
        "Model B",
        "Model C",
    ],
    [0.929, 0.896, 0.914, 0.809, 0.71, 0.421],
    [0.71, 0.619, None, None, None, None],
    "Accuracy with thinking",
    "Accuracy on the first try. Inner bar is without thinking",
    source="Illustrative data",
)
fig.axes[0].set_ylim(0, 100)

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "05_with_without.png")
