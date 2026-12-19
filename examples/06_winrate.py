"""Stack wins and ties with a whisker on their combined share."""

from pathlib import Path

import numpy as np

import ryanplot as rp
from ryanplot import charts as C

rp.use()
names = ["Wren", "Pipit", "Robin", "Starling", "Finch 1", "Finch 2", "Finch 3"]
tot = np.array([0.124, 0.243, 0.255, 0.279, 0.341, 0.388, 0.476])
ties = np.array([0.024, 0.031, 0.021, 0.026, 0.033, 0.032, 0.04])
fig, ax = C.winrate_bars(
    names,
    tot - ties,
    ties,
    tot - 0.018,
    tot + 0.02,
    "Wins against experts",
    "Share won or tied against a professional, with example intervals",
    parity=None,
    source="Illustrative data",
)

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "06_winrate.png")
