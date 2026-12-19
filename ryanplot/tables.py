"""Benchmark tables in the style of Thinking Machines' interaction-models results table.

rows = [dict(name="Latency", values=[0.4, 1.2], better="low")]
fig, ax = rp.tables.table(rows, ["Model", "Baseline"], title="Response time")
"""

import re
import textwrap

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

from .style import COBALT, GRID, INK, MUTED, SANS, tint

BEST, SECOND = tint(COBALT, 0.55), tint(COBALT, 0.22)
BEST_DOT, SECOND_DOT = (
    tint(COBALT, 0.8),
    tint(COBALT, 0.35),
)  # legend dots a touch stronger: small marks read paler
FRAME = "#D9D8D6"
RULE = GRID  # diagram box edge, chart grid
TXT = INK
SUB = MUTED
HEAD = MUTED
FONT = SANS[0]


def _num(v):
    """Parse the first number in a cell or return None."""
    m = re.search(r"-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?", str(v).replace(",", ""))
    return float(m.group()) if m else None


def _rich(ax, x, y, s, size, ha="left", **kw):
    """Text where runs of '*' are set as small raised footnote marks. Returns the width in points."""
    r = ax.figure.canvas.get_renderer()
    k = 72 / ax.figure.dpi
    parts = [p for p in re.split(r"(\*+)", str(s)) if p]
    arts = []
    for p in parts:
        sup = p.startswith("*")
        a = ax.text(
            0,
            y - (0.38 * size if sup else 0),
            p,
            fontsize=size * (0.72 if sup else 1),
            family=FONT,
            va="center",
            ha="left",
            **kw,
        )
        arts.append((a, a.get_window_extent(r).width * k))
    total = sum(w for _, w in arts)
    x0 = x - {"left": 0, "center": total / 2, "right": total}[ha]
    for a, w in arts:
        a.set_x(x0)
        x0 += w
    return total


def _rank(values, better):
    """Return matching column indices for each of the top two distinct scores."""
    scores = [_num(v) for v in values]
    ranked = sorted({v for v in scores if v is not None}, reverse=better != "low")
    return [[i for i, v in enumerate(scores) if v in ranked[n : n + 1]] for n in range(2)]


def table(
    rows,
    columns,
    ours=0,
    title=None,
    subtitle=None,
    footnotes=(),
    legend=("Best per row", "Second best"),
    width=6.4,
    fmt="{:.1f}",
):
    """Benchmark table. rows: dicts with name, sub (str or list of lines), values, optional fmt, and either
    better ('high'/'low', ranked automatically) or explicit best/second column indices (None for no fill).
    columns: header strings ('\\n' for a second line). ours: index of our column, its header set in ink.
    Thinking Machines grid: one hairline under every row and between every column, all the same colour and span,
    with the best and second-best washes filling whole cells under the lines. The key sits at the top right.
    Returns (fig, ax).
    A '*' run in any name or value is set as a superscript footnote mark."""
    W = width * 72  # work in points, y down
    pad, gut = 0.035 * W, 0.075 * W  # outer margin, row-name indent
    fig = plt.figure(figsize=(width, 1), facecolor="white")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.axis("off")
    fig.canvas.draw()
    rend = fig.canvas.get_renderer()

    def width_of(s, size):
        a = ax.text(0, 0, s, fontsize=size, family=FONT)
        w = a.get_window_extent(rend).width * 72 / fig.dpi
        a.remove()
        return w

    subs = [[r["sub"]] if isinstance(r.get("sub"), str) else list(r.get("sub") or []) for r in rows]
    widest = max(
        max(width_of(r["name"], 10.2), *[width_of(q, 8.7) for q in sb], 0)
        for r, sb in zip(rows, subs)
    )
    x_vals = max(0.3 * W, gut + widest + 16)
    right = W - pad * 0.5
    cw = (right - x_vals) / len(columns)
    cx = [x_vals + cw * (i + 0.5) for i in range(len(columns))]

    y = pad * 0.6
    head = []
    if title:
        head.append((y, title, 14, SANS, "bold", TXT))
        y += 22
    if subtitle:
        head.append((y, subtitle, 9.5, FONT, "normal", MUTED))
        y += 20
    y += 8 if head else 0
    nh = max(len(c.split("\n")) for c in columns)
    y_head = y
    y += 14 + 12.5 * nh  # header band
    y_top = y
    layout = []
    for sb in subs:
        h = 27 + 11.5 * len(sb)
        layout.append((y, h))
        y += h
    y_bot = y
    y += 10
    notes = [ln for n in footnotes for ln in textwrap.wrap(n, int(W / 4.9))]
    y_notes = y + 4
    y += 13 * len(notes) + (10 if notes else 0)
    H = y + pad * 0.4
    fig.set_size_inches(width, H / 72)
    ax.set_ylim(H, 0)

    def t(x, yy, s, size, **kw):
        return ax.text(x, yy, s, fontsize=size, family=kw.pop("family", FONT), **kw)

    for yy, s, size, fam, wt, col in head:
        t(pad, yy, s, size, family=fam, fontweight=wt, color=col, va="top")
    for i, c in enumerate(columns):
        t(
            cx[i],
            (y_head + y_top) / 2 - 1,
            c,
            9.6,
            color=TXT if i == ours else HEAD,
            ha="center",
            va="center",
            linespacing=1.3,
            fontweight="bold" if i == ours else "normal",
        )
    # One grid, one colour: a rule under the header and every row, a rule left of every value column.
    for yr in [y_top] + [yy + h for yy, h in layout]:
        ax.plot([pad, right], [yr, yr], color=RULE, lw=0.7, zorder=2, solid_capstyle="butt")
    for j in range(len(columns)):
        xl = cx[j] - cw / 2
        ax.plot([xl, xl], [y_head, y_bot], color=RULE, lw=0.7, zorder=2, solid_capstyle="butt")

    for k, (r, sub, (yy, h)) in enumerate(zip(rows, subs, layout)):
        vals = r["values"]
        if "best" in r or "second" in r:
            best = [] if r.get("best") is None else [r["best"]]
            second = [] if r.get("second") is None else [r["second"]]
        else:
            best, second = _rank(vals, r.get("better", "high"))
        for indices, fill in ((best, BEST), (second, SECOND)):
            for j in indices:
                ax.add_patch(
                    Rectangle((cx[j] - cw / 2, yy), cw, h, fc=fill, ec="none", zorder=1)
                )  # whole cell
        ty = yy + h / 2 - 5.5 * len(sub)
        _rich(ax, pad, ty, r["name"], 10.2, color=TXT)
        for q, s in enumerate(sub):
            t(pad, ty + 13.5 + 11 * q, s, 8.7, color=SUB, va="center")
        f = r.get("fmt", fmt)
        for j, v in enumerate(vals):
            s = f.format(v) if isinstance(v, (int, float)) else str(v)
            _rich(
                ax,
                cx[j],
                yy + h / 2 + 0.5,
                s,
                10.2,
                ha="center",
                color=TXT,
                fontweight="bold" if j in best else "normal",
                zorder=4,
            )

    if legend:  # top right, on the title line
        items, x = [], 0
        for lab, dot in zip(legend, (BEST_DOT, SECOND_DOT)):
            items.append((x, lab, dot))
            x += 11 + width_of(lab, 8.8) + 14
        x0 = right - (x - 14)
        y_leg = pad * 0.6 + 9
        for dx, lab, dot in items:
            ax.add_patch(Circle((x0 + dx + 3.2, y_leg), 3.2, fc=dot, ec="none"))
            t(x0 + dx + 11, y_leg, lab, 8.8, color=MUTED, va="center")
    for q, s in enumerate(notes):
        t(pad, y_notes + 13 * q, s, 8.4, color=MUTED, va="top")
    return fig, ax
