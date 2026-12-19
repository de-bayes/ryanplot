"""Highlight one model in a ranking."""

from pathlib import Path

import ryanplot as rp
from ryanplot import charts as C

rp.use()
fig, ax = C.ranked_bars(
    ["Model A", "Model B", "Model C", "Model D", "Ours"],
    [0.412, 0.574, 0.631, 0.702, 0.884],
    "Puzzle solving",
    "Share of 1,000 puzzles solved in one attempt",
    color=rp.COBALT,
    highlight="Ours",
    source="Illustrative data",
)

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "04_ranked_bars.png")
