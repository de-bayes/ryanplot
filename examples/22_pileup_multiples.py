"""Compare marathon finish times on either side of four hours."""

from pathlib import Path

import numpy as np

import ryanplot as rp
from ryanplot import charts as C

rp.use()
rng = np.random.default_rng(4)
MIN = np.arange(
    210, 271
)  # minutes from 3:30 to 4:30, one bin per minute, plus the closing edge for the steps

# city, level of the smooth curve (% of finishers per minute), slope per hour, height of the pile-up
CITIES = [
    ("Race A", 0.55, 0.15, 0.40),
    ("Race B", 0.62, 0.05, 0.45),
    ("Race C", 0.62, -0.05, 0.28),
    ("Race D", 0.55, 0.20, 0.42),
    ("Race E", 0.60, 0.12, 0.32),
    ("Race F", 0.78, 0.0, 0.50),
    ("Race G", 0.52, 0.10, 0.26),
    ("Race H", 0.95, -0.60, 0.10),
]


def finishers(level, slope, bump):
    """A smooth trend, a bump that builds over the ten minutes before 4:00 and stops dead at it, and noise."""
    m = MIN[:-1] + 0.5
    trend = level + slope * (m - 240) / 60
    pile = bump * np.clip((m - 228) / 12, 0, 1) ** 2 * (m < 240)
    return np.clip(trend + pile + rng.normal(0, 0.035, m.size), 0.05, None)


fig, ax = rp.frame(
    "Finishers near four hours",
    "Share per minute. Badges give the ratio of finishers five minutes before to five after",
    size=(6.4, 4.6),
    left=0.085,
    right=0.965,
    source="Illustrative data",
)
p = ax.get_position()
ax.set_position(
    [p.x0, p.y0, p.width, p.height - 0.18 / 4.6]
)  # room for the first row's city names
axes = C._grid(fig, ax, 2, 4, sharex=True, sharey=True, wspace=0.14, hspace=0.55)
r = fig.canvas.get_renderer()
for a, (city, level, slope, bump) in zip(axes.ravel(), CITIES):
    v = finishers(level, slope, bump)
    ratio = v[25:30].sum() / v[30:35].sum()  # 3:55 to 4:00 against 4:00 to 4:05
    # Set the reference race apart in grey.
    fill, edge = (rp.FOG[200], rp.FOG[600]) if city == "Race H" else (rp.COBALT, rp.INK)
    steps = np.r_[v, v[-1]]
    a.fill_between(MIN, steps, step="post", color=fill, lw=0, zorder=2)
    a.step(MIN, steps, where="post", color=edge, lw=0.8, zorder=3)
    a.axvline(240, color=rp.INK, lw=0.8, ls=(0, (3, 2)), zorder=4)
    a.set_xlim(210, 270)
    a.set_ylim(0, 1.5)
    a.set_xticks([210, 240, 270], ["3:30", "4:00", "4:30"])
    a.set_yticks([0, 0.5, 1.0, 1.5], ["0", "0.5", "1.0", "1.5%"])
    a.tick_params(axis="x", labelsize=8.4)
    a.tick_params(axis="y", labelsize=8.4)
    a.spines["bottom"].set_visible(True)
    a.spines["bottom"].set_color(C.AXIS)
    name = a.text(
        0,
        1.07,
        city,
        transform=a.transAxes,
        fontsize=10,
        fontweight="bold",
        color=rp.ink(),
        va="bottom",
    )
    fig.canvas.draw()
    w = name.get_window_extent(r).transformed(a.transAxes.inverted()).x1
    a.text(
        w + 0.1,
        1.07,
        f"{ratio:.1f}x",
        transform=a.transAxes,
        fontsize=8.6,
        color=rp.ink(),
        va="bottom",
        bbox={
            "boxstyle": "round,pad=0.3,rounding_size=0.5",
            "fc": rp.FOG[100],
            "ec": "none",
        },
    )
for a in axes[0]:
    a.tick_params(axis="x", labelbottom=False)
for a in axes[1]:
    # End labels lean inward so 4:30 in one panel never meets 3:30 in the next.
    lab = a.get_xticklabels()
    lab[0].set_ha("left")
    lab[-1].set_ha("right")
for a in axes[:, 1:].ravel():
    a.tick_params(axis="y", labelleft=False)

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "22_pileup_multiples.png")
