"""Label each observation on the outside of a bend."""

from pathlib import Path

import numpy as np

import ryanplot as rp

rp.use()
yrs = np.array([2004, 2006, 2008, 2010, 2012, 2014, 2016, 2018, 2020, 2022, 2024])
close = np.array(
    [31, 38, 35, 41, 27, 22, 19, 33, 25, 30, 24]
)  # House races decided by under 5 points

fig, ax = rp.frame(
    "Close House races",
    "Number of seats decided by fewer than five percentage points",
    size=(6.4, 4.2),
    source="Illustrative data",
)
ax.plot(yrs, close, color=rp.COBALT, lw=2, zorder=3)
ax.plot(yrs, close, "o", ms=6.5, color="white", mec=rp.COBALT, mew=1.8, zorder=4)
for x, y in zip(yrs, close):
    up = y >= np.interp(
        x, yrs, np.convolve(close, np.ones(3) / 3, "same")
    )  # label on the outside of the bend
    last = x == yrs[-1]
    ax.annotate(
        str(y),
        (x, y),
        xytext=(0, 9 if up else -9),
        textcoords="offset points",
        ha="center",
        va="bottom" if up else "top",
        fontsize=9,
        color=rp.INK,
        fontweight="bold" if last else "normal",
    )
ax.set_ylim(0, 50)
ax.set_xlim(2002.8, 2025.2)
ax.set_xticks(yrs[::2])
ax.set_yticks([0, 10, 20, 30, 40, 50])
fig.axes[0].set_ylabel("Close seats")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "18_labelled_line.png")
