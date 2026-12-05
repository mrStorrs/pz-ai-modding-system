"""Toolchest-table junk pile (DylansJunkstacks01_33) built from real parts.

A pine kitchen table, long along X, carries a white microwave, door to +Y,
and a radio basket; a red rolling tool chest with its lid propped open
stands behind it on the -Y side, black rubbish bags and food litter are
heaped on top of the two, and broken glass lies on the floor under the
table. Every part takes the sprite through its own plane square to the
view, masked to that part. Dimensions are world-space tile units fitted
with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_33"
CANVAS = [386, 0, 123, 169, 5, 85, 128, 256]

P = {
    # table footprint and height
    "x0": -0.495, "x1": 0.4675, "y0": -0.115, "y1": 0.3825, "h": 0.6325,
    # microwave on the table: X extent, Y extent, height
    "mx0": -0.51, "mx1": 0.09, "my0": -0.0625, "my1": 0.2825, "mh": 0.6125,
    # chest: footprint, height, lid height
    "cx0": -0.355, "cx1": 0.3625, "cy0": -0.3675, "cy1": -0.06, "ch": 1.1875, "lh": 0.29,
    # radio basket on the table: X extent, height
    "rx0": 0.155, "rx1": 0.455, "rh": 0.2825,
    # rubbish bags: radius, height
    "br": 0.19, "bh": 0.2075,
}

TOP = 0.05
LEG = 0.06
LID = 0.03
# Shard positions as fractions of the glass patch, and half sizes.
SHARDS = ((0.1, 0.2, 0.04), (0.35, 0.1, 0.03), (0.6, 0.3, 0.045), (0.85, 0.15, 0.03),
          (0.2, 0.55, 0.035), (0.5, 0.6, 0.04), (0.8, 0.65, 0.03), (0.3, 0.9, 0.04),
          (0.65, 0.9, 0.035), (0.95, 0.45, 0.03))
PARTS = ("table", "microwave", "chest", "trash", "items", "floor")


def _table(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.4), y0, max(y1, y0 + 0.25), max(p["h"], 0.3)


def _microwave(p):
    x0, x1, y0, y1, h = _table(p)
    a0, a1 = max(p["mx0"], x0), min(p["mx1"], x1)
    b0, b1 = max(p["my0"], y0), min(p["my1"], y1)
    return a0, max(a1, a0 + 0.2), b0, max(b1, b0 + 0.2), h, h + max(p["mh"], 0.15)


def _chest(p):
    a0, a1 = max(p["cx0"], -0.5), min(p["cx1"], 0.5)
    b0, b1 = max(p["cy0"], -0.5), min(p["cy1"], 0.5)
    return a0, max(a1, a0 + 0.2), b0, max(b1, b0 + 0.15), max(p["ch"], 0.4)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _table(p)
    m.box(x0, x1, y0, y1, h - TOP, h, "table", {"*": "table"})
    for lx in (x0 + 0.03, x1 - 0.03 - LEG):
        for ly in (y0 + 0.03, y1 - 0.03 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, h - TOP, "table", {"*": "table"})
    view_roles(m, start, "table", "table_plain")
    start = len(m.faces)
    mw = _microwave(p)
    m.box(*mw, "microwave", {"*": "microwave"})
    view_roles(m, start, "microwave", "microwave_plain")
    start = len(m.faces)
    c0, c1, d0, d1, ch = _chest(p)
    m.box(c0, c1, d0, d1, 0.08, ch, "chest", {"*": "chest"})
    for lx in (c0 + 0.02, c1 - 0.08):
        for ly in (d0 + 0.02, d1 - 0.08):
            m.box(lx, lx + 0.06, ly, ly + 0.06, 0, 0.08, "chest", {"*": "chest"})
    lh = min(max(p["lh"], 0.1), 0.6)
    m.box(c0, c1, d0, d0 + LID, ch, ch + lh, "chest", {"*": "chest"})
    view_roles(m, start, "chest", "chest_plain")
    start = len(m.faces)
    br = min(max(p["br"], 0.06), 0.25)
    bh = max(p["bh"], 0.08)
    m.box(mw[0], mw[1], mw[2], mw[3], mw[5], mw[5] + 0.04, "trash", {"*": "trash"})
    for bx, by, z in ((mw[0] + br, (mw[2] + mw[3]) / 2, mw[5]),
                      ((c0 + c1) / 2 - 0.05, (d0 + d1) / 2 + 0.05, ch)):
        m.cylinder((bx, by, z), (bx, by, z + bh), br, "trash", "trash", sides=9)
        m.cylinder((bx, by, z + bh), (bx, by, z + bh + 0.08), br * 0.4, "trash", "trash",
                   sides=6)
    view_roles(m, start, "trash", "trash_plain")
    start = len(m.faces)
    r0, r1 = max(p["rx0"], mw[1]), min(p["rx1"], x1)
    m.box(r0, max(r1, r0 + 0.1), y0 + 0.05, y1 - 0.05, h, h + max(p["rh"], 0.05), "items",
          {"*": "items"})
    view_roles(m, start, "items", "items_plain")
    start = len(m.faces)
    # Shards of glass scattered under the table's -X half.
    for u, v, w in SHARDS:
        sx, sy = x0 + 0.1 + 0.45 * u, y0 + 0.05 + (min(y1 + 0.05, 0.5) - y0 - 0.05) * v
        m.box(sx - w, sx + w, sy - w * 0.7, sy + w * 0.7, 0, 0.008, "floor", {"*": "floor"})
    view_roles(m, start, "floor", "floor_plain")
    return m


MICRO = [(8, 128), (42, 118), (78, 134), (78, 186), (48, 200), (8, 180)]
TRASH = [(10, 98), (50, 86), (82, 96), (90, 132), (78, 140), (42, 124), (10, 128)]
ITEMS = [(56, 164), (80, 150), (100, 168), (98, 186), (68, 200), (56, 190)]
FLOOR = [(10, 210), (60, 205), (80, 222), (76, 252), (40, 252), (10, 230)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    red = (r > g + 60) & (r > b + 50)
    wood = (r > b + 40) & (g > b + 15) & ~red
    pale = (mx >= 120) & (mx - mn < 50)
    items = _poly(canvas, ITEMS) & opaque & ~red
    microwave = _poly(canvas, MICRO) & opaque & (pale | (mx < 120) & ~wood) & ~red & ~items
    trash = _poly(canvas, TRASH) & opaque & ~red & ~microwave
    chest = opaque & red & ~trash
    # Pale glass shards, not the dark shadow they lie in.
    floor = _poly(canvas, FLOOR) & (canvas[..., 3] >= 60) & (mx >= 110) & ~wood & ~red
    table = opaque & ~floor & ~microwave & ~trash & ~items & ~chest & ~floor
    return {"table": table, "microwave": microwave, "chest": chest, "trash": trash,
            "items": items, "floor": floor}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the toolchest-table pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_toolchest_table_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _table(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2 - 0.1, h)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 391 + k, tolerance=18)
        images[prefix + part + "_plain"] = plain
        # The glass shards are mostly translucent and too sparse to print, so the
        # floor takes their swatch.
        roles[part] = prefix + part + "_plain" if part == "floor" else plane(
            part, view_plane(centre, 0.85, 1.05), mask, (128, 160), 0.005, plain)
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Kitchen table with a microwave and a radio basket, an open red tool chest "
        "behind it and rubbish bags heaped on top",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
