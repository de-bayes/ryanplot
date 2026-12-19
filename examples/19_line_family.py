"""Draw cased curves with arrowheads and mark each minimum."""

from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.patheffects as pe
import matplotlib.transforms as mtransforms
import numpy as np

import ryanplot as rp

rp.use()
sizes = [("5M", 5), ("15M", 15), ("40M", 40), ("100M", 100)]
lo = np.log10(sizes[0][1])
TOP = 2.72
tok = np.logspace(7, 10, 1200)
LW = 2.2
EDGE = 0.4  # the hairline, thinner than the bubbles' since it runs the whole length
CASED = [
    pe.Stroke(linewidth=LW + 2 * EDGE, foreground=rp.BRIGHT_EDGE),
    pe.Normal(),
]  # the bubble outline, on a line
fig, ax = rp.frame(
    "Loss by model size",
    "Each dot marks the lowest validation loss for that model size",
    size=(6.4, 4.6),
    legend_rows=1,
    source="Illustrative data",
)
rp.legend(fig, [(name, c, "dot") for (name, _), c in zip(sizes, rp.BRIGHT)])


ax.set_xscale("log")
ax.minorticks_off()
ax.set_ylim(1.6, 2.8)
ax.set_xlim(1e7, 1e10)
HEAD_L, HEAD_W = 0.085, 0.075  # inches


def end_with_head(x, y, c):
    """Trim the line back from the tip and cap it with one outlined triangle, so the head and line meet cleanly."""
    d = (
        ax.transData.transform(np.column_stack([x, y])) / fig.dpi
    )  # inches, so the angle survives the save dpi
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(d, axis=0).T))]
    j = np.searchsorted(run, run[-1] - HEAD_L * 0.7)
    u = d[-1] - d[j]
    u /= np.hypot(*u)
    n = np.array([-u[1], u[0]])
    tri = [
        (0, 0),
        tuple(-u * HEAD_L + n * HEAD_W / 2),
        tuple(-u * HEAD_L - n * HEAD_W / 2),
    ]
    tr = fig.dpi_scale_trans + mtransforms.ScaledTranslation(x[-1], y[-1], ax.transData)
    ax.add_patch(
        mpatches.Polygon(tri, closed=True, fc=c, ec="none", transform=tr, zorder=4)
    )
    # Outline every edge except where the line enters, so the line's own casing runs straight into the head.
    cw = (LW / 2 + EDGE) / 72
    base = -u * HEAD_L
    edge = [base + n * cw, tri[1], tri[0], tri[2], base - n * cw]
    ax.plot(
        *zip(*edge),
        color=rp.BRIGHT_EDGE,
        lw=EDGE,
        solid_joinstyle="miter",
        solid_capstyle="butt",
        transform=tr,
        zorder=4.1,
    )
    return j


for (name, n), c in zip(sizes, rp.BRIGHT):
    size_offset = np.log10(n) - lo
    opt = 10 ** (7.9 + 0.7 * size_offset)
    loss = 2.2 - 0.34 * size_offset + 0.55 * np.log10(tok / opt) ** 2
    keep = (loss <= TOP) & (tok >= 1.08e7) & (tok <= 9.2e9)
    x, y = tok[keep], loss[keep]
    j1 = end_with_head(x, y, c)
    j0 = x.size - 1 - end_with_head(x[::-1], y[::-1], c)
    ax.plot(
        x[j0 : j1 + 1],
        y[j0 : j1 + 1],
        color=c,
        lw=LW,
        solid_capstyle="butt",
        path_effects=CASED,
        zorder=3,
    )
    i = np.argmin(y)
    ax.plot(x[i], y[i], "o", ms=6.5, color=c, mec=rp.BRIGHT_EDGE, mew=EDGE, zorder=5)

ax.set_xticks([1e7, 1e8, 1e9, 1e10], ["10M", "100M", "1B", "10B"])
ax.set_xlabel("Training tokens (log scale)")
ax.set_ylabel("Validation loss")

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "19_line_family.png")
