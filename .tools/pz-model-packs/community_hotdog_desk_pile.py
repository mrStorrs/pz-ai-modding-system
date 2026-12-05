"""Hot-dog-desk junk pile (DylansJunkstacks01_62) built from real parts.

A writing desk with a tan top, a green apron and drawer and square legs
carries a glass hot-dog warmer with a white roof, a red can, a grey speaker
and a blue snack packet; under it lie an open pink box, a crisp packet and
bottles. Every part takes the sprite through its own plane square to the
view, masked to that part. Dimensions are world-space tile units fitted
with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_62"
CANVAS = [0, 0, 128, 189, 0, 63, 128, 256]

P = {
    # desk top footprint, height, top thickness and apron depth
    "x0": -0.5, "x1": 0.1725, "y0": -0.4975, "y1": 0.51, "h": 0.815, "tt": 0.1, "ad": 0.3,
    # warmer: footprint and height (roof included)
    "wx0": -0.495, "wx1": -0.045, "wy0": -0.47, "wy1": 0.21, "wh": 0.6275,
    # can: centre and height; speaker: footprint and height
    "ux": -0.3725, "uy": 0.38, "uh": 0.245,
    "sx0": -0.1725, "sx1": 0.01, "sy0": 0.21, "sy1": 0.48, "sh": 0.3625,
    # floor box under the desk: footprint and height
    "fx0": -0.1625, "fx1": 0.265, "fy0": -0.1375, "fy1": 0.135, "fh": 0.15,
}

LEG = 0.06
ROOF = 0.08
CAN_R = 0.07
PARTS = ("desk", "warmer", "items", "floor")


def _desk(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.3), max(p["h"], 0.3)


def _on_top(p, k, least=0.08):
    x0, x1, y0, y1, h = _desk(p)
    a0, a1 = max(p[k + "x0"], x0), min(p[k + "x1"], x1)
    b0, b1 = max(p[k + "y0"], y0), min(p[k + "y1"], y1)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least), h, h + max(p[k + "h"], 0.05)


def _can(p):
    x0, x1, y0, y1, h = _desk(p)
    return (min(max(p["ux"], x0 + CAN_R), x1 - CAN_R),
            min(max(p["uy"], y0 + CAN_R), y1 - CAN_R), h, max(p["uh"], 0.08))


def _floor(p):
    x0, x1, y0, y1, h = _desk(p)
    a0, a1 = max(p["fx0"], -0.5), min(p["fx1"], 0.5)
    b0, b1 = max(p["fy0"], -0.5), min(p["fy1"], 0.5)
    return a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.1), 0, max(p["fh"], 0.03)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _desk(p)
    tt = min(max(p["tt"], 0.02), 0.08)
    ad = min(max(p["ad"], 0.05), 0.3)
    m.box(x0, x1, y0, y1, h - tt, h, "desk", {"*": "desk"})
    m.box(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, h - tt - ad, h - tt, "desk",
          {"*": "desk"})
    for lx in (x0 + 0.02, x1 - 0.02 - LEG):
        for ly in (y0 + 0.02, y1 - 0.02 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, h - tt, "desk", {"*": "desk"})
    view_roles(m, start, "desk", "desk_plain")
    start = len(m.faces)
    a0, a1, b0, b1, z0, z1 = _on_top(p, "w", 0.15)
    m.box(a0 + 0.02, a1 - 0.02, b0 + 0.02, b1 - 0.02, z0, z1 - ROOF, "warmer",
          {"*": "warmer"})
    m.box(a0, a1, b0, b1, z1 - ROOF, z1, "warmer", {"*": "warmer"})
    view_roles(m, start, "warmer", "warmer_plain")
    start = len(m.faces)
    cx, cy, cz, ch = _can(p)
    m.cylinder((cx, cy, cz), (cx, cy, cz + ch), CAN_R, "items", "items", sides=12)
    m.box(*_on_top(p, "s"), "items", {"*": "items"})
    # The snack packet lies by the desk's -Y+X corner.
    m.box(x1 - 0.16, x1 - 0.03, y0 + 0.04, y0 + 0.16, h, h + 0.05, "items", {"*": "items"})
    view_roles(m, start, "items", "items_plain")
    start = len(m.faces)
    f0, f1, g0, g1, _, fh = _floor(p)
    m.box(f0, f1, g0, g1, 0, fh, "floor", {"*": "floor"})
    # A crisp packet and a bottle lying beside the box.
    m.cylinder((f1 - 0.1, min(g1 + 0.08, 0.45), 0.05), (f1 + 0.05, min(g1 + 0.02, 0.45),
               0.05), 0.05, "floor", "floor", sides=8)
    m.cylinder((f0 - 0.15, g1 - 0.05, 0.035), (f0 - 0.02, g1 + 0.08, 0.035), 0.035,
               "floor", "floor", sides=8)
    view_roles(m, start, "floor", "floor_plain")
    return m


WARMER = [(20, 98), (55, 81), (90, 92), (90, 140), (52, 162), (20, 145)]
ITEMS = [[(9, 138), (24, 136), (25, 162), (9, 162)],
         [(24, 140), (40, 133), (50, 138), (50, 172), (35, 176), (24, 170)],
         [(86, 143), (96, 140), (100, 150), (93, 155), (86, 152)]]
FLOOR = [(22, 205), (40, 205), (55, 202), (84, 210), (94, 225), (80, 240), (62, 240),
         (44, 226), (22, 222)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    items = np.zeros(opaque.shape, bool)
    for pts in ITEMS:
        items |= _poly(canvas, pts)
    items &= opaque
    warmer = _poly(canvas, WARMER) & opaque & ~items
    floor = _poly(canvas, FLOOR) & opaque & ~warmer & ~items & (mx >= 60)
    desk = opaque & ~warmer & ~items & ~floor
    return {"desk": desk, "warmer": warmer, "items": items, "floor": floor}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the hot-dog-desk pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_hotdog_desk_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _desk(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h * 0.8)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 301 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.0), mask, (128, 160), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Writing desk with a hot-dog warmer, a can and a speaker on top and a box and "
        "packets under it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
