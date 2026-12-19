"""Connect the stages of a conversation with labelled arrows."""

from pathlib import Path

import ryanplot as rp
from ryanplot import diagram as d

rp.use()
BLUE_PULSE = rp.tint(rp.SKY[0], 0.6)
GREEN_PULSE = "#B5D96A"


fig, ax = d.canvas(640, 405, card=False, source="Illustrative data")
d.group(ax, 40, 182, 278, 200, "real-time")
bg = d.box(ax, 350, 80, 126, 60, "background\nmodel")
im = d.box(ax, 177, 203, 126, 60, "interaction\nmodel")
user = d.box(ax, 54, 304, 126, 60, "user")
d.connect(ax, (user, "top"), (im, "left"), pulse=(BLUE_PULSE, 0.7, 0.84))
d.connect(ax, (im, "bottom"), (user, "right", 0.45), pulse=(BLUE_PULSE, 0.7, 0.84))
d.connect(ax, (im, "top"), (bg, "left", 0.45), label="context")
d.connect(ax, (bg, "bottom"), (im, "right", 0.5), label="response", label_at=0.72)
x = bg.x + bg.w / 2
d.connect(
    ax,
    (bg, "top"),
    (bg, "right", 0.45),
    via=[(x, 40), (bg.x + bg.w + 30, 40), (bg.x + bg.w + 30, bg.y + 0.45 * bg.h)],
    pulse=(GREEN_PULSE, 0.33, 0.5),
)  # on the long top leg
d.text(ax, bg.x + bg.w + 44, 50, "tool calls", va="top", color="#4A4847")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "13_state_loop.png")
