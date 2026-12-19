"""State and architecture diagrams in the Thinking Machines manner: rounded boxes, elbow connectors,
dashed groups, tinted regions, timeline lanes and layered stacks.

Coordinates are diagram units, 100 per inch, y pointing down, so a 640 x 300 canvas is a 6.4 x 3.0 in
figure and (0, 0) is its top-left corner. Font sizes stay in points.

    fig, ax = rp.diagram.canvas(640, 300, caption="The user talks to the model.", num=2)
    u = rp.diagram.box(ax, 60, 200, 120, 56, "user")
    m = rp.diagram.box(ax, 260, 100, 120, 56, "model")
    rp.diagram.connect(ax, (u, "top"), (m, "left"), label="audio")
"""

import itertools
import textwrap
from collections import namedtuple

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, FancyBboxPatch, PathPatch, Polygon, Rectangle
from matplotlib.path import Path

from .style import (
    APRICOT,
    COBALT,
    EMBER,
    EMERALD,
    INK,
    MONO,
    PLUM,
    SANS,
    SKY,
    WHITE,
    YELLOW,
    _caption,
    caption_height,
    shade,
    tint,
)

B = namedtuple("B", "x y w h")  # a placed box: top-left corner, width, height

LINE = "#A3A1A0"  # connector grey
EDGE = "#D9D8D6"  # white box edge
CARD = "#F8F8F7"  # Background behind a diagram
CAPTION = "#6C6A68"


def _tone(c, fill_t=0.34, text_t=0.5):
    return {"fill": tint(c, fill_t), "edge": "none", "text": shade(c, text_t), "solid": c}


# name -> fill, edge, text colour, and the saturated colour used for solid boxes, pulses and icons
TONES = {
    "white": {"fill": WHITE, "edge": EDGE, "text": INK, "solid": INK},
    "gray": {"fill": "#F1F1F0", "edge": EDGE, "text": INK, "solid": "#8A8784"},
    "sky": _tone(SKY[0], 0.42, 0.42),
    "sky.pale": _tone(SKY[0], 0.16, 0.42),
    "mint.pale": {"fill": "#EEF5DF", "edge": "none", "text": "#56732E", "solid": "#86B84A"},
    "cobalt.line": {"fill": WHITE, "edge": tint(COBALT, 0.5), "text": COBALT, "solid": COBALT},
    "mint": {"fill": "#D5EBC0", "edge": "none", "text": "#56732E", "solid": "#86B84A"},
    "cobalt": {
        "fill": tint(COBALT, 0.17),
        "edge": shade(COBALT, 0.55),
        "text": COBALT,
        "solid": "#3F6FD0",
    },
    "emerald": _tone(EMERALD, 0.2, 0.25),
    "apricot": _tone(APRICOT[0], 0.32, 0.5),
    "ember": _tone(EMBER[0], 0.26, 0.35),
    "plum": _tone(PLUM[0], 0.22, 0.1),
    "yellow": {
        "fill": tint(YELLOW, 0.78),
        "edge": shade(YELLOW, 0.12),
        "text": INK,
        "solid": YELLOW,
    },
}


def tone(name):
    """Look up a named tone or create one from a colour."""
    return TONES[name] if name in TONES else _tone(name)


def canvas(w=640, h=360, card=True, caption=None, num=None, pad=0, source=None):
    """Blank diagram canvas w x h units (100 per inch), y down, optional background and 'Figure N:' caption."""
    cap_lines = []
    if caption:
        lead = f"Figure {num}: " if num is not None else ""
        cap_lines = textwrap.wrap(lead + caption, int(w * 0.155), break_on_hyphens=False)
    cap_h = 14 + 17 * len(cap_lines) if cap_lines else 0
    H = h + cap_h + 100 * caption_height(source=source)
    fig = plt.figure(figsize=(w / 100, H / 100))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(H, 0)
    ax.axis("off")
    if source:
        _caption(fig, "", None, None, source)
    if card:
        ax.add_patch(
            FancyBboxPatch(
                (pad + 2, pad + 2),
                w - 2 * pad - 4,
                h - 2 * pad - 4,
                boxstyle="round,pad=0,rounding_size=12",
                fc=CARD,
                ec="none",
                zorder=0,
            )
        )
    if cap_lines:
        y = h + 16
        for i, line in enumerate(cap_lines):
            if i == 0 and num is not None:
                head = f"Figure {num}:"
                tx = ax.text(4, y, head, fontsize=8.8, weight="bold", color="#4A4847", va="center")
                ax.annotate(
                    line[len(head) :],
                    xycoords=tx,
                    xy=(1, 0.5),
                    va="center",
                    fontsize=8.8,
                    color=CAPTION,
                )
            else:
                ax.text(4, y, line, fontsize=8.8, color=CAPTION, va="center")
            y += 17
    return fig, ax


def text(ax, x, y, s, fs=10.5, color=INK, ha="left", va="center", mono=False, lh=1.36, **kw):
    """Diagram text (sans or monospace). Lines sit on a fixed pitch of lh x font size,
    because matplotlib spaces lines unevenly around descenders. va places the whole block."""
    lines = s.split("\n")
    pitch = fs * lh * 100 / 72
    off = {"center": -(len(lines) - 1) / 2, "top": 0, "bottom": -(len(lines) - 1)}.get(va, 0)
    out = [
        ax.text(
            x,
            y + (i + off) * pitch,
            line,
            fontsize=fs,
            color=color,
            ha=ha,
            va=va,
            family=MONO if mono else SANS,
            **kw,
        )
        for i, line in enumerate(lines)
    ]
    return out[0] if len(out) == 1 else out


def _rbox(ax, x, y, w, h, r, fc, ec, lw=0.8, z=3, **kw):
    p = FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw, zorder=z, **kw
    )
    ax.add_patch(p)
    return p


def box(
    ax,
    x,
    y,
    w,
    h,
    label="",
    tone="white",
    fs=10.5,
    r=6,
    icon=None,
    solid=False,
    weight="normal",
    color=None,
    fill=None,
    edge=None,
    z=3,
):
    """Rounded box with centred label (\\n for lines). The tone picks the fill, solid=True fills with the saturated
    colour and white text, icon is 'text', 'audio' or 'image', or (kind, colour). Returns B(x, y, w, h)."""
    t = TONES[tone] if tone in TONES else _tone(tone)
    fc = fill or (t["solid"] if solid else t["fill"])
    ec = edge or (shade(t["solid"], 0.35) if solid else t["edge"])
    tc = color or (WHITE if solid else t["text"])
    _rbox(ax, x, y, w, h, r, fc, ec, z=z)
    cx, cy = x + w / 2, y + h / 2
    if icon:
        kind, ic = (
            (icon, t["solid"] if tone != "white" else COBALT) if isinstance(icon, str) else icon
        )
        tw = _width(ax, label, fs)
        iw = 13
        x0 = cx - (tw + iw + 6) / 2
        glyph(ax, kind, x0 + iw / 2, cy, ic)
        ax.text(
            x0 + iw + 6,
            cy,
            label,
            fontsize=fs,
            color=tc,
            ha="left",
            va="center",
            weight=weight,
            zorder=z + 1,
        )
    elif label:
        text(ax, cx, cy + 0.5, label, fs=fs, color=tc, ha="center", weight=weight, zorder=z + 1)
    return B(x, y, w, h)


def _width(ax, s, fs):
    """Rendered width of a label in diagram units."""
    r = ax.figure.canvas.get_renderer()
    tt = ax.text(0, 0, s, fontsize=fs)
    bb = tt.get_window_extent(r)
    tt.remove()
    return bb.width / ax.figure.dpi * 100


def port(b, side, t=0.5):
    """Point on a box edge: side in top/bottom/left/right, t runs left to right or top to bottom."""
    return {
        "top": (b.x + t * b.w, b.y),
        "bottom": (b.x + t * b.w, b.y + b.h),
        "left": (b.x, b.y + t * b.h),
        "right": (b.x + b.w, b.y + t * b.h),
    }[side]


_VERT = {"top", "bottom"}


def _end(spec):
    """(point, side or None) from a bare point, (box, side) or (box, side, t)."""
    if isinstance(spec[0], B):
        return port(*spec), spec[1]
    return tuple(spec), None


def _route(a, sa, b, sb, mid):
    (ax_, ay), (bx, by) = a, b
    if sa in _VERT and sb not in _VERT and sb is not None:
        return [a, (ax_, by), b]
    if sa not in _VERT and sa is not None and sb in _VERT:
        return [a, (bx, ay), b]
    if sa in _VERT or (sa is None and sb in _VERT):
        if abs(ax_ - bx) < 1e-6:
            return [a, b]
        m = (ay + by) / 2 if mid is None else mid
        return [a, (ax_, m), (bx, m), b]
    if abs(ay - by) < 1e-6:
        return [a, b]
    m = (ax_ + bx) / 2 if mid is None else mid
    return [a, (m, ay), (m, by), b]


def _rounded(pts, r):
    """Path through orthogonal points with corners rounded to radius r."""
    pts = [np.asarray(p, float) for p in pts]
    verts, codes = [pts[0]], [Path.MOVETO]
    for p0, p1, p2 in zip(pts, pts[1:], pts[2:]):
        l1, l2 = np.linalg.norm(p1 - p0), np.linalg.norm(p2 - p1)
        rr = min(r, l1 / 2, l2 / 2)
        verts += [p1 - (p1 - p0) / l1 * rr, p1, p1 + (p2 - p1) / l2 * rr]
        codes += [Path.LINETO, Path.CURVE3, Path.CURVE3]
    verts.append(pts[-1])
    codes.append(Path.LINETO)
    return Path(verts, codes)


def _along(pts, s):
    """Point and unit direction at arc length s along a polyline."""
    pts = np.asarray(pts, float)
    for p0, p1 in itertools.pairwise(pts):
        L = np.linalg.norm(p1 - p0)
        if s <= L or (p1 == pts[-1]).all():
            d = (p1 - p0) / L
            return p0 + d * min(s, L), d
        s -= L


def _length(pts):
    pts = np.asarray(pts, float)
    return float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))


def head(ax, tip, d, color=LINE, size=7, filled=False, lw=1.3, z=6):
    """Arrowhead at tip pointing along unit vector d: open chevron or filled triangle."""
    tip, d = np.asarray(tip, float), np.asarray(d, float)
    n = np.array([-d[1], d[0]])
    back = tip - d * size
    if filled:
        ax.add_patch(
            Polygon(
                [tip, back + n * size * 0.5, back - n * size * 0.5],
                closed=True,
                fc=color,
                ec=color,
                lw=0.5,
                zorder=z,
            )
        )
    else:
        ax.plot(
            [back[0] + n[0] * size * 0.62, tip[0], back[0] - n[0] * size * 0.62],
            [back[1] + n[1] * size * 0.62, tip[1], back[1] - n[1] * size * 0.62],
            color=color,
            lw=lw,
            solid_joinstyle="miter",
            solid_capstyle="butt",
            zorder=z,
        )


def connect(
    ax,
    a,
    b,
    via=None,
    mid=None,
    label=None,
    label_at=None,
    side=None,
    color=LINE,
    lw=1.3,
    r=7,
    arrow=True,
    filled=False,
    size=7,
    pulse=None,
    start_arrow=False,
    fs=10,
    label_color="#4A4847",
    dashed=False,
    z=2,
):
    """Orthogonal connector from a to b with rounded elbows and an arrowhead at b.
    a, b: a point, (box, side) or (box, side, t). Routing is automatic from the sides. Pass via=[points]
    for loops or detours, mid= to move the middle leg. label sits on the longest leg (or at label_at,
    a 0..1 fraction of the length), side='above'/'below'/'left'/'right' flips it.
    pulse=(colour, t0, t1) paints a thick highlight between two fractions of the length."""
    pa, sa = _end(a)
    pb, sb = _end(b)
    pts = [pa] + list(via) + [pb] if via else _route(pa, sa, pb, sb, mid)
    pts = [tuple(map(float, p)) for p in pts]
    L = _length(pts)
    # stop the line short of a filled head so the tip stays sharp
    trim = size * 0.8 if (arrow and filled) else lw * 0.4 if arrow else 0
    tip, d = _along(pts, L)
    line = pts[:-1] + [tuple(np.asarray(pts[-1]) - d * trim)]
    if start_arrow:
        p0, d0 = _along(pts, 0)
        line[0] = tuple(p0 + d0 * trim)
    ax.add_patch(
        PathPatch(
            _rounded(line, r),
            fc="none",
            ec=color,
            lw=lw,
            capstyle="butt",
            joinstyle="round",
            ls=(0, (3, 2.2)) if dashed else "-",
            zorder=z,
        )
    )
    if arrow:
        head(ax, tip, d, color, size, filled, lw, z + 1)
    if start_arrow:
        p0, d0 = _along(pts, 0)
        head(ax, p0, -d0, color, size, filled, lw, z + 1)
    if pulse:
        c, t0, t1 = pulse
        # Keep the packet on one straight leg, clear of the rounded elbows, so it never wraps a corner or
        # leaves a stub of line poking out past its cap.
        legs = np.r_[
            0, np.cumsum([np.linalg.norm(np.subtract(q, p)) for p, q in itertools.pairwise(pts)])
        ]
        k = min(np.searchsorted(legs, L * (t0 + t1) / 2) - 1, len(legs) - 2)
        k = max(k, 0)
        gap = r + lw * 1.5 + 4
        s0 = max(L * t0, legs[k] + (gap if k > 0 else 4))
        s1 = min(L * t1, legs[k + 1] - (gap if k < len(legs) - 2 else size + 4))
        if s1 - s0 < 8:  # a short leg: centre a small packet on it rather than shrink it to a dot
            m = (legs[k] + legs[k + 1]) / 2
            h = max(min(5, (legs[k + 1] - legs[k]) / 2 - 1), 1)
            s0, s1 = m - h, m + h
        seg = [_along(pts, s)[0] for s in np.linspace(s0, s1, 12)]
        seg = np.array(seg)
        ax.plot(seg[:, 0], seg[:, 1], color=c, lw=lw * 2.9, solid_capstyle="round", zorder=z + 2)
    if label:
        if label_at is None:
            legs = [np.linalg.norm(np.subtract(q, p)) for p, q in itertools.pairwise(pts)]
            k = int(np.argmax(legs))
            s = sum(legs[:k]) + legs[k] / 2
        else:
            s = L * label_at
        p, dd = _along(pts, s)
        horiz = abs(dd[0]) > abs(dd[1])
        side = side or ("above" if horiz else "right")
        off = {
            "above": (0, -6, "center", "bottom"),
            "below": (0, 6, "center", "top"),
            "left": (-7, 0, "right", "center"),
            "right": (7, 0, "left", "center"),
        }[side]
        text(
            ax,
            p[0] + off[0],
            p[1] + off[1],
            label,
            fs=fs,
            color=label_color,
            ha=off[2],
            va=off[3],
            zorder=z + 3,
        )
    return pts


def arrow(ax, p0, p1, **kw):
    """Straight arrow between two points."""
    return connect(ax, p0, p1, via=[], **kw)


def group(ax, x, y, w, h, label=None, corner="br", color="#9C9A98", r=8, fs=10, z=1):
    """Dashed rounded group with a small label tucked inside one corner."""
    _rbox(ax, x, y, w, h, r, "none", color, lw=0.85, z=z, ls=(0, (2.6, 2.1)))
    if label:
        right, bottom = corner[1] == "r", corner[0] == "b"
        ax.text(
            x + w - 8 if right else x + 8,
            y + h - 7 if bottom else y + 7,
            label,
            fontsize=fs,
            color="#5E5C5A",
            ha="right" if right else "left",
            va="bottom" if bottom else "top",
            zorder=z + 1,
        )


def region(ax, x, y, w, h, label=None, tone="cobalt", r=10, fs=9.5, edge=True, z=1):
    """Soft tinted region with a bold label centred above it (the Mantic 'Research phase' panels)."""
    t = TONES[tone] if tone in TONES else _tone(tone)
    ec = t["edge"] if edge and t["edge"] != "none" else (shade(t["solid"], 0.3) if edge else "none")
    _rbox(ax, x, y, w, h, r, tint(t["solid"], 0.16), ec, lw=0.9, z=z)
    if label:
        ax.text(
            x + w / 2,
            y - 7,
            label,
            fontsize=fs,
            color=t["text"],
            ha="center",
            va="bottom",
            weight="bold",
            zorder=z + 1,
        )


def dots(ax, x, y, n=3, r=5, gap=13, tone="cobalt", z=4):
    """Vertical run of n dots meaning 'and more', centred on x, starting at y."""
    t = TONES[tone] if tone in TONES else _tone(tone)
    for i in range(n):
        ax.add_patch(
            Circle((x, y + i * gap), r, fc=t["solid"], ec=shade(t["solid"], 0.35), lw=0.6, zorder=z)
        )


def _fade_cell(ax, x, y, w, h, r, fc, direction, z):
    """A cell whose colour fades to nothing toward one side, clipped to its rounded shape."""
    clip = _rbox(ax, x, y, w, h, r, "none", "none", z=z)
    g = np.linspace(1, 0, 64) if direction == "right" else np.linspace(0, 1, 64)
    rgba = np.zeros((1, 64, 4))
    rgba[..., :3] = plt.matplotlib.colors.to_rgb(fc)
    rgba[..., 3] = g**1.3
    im = ax.imshow(
        rgba, extent=(x, x + w, y + h, y), aspect="auto", interpolation="bilinear", zorder=z
    )
    im.set_clip_path(clip)


def lanes(
    ax,
    x,
    y,
    w,
    rows,
    span=(0, 1),
    row_h=28,
    gap=4,
    r=3.5,
    fs=10,
    ticks=None,
    tick_fmt="{:g}",
    tick_ext=16,
    inset=2,
):
    """Stacked timeline rows. Each row is a list of cells (t0, t1, text, tone) or (t0, t1, text, tone, fade)
    with fade 'left' or 'right'. The time span maps onto x..x+w. The ticks argument draws hairlines between cells with
    Menlo labels below. Returns the y just under the drawing."""
    k = w / (span[1] - span[0])
    X = lambda t: x + (t - span[0]) * k
    for i, row in enumerate(rows):
        yy = y + i * (row_h + gap)
        for cell in row:
            t0, t1, s, tn = cell[:4]
            fade = cell[4] if len(cell) > 4 else None
            T = TONES[tn] if tn in TONES else _tone(tn)
            x0, x1 = X(t0) + inset, X(t1) - inset
            if fade:
                _fade_cell(ax, x0, yy, x1 - x0, row_h, r, T["fill"], fade, 2)
            else:
                _rbox(ax, x0, yy, x1 - x0, row_h, r, T["fill"], "none", z=2)
            if s:
                ax.text(
                    (x0 + x1) / 2,
                    yy + row_h / 2 + 0.5,
                    s,
                    fontsize=fs,
                    color=T["text"],
                    ha="center",
                    va="center",
                    alpha=0.35 if fade == "left" else 1,
                    zorder=3,
                )
    bottom = y + len(rows) * (row_h + gap) - gap
    if ticks is not None:
        top = y + row_h + gap / 2 if len(rows) > 1 else y
        for t in ticks:
            ax.plot([X(t), X(t)], [top, bottom + tick_ext], color="#DCDBD9", lw=0.8, zorder=1)
            ax.text(
                X(t),
                bottom + tick_ext + 3,
                tick_fmt.format(t),
                fontsize=7.6,
                color="#7A7876",
                ha="center",
                va="top",
                family=MONO,
            )
        bottom += tick_ext + 14
    return bottom


def sequence(t0, dur, labels, tones, fade_last=False):
    """Cells laid end to end for lanes(): labels[i] with tones[i % len(tones)], each dur long."""
    cells = [
        (t0 + i * dur, t0 + (i + 1) * dur, s, tones[i % len(tones)]) for i, s in enumerate(labels)
    ]
    if fade_last:
        cells[-1] = cells[-1] + ("right",)
    return cells


def column(ax, x, y, w, items, h=34, gap=12, up=True, arrows=False, highlight=None, fs=9.6, r=5):
    """Boxes stacked in a column joined by short links. Items run from source to sink. Each is a label or
    (label, tone) or (label, tone, icon). up=True stacks upward from y (the source's top edge).
    arrows=True makes the links arrows. Use highlight=(i, colour) to paint link i (items i to i+1).
    Returns the boxes in item order."""
    out = []
    for i, it in enumerate(items):
        it = (it,) if isinstance(it, str) else tuple(it)
        lab, tn, ic = it[0], it[1] if len(it) > 1 else "white", it[2] if len(it) > 2 else None
        yy = y - i * (h + gap) if up else y + i * (h + gap)
        out.append(box(ax, x, yy, w, h, lab, tn, fs=fs, r=r, icon=ic))
    for i, (a, b) in enumerate(itertools.pairwise(out)):
        hl = highlight is not None and highlight[0] == i
        ends = ((a, "top"), (b, "bottom")) if up else ((a, "bottom"), (b, "top"))
        connect(
            ax,
            *ends,
            arrow=arrows,
            color=LINE if arrows else "#C4C3C1",
            lw=1.3 if arrows else 1.0,
            size=6,
            pulse=(highlight[1], 0.04, 0.5 if arrows else 0.96) if hl else None,
        )
    return out


def squares(ax, x0, x1, y, pitch=18.8, size=7.4, skip=(), clear=6, color="#DADAD8"):
    """Draw a row of small squares, skipping the supplied positions."""
    for x in np.arange(x0, x1 + 0.01, pitch):
        if all(abs(x - s) > clear for s in skip):
            ax.add_patch(
                Rectangle((x - size / 2, y - size / 2), size, size, fc=color, ec="none", zorder=2)
            )


def span(ax, x0, x1, y, label, below=True, color="#B5B4B2", fs=8.6):
    """Measured bracket with end ticks and a label, e.g. '200ms' under a block of inputs."""
    ax.plot([x0, x1], [y, y], color=color, lw=0.8)
    for x in (x0, x1):
        ax.plot([x, x], [y - 4.5, y + 4.5], color=color, lw=0.8)
    ax.text(
        (x0 + x1) / 2,
        y + (8 if below else -8),
        label,
        fontsize=fs,
        color="#4A4847",
        ha="center",
        va="top" if below else "bottom",
        family=MONO,
    )


def glyph(ax, kind, x, y, color=COBALT, s=1.0, z=6):
    """Small glyph centred at (x, y): 'text' (Aa), 'audio' (waveform), 'image' (framed mountain)."""
    if kind == "text":
        ax.text(x, y, "Aa", fontsize=10 * s, color=color, ha="center", va="center", zorder=z)
    elif kind == "audio":
        for dx, hh in zip(np.arange(-5, 5.1, 2) * s, [2, 4.5, 6.5, 3.8, 5.5, 2.2]):
            ax.plot(
                [x + dx, x + dx],
                [y - hh * s, y + hh * s],
                color=color,
                lw=1.0,
                solid_capstyle="round",
                zorder=z,
            )
    elif kind == "image":
        _rbox(ax, x - 7 * s, y - 5.5 * s, 14 * s, 11 * s, 1.5, "none", color, lw=1.0, z=z)
        ax.add_patch(
            Polygon(
                [
                    (x - 5.5 * s, y + 4 * s),
                    (x - 1.5 * s, y - 1 * s),
                    (x + 1.5 * s, y + 2 * s),
                    (x + 3.2 * s, y + 0.5 * s),
                    (x + 5.5 * s, y + 4 * s),
                ],
                fc=color,
                ec="none",
                zorder=z,
            )
        )
        ax.add_patch(Circle((x + 3 * s, y - 2.5 * s), 1.3 * s, fc=color, ec="none", zorder=z))
