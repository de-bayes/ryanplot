"""Core style: palette, rcParams, figure frame, legends and small marks. Every other module builds on this."""

import os
import pathlib
import warnings

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_hex, to_rgb
from matplotlib.patches import Patch
from matplotlib.path import Path
from matplotlib.transforms import Bbox, IdentityTransform

# LAGOON[500] is the blue for a single highlighted series.
LAGOON = {
    50: "#f1f6fc",
    100: "#dbe8f6",
    200: "#c3daf3",
    300: "#a6cbf3",
    400: "#6fa9e8",
    500: "#3a8ade",
    600: "#2a6fcc",
    700: "#1e5aba",
    800: "#173a86",
    900: "#121e4e",
    950: "#0c1434",
}
INDIGO = {
    50: "#f3f7ff",
    100: "#e0eafe",
    200: "#c3d4fe",
    300: "#a3bcfd",
    400: "#83a1fc",
    500: "#6886f4",
    600: "#566ed9",
    700: "#485ab2",
    800: "#3d4a88",
    900: "#323a60",
    950: "#252a3e",
}
EMBER_RAMP = {
    50: "#fff4f3",
    100: "#fee2de",
    200: "#fec4bb",
    300: "#fda293",
    400: "#fb7a63",
    500: "#eb583b",
    600: "#cf401e",
    700: "#a93716",
    800: "#83331b",
    900: "#5e2d1e",
    950: "#3d241b",
}
GOLD = {
    50: "#fff5ec",
    100: "#fde5cd",
    200: "#f3cda5",
    300: "#e9b273",
    400: "#dc9533",
    500: "#c17f11",
    600: "#a26c0d",
    700: "#855909",
    800: "#6b4806",
    900: "#503811",
    950: "#352916",
}
SKY_RAMP = {
    50: "#eff8ff",
    100: "#d6eefd",
    200: "#b3daf5",
    300: "#8ac6ee",
    400: "#5dafe5",
    500: "#3398d5",
    600: "#1780bc",
    700: "#1a699a",
    800: "#225477",
    900: "#244056",
    950: "#1f2d39",
}
PLUM_RAMP = {
    50: "#fff3f9",
    100: "#fee0ee",
    200: "#f5c4db",
    300: "#eda4c8",
    400: "#e283b2",
    500: "#d0659c",
    600: "#b64f84",
    700: "#96416c",
    800: "#753955",
    900: "#552f40",
    950: "#39242d",
}
FOG = {
    50: "#f6f6f6",
    100: "#ececec",
    200: "#dedede",
    300: "#cfcfcf",
    400: "#b3b3b3",
    500: "#9b9b9b",
    600: "#7f7f7f",
    700: "#686868",
    800: "#4a4a4a",
    900: "#333333",
    950: "#232323",
}
RAMPS = {
    "lagoon": LAGOON,
    "indigo": INDIGO,
    "ember": EMBER_RAMP,
    "gold": GOLD,
    "sky": SKY_RAMP,
    "plum": PLUM_RAMP,
    "fog": FOG,
}

INK = FOG[950]
MUTED = FOG[700]
GRID = FOG[100]
PANEL = FOG[50]
WHITE = "#FFFFFF"
# Old names kept so every chart follows: COBALT is the signature ("ours"), EMERALD the indigo partner.
COBALT = LAGOON[500]
EMERALD = "#1e5aba"
RED = "#de4e36"
AMBER = "#ba8a36"
YELLOW = GOLD[300]
AZURE = "#5a42ae"
GRAY = FOG[500]
MINT = LAGOON[100]


def on(c):
    """Text colour for a label sitting on fill c: ink on light fills such as pale blue, white on dark ones."""
    r = np.array(to_rgb(c))
    r = np.where(r <= 0.04045, r / 12.92, ((r + 0.055) / 1.055) ** 2.4)
    return INK if r @ [0.2126, 0.7152, 0.0722] > 0.3 else WHITE


def tint(c, t):
    """Mix with white, keeping the fraction t of the original colour."""
    r = np.array(to_rgb(c))
    return to_hex(1 - (1 - r) * t)


def shade(c, t):
    """Mix with a fraction t of ink."""
    r, k = np.array(to_rgb(c)), np.array(to_rgb(INK))
    return to_hex(r + (k - r) * t)


def ramp(c):
    """Four steps of one hue: [pale, light, base, deep]."""
    return [tint(c, 0.18), tint(c, 0.45), to_hex(to_rgb(c)), shade(c, 0.4)]


OURS = [LAGOON[100], LAGOON[300], LAGOON[500], LAGOON[800]]  # ours, always
WITH = [INDIGO[100], INDIGO[300], INDIGO[600], INDIGO[800]]  # with our method, frontiers, gains
OTHER = [
    EMBER_RAMP[100],
    EMBER_RAMP[300],
    EMBER_RAMP[500],
    EMBER_RAMP[700],
]  # the main competitor or contrast family
WARM = [GOLD[100], GOLD[200], GOLD[400], GOLD[600]]  # a third family
NEUTRAL = [FOG[100], FOG[300], FOG[500], FOG[800]]  # everyone else
SERIES = [COBALT, RED, EMERALD, AMBER, AZURE, GRAY, INK]

# Tile families: six steps of a ramp, saturated to pale. Use for tiles, stacked categories, diagrams.
EMBER = [EMBER_RAMP[s] for s in (500, 400, 300, 200, 100, 50)]
APRICOT = [GOLD[s] for s in (500, 400, 300, 200, 100, 50)]
SKY = [SKY_RAMP[s] for s in (500, 400, 300, 200, 100, 50)]
PLUM = [PLUM_RAMP[s] for s in (800, 700, 600, 500, 400, 300)]
TILE = [EMBER, APRICOT, SKY, PLUM]
TILE_GRAY = [FOG[200], FOG[100], FOG[50], "#F8FBFC"]
# Categorical colours inspired by Observable 10.
OBS = {
    "blue": "#1e5aba",
    "gold": "#ba8a36",
    "coral": "#de4e36",
    "teal": "#429672",
    "green": "#429672",
    "pink": "#ae427e",
    "purple": "#5a42ae",
    "sky": "#aed2f0",
    "brown": "#8a6a4e",
    "grey": "#9b9b9b",
}
# Categorical set, in order. Fog 300 is "everyone else".
CAT = [LAGOON[500], OBS["coral"], OBS["purple"], OBS["pink"], OBS["gold"], OBS["green"], FOG[300]]
# Bright mode: four loud groups that are equals, none of them "ours" (the Gapminder idea).
# BRIGHT_EDGE is the hairline round every circle.
BRIGHT = [
    "#4269d0",
    "#efb118",
    "#ff725c",
    "#6cc5b0",
]  # vivid Observable four, kept for bubbles and size families
BRIGHT_EDGE = "#3A3A3A"
WATERMARK = "#E3E7EA"
# Ordered line family: lines that differ by one continuous parameter, light lagoon to deep indigo.
FAMILY = [LAGOON[300], LAGOON[500], LAGOON[700], LAGOON[900]]
FAMILY_CMAP = mpl.colors.LinearSegmentedColormap.from_list("family", FAMILY)
# Two-sided diverging field: ember low, fog middle, lagoon high.
DIVERGE = [EMBER_RAMP[700], EMBER_RAMP[300], FOG[50], LAGOON[300], LAGOON[700]]
DIVERGE_CMAP = mpl.colors.LinearSegmentedColormap.from_list("diverge", DIVERGE)
# Vivid ordered scale, gold to violet with lightness falling: model size and other sweeps where every step should glow.
SUNSET = ["#ffc53d", "#ff8a4c", "#ff4f8f", "#b45cff", "#7340f0"]
SUNSET_CMAP = mpl.colors.LinearSegmentedColormap.from_list("sunset", SUNSET)

# Prefer system fonts and fall back to the families included with Matplotlib.
_FONTS = set(mpl.font_manager.get_font_names())
SANS = [
    next(
        f
        for f in ("Helvetica Neue", "Helvetica", "Arial", "Liberation Sans", "DejaVu Sans")
        if f in _FONTS
    )
]
MONO = [
    next(f for f in ("Menlo", "Consolas", "Liberation Mono", "DejaVu Sans Mono") if f in _FONTS)
]


def use(dark=False):
    """Apply the palette, typography and grid defaults to subsequent figures."""
    ink, mut, grid, bg = (
        (INK, MUTED, GRID, WHITE) if not dark else ("#ECECEA", "#9A9794", "#2E2E2E", "#111111")
    )
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": SANS,
            "font.size": 10,
            "text.color": ink,
            "axes.labelcolor": mut,
            "axes.edgecolor": grid,
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "grid.color": grid,
            "grid.linewidth": 0.8,
            "axes.axisbelow": True,
            "axes.prop_cycle": mpl.cycler(color=SERIES),
            "axes.facecolor": bg,
            "figure.facecolor": bg,
            "savefig.facecolor": bg,
            "xtick.color": mut,
            "ytick.color": mut,
            "xtick.labelcolor": ink,
            "ytick.labelcolor": mut,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
            "xtick.major.pad": 7,
            "ytick.major.pad": 6,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9,
            "axes.labelsize": 9.5,
            "axes.labelpad": 8,
            "lines.linewidth": 1.8,
            "lines.markersize": 5,
            "legend.frameon": False,
            "figure.dpi": 100,
            "savefig.dpi": 200,
            "mathtext.fontset": "custom",
            "mathtext.rm": SANS[0],
            "hatch.color": ink,
            "text.parse_math": False,  # "$5" in a caption is money, not math
        }
    )
    global _DARK
    _DARK = dark


_DARK = False


def ink():
    return "#ECECEA" if _DARK else INK


def muted():
    return "#9A9794" if _DARK else MUTED


# Header rhythm, in inches: every gap between stacked header lines is HEAD_GAP, measured between text boxes.
HEAD_TOP = 0.16
HEAD_GAP = 0.08
PLOT_GAP = 0.22
CAP_SIZE = 7.8
CAP_LINE = 0.16
CAP_PAD = 0.1
CAP_GAP = 0.14


def caption_height(caption=None, source=None):
    """Inches the one-line caption takes at the bottom of a frame."""
    return 0 if not (caption or source) else CAP_PAD + CAP_LINE + 0.04


def _caption(fig, title, caption, num, source):
    """Reserve a source line at bottom right and an optional note at bottom left."""
    W, H = fig.get_size_inches()
    r = fig.canvas.get_renderer()
    x0, room = 0.035, 0.93
    inv = fig.transFigure.inverted()
    y = CAP_PAD / H
    fig._caps = []
    left, right = x0, x0 + room
    if source:
        s = (
            source
            if source.lower().startswith(("data", "source", "illustrative"))
            else f"Data: {source}"
        )
        t = fig.text(
            right,
            y,
            s,
            fontsize=CAP_SIZE - 0.6,
            color=tint(muted(), 0.8),
            va="baseline",
            ha="right",
        )
        fig._caps.append(t)
        right = t.get_window_extent(r).transformed(inv).x0 - 0.18 / W
    if caption:
        t = fig.text(
            left,
            y,
            caption,
            fontsize=CAP_SIZE + 1.2,
            family=SANS,
            style="italic",
            color=ink(),
            va="baseline",
        )
        fig._caps.append(t)
        if t.get_window_extent(r).transformed(inv).x1 > right:
            warnings.warn(f"ryanplot: caption line overflows in figure '{title}'. Shorten it.")


def frame(
    title,
    subtitle=None,
    size=(6.4, 4.6),
    ncols=1,
    legend_rows=0,
    caption=None,
    num=None,
    left=0.11,
    right=0.96,
    bottom=None,
    wspace=0.28,
    source=None,
    **kw,
):
    """Return a figure and one axes or a row of axes.

    Set legend_rows to reserve space under the title. The optional source
    appears in the lower right corner.
    """
    fig, axes = plt.subplots(1, ncols, figsize=size, squeeze=False, **kw)
    axes = axes[0]
    H = size[1]
    r = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()
    y = 1 - HEAD_TOP / H
    t = fig.text(
        0.035, y, title, fontsize=14, family=SANS, fontweight="bold", color=ink(), va="top"
    )
    y = t.get_window_extent(r).transformed(inv).y0
    if subtitle:
        t = fig.text(0.035, y - HEAD_GAP / H, subtitle, fontsize=9.5, color=muted(), va="top")
        y = t.get_window_extent(r).transformed(inv).y0
    # Measure one 9 pt label to set the legend row height.
    probe = fig.text(0, 0, "Lp", fontsize=9)
    lh = probe.get_window_extent(r).height / fig.dpi
    probe.remove()
    fig._legend_step = (lh + HEAD_GAP) / H
    fig._legend_y = y - (HEAD_GAP + lh / 2) / H
    if legend_rows:
        y = fig._legend_y - (legend_rows - 1) * fig._legend_step - lh / 2 / H
    top = y - PLOT_GAP / H
    if caption or source:
        _caption(fig, title, caption, num, source)
    b = bottom if bottom is not None else (0.62 + caption_height(caption, source)) / H
    fig.subplots_adjust(left=left, right=right, top=top, bottom=b, wspace=wspace)
    return fig, (axes if ncols > 1 else axes[0])


def legend(fig, items, row=0, x0=0.035, gap=0.03):
    """One legend row under the subtitle. items: (label, colour, kind) with kind in
    'dot', 'ring', 'line', 'dash', 'box', 'hollow' or a marker character."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.get_size_inches()
    y = fig._legend_y - row * getattr(fig, "_legend_step", 0.24 / H)
    x = x0
    for label, c, kind in items:
        dx = 0.016
        if kind in ("line", "dash"):
            fig.add_artist(
                plt.Line2D(
                    [x, x + 0.03],
                    [y, y],
                    color=c,
                    lw=1.8,
                    ls="-" if kind == "line" else (0, (3, 2)),
                    transform=fig.transFigure,
                )
            )
            dx = 0.038
        elif kind in ("box", "hollow"):
            fig.add_artist(
                plt.Rectangle(
                    (x, y - 0.045 / H),
                    0.1 / W,
                    0.1 / H,
                    transform=fig.transFigure,
                    fc=c if kind == "box" else "none",
                    ec=ink() if kind == "hollow" else "none",
                    lw=0.9,
                )
            )
            dx = 0.024
        else:
            m = {"dot": "o", "ring": "o"}.get(kind, kind)
            fig.add_artist(
                plt.Line2D(
                    [x + 0.006],
                    [y],
                    marker=m,
                    ms=6.5,
                    color=c,
                    mfc=c if kind != "ring" else "none",
                    mew=1.3,
                    ls="",
                    transform=fig.transFigure,
                )
            )
            dx = 0.022
        t = fig.text(x + dx, y, label, fontsize=9, color=ink(), va="center")
        x = t.get_window_extent(r).transformed(fig.transFigure.inverted()).x1 + gap


def colorbar(
    fig, cmap, vmin, vmax, label=None, row=0, x0=0.035, width=0.22, lo=None, hi=None, fmt="{:g}"
):
    """Continuous colour key with triangular tips.
    End labels sit inline beside the bar (lo/hi text, or the formatted vmin/vmax), so the key stays one row."""
    H = fig.get_figheight()
    y = fig._legend_y - row * getattr(fig, "_legend_step", 0.24 / H)
    r = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()
    x = x0
    for text, col in ((label, ink()), (lo if lo is not None else fmt.format(vmin), muted())):
        if text:
            t = fig.text(x, y, text, fontsize=9, color=col, va="center")
            x = t.get_window_extent(r).transformed(inv).x1 + 0.012
    h = 0.1 / H
    cax = fig.add_axes([x, y - h / 2, width, h])
    cb = fig.colorbar(
        mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(vmin, vmax), cmap=cmap),
        cax=cax,
        orientation="horizontal",
        extend="both",
        extendfrac=0.06,
    )
    cb.outline.set_linewidth(0.5)
    cb.outline.set_edgecolor(BRIGHT_EDGE)
    cb.set_ticks([])
    fig.text(
        x + width + 0.012,
        y,
        hi if hi is not None else fmt.format(vmax),
        fontsize=9,
        color=muted(),
        va="center",
    )
    return cb


class _RoundBar(Patch):
    """Bar whose far end has rounded corners, built in screen space at draw time so the radius stays round
    whatever the axis limits or aspect. Kept as a tiny Patch subclass because the shape depends on the live transform."""

    def __init__(self, ax, x0, y0, w, h, radius, horizontal, **kw):
        super().__init__(**kw)
        self._ax, self._box, self._r, self._hz = ax, (x0, y0, w, h), radius, horizontal

    def get_transform(self):
        return IdentityTransform()

    def get_path(self):
        x0, y0, w, h = self._box
        (X0, Y0), (X1, Y1) = self._ax.transData.transform([(x0, y0), (x0 + w, y0 + h)])
        if self._hz:  # rotate so the far (rounded) end is "up", build, rotate back
            pts = _round_end(Y0, X0, Y1, X1, self._r * self._ax.figure.dpi / 72)
            return Path([(b, a) for a, b in pts[0]], pts[1])
        return Path(*_round_end(X0, Y0, X1, Y1, self._r * self._ax.figure.dpi / 72))


def _round_end(X0, Y0, X1, Y1, r):
    """Vertices and codes of a box from base Y0 to far end Y1 with the two far corners rounded by r pixels."""
    xa, xb = min(X0, X1), max(X0, X1)
    s = 1 if Y1 >= Y0 else -1
    r = max(0.0, min(r, (xb - xa) / 2, abs(Y1 - Y0)))
    v = [
        (xa, Y0),
        (xa, Y1 - s * r),
        (xa, Y1),
        (xa + r, Y1),
        (xb - r, Y1),
        (xb, Y1),
        (xb, Y1 - s * r),
        (xb, Y0),
        (xa, Y0),
    ]
    c = [
        Path.MOVETO,
        Path.LINETO,
        Path.CURVE3,
        Path.CURVE3,
        Path.LINETO,
        Path.CURVE3,
        Path.CURVE3,
        Path.LINETO,
        Path.CLOSEPOLY,
    ]
    return v, c


def rbar(
    ax,
    x,
    h,
    width=0.72,
    bottom=0,
    color=COBALT,
    edgecolor=None,
    lw=0.9,
    zorder=2,
    horizontal=False,
    radius=2.6,
):
    """Draw a bar with a rounded end and a thin ink outline.
    Returns the patch. radius is in points."""
    x0, w = x - width / 2, width
    box = (bottom, x0, h, w) if horizontal else (x0, bottom, w, h)
    p = _RoundBar(
        ax,
        *box,
        radius,
        horizontal,
        facecolor=color,
        edgecolor=edgecolor or ink(),
        lw=lw,
        zorder=zorder,
        joinstyle="round",
    )
    ax.add_patch(p)
    # The patch lives in screen space, so supply the data bounds explicitly.
    ax.update_datalim([(box[0], box[1]), (box[0] + box[2], box[1] + box[3])])
    (p.sticky_edges.x if horizontal else p.sticky_edges.y).append(bottom)
    ax.autoscale_view()
    return p


def bars(ax, x, v, colors, width=0.72, labels=True, fmt="{:.1f}%", hollow=None, edge=True):
    """OpenAI-style bars: rounded top, thin ink outline, value on top. hollow=[bool] draws white bars for baselines."""
    if hollow is None:
        hollow = [False] * len(v)
    for xi, vi, c, h in zip(x, v, colors, hollow):
        rbar(ax, xi, vi, width, color=WHITE if h else c, edgecolor=ink() if (edge or h) else c)
        if labels:
            ax.text(
                xi,
                vi,
                " " + fmt.format(vi) + " ",
                ha="center",
                va="bottom" if vi >= 0 else "top",
                fontsize=9,
                color=ink(),
                zorder=3,
            )


def inner(ax, x, v, color, width=0.72, fmt="{:.1f}%"):
    """The 'without' value drawn inside a bar in a lighter step of the same hue, labelled inside."""
    for xi, vi in zip(x, v):
        if vi is None:
            continue
        # Square top: a rounded corner halfway up a bar reads as a second bar end.
        ax.bar(xi, vi, width, color=color, edgecolor=ink(), lw=0.9, zorder=3)
        ax.text(
            xi, vi - 1.2, fmt.format(vi), ha="center", va="top", fontsize=8.6, color=ink(), zorder=4
        )


def interval(ax, x, mid, lo95, hi95, lo50=None, hi50=None, color=COBALT, horizontal=False, w=3.4):
    """Draw the outer interval, an optional inner interval and a point estimate."""
    if (lo50 is None) != (hi50 is None):
        raise ValueError("Pass both endpoints of the inner interval or neither.")

    def draw(values, positions, **kw):
        ax.plot(*((values, positions) if horizontal else (positions, values)), color=color, **kw)

    draw([lo95, hi95], [x, x], lw=1, alpha=0.75, solid_capstyle="butt")
    if lo50 is not None:
        draw([lo50, hi50], [x, x], lw=w, solid_capstyle="butt")
    draw(mid, x, marker="o", ms=4.2, mfc=ax.get_facecolor(), mec=color, mew=1.2)


def refline(ax, y, text, x=None, color=None):
    """Dashed reference line with its label sitting on it (OpenAI parity line)."""
    c = color or ink()
    ax.axhline(y, color=c, lw=0.9, ls=(0, (3, 3)), zorder=1)
    x0 = ax.get_xlim()[0] if x is None else x
    ax.text(x0, y, " " + text, fontsize=8.8, color=c, va="bottom", ha="left")


def tag(ax, x, y, s, ours=False, dx=6, dy=3, ha="left", va="bottom", color=None):
    """Direct label beside a mark (Thinking Machines). Ours is bold."""
    ax.annotate(
        s,
        (x, y),
        xytext=(dx, dy),
        textcoords="offset points",
        ha=ha,
        va=va,
        fontsize=9.2,
        color=color or ink(),
        fontweight="bold" if ours else "normal",
    )


def pill(ax, x, y, s, color=EMERALD):
    """Small rounded callout for the headline delta, e.g. '+7.4 points'."""
    ax.text(
        x,
        y,
        s,
        ha="center",
        va="center",
        fontsize=8.8,
        color=shade(color, 0.15),
        fontweight="bold",
        bbox={
            "boxstyle": "round,pad=0.42,rounding_size=0.85",
            "fc": tint(color, 0.16),
            "ec": "none",
        },
        zorder=5,
    )


def bubbles(ax, x, y, size, colors, max_size=2400, alpha=0.86):
    """Gapminder circles: area follows size, the largest are drawn first so small ones stay on top."""
    x, y, size = map(np.asarray, (x, y, size))
    colors = np.asarray(colors, dtype=object)
    order = np.argsort(-size)
    a = size / size.max() * max_size
    ax._bubble_scale = max_size / size.max()
    return ax.scatter(
        x[order],
        y[order],
        s=a[order],
        c=list(colors[order]),
        alpha=alpha,
        edgecolors=BRIGHT_EDGE,
        linewidths=0.6,
        zorder=3,
    )


def bubble_label(ax, x, y, size, text, side="right", color=None, **kw):
    """Label a bubble just outside its edge, and redraw that circle on top of its neighbours so its whole
    outline shows and the name plainly belongs to it. Pass the circle's colour to redraw it."""
    if color is not None:
        ax.scatter(
            [x],
            [y],
            s=size * ax._bubble_scale,
            c=[tint(color, 0.86)],
            alpha=1,
            edgecolors=BRIGHT_EDGE,
            linewidths=0.6,
            zorder=4,
        )
    r = np.sqrt(size * ax._bubble_scale / np.pi) + 3
    dx, dy, ha, va = {
        "right": (r, 0, "left", "center"),
        "left": (-r, 0, "right", "center"),
        "top": (0, r, "center", "bottom"),
        "bottom": (0, -r, "center", "top"),
    }[side]
    ax.annotate(
        text,
        (x, y),
        xytext=(dx, dy),
        textcoords="offset points",
        ha=ha,
        va=va,
        fontsize=kw.pop("fontsize", 8.8),
        color=kw.pop("tcolor", INK),
        zorder=6,
        **kw,
    )


def watermark(ax, s, size=132):
    """A huge pale bold label centred behind the data, Gapminder's year: says which slice of time you are looking at."""
    ax.text(
        0.5,
        0.5,
        s,
        transform=ax.transAxes,
        ha="center",
        va="center_baseline",
        fontsize=size,
        color=WATERMARK,
        zorder=0,
        fontweight="bold",
    )


def pct(ax, axis="y", dec=0):
    """Format values already expressed as percentages, for example 25 as 25%."""
    target = ax.yaxis if axis == "y" else ax.xaxis
    target.set_major_formatter(lambda v, _: f"{v:.{dec}f}%")


def _tuck_caption(fig):
    """Lift the caption to CAP_GAP under the lowest plot artist and return the crop box, so the gap never depends on guessed margins."""
    caps = getattr(fig, "_caps", None)
    if not caps:
        return None
    r = fig.canvas.get_renderer()
    fig.draw_without_rendering()
    others = [
        a.get_window_extent(r) for a in fig.texts + fig.legends if a not in caps and a.get_visible()
    ]
    others += [ax.get_tightbbox(r) for ax in fig.axes if ax.get_visible()]
    low = min(b.y0 for b in others if b is not None and b.height > 0)
    top = max(t.get_window_extent(r).y1 for t in caps)
    dy = (low - CAP_GAP * fig.dpi - top) / fig.bbox.height
    if dy > 0:
        for t in caps:
            t.set_y(t.get_position()[1] + dy)
    bottom = min(t.get_window_extent(r).y0 for t in caps) / fig.dpi - CAP_PAD
    W, H = fig.get_size_inches()
    return Bbox([[0, max(bottom, 0)], [W, H]])


WIDTH_PX = 3840


def _keep_left(fig, pad=0.06):
    """Nothing gets cut off: if a y label or tick label pokes past the left edge, squeeze the plots rightward."""
    plots = [a for a in fig.axes if a.get_visible() and a.axison and a.get_label() != "<colorbar>"]
    if not plots:
        return
    r = fig.canvas.get_renderer()
    W = fig.get_figwidth()
    x0 = min(a.get_tightbbox(r).x0 for a in plots) / fig.dpi  # inches
    if x0 >= pad:
        return
    L = min(a.get_position().x0 for a in plots)
    R = max(a.get_position().x1 for a in plots)
    k = (R - L - (pad - x0) / W) / (R - L)
    for a in fig.axes:
        p = a.get_position()
        if p.x0 >= L - 1e-6 and p.x1 <= R + 1e-6:
            a.set_position([R - (R - p.x0) * k, p.y0, p.width * k, p.height])


def snap(ax, which="xy"):
    """End every gridded axis on a tick, so the first and last gridlines sit at the same spacing as the rest.
    An end pulls in to the nearest tick when the data clears it, else pushes out to the next tick, so no dot
    is ever cut in half by the frame.
    Set limits explicitly for hand-labelled ticks."""
    from matplotlib.ticker import FixedFormatter

    for nm in which:
        axis = ax.yaxis if nm == "y" else ax.xaxis
        if not any(line.get_visible() for line in axis.get_gridlines()):
            continue
        log = axis.get_scale() == "log"
        if axis.get_scale() not in ("linear", "log"):
            continue
        f = np.log10 if log else (lambda v: v)
        g = (lambda v: 10**v) if log else (lambda v: v)
        lo, hi = ax.get_ylim() if nm == "y" else ax.get_xlim()
        flip = lo > hi
        lo, hi = sorted((lo, hi))
        t = np.array(sorted(v for v in axis.get_ticklocs() if lo - 1e-9 <= v <= hi + 1e-9))
        if t.size < 2:
            continue
        ft = f(t)
        step = np.diff(ft)
        if step[0] <= 0 or not np.allclose(step, step[0], rtol=1e-6, atol=0):
            continue  # 1-2-5 log ticks and other uneven sets: leave to the chart
        step = step[0]
        sib = (ax.get_shared_y_axes() if nm == "y" else ax.get_shared_x_axes()).get_siblings(
            ax
        )  # panels sharing it
        d0 = min((a.dataLim.y0 if nm == "y" else a.dataLim.x0) for a in sib)
        d1 = max((a.dataLim.y1 if nm == "y" else a.dataLim.x1) for a in sib)
        fixed = isinstance(axis.get_major_formatter(), FixedFormatter)
        # Only the log transform needs positive data. Keep negative linear values intact.
        if log:
            d0, d1 = max(d0, 1e-300), max(d1, 1e-300)
        room = 0.06 * step
        new_lo, new_hi = lo, hi
        if f(lo) < ft[0] - 1e-9:
            new_lo = t[0] if (f(d0) >= ft[0] + room) else g(ft[0] - step)
        if f(hi) > ft[-1] + 1e-9:
            new_hi = t[-1] if (f(d1) <= ft[-1] - room) else g(ft[-1] + step)
        if fixed and (new_lo < lo or new_hi > hi):
            continue
        if (new_lo, new_hi) == (lo, hi):
            continue
        lim = (new_hi, new_lo) if flip else (new_lo, new_hi)
        (ax.set_ylim if nm == "y" else ax.set_xlim)(*lim)
        if not fixed:
            n = round((f(new_hi) - f(new_lo)) / step)
            (ax.set_yticks if nm == "y" else ax.set_xticks)(g(f(new_lo) + step * np.arange(n + 1)))


def _clashes(texts, pts, r, pad):
    """Find labels that touch text or markers given by (x, y, radius) in pixels."""
    texts = [
        t
        for t in texts
        if t.get_visible()
        and t.get_text().strip()
        and t.get_alpha() not in (0,)
        and t.get_fontsize() < 40
    ]  # big watermarks are meant to sit behind everything
    # Text.get_window_extent, not the annotation's own, so an arrow reaching its target does not count.
    boxes = [mpl.text.Text.get_window_extent(t, r).padded(pad) for t in texts]
    hits = []
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            if boxes[i].overlaps(boxes[j]):
                hits.append(f"{texts[i].get_text()!r} touches {texts[j].get_text()!r}")
    for t, b in zip(texts, boxes):
        for x, y, q in pts:
            dx = max(b.x0 - x, 0, x - b.x1)
            dy = max(b.y0 - y, 0, y - b.y1)
            if dx * dx + dy * dy < q * q:
                hits.append(f"{t.get_text()!r} sits on a marker")
                break
    return hits


def _markers(fig, collections, lines):
    """(x, y, radius) in display px for every scatter point and line marker."""
    pts = []
    for c in collections:
        if not hasattr(c, "get_sizes") or not len(c.get_sizes()) or not len(c.get_offsets()):
            continue
        xy = c.get_offset_transform().transform(c.get_offsets())
        rad = np.sqrt(np.resize(c.get_sizes(), len(xy))) * fig.dpi / 72 / 2
        pts += [(x, y, q) for (x, y), q in zip(xy, rad)]
    for ln in lines:
        if ln.get_marker() in (None, "None", "", " ") or not ln.get_visible():
            continue
        xy = ln.get_transform().transform(ln.get_xydata())
        pts += [(x, y, ln.get_markersize() * fig.dpi / 72 / 2) for x, y in xy]
    return pts


def check_overlaps(fig, pad=1.0):
    """Names of text that touches other text or sits on a plotted marker (scatter points, line markers), in display px.
    Check text in each plot and in the figure header and footer separately.
    Labels inside bars are allowed."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    hits = []
    for ax in fig.axes:
        hits += _clashes(ax.texts, _markers(fig, ax.collections, ax.lines), r, pad)
    hits += _clashes(
        fig.texts,
        _markers(
            fig,
            [a for a in fig.artists if isinstance(a, mpl.collections.Collection)],
            [a for a in fig.artists if isinstance(a, mpl.lines.Line2D)],
        ),
        r,
        pad,
    )
    return hits


def save(fig, path, dpi=None):
    """Save at 3840 pixels wide and close the figure. Set dpi to override the width.
    Every gridded axis is snapped to end on a tick first (snap)."""
    for a in fig.axes:
        if a.get_visible() and a.axison and a.get_label() != "<colorbar>":
            snap(a)
    _keep_left(fig)
    for h in check_overlaps(fig):
        warnings.warn(f"ryanplot overlap in {path}: {h}", stacklevel=2)
    box = _tuck_caption(fig)
    w = box.width if box is not None else fig.get_size_inches()[0]
    if isinstance(path, (str, os.PathLike)):
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    options = {"bbox_inches": box, "facecolor": fig.get_facecolor()}
    fig.savefig(path, dpi=dpi or WIDTH_PX / w, **options)
    # The gallery builds vector copies from the same layout as the PNGs.
    svg_dir = os.getenv("RYANPLOT_SVG_DIR")
    if svg_dir and isinstance(path, (str, os.PathLike)):
        svg = pathlib.Path(svg_dir) / pathlib.Path(path).with_suffix(".svg").name
        with mpl.rc_context({"svg.hashsalt": "ryanplot", "svg.fonttype": "path"}):
            fig.savefig(svg, metadata={"Date": None}, **options)
    plt.close(fig)
