"""Trace tokens from an input layer to the next prediction."""

from pathlib import Path

import ryanplot as rp
from ryanplot import diagram as d

rp.use()
IN_BLUE, OUT_GREEN = "#4F7AA0", "#5D9A6C"  # input and output label colours


def recolor(ax, label, color):
    ax.texts[[t.get_text() for t in ax.texts].index(label)].set_color(color)


fig, ax = d.canvas(640, 470, card=False, source="Illustrative data")
band = d.box(
    ax,
    43,
    214,
    554,
    38,
    "Transformer  ·  8 blocks  ·  width 512  ·  8 heads",
    tone="sky.pale",
    fs=9.6,
)
xs = [43, 155, 267]
cols = [
    [("Gap", "white"), ("Token table", "gray")],
    [("Amount", "white"), ("Token table", "gray")],
    [("Product", "white"), ("Token table\n+ attributes", "gray")],
]
for i, (x, items) in enumerate(zip(xs, cols)):
    bs = d.column(
        ax,
        x,
        392,
        100,
        items,
        h=40,
        gap=16,
        highlight=(0, "#8FB3D1") if i == 2 else None,
    )
    d.connect(
        ax,
        (bs[-1], "top"),
        (x + 50, band.y + band.h),
        size=6,
        pulse=("#8FB3D1", 0.15, 0.55) if i == 0 else None,
    )
for label in ("Gap", "Amount", "Product"):
    recolor(ax, label, IN_BLUE)
tb = d.column(
    ax,
    410,
    392,
    187,
    [("Sale date", "white"), ("Position, day,\nmonth of year", "gray")],
    h=40,
    gap=16,
)
d.connect(ax, (tb[-1], "top"), (503.5, band.y + band.h), size=6)
recolor(ax, "Sale date", IN_BLUE)
d.squares(ax, 55, 395, 273, skip=[x + 50 for x in xs])
d.span(ax, 43, 367, 448, "3 tokens per sale")
outs = d.column(
    ax,
    380,
    150,
    217,
    [("Unembedding, tied\nto the token table", "gray"), ("Next token", "white")],
    h=40,
    gap=24,
    arrows=True,
    highlight=(0, "#8FC49B"),
)
recolor(ax, "Next token", OUT_GREEN)
d.connect(ax, (488.5, band.y), (outs[0], "bottom"), size=6)
d.squares(ax, 392, 592, 199, skip=[488.5])
d.span(ax, 380, 597, 52, "8,192 tokens scored", below=False)

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "15_architecture.png")
