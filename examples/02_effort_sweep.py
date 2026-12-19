"""Compare a model at different effort levels to four fixed baselines."""

from pathlib import Path

import numpy as np

import ryanplot as rp
from ryanplot import charts as C

rp.use()


def sweep(scale, lo, hi, k):
    x = np.array([0.08, 0.14, 0.24, 0.38, 0.6, 0.85, 1.0]) * scale
    return x, lo + (hi - lo) * (1 - np.exp(-x / (scale * k))) / (1 - np.exp(-1 / k))


x1, y1 = sweep(48_000, 0.36, 0.61, 0.16)
x2, y2 = sweep(34_000, 0.10, 0.30, 0.35)
x3, y3 = sweep(5_200, 0.70, 0.805, 0.2)
fig, ax = C.effort_sweep(
    [
        {
            "name": "Programming",
            "x": x1,
            "y": y1,
            "others": {
                "Wren": (82_000, 0.78),
                "Starling": (42_000, 0.70),
                "Robin": (33_000, 0.565),
                "Pipit": (19_000, 0.495),
            },
        },
        {
            "name": "Science",
            "x": x2,
            "y": y2,
            "others": {
                "Wren": (41_000, 0.40),
                "Starling": (43_000, 0.36),
                "Robin": (37_000, 0.27),
                "Pipit": (25_000, 0.295),
            },
        },
        {
            "name": "Instructions",
            "x": x3,
            "y": y3,
            "others": {
                "Wren": (6_900, 0.76),
                "Starling": (6_400, 0.735),
                "Robin": (5_000, 0.815),
                "Pipit": (5_900, 0.70),
            },
        },
    ],
    "Score as effort rises",
    "Benchmark score by average tokens generated",
    ours="Finch",
    source="Illustrative data",
)
fig.axes[0].set_ylabel("Score")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "02_effort_sweep.png")
