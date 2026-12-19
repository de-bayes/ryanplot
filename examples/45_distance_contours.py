"""Find the sites that minimize the average and the longest drone flights."""

from pathlib import Path

import numpy as np
import ryanplot as rp
from matplotlib.colors import LinearSegmentedColormap

rp.use()
# Locations in kilometres, in order around a convex quadrilateral.
clinics = np.array([[-5, 0.0], [-3, 4.0], [4, -3.0], [-3, -2.5]])
a, b, c, d = clinics
# The diagonal intersection minimizes the sum by the triangle inequality.
t, u = np.linalg.solve(np.column_stack([c - a, b - d]), b - a)
assert 0 <= t <= 1 and 0 <= u <= 1
median = a + t * (c - a)
# Three clinics form an acute triangle on a 5 km circle. The fourth lies inside.
sides = np.array([b - a, c - a])
center = a + np.linalg.solve(2 * sides, (sides**2).sum(axis=1))
u, v = np.linalg.solve(sides.T, center - a)
assert min(u, v, 1 - u - v) > 0
assert np.linalg.norm(d - center) <= np.linalg.norm(a - center)


def flights(x, y):
    """Return the four one-way distances from each site."""
    return np.stack([np.hypot(u - x, v - y) for u, v in clinics])


def contours(site, measure, levels):
    """Trace each level outward along rays from its minimum."""
    angles = np.linspace(0, 2 * np.pi, 240, endpoint=False)
    dx, dy = np.cos(angles), np.sin(angles)
    low, high = 0, 2 * levels.max()
    for _ in range(25):
        r = (low + high) / 2
        distance = measure(flights(site[0] + r * dx, site[1] + r * dy), axis=0)
        inside = distance < levels[:, None]
        low, high = np.where(inside, r, low), np.where(inside, high, r)
    return np.stack([site[0] + r * dx, site[1] + r * dy], axis=2)


fig, axes = rp.frame(
    "Four clinics, one drone base",
    "One-way flight distances from each possible base",
    size=(6.4, 4.0),
    left=0.035,
    right=0.965,
    wspace=0.08,
    ncols=2,
    legend_rows=2,
    bottom=0.105,
    source="Illustrative data",
)
spot = rp.INK
rp.legend(fig, [("Clinic", spot, "dot"), ("Best site", rp.INK, "ring")])
fig.text(
    0.965, fig._legend_y, "Each contour adds 500 m", ha="right", va="center", fontsize=9
)

cmap = LinearSegmentedColormap.from_list(
    "distance", [rp.EMBER_RAMP[i] for i in (600, 400, 300, 100, 50)]
)
for ax, site, measure, label in zip(
    axes, [median, center], [np.mean, np.max], ["Average flight", "Longest flight"]
):
    best = measure(flights(*site))
    extra = np.arange(9, 0, -0.5)
    rings = contours(site, measure, best + extra)
    for ring, km in zip(rings, extra):
        ax.fill(*ring.T, fc=cmap((km - 0.5) / 5.5), ec="white", lw=0.6)
    ax.plot(*clinics.T, "o", ms=6.4, mfc=spot, mec="white", mew=1)
    ax.plot(*site, "o", ms=8, mfc="white", mec=rp.INK, mew=1.6)
    ax.set(xlim=(-6.7, 5.7), ylim=(-4.5, 5.5), aspect="equal")
    ax.set_title(f"{label}    {best:.1f} km minimum", fontsize=10.4, loc="left", pad=8)
    ax.set_axis_off()

rp.save(fig, Path(__file__).resolve().parents[1] / "out" / "45_distance_contours.png")
