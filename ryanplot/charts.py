"""Reusable research charts: effort sweeps, bar families, interval clusters, small multiples, densities, win rates.

Every function takes plain data (scores as fractions in [0, 1] unless noted), builds the figure with
rp.frame, and returns (fig, ax) or (fig, axes). Extra keyword arguments go to rp.frame (caption, num, size).
"""

import textwrap

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_hex, to_rgb
from matplotlib.ticker import FuncFormatter, MaxNLocator

from .style import (
    APRICOT,
    COBALT,
    EMBER,
    EMERALD,
    GRAY,
    MUTED,
    NEUTRAL,
    PLUM,
    SKY,
    WHITE,
    bars,
    caption_height,
    frame,
    ink,
    inner,
    interval,
    muted,
    on,
    rbar,
    refline,
    shade,
    tint,
)

# Colours for "everyone else" in sweep plots: distinct, never cobalt (cobalt is ours).
OTHERS = [EMERALD, APRICOT[0], NEUTRAL[3], EMBER[0], SKY[0], PLUM[0], GRAY]
# Learning-curve families: (colour, marker). Ours first, then earlier versions, then outside models in greys.
CURVES = [
    (COBALT, "o"),
    (EMBER[0], "D"),
    (EMERALD, "s"),
    ("#4E4B48", "o"),
    ("#8A8784", "D"),
    ("#B9B6B2", "s"),
    (APRICOT[0], "^"),
    (PLUM[0], "v"),
]
# Ordered series (months, checkpoints): cool to warm, like OpenAI's month glyphs.
TIMELINE = [shade(COBALT, 0.25), SKY[1], APRICOT[0], "#e57b3e", EMBER[0], PLUM[0]]
AXIS = "#C9C6C2"
STEPS = [1, 2, 2.5, 5, 10]


def blend(colors, n):
    """n colours spaced evenly along a path through the given colours."""
    c = np.array([to_rgb(x) for x in colors])
    t = np.linspace(0, len(c) - 1, n)
    i = np.minimum(t.astype(int), len(c) - 2)
    f = (t - i)[:, None]
    return [to_hex(v) for v in c[i] * (1 - f) + c[i + 1] * f]


def kfmt(v, _=None):
    """Token counts as 0, 25k, 1.5M."""
    if v == 0:
        return "0"
    if abs(v) >= 1e6:
        return f"{v / 1e6:g}M"
    if abs(v) >= 1e3:
        return f"{v / 1e3:g}k"
    return f"{v:g}"


def _pct(ax, axis="y", dec=None):
    target = ax.yaxis if axis == "y" else ax.xaxis
    if dec is None:
        # The tick interval gives the precision, including half steps such as 0.025%.
        step = np.diff(target.get_ticklocs())[0] * 100
        digits = np.format_float_positional(step, precision=3, fractional=False, trim="-")
        dec = len(digits.partition(".")[2])
    target.set_major_formatter(FuncFormatter(lambda v, _: f"{v * 100:.{dec}f}%"))


def _ticks(ax, n=5, axis="y"):
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_locator(MaxNLocator(n, steps=STEPS))


def _bottom(kw, base):
    """Bottom margin as a figure fraction: base inches for ticks and labels, plus the caption block frame() draws."""
    if "bottom" in kw:
        return kw.pop("bottom")
    H = kw.get("size", (6.4, 4.6))[1]
    return (base + caption_height(kw.get("caption"), kw.get("source"))) / H


def _drop(fig, axes, inches):
    """Lower the tops of the axes to make room for panel titles under the legend."""
    H = fig.get_size_inches()[1]
    for a in np.ravel(axes):
        p = a.get_position()
        a.set_position([p.x0, p.y0, p.width, p.height - inches / H])


def _w(label, kind, W):
    sw = 0.044 if str(kind).startswith("lm") or kind in ("line", "dash") else 0.022
    return sw + len(label) * 0.0655 / W + 0.03


def _layout(items, W=6.4, x0=0.035, right=0.965):
    """Split items into legend rows: as few rows as fit, balanced so no label sits alone on the last row."""
    for rows in range(1, len(items) + 1):
        per = int(np.ceil(len(items) / rows))
        chunks = [items[i : i + per] for i in range(0, len(items), per)]
        if all(sum(_w(label, k, W) for label, _, k in c) <= right - x0 for c in chunks):
            return chunks
    return [[i] for i in items]


def _rows(items, W=6.4):
    return len(_layout(items, W))


def key(fig, items, x0=0.035, gap=0.03):
    """Legend rows under the subtitle, wrapped and balanced. kind: 'dot', 'ring', 'line', 'dash', 'box', 'hollow',
    'lm:<marker>' (line through a marker) or a bare marker character."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    W, H = fig.get_size_inches()
    for row, chunk in enumerate(_layout(items, W)):
        y = fig._legend_y - row * getattr(fig, "_legend_step", 0.24 / H)
        x = x0
        for label, c, kind in chunk:
            kind = str(kind)
            if kind.startswith("lm") or kind in ("line", "dash"):
                fig.add_artist(
                    plt.Line2D(
                        [x, x + 0.036],
                        [y, y],
                        color=c,
                        lw=1.8,
                        ls=(0, (3, 2)) if kind == "dash" else "-",
                        transform=fig.transFigure,
                    )
                )
                if kind.startswith("lm"):
                    m = kind.split(":")[1] if ":" in kind else "o"
                    fig.add_artist(
                        plt.Line2D(
                            [x + 0.018],
                            [y],
                            marker=m,
                            ms=5.2 if m != "D" else 4.4,
                            color=c,
                            mec=WHITE,
                            mew=0.7,
                            ls="",
                            transform=fig.transFigure,
                        )
                    )
                dx = 0.044
            elif kind in ("box", "hollow"):
                fig.add_artist(
                    plt.Rectangle(
                        (x, y - 0.05 / H),
                        0.1 / W,
                        0.1 / H,
                        transform=fig.transFigure,
                        fc=c if kind == "box" else WHITE,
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


def _grid(fig, ax, nrows, ncols, sharex=False, sharey=False, wspace=0.28, hspace=0.35):
    """Replace frame()'s single axes with an nrows x ncols grid occupying the same box."""
    p = ax.get_position()
    ax.remove()
    gs = fig.add_gridspec(
        nrows, ncols, left=p.x0, right=p.x1, bottom=p.y0, top=p.y1, wspace=wspace, hspace=hspace
    )
    axes = np.empty((nrows, ncols), dtype=object)
    for i in range(nrows):
        for j in range(ncols):
            kw = {}
            if sharex and (i or j):
                kw["sharex"] = axes[0, 0]
            if sharey and (i or j):
                kw["sharey"] = axes[0, 0]
            axes[i, j] = fig.add_subplot(gs[i, j], **kw)
    return axes


def _xlabel(fig, axes, text, drop=0.36):
    """Centre a shared x label the given number of inches below the panels."""
    a = np.ravel(axes)
    p0, p1 = a[0].get_position(), a[-1].get_position()
    H = fig.get_size_inches()[1]
    fig.text(
        (p0.x0 + p1.x1) / 2,
        min(x.get_position().y0 for x in a) - drop / H,
        text,
        ha="center",
        va="top",
        fontsize=9.5,
        color=muted(),
    )


def _panel(ax, name):
    ax.set_title(name, fontsize=10, color=ink(), pad=7)


def _wrap(s, n):
    return s if "\n" in s else "\n".join(textwrap.wrap(s, n, break_long_words=False))


def _barbase(ax):
    ax.spines["bottom"].set_color(AXIS)


def effort_sweep(
    panels,
    title,
    subtitle=None,
    xlabel="Mean generated tokens",
    ours="Ours (effort sweep)",
    others_order=None,
    **kw,
):
    """One panel per benchmark: our score traced across effort settings, other models as single dots.
    panels: [{"name": str, "x": tokens, "y": scores, "others": {model: (tokens, score)}}]."""
    names = others_order or list(dict.fromkeys(m for p in panels for m in p.get("others", {})))
    col = {m: OTHERS[i % len(OTHERS)] for i, m in enumerate(names)}
    items = [(ours, COBALT, "lm:o")] + [(m, col[m], "dot") for m in names]
    fig, axes = frame(
        title,
        subtitle,
        ncols=len(panels),
        legend_rows=_rows(items),
        wspace=0.34,
        left=0.085,
        bottom=_bottom(kw, 0.82),
        **kw,
    )
    axes = np.atleast_1d(axes)
    _drop(fig, axes, 0.24)
    for ax, p in zip(axes, panels):
        ax.grid(True, axis="both")
        for m, (tx, sy) in p.get("others", {}).items():
            ax.plot(tx, sy, "o", ms=6.2, color=col[m], mec=WHITE, mew=0.8, zorder=3, clip_on=False)
        ax.plot(p["x"], p["y"], color=COBALT, lw=2, zorder=4, solid_capstyle="round")
        ax.plot(
            p["x"], p["y"], "o", ms=4.4, color=COBALT, mec=WHITE, mew=0.8, zorder=5, clip_on=False
        )
        xs = list(p["x"]) + [v[0] for v in p.get("others", {}).values()]
        ys = list(p["y"]) + [v[1] for v in p.get("others", {}).values()]
        ax.xaxis.set_major_locator(MaxNLocator(3, steps=STEPS, min_n_ticks=3))
        ax.xaxis.set_major_formatter(kfmt)
        ax.set_xlim(0, max(xs) * 1.1)
        _ticks(ax, 4)
        lo, hi = min(ys), max(ys)
        pad = (hi - lo) * 0.12 if hi > lo else 0.04
        ax.set_ylim(max(0, lo - pad), min(1, hi + pad))
        _pct(ax)
        _panel(ax, p["name"])
    key(fig, items)
    _xlabel(fig, axes, xlabel)
    return fig, axes


def with_without_bars(
    labels,
    with_vals,
    without_vals,
    title,
    subtitle=None,
    color=COBALT,
    with_label="With thinking",
    without_label="Without thinking",
    earlier_label="Earlier models",
    **kw,
):
    """OpenAI with/without bars. without_vals[i] is None for earlier models, which are drawn hollow."""
    r = [tint(color, 0.45), color]
    hollow = [w is None for w in without_vals]
    items = [(with_label, r[1], "box"), (without_label, r[0], "box")] + (
        [(earlier_label, None, "hollow")] if any(hollow) else []
    )
    two = any("\n" in s for s in labels)
    fig, ax = frame(
        title, subtitle, legend_rows=1, left=0.09, bottom=_bottom(kw, 0.74 if two else 0.5), **kw
    )
    x = np.arange(len(labels))
    v = np.array(with_vals) * 100
    bars(ax, x, v, [r[1]] * len(x), hollow=hollow)
    inner(ax, x, [None if w is None else w * 100 for w in without_vals], r[0])
    ax.set_xticks(x, labels, linespacing=1.35)
    ax.set_xlim(-0.6, len(x) - 0.4)
    top = 100
    ax.set_ylim(0, top)
    ax.set_yticks(np.arange(0, top + 1, 20))
    ax.yaxis.set_major_formatter(lambda t, _: f"{t:.0f}%")
    _barbase(ax)
    key(fig, items)
    return fig, ax


def graded_bars(
    labels, values, title, subtitle=None, color=COBALT, delta=True, fmt="{:.1f}%", **kw
):
    """One family, light to dark in the order the configurations were built. delta=True adds a label with last minus first."""
    n = len(values)
    v = np.array(values) * 100
    cols = blend([tint(color, 0.14), tint(color, 0.55), color, shade(color, 0.5)], n)
    two = any("\n" in s for s in labels)
    fig, ax = frame(title, subtitle, left=0.09, bottom=_bottom(kw, 0.74 if two else 0.5), **kw)
    x = np.arange(n)
    w = 0.7
    bars(ax, x, v, cols, width=w, fmt=fmt)
    top = 100
    ax.set_ylim(0, top)
    ax.set_yticks(np.arange(0, top + 1, 20))
    ax.set_xlim(-0.6, n - 0.4 + (0.75 if delta else 0))
    ax.yaxis.set_major_formatter(lambda t, _: f"{t:.0f}%")
    ax.set_xticks(x, labels, linespacing=1.35)
    _barbase(ax)
    if delta:
        # Measure the gain from the first bar to the last.
        d = v[-1] - v[0]
        bx = n - 1 + w / 2 + 0.16
        ax.plot([0 + w / 2, bx], [v[0], v[0]], color=MUTED, lw=0.9, ls=(0, (1.5, 2)), zorder=1)
        ax.plot(
            [bx - 0.05, bx, bx, bx - 0.05],
            [v[0], v[0], v[-1], v[-1]],
            color=MUTED,
            lw=0.9,
            zorder=1,
        )
        ax.text(
            bx + 0.1,
            (v[0] + v[-1]) / 2,
            (f"+{d:.1f}" if d >= 0 else f"{d:.1f}") + " pts",
            va="center",
            ha="left",
            fontsize=9,
            color=ink(),
        )
    return fig, ax


def ranked_bars(
    names,
    values,
    title,
    subtitle=None,
    base=None,
    sub=None,
    color=EMERALD,
    sort=False,
    highlight=None,
    base_label="Base",
    label="Trained",
    **kw,
):
    """Print values inside tall bars and above short ones. Set base to add hollow baseline bars.
    Supply sub for a second line of text and highlight to single out a bar."""
    v = np.array(values) * 100
    b = None if base is None else np.array(base) * 100
    idx = np.argsort(v) if sort else np.arange(len(v))
    n = len(v)
    pair = b is not None
    fig, ax = frame(
        title,
        subtitle,
        legend_rows=1 if pair else 0,
        left=0.09,
        bottom=_bottom(kw, 0.74 if sub else 0.5),
        **kw,
    )
    w = 0.36 if pair else 0.64
    gap = 0.04
    top = 100
    pad = top * 0.025
    fontsize = 8.4
    height_pt = ax.get_position().height * fig.get_figheight() * 72
    min_height = top * fontsize / height_pt + 2 * pad

    def label_value(x, value, inside):
        above = value < min_height
        ax.text(
            x,
            value + pad if above else value - pad,
            f"{value:.1f}",
            ha="center",
            va="bottom" if above else "top",
            fontsize=fontsize,
            color=ink() if above else inside,
            fontweight="bold",
            zorder=3,
        )

    for k, i in enumerate(idx):
        if pair:
            xb = k - w / 2 - gap / 2
            rbar(ax, xb, b[i], w, color=WHITE)
            label_value(xb, b[i], ink())
            xc = k + w / 2 + gap / 2
        else:
            xc = k
        dim = highlight is not None and names[i] != highlight
        rbar(ax, xc, v[i], w, color=tint(color, 0.4) if dim else color)
        label_value(xc, v[i], shade(color, 0.55) if dim else on(color))
    ax.set_xlim(-0.6, n - 0.4)
    ax.set_ylim(0, top)
    ax.set_yticks(np.arange(0, top + 1, 20))
    ax.yaxis.set_major_formatter(lambda t, _: f"{t:.0f}%")
    ax.set_xticks(range(n), [""] * n)
    _barbase(ax)
    for k, i in enumerate(idx):
        ax.annotate(
            names[i],
            (k, 0),
            xytext=(0, -8),
            textcoords="offset points",
            ha="center",
            va="top",
            fontsize=9.2,
            fontweight="bold",
            color=ink(),
            annotation_clip=False,
        )
        if sub:
            ax.annotate(
                sub[i],
                (k, 0),
                xytext=(0, -21),
                textcoords="offset points",
                ha="center",
                va="top",
                fontsize=8.4,
                color=muted(),
                annotation_clip=False,
            )
    if pair:
        key(fig, [(base_label, None, "hollow"), (label, color, "box")])
    return fig, ax


def interval_clusters(
    categories, series, mid, lo, hi, title, subtitle=None, xlabel=None, colors=None, **kw
):
    """Grouped OpenAI interval glyphs: one cluster per category, one glyph per series (ordered, e.g. months).
    mid, lo, hi: arrays shaped (len(categories), len(series)), fractions."""
    mid, lo, hi = (np.asarray(a) for a in (mid, lo, hi))
    k = len(series)
    cols = colors or (
        [TIMELINE[round(i)] for i in np.linspace(0, len(TIMELINE) - 1, k)]
        if k <= len(TIMELINE)
        else blend(TIMELINE, k)
    )
    items = [(s, c, "dot") for s, c in zip(series, cols)]
    fig, ax = frame(
        title,
        subtitle,
        legend_rows=_rows(items),
        left=0.09,
        bottom=_bottom(kw, 0.8 if xlabel else 0.5),
        **kw,
    )
    span = 0.72
    off = np.linspace(-span / 2, span / 2, k) if k > 1 else [0]
    for i in range(len(categories)):
        for j in range(k):
            interval(ax, i + off[j], mid[i, j], lo[i, j], hi[i, j], color=cols[j], w=3.2)
    ax.set_xticks(range(len(categories)), categories)
    ax.set_xlim(-0.6, len(categories) - 0.4)
    ax.set_ylim(0, 1)
    _ticks(ax)
    _pct(ax)
    _barbase(ax)
    if xlabel:
        ax.set_xlabel(xlabel, color=muted())
    key(fig, items)
    return fig, ax


def _lines(ax, series, styles, markers=True, clip_on=True):
    """Draw {name: (x, y)} where y may be 2-D: the first row is the main run, the rest are paler sweeps behind it."""
    for name, (x, y) in series.items():
        c, m = styles[name]
        y = np.atleast_2d(y)
        for t, yr in zip(np.linspace(0.5, 0.28, max(len(y) - 1, 1)), y[1:]):
            ax.plot(x, yr, color=tint(c, t), lw=1.3, zorder=2)
        ax.plot(
            x,
            y[0],
            color=c,
            lw=1.9,
            zorder=3,
            marker=m if markers else None,
            clip_on=clip_on,
            ms=4.6 if m != "D" else 3.9,
            mec=WHITE,
            mew=0.7,
        )


def small_multiples(
    panels,
    title,
    subtitle=None,
    xlabel=None,
    ncols=None,
    colors=None,
    markers=True,
    logx=False,
    ylim=None,
    percent=False,
    **kw,
):
    """N panels of the same lines with shared axes. panels: [{"name": str, "series": {label: (x, y)}}].
    y may be 2-D to draw a sweep (paler runs) behind the main line."""
    names = list(dict.fromkeys(s for p in panels for s in p["series"]))
    cols = colors or [COBALT, EMBER[0], EMERALD, APRICOT[0], NEUTRAL[3], SKY[0]]
    styles = {s: (cols[i % len(cols)], "o") for i, s in enumerate(names)}
    items = [(s, styles[s][0], "lm:o" if markers else "line") for s in names]
    n = len(panels)
    ncols = ncols or min(n, 4)
    nrows = int(np.ceil(n / ncols))
    fig, ax0 = frame(
        title,
        subtitle,
        legend_rows=_rows(items),
        left=0.085,
        bottom=_bottom(kw, 0.82 if xlabel else 0.45),
        **kw,
    )
    _drop(fig, ax0, 0.24)
    axes = _grid(fig, ax0, nrows, ncols, sharex=True, sharey=True, wspace=0.12, hspace=0.42)
    for k, ax in enumerate(axes.flat):
        if k >= n:
            ax.set_visible(False)
            continue
        p = panels[k]
        # Keep the entire marker visible at zero or one on a bounded share axis.
        _lines(ax, p["series"], styles, markers, clip_on=not percent or ylim is not None)
        _panel(ax, p["name"])
        ax.grid(True, axis="both")
        if logx:
            ax.set_xscale("log", base=2)
            ax.xaxis.set_major_formatter(lambda v, _: f"{v:g}")
        if k % ncols:
            ax.tick_params(labelleft=False)
        if k < n - ncols:
            ax.tick_params(labelbottom=False)
    a = axes.flat[0]
    if ylim:
        a.set_ylim(*ylim)
    _ticks(a)
    if percent:
        lo, hi = a.get_ylim()
        a.set_ylim(max(0, lo), min(1, hi))
        _pct(a)
    if logx:
        x = np.concatenate([np.ravel(v[0]) for p in panels for v in p["series"].values()])
        a.set_xticks([t for t in 2.0 ** np.arange(0, 20) if x.min() <= t <= x.max()][::2])
        a.minorticks_off()
    key(fig, items)
    if xlabel:
        _xlabel(fig, axes[-1], xlabel)
    return fig, axes


def learning_curves(panels, title, subtitle=None, ylabel=None, order=None, **kw):
    """Shared y-axis panels with one marker line per model, legend rows on top.
    panels: [{"xlabel": str, "series": {model: (x, y)}, "xticks": [...], "xfmt": f, "xscale": "log" or (fwd, inv)}].
    The first model is ours: drawn last, slightly heavier."""
    names = order or list(dict.fromkeys(s for p in panels for s in p["series"]))
    styles = {s: CURVES[i % len(CURVES)] for i, s in enumerate(names)}
    items = [(s, styles[s][0], f"lm:{styles[s][1]}") for s in names]
    fig, axes = frame(
        title,
        subtitle,
        ncols=len(panels),
        legend_rows=_rows(items),
        wspace=0.16,
        left=0.1 if ylabel else 0.075,
        bottom=_bottom(kw, 0.8),
        sharey=True,
        **kw,
    )
    axes = np.atleast_1d(axes)
    for ax, p in zip(axes, panels):
        for s in reversed(names):
            if s not in p["series"]:
                continue
            (x, y), (c, m) = p["series"][s], styles[s]
            ax.plot(
                x,
                y,
                color=c,
                lw=2 if s == names[0] else 1.5,
                marker=m,
                ms=(5 if m != "D" else 4.3),
                mec=WHITE,
                mew=0.7,
                zorder=4 if s == names[0] else 3,
            )
        ax.grid(True, axis="y")
        sc = p.get("xscale")
        if isinstance(sc, str):
            ax.set_xscale(sc)
        elif sc is not None:
            ax.set_xscale("function", functions=sc)
        if "xticks" in p:
            ax.set_xticks(p["xticks"])
            ax.minorticks_off()
        if "xfmt" in p:
            ax.xaxis.set_major_formatter(p["xfmt"])
        ax.set_xlabel(p.get("xlabel", ""), color=muted())
    _ticks(axes[0])
    if ylabel:
        axes[0].set_ylabel(ylabel)
    key(fig, items)
    return fig, axes


def density_stack(
    x,
    components,
    title,
    subtitle=None,
    weights=None,
    xlabel=None,
    colors=None,
    combined="Combined",
    xticks=None,
    xfmt=None,
    **kw,
):
    """Stacked density panels, one per component, then the weighted mixture with each component's share shaded in.
    components: [(label, density over x)]. Densities are normalised here."""
    k = len(components)
    palette = colors or [COBALT, EMERALD, APRICOT[0], EMBER[0], SKY[0], PLUM[0], GRAY]
    cols = [palette[i % len(palette)] for i in range(k)]
    w = np.ones(k) / k if weights is None else np.asarray(weights) / np.sum(weights)
    integrate = np.trapezoid if hasattr(np, "trapezoid") else np.trapz
    dens = [np.asarray(d) / integrate(d, x) for _, d in components]
    mix = sum(wi * d for wi, d in zip(w, dens, strict=True))
    fig, ax0 = frame(
        title, subtitle, left=0.05, right=0.965, bottom=_bottom(kw, 0.62 if xlabel else 0.4), **kw
    )
    _drop(fig, ax0, 0.22)
    axes = _grid(fig, ax0, k + 1, 1, sharex=True, hspace=0.62)[:, 0]
    rows = [(lab, d, c) for (lab, _), d, c in zip(components, dens, cols)] + [
        (combined, mix, ink())
    ]
    for i, (ax, (lab, d, c)) in enumerate(zip(axes, rows)):
        last = i == k
        if last:
            # Each weighted component is a pale band under the mixture, so every bump traces back to its scenario.
            base = np.zeros_like(x)
            for wi, di, ci in zip(w, dens, cols):
                ax.fill_between(x, base, base + wi * di, color=tint(ci, 0.22), lw=0, zorder=1)
                base = base + wi * di
        else:
            ax.fill_between(x, 0, d, color=tint(c, 0.16), lw=0, zorder=1)
        ax.plot(x, d, color=c, lw=1.6, zorder=3)
        ax.set_ylim(0, d.max() * 1.12)
        ax.set_yticks([])
        ax.grid(False)
        _barbase(ax)
        ax.text(
            0,
            1.06,
            lab,
            transform=ax.transAxes,
            fontsize=9.2,
            color=ink(),
            va="bottom",
            fontweight="bold" if last else "normal",
        )
        if not last:
            ax.tick_params(labelbottom=False)
    axes[0].set_xlim(x[0], x[-1])
    if xticks is not None:
        axes[-1].set_xticks(xticks)
    if xfmt:
        axes[-1].xaxis.set_major_formatter(xfmt)
    if xlabel:
        axes[-1].set_xlabel(xlabel, color=muted(), labelpad=6)
    return fig, axes


def winrate_bars(
    labels,
    wins,
    ties,
    lo,
    hi,
    title,
    subtitle=None,
    parity=0.5,
    parity_label="Parity with industry expert",
    sort=True,
    color=COBALT,
    highlight=None,
    **kw,
):
    """OpenAI GDPval: wins (deep) stacked under ties (light), a whisker on the total, value above, dashed parity line.
    Supply fractions for the score and the bounds of the win-or-tie rate."""
    wins, ties, lo, hi = (np.asarray(a) * 100 for a in (wins, ties, lo, hi))
    tot = wins + ties
    idx = np.argsort(tot) if sort else np.arange(len(tot))
    labs = [_wrap(labels[i], 11) for i in idx]
    two = any("\n" in s for s in labs)
    deep, light = shade(color, 0.3), tint(color, 0.5)
    fig, ax = frame(
        title, subtitle, legend_rows=1, left=0.085, bottom=_bottom(kw, 0.74 if two else 0.5), **kw
    )
    x = np.arange(len(idx))
    w = 0.74
    for k, i in enumerate(idx):
        hd, hl = (
            (shade(EMERALD, 0.3), tint(EMERALD, 0.5)) if highlight == labels[i] else (deep, light)
        )
        # Overlay the lower block to keep the split square and the top rounded.
        rbar(ax, k, tot[i], w, color=hl, lw=0.8)
        ax.add_patch(plt.Rectangle((k - w / 2, 0), w, wins[i], fc=hd, ec=ink(), lw=0.8, zorder=2.5))
        ax.plot([k, k], [lo[i], hi[i]], color=ink(), lw=0.9, zorder=4, solid_capstyle="butt")
        for yy in (lo[i], hi[i]):
            ax.plot([k - 0.07, k + 0.07], [yy, yy], color=ink(), lw=0.9, zorder=4)
        # White knockout so a value sitting on the parity line stays readable.
        ax.text(
            k,
            hi[i] + 1.2,
            f"{tot[i]:.1f}",
            ha="center",
            va="bottom",
            fontsize=9,
            color=ink(),
            zorder=5,
            bbox={"boxstyle": "square,pad=0.12", "fc": WHITE, "ec": "none"},
        )
    top = min(100, max(np.ceil((hi.max() + 7) / 10) * 10, (parity or 0) * 100 + 10))
    ax.set_ylim(0, top)
    ax.set_xlim(-0.6, len(x) - 0.4)
    _ticks(ax, 6)
    ax.yaxis.set_major_formatter(lambda t, _: f"{t:.0f}%")
    ax.set_xticks(x, labs, linespacing=1.3)
    _barbase(ax)
    if parity is not None:
        refline(ax, parity * 100, parity_label, x=-0.55)
    key(fig, [("Wins", deep, "box"), ("Ties", light, "box")])
    return fig, ax
