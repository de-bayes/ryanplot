"""Compare training runs by step and by cost."""

from pathlib import Path

import numpy as np

import ryanplot as rp
from ryanplot import charts as C

rp.use()
rng = np.random.default_rng(3)
steps = np.array([0, 25, 50, 75, 100, 125, 150, 175, 200])
# Each model has a starting score, final score, midpoint and cost multiplier.
models = {
    "Finch 2": (0.33, 0.94, 55, 1.0),
    "Finch 1": (0.30, 0.79, 120, 1.6),
    "Finch Mini": (0.31, 0.82, 95, 2.9),
    "Wren": (0.33, 0.83, 60, 1.2),
    "Starling": (0.31, 0.84, 60, 1.25),
    "Robin": (0.26, 0.73, 100, 3.2),
}
s_series, c_series = {}, {}
for m, (a, b, mid, cost) in models.items():
    y = a + (b - a) / (1 + np.exp(-(steps - mid) / 22))
    y = (y - y[0]) / (y[-1] - y[0]) * (b - a) + a
    y = y + np.r_[0, rng.normal(0, 0.012, 8)]
    s_series[m] = (steps, y)
    c_series[m] = (steps * cost * 12, y)

fig, axes = C.learning_curves(
    [
        {
            "xlabel": "Training steps",
            "series": s_series,
            "xticks": [0, 50, 100, 150, 200],
        },
        {
            "xlabel": "Cost (square root scale)",
            "series": c_series,
            "xscale": (np.sqrt, np.square),
            "xticks": [0, 500, 2000, 8000],
            "xfmt": lambda v, _: f"${v:,.0f}",
        },
    ],
    "How fast models learn a task",
    "Reward on held-out tasks, by training step and by cost",
    ylabel="Reward",
    source="Illustrative data",
)
for ax in axes:
    ax.set_ylim(0, 1)
    for line in ax.lines:
        line.set_clip_on(False)

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "01_line_steps.png")
