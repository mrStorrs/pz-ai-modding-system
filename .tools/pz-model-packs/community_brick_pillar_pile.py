"""Brick-pillar junk pile (DylansJunkstacks01_56) built from real parts.

A square brick pillar whose top is covered by a crumpled dust sheet that
hangs a little over the edges, a hollow traffic cone on its square base plate,
a loose brick beside it, and broken glass on the floor at its foot. Dimensions
are world-space tile units fitted with source_fit; visible faces carry the
sprite's own pixels and hidden faces reuse the brickwork's wear.
"""

import math

import numpy as np
from PIL import Image

from fitted_parts import (
    Model,
    _cross,
    _sub,
    bounds_uv,
    flat,
    median,
    plane_uv,
    traffic_cone,
    weathered,
)
from source_fit import K, rectify, source_canvas

NAME = "DylansJunkstacks01_56"
CANVAS = [118, 471, 115, 171, 2, 80, 128, 256]

P = {
    # pillar
    "cx0": -0.485, "cx1": 0.115, "cy0": -0.19, "cy1": 0.4575, "ch": 1.225,
    # dust sheet: overhang beyond the pillar and how far it hangs down
    "so": 0.005, "sd": 0.04, "sb": 0.025,
    # traffic cone
    "kx": -0.3025, "ky": 0.225, "kb": 0.185, "kr0": 0.15, "kr1": 0.045, "kh": 0.5,
    # loose brick
    "bx": -0.01, "by": 0.0275, "bw": 0.2025, "bd": 0.1025, "bh": 0.075,
}

# Glass shards on the floor: (screen x, screen y, size, turn) at the sprite's
# 2x canvas, placed on the floor plane, where depth is known.
SHARDS = [
    (88, 216, 3.2, 0.3), (92, 219, 2.6, 1.9), (96, 222, 2.2, 4.0),
    (100, 218, 2.4, 2.6), (90, 226, 2.0, 5.1), (114, 221, 1.6, 0.8),
    (56, 241, 3.4, 1.2), (61, 245, 2.4, 3.3), (68, 238, 2.8, 2.2),
    (75, 232, 1.8, 4.6),
]


def floor_point(sx, sy):
    """World point on the floor (Z=0) under a 2x-canvas screen position."""
    d = (sx - 64) / 64
    s = (sy - 224) / 32
    return ((s + d) / 2, (s - d) / 2, 0.0)


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = p["cx0"], p["cx1"], p["cy0"], p["cy1"], p["ch"]
    m.box(x0, x1, y0, y1, 0, h, "pillar",
          {"*": "brick_plain", "+y": "brick_y", "+x": "brick_x", "+z": "brick_top"})
    # Dust sheet: a crumpled top over the pillar and a short hanging skirt.
    o, sd, sb = p["so"], p["sd"], p["sb"]
    a0, a1, b0, b1 = x0 - o, x1 + o, y0 - o, y1 + o
    n = 6
    def top(i, j):
        u, v = i / n, j / n
        edge = min(i, j, n - i, n - j) == 0
        bump = 0.0 if edge else sb * (
            0.55 * math.sin(7.1 * u + 2.3 * v + 0.4) * math.cos(5.3 * v - 1.1 * u)
            + 0.45 * math.sin(11.0 * u * v + 1.7)
        ) ** 2
        return (a0 + (a1 - a0) * u, b0 + (b1 - b0) * v, h + 0.012 + bump)
    for i in range(n):
        for j in range(n):
            m.quad([top(i, j), top(i + 1, j), top(i + 1, j + 1), top(i, j + 1)],
                   "sheet", "sheet_top", "+z", (0, 0, 1))
    # Skirt: the sheet's edge folds down over each side, with a wavy hem.
    for side in range(4):
        for k in range(n):
            if side == 0:
                p0, p1, nrm = top(k, n), top(k + 1, n), (0, 1, 0)
            elif side == 1:
                p0, p1, nrm = top(n, n - k), top(n, n - k - 1), (1, 0, 0)
            elif side == 2:
                p0, p1, nrm = top(n - k, 0), top(n - k - 1, 0), (0, -1, 0)
            else:
                p0, p1, nrm = top(0, k), top(0, k + 1), (-1, 0, 0)
            d0 = sd * (0.6 + 0.4 * math.sin(2.7 * k + side))
            d1 = sd * (0.6 + 0.4 * math.sin(2.7 * (k + 1) + side))
            m.quad([(p0[0], p0[1], h - d0), (p1[0], p1[1], h - d1), p1, p0],
                   "sheet", "sheet_side", None, nrm)
    surface = h + 0.012
    traffic_cone(m, p["kx"], p["ky"], surface, p["kh"], p["kb"], p["kr0"], p["kr1"],
                 "cone", "cone", "cone_inside")
    bx, by, bw, bd, bh = p["bx"], p["by"], p["bw"], p["bd"], p["bh"]
    m.box(bx - bw / 2, bx + bw / 2, by - bd / 2, by + bd / 2, surface,
          surface + bh, "brick",
          {"*": "loose_plain", "+y": "loose_y", "+x": "loose_x", "+z": "loose_top"})
    for sx, sy, size, turn in SHARDS:
        c = floor_point(sx, sy)
        r = size / 64
        pts = [
            (c[0] + r * math.cos(turn + a), c[1] + r * math.sin(turn + a), 0.004)
            for a in (0.0, 2.3, 4.1)
        ]
        m.quad(pts, "glass", "glass", None, (0, 0, 1))
    return m


def classify(canvas):
    """Source part masks: 1 brickwork, 2 sheet, 3 orange (cone, brick), 4 glass."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 200
    lab = np.zeros(r.shape, int)
    lab[op & (r > 150) & (r > g + 50) & (g > b)] = 3
    lab[op & (mx > 150) & (mx - mn < 40)] = 2
    lab[op & (lab == 0) & (r >= g) & (g > b + 15) & (r < 200)] = 1
    lab[(a > 0) & (b > r + 10) & (lab == 0)] = 4
    lab[op & (lab == 0)] = 7
    return lab


def masks(canvas):
    lab = classify(canvas)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    loose = (lab == 3) & (xx >= 55) & (yy < 135)
    return {
        "pillar": lab == 1,
        "sheet": ((lab == 2) | (lab == 7)) & (yy < 150),
        "cone": (lab == 3) & ~loose,
        "brick": loose,
        "glass": lab == 4,
    }


def make(name, values, source, images):
    """Return (Mesh, description) for the salvage builder."""
    from model_geometry import Mesh

    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the brick-pillar pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    model = build()
    prefix = "salvage_brick_pillar_"
    p = P
    planes = {}

    def plane(key, corners, region, size, coverage=0.5, fill=None):
        if key not in planes:
            images[prefix + key] = rectify(
                image, values, corners, region, *size, min_coverage=coverage,
                nearest=True, fill=fill,
            )
            planes[key] = corners
        return prefix + key

    x0, x1, y0, y1, h = p["cx0"], p["cx1"], p["cy0"], p["cy1"], p["ch"]
    pillar = parts["pillar"] | (classify(canvas) == 7)
    brick_y = plane("brick_y", [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)],
                    pillar, (96, 128))
    brick_x = plane("brick_x", [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)],
                    pillar, (72, 128))
    density = images[brick_y].width / (x1 - x0)
    images[prefix + "brick_far"] = weathered(images[brick_y], images[brick_y].width,
                                             128, 21)
    images[prefix + "brick_back"] = weathered(
        images[brick_y], max(16, round((y1 - y0) * density)), 128, 22)
    o = p["so"]
    surface = h + 0.012
    sheet_mask = parts["sheet"]
    sheet_colour = median(image, values, sheet_mask & (canvas[..., 3] >= 200))
    sheet_top = plane(
        "sheet_top",
        [(x0 - o, y0 - o, surface), (x1 + o, y0 - o, surface),
         (x1 + o, y1 + o, surface), (x0 - o, y1 + o, surface)],
        sheet_mask, (96, 72), coverage=0.2,
    )
    bx, by, bw, bd, bh = p["bx"], p["by"], p["bw"], p["bd"], p["bh"]
    c0, c1, d0, d1, top = bx - bw / 2, bx + bw / 2, by - bd / 2, by + bd / 2, surface + bh
    loose = parts["brick"]
    loose_colour = median(image, values, loose & (canvas[..., 3] >= 200))
    # The brick is a few pixels across: unseen texels take its own colour.
    loose_fill = Image.new("RGBA", (24, 24), tuple(loose_colour) + (255,))
    loose_y = plane("loose_y", [(c0, d1, surface), (c1, d1, surface), (c1, d1, top),
                                (c0, d1, top)], loose, (24, 16), coverage=0.1, fill=loose_fill)
    loose_x = plane("loose_x", [(c1, d1, surface), (c1, d0, surface), (c1, d0, top),
                                (c1, d1, top)], loose, (24, 16), coverage=0.1, fill=loose_fill)
    loose_top = plane("loose_top", [(c0, d0, top), (c1, d0, top), (c1, d1, top),
                                    (c0, d1, top)], loose, (24, 24), coverage=0.1, fill=loose_fill)
    orange = median(image, values, parts["cone"] & (canvas[..., 3] >= 200))
    glass = median(image, values, parts["glass"])
    roles = {
        "brick_y": brick_y,
        "brick_x": brick_x,
        "brick_top": flat(images, prefix + "mortar", tuple(int(c * 0.8) for c in sheet_colour)),
        "sheet_top": sheet_top,
        "sheet_side": flat(images, prefix + "sheet_side",
                           tuple(int(c * 0.9) for c in sheet_colour)),
        "cone": flat(images, prefix + "cone", orange),
        "cone_inside": flat(images, prefix + "cone_inside",
                            tuple(int(c * 0.45) for c in orange)),
        "loose_y": loose_y,
        "loose_x": loose_x,
        "loose_top": loose_top,
        "loose_plain": flat(images, prefix + "loose_plain",
                            tuple(int(c * 0.8) for c in loose_colour)),
        "glass": flat(images, prefix + "glass", glass),
    }
    planar = {roles[k]: planes[k] for k in planes}
    bounds = ((x0, x1), (y0, y1), (0.0, h))
    mesh = Mesh()
    for pts, part, role, _ in model.faces:
        if role == "brick_plain":
            n = _cross(_sub(pts[1], pts[0]), _sub(pts[2], pts[0]))
            axis = max(range(3), key=lambda i: abs(n[i]))
            if axis == 2:
                mesh.face(pts, roles["brick_top"], bounds_uv(pts))
                continue
            material = prefix + ("brick_back" if axis == 0 else "brick_far")
            across = 1 if axis == 0 else 0
            lo, hi = bounds[across]
            uv = [(min(1.0, max(0.0, (q[across] - lo) / (hi - lo))),
                   min(1.0, max(0.0, 1 - q[2] / h))) for q in pts]
            mesh.face(pts, material, uv)
            continue
        material = roles[role]
        if role == "sheet_top":
            uv = [plane_uv(planes["sheet_top"], (q[0], q[1], surface)) for q in pts]
        elif material in planar:
            uv = [plane_uv(planar[material], q) for q in pts]
        else:
            uv = bounds_uv(pts)
        mesh.face(pts, material, uv)
    return (
        mesh,
        "Brick pillar under a crumpled dust sheet with a hollow traffic cone, "
        "a loose brick and broken glass at its foot",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
