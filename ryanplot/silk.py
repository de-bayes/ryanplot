"""Silk threads: each item is a small bundle of hairs running from its left value to its right value. Ink adds up where
bundles overlap, so a crowd reads as tone and no single line shouts."""

import numpy as np
from matplotlib.colors import LinearSegmentedColormap

BLUE = LinearSegmentedColormap.from_list(
    "silk_blue", ["#ffffff", "#c4e4f3", "#5fb4de", "#1c7fc0", "#0d4c86", "#082a52"]
)
WARM = LinearSegmentedColormap.from_list(
    "silk_warm", ["#ffffff", "#fcd5c6", "#f58c68", "#e2502f", "#a93319", "#641a10"]
)
YLIM = (-0.03, 1.03)


def _smooth(t):
    """Smoothstep, level at both ends."""
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def silk(left, right, w=2600, h=1800, hairs=14, spread=0.006, k=0.6, warm=False, seed=3):
    """RGB image of threads from left to right, values in [0, 1]. Raise k for lighter ink. Set warm=True to fade blue to ember."""
    rng = np.random.default_rng(seed)
    a, b = (np.repeat(np.asarray(v, float), hairs) for v in (left, right))
    a, b = a + rng.normal(0, spread, a.size), b + rng.normal(0, spread, b.size)
    ink = np.zeros((h, w))
    prev = None
    for x in range(
        w
    ):  # one pixel column at a time, weighted by path length so steep threads keep their tone
        e = _smooth(x / (w - 1))
        y = (YLIM[1] - (a * (1 - e) + b * e)) / (YLIM[1] - YLIM[0]) * h - 0.5
        step = np.zeros_like(y) if prev is None else y - prev
        prev = y
        n = max(1, int(np.ceil(np.abs(step).max() / 0.5)))
        for j in range(n):  # fill the gap to the last column so steep threads stay unbroken
            yy = y - step * j / n
            i = np.floor(yy).astype(int)
            f = yy - i
            wt = 0.05 * np.hypot(1, step) / n
            for ii, ww in ((i, wt * (1 - f)), (i + 1, wt * f)):
                m = (ii >= 0) & (ii < h)
                ink[:, x] += np.bincount(ii[m], ww[m], minlength=h)
    tone = (1 - np.exp(-ink / k)) ** 0.85
    img = BLUE(tone)[..., :3]
    if warm:
        g = _smooth((np.linspace(0, 1, w) - 0.25) / 0.6)[None, :, None]
        img = img * (1 - g) + WARM(tone)[..., :3] * g
    return img


def threads(ax, left, right, left_label, right_label, left_color, right_color, ticks=True, **kw):
    """Draw silk on ax with a rail and a coloured name at each end and a percent scale on the left."""
    ax.imshow(
        silk(left, right, **kw),
        extent=(0, 1, *YLIM),
        aspect="auto",
        interpolation="lanczos",
        zorder=2,
    )
    ax.set_xlim(0, 1)
    ax.set_ylim(*YLIM)
    ax.set_xticks([])
    ax.grid(False)
    v = [0, 0.25, 0.5, 0.75, 1]
    ax.set_yticks(v, [f"{t:.0%}" if ticks else "" for t in v])
    for s in ax.spines.values():
        s.set_visible(False)
    for x, ha, t, c in (
        (0, "left", left_label, left_color),
        (1, "right", right_label, right_color),
    ):
        ax.plot([x, x], [0, 1], color="#cfcfcf", lw=0.8, zorder=3, clip_on=False)
        ax.annotate(
            t,
            (x, YLIM[0]),
            xytext=(0, -9),
            textcoords="offset points",
            ha=ha,
            va="top",
            fontsize=9.6,
            color=c,
            fontweight="bold",
            annotation_clip=False,
        )
