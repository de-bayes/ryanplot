"""Pair each model with its baseline and date the releases."""

from pathlib import Path

import ryanplot as rp
from ryanplot import charts as C

rp.use()
fig, ax = C.ranked_bars(
    ["Finch", "Wren", "Starling", "Robin", "Pipit"],
    [0.772, 0.743, 0.758, 0.782, 0.780],
    "Fine-tuning on expert tasks",
    "Accuracy on held-out financial tasks, before and after",
    base=[0.472, 0.501, 0.472, 0.485, 0.456],
    sub=["Feb 5", "Feb 19", "Mar 5", "Apr 23", "May 28"],
    base_label="Off the shelf",
    label="Fine-tuned",
    color=rp.COBALT,
    source="Illustrative data",
)

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "03_paired_bars.png")
