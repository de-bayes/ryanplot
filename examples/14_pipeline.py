"""Branch a data pipeline into two outcomes."""

from pathlib import Path

import ryanplot as rp
from ryanplot import diagram as d

rp.use()
N_ACCEPTED, N_RULED_OUT = 72, 428
BLUE, GREEN = rp.tint(rp.SKY[0], 0.6), "#B5D96A"


fig, ax = d.canvas(640, 300, card=False, source="Illustrative data")
dk = d.box(ax, 60, 40, 130, 58, "image queue", tone="gray")
ag = d.box(ax, 60, 186, 130, 58, "worker")
lc = d.box(ax, 290, 186, 118, 58, "archive", tone="gray")
pr = d.box(ax, 290, 40, 118, 58, "candidate")
vt = d.box(ax, 452, 40, 156, 58, "check for a transit", tone="sky.pale")
ac = d.box(ax, 452, 186, 74, 58, f"accepted\n{N_ACCEPTED:,}", tone="mint")
ro = d.box(ax, 534, 186, 74, 58, f"ruled out\n{N_RULED_OUT:,}", tone="gray")
d.connect(
    ax,
    (dk, "bottom", 0.2),
    (ag, "top", 0.2),
    label="next star",
    side="left",
    pulse=(BLUE, 0.1, 0.45),
)
d.connect(ax, (ag, "top", 0.8), (dk, "bottom", 0.8), label="status", side="right")
d.connect(ax, (ag, "right"), (lc, "left"), label="find", label_at=0.72)
d.connect(ax, (lc, "top"), (pr, "bottom"), label="light curve", side="right")
d.connect(ax, (pr, "right"), (vt, "left"), pulse=(GREEN, 0.15, 0.6))
d.connect(ax, (vt, "bottom", (ac.x + ac.w / 2 - vt.x) / vt.w), (ac, "top"))
d.connect(ax, (vt, "bottom", (ro.x + ro.w / 2 - vt.x) / vt.w), (ro, "top"))
d.group(ax, 14, 22, 219, 254, "job scheduler", corner="br")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "14_pipeline.png")
