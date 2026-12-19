"""Election maps: a county margin choropleth, a wind-map layer of shift arrows, state lines and their keys.
Geometry comes in as a projected GeoDataFrame (EPSG:5070 for the lower 48), already clipped to land.
Margins and shifts are Democratic minus Republican share. Positive shifts point left and negative shifts point right."""

import matplotlib as mpl
import numpy as np
from matplotlib import patheffects as pe
from matplotlib.collections import LineCollection

from .style import (
    BRIGHT_EDGE,
    EMBER_RAMP,
    FOG,
    INDIGO,
    INK,
    MUTED,
    OBS,
    WHITE,
    colorbar,
    tint,
)

DEM, REP = OBS["blue"], OBS["coral"]
# Diverging party ramp, Democratic (left) to Republican (right) through a near-white fog middle. Deep ends are the
# indigo 700 and ember 600 steps so a landslide county prints rich, not brown or black.
MARGIN = [INDIGO[700], DEM, tint(DEM, 0.42), FOG[50], tint(REP, 0.42), REP, EMBER_RAMP[600]]
MARGIN_CMAP = mpl.colors.LinearSegmentedColormap.from_list("margin", MARGIN)
LAND = tint(FOG[100], 0.75)  # the ground under arrow layers


def bare(ax, gdf, pad=0.01):
    """Equal-aspect map axes with no frame, fitted to gdf's bounds."""
    x0, y0, x1, y1 = gdf.total_bounds
    px, py = (x1 - x0) * pad, (y1 - y0) * pad
    ax.set_xlim(x0 - px, x1 + px)
    ax.set_ylim(y0 - py, y1 + py)
    ax.set_aspect("equal")
    ax.set_axis_off()


def fade(weight, floor=0.3, lo=5, hi=97, gamma=0.8):
    """Opacity in [floor, 1] from a positive weight such as votes per square km, ranked on a log scale between percentiles."""
    weight = np.asarray(weight, float)
    if not np.isfinite(weight).all():
        raise ValueError("Map weights must be finite. Handle missing values before scaling.")
    w = np.log10(np.maximum(weight, 1e-9))
    a, b = np.percentile(w, [lo, hi])
    if a == b:
        return np.ones_like(w)
    return floor + (1 - floor) * np.clip((w - a) / (b - a), 0, 1) ** gamma


def margin_colors(margin, limit=0.6, alpha=None, power=0.6):
    """Map margins to a diverging scale. A power below one distinguishes close races.
    Pass opacity from fade() to lighten sparse districts."""
    margin = np.asarray(margin, float)
    if not np.isfinite(margin).all():
        raise ValueError("Margins must be finite. Draw missing districts as a separate layer.")
    m = np.clip(margin / limit, -1, 1)
    m = np.sign(m) * np.abs(m) ** power
    c = MARGIN_CMAP((1 - m) / 2)[:, :3]
    if alpha is not None:
        c = 1 - (1 - c) * np.asarray(alpha)[:, None]
    return c


def margin_map(ax, gdf, margin, limit=0.6, weight=None, floor=0.3):
    """Draw a county margin map. Pass weight (votes per area) to fade sparse places toward white. Returns the colours."""
    c = margin_colors(np.asarray(margin), limit, None if weight is None else fade(weight, floor))
    gdf.plot(
        ax=ax, color=c, edgecolor=c, linewidth=0.15, zorder=1
    )  # edge in the fill colour closes hairline seams
    bare(ax, gdf)
    return c


def state_lines(ax, states, color=WHITE, lw=0.55, land=None):
    """Draw state borders on an optional land fill."""
    if land is not None:
        states.plot(ax=ax, color=land, edgecolor="none", zorder=0)
    states.boundary.plot(ax=ax, color=color, linewidth=lw, zorder=3)
    bare(ax, states)


def _arrows(x, y, dx, dy, head=0.32, spread=26):
    """Segments for open arrows (shaft plus two head strokes) from (x, y) along (dx, dy)."""
    L = np.hypot(dx, dy)
    ux, uy = dx / np.maximum(L, 1e-9), dy / np.maximum(L, 1e-9)
    h = head * L
    tx, ty = x + dx, y + dy
    segs = [np.stack([np.c_[x, y], np.c_[tx, ty]], 1)]
    for s in (spread, -spread):
        r = np.radians(180 + s)
        cx = ux * np.cos(r) - uy * np.sin(r)
        cy = ux * np.sin(r) + uy * np.cos(r)
        segs.append(np.stack([np.c_[tx, ty], np.c_[tx + h * cx, ty + h * cy]], 1))
    return np.concatenate(segs)


def shift_arrows(ax, gdf, shift, per_point=9500, angle=40, lw=0.6, points=None):
    """Wind-map arrows from each unit's interior point: left and blue for a Democratic shift, right and coral for a
    Republican one, slanted up by angle degrees, length per_point metres for every point of shift.
    Pass points=(x, y) for projected coordinates without a GeoDataFrame."""
    if points is None:
        points = gdf.representative_point()
    x, y = points if isinstance(points, tuple) else (points.x, points.y)
    x, y = np.asarray(x), np.asarray(y)
    s = np.asarray(shift) * 100
    L = np.abs(s) * per_point
    a = np.radians(angle)
    dx = np.sign(-s) * L * np.cos(a)
    dy = L * np.sin(a)  # a positive shift is Democratic: points left
    order = np.argsort(-L)  # long arrows first, so short ones stay visible on top
    for side, col in ((s < 0, REP), (s > 0, DEM)):
        k = order[side[order]]
        segs = _arrows(x[k], y[k], dx[k], dy[k])
        ax.add_collection(
            LineCollection(
                segs,
                colors=col,
                linewidths=lw,
                capstyle="round",
                joinstyle="round",
                zorder=4,
                clip_on=False,
            )
        )  # arrows may reach past the frame
    return {"per_point": per_point, "angle": angle, "lw": lw}


def arrow_key(fig, ax, spec, points=10, row=0, x0=0.035, gap=0.04):
    """Legend row with one arrow each way at the map's own scale: '<- 10 points more Democratic', '10 points more Republican ->'."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()
    W, H = fig.get_size_inches()
    y = fig._legend_y - row * fig._legend_step
    x0d, x1d = ax.get_xlim()
    inch_per_m = ax.get_window_extent(r).width / fig.dpi / (x1d - x0d)
    L = points * spec["per_point"] * inch_per_m
    a = np.radians(spec["angle"])
    dx, dy = L * np.cos(a), L * np.sin(a)
    x = x0 * W
    for col, word, left in ((DEM, "Democratic", True), (REP, "Republican", False)):
        if left:  # the Democratic arrow points left, so its tail sits on the right
            seg = _arrows(
                np.array([x + dx]), np.array([y * H - dy / 2]), np.array([-dx]), np.array([dy])
            )
        else:
            seg = _arrows(np.array([x]), np.array([y * H - dy / 2]), np.array([dx]), np.array([dy]))
        fig.add_artist(
            LineCollection(
                seg / [W, H],
                colors=col,
                linewidths=spec["lw"] * 1.6,
                capstyle="round",
                joinstyle="round",
                transform=fig.transFigure,
            )
        )
        t = fig.text(
            (x + dx) / W + 0.01,
            y,
            f"{points} points more {word}",
            fontsize=9,
            color=INK,
            va="center",
        )
        x = t.get_window_extent(r).transformed(inv).x1 * W + gap * W


def margin_key(
    fig,
    lo,
    hi,
    limit=0.6,
    floor=None,
    dense="More votes",
    sparse="Fewer votes",
    row=0,
    x0=0.035,
    width=0.24,
):
    """Outlined margin key in the legend rows. With floor (the fade used on the map) it is two-dimensional:
    margin across, full strength on top fading to the floor below, labelled dense and sparse at the right."""
    if floor is None:
        return colorbar(fig, MARGIN_CMAP, 0, 1, lo=lo, hi=hi, row=row, x0=x0, width=width)
    r = fig.canvas.get_renderer()
    inv = fig.transFigure.inverted()
    H = fig.get_figheight()
    step = fig._legend_step
    y_top = fig._legend_y - row * step
    h = (
        step + 0.1 / H
    )  # two legend rows tall, from the middle of the first to the middle of the second, plus a bar's height
    t = fig.text(x0, y_top - step / 2, lo, fontsize=9, color=MUTED, va="center")
    x = t.get_window_extent(r).transformed(inv).x1 + 0.012
    m = np.linspace(limit, -limit, 256)
    img = np.stack([margin_colors(m, limit, np.full(256, a)) for a in np.linspace(1, floor, 24)])
    cax = fig.add_axes([x, y_top + 0.05 / H - h, width, h])
    cax.imshow(img, aspect="auto", interpolation="bilinear", extent=(0, 1, 0, 1))
    cax.set_xticks([])
    cax.set_yticks([])
    for s in cax.spines.values():
        s.set_visible(True)
        s.set_linewidth(0.5)
        s.set_edgecolor(BRIGHT_EDGE)
    t = fig.text(x + width + 0.012, y_top - step / 2, hi, fontsize=9, color=MUTED, va="center")
    x = t.get_window_extent(r).transformed(inv).x1 + 0.03
    fig.text(x, y_top, dense, fontsize=9, color=INK, va="center")
    fig.text(x, y_top - step, sparse, fontsize=9, color=MUTED, va="center")
    return cax


def place_labels(ax, places, crs, size=7.5, dot=1.6):
    """Small ink dots and names for (name, lon, lat, side) places, side one of left, right, top, bottom."""
    import geopandas as gpd
    from shapely.geometry import Point

    pts = gpd.GeoSeries([Point(lon, lat) for _, lon, lat, _ in places], crs=4326).to_crs(crs)
    ax.scatter(pts.x, pts.y, s=dot**2, color=INK, lw=0, zorder=6)
    off = {
        "left": (-4, 0, "right", "center"),
        "right": (4, 0, "left", "center"),
        "top": (0, 3.5, "center", "bottom"),
        "bottom": (0, -3.5, "center", "top"),
    }
    halo = [pe.withStroke(linewidth=2.2, foreground=WHITE)]
    for (name, *_, side), x, y in zip(places, pts.x, pts.y):
        dx, dy, ha, va = off[side]
        ax.annotate(
            name,
            (x, y),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            va=va,
            fontsize=size,
            color=INK,
            path_effects=halo,
            zorder=7,
        )
