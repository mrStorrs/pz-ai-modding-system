"""Leaning-door junk pile (DylansJunkstacks01_25) built from real parts.

A tall wooden cabinet carries a blue radio, an orange soda bottle and a
crumpled white bag on its top; a black door with a glazed panel, a lever
handle and a red edge leans back against its +X face, foot out on the
floor. Every part takes the sprite through its own plane square to the
view, masked to that part. Dimensions are world-space tile units fitted
with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    bottle,
    make_plane,
    swatch,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_25"
CANVAS = [224, 499, 108, 231, 4, 19, 128, 256]

P = {
    # cabinet footprint and height
    "x0": -0.45, "x1": 0.0175, "y0": -0.33, "y1": 0.465, "h": 2.035,
    # door: Y extent, foot out from the cabinet, height
    "dy0": -0.435, "dy1": 0.3375, "df": 0.235, "dh": 1.8475,
    # radio: footprint and height
    "rx0": -0.415, "rx1": -0.17, "ry0": 0.0275, "ry1": 0.37, "rh": 0.205,
    # bottle: centre and height; bag: centre and radius
    "bx": -0.41, "by": -0.14, "bh": 0.43, "gx": -0.1325, "gy": -0.2, "gr": 0.1425,
}

DOOR = 0.05
PARTS = ("cabinet", "door", "radio", "bottle", "bag")


def _cabinet(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.4)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.2), y0, max(y1, y0 + 0.2), max(p["h"], 0.5)


def _door(p):
    """Door face corners (foot -Y, foot +Y, top +Y, top -Y) leaning on the
    cabinet's +X face."""
    x0, x1, y0, y1, h = _cabinet(p)
    b0, b1 = max(p["dy0"], -0.5), min(p["dy1"], 0.5)
    b1 = max(b1, b0 + 0.3)
    foot = min(x1 + DOOR + max(p["df"], 0.02), 0.5)
    dh = max(p["dh"], 0.5)
    top = x1 + DOOR
    return [(foot, b0, 0), (foot, b1, 0), (top, b1, dh), (top, b0, dh)]


def _top_items(p):
    x0, x1, y0, y1, h = _cabinet(p)
    a0, a1 = max(p["rx0"], x0), min(p["rx1"], x1)
    c0, c1 = max(p["ry0"], y0), min(p["ry1"], y1)
    radio = (a0, max(a1, a0 + 0.1), c0, max(c1, c0 + 0.1), h, h + max(p["rh"], 0.08))
    hold = lambda v, lo, hi, r: min(max(v, lo + r), hi - r)
    bot = (hold(p["bx"], x0, x1, 0.05), hold(p["by"], y0, y1, 0.05), h, max(p["bh"], 0.12))
    gr = min(max(p["gr"], 0.05), 0.2)
    bag = (hold(p["gx"], x0, x1, gr), hold(p["gy"], y0, y1, gr), h, gr)
    return radio, bot, bag


def build(p=P):
    m = Model()
    start = len(m.faces)
    m.box(*_cabinet(p)[:4], 0, _cabinet(p)[4], "cabinet", {"*": "cabinet"})
    view_roles(m, start, "cabinet", "cabinet_plain")
    start = len(m.faces)
    f = _door(p)
    back = [(q[0] - DOOR, q[1], q[2]) for q in f]
    m.quad(f, "door", "door", None, (1, 0, 0.2))
    m.quad(back, "door", "door", None, (-1, 0, -0.2))
    for i, j, n in ((0, 3, (0, -1, 0)), (1, 2, (0, 1, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], "door", "door", None, n)
    view_roles(m, start, "door", "door_plain")
    radio, bot, bag = _top_items(p)
    start = len(m.faces)
    m.box(*radio, "radio", {"*": "radio"})
    view_roles(m, start, "radio", "radio_plain")
    start = len(m.faces)
    bottle(m, bot[0], bot[1], bot[2], 0.05, bot[3], "bottle", "bottle", sides=10)
    view_roles(m, start, "bottle", "bottle_plain")
    start = len(m.faces)
    gx, gy, z, gr = bag
    m.cylinder((gx, gy, z), (gx, gy, z + gr * 0.9), gr, "bag", "bag", sides=10)
    m.cylinder((gx, gy, z + gr * 0.9), (gx, gy, z + gr * 1.3), gr * 0.6, "bag", "bag",
               sides=10)
    view_roles(m, start, "bag", "bag_plain")
    return m


DOOR_POLY = [(42, 76), (94, 50), (98, 62), (110, 220), (98, 240), (60, 248), (48, 230)]
RADIO = [(14, 37), (38, 26), (50, 32), (50, 58), (30, 70), (14, 62)]
BOTTLE = [(40, 18), (50, 18), (54, 40), (52, 50), (40, 50)]
BAG = [(50, 44), (60, 34), (78, 32), (80, 50), (72, 60), (50, 58)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    opaque = a >= 160
    bottle_m = _poly(canvas, BOTTLE) & opaque & (r > b + 40)
    radio = _poly(canvas, RADIO) & opaque & ~bottle_m & ~((r > b + 40) & (r > g + 20))
    bag = _poly(canvas, BAG) & opaque & ~bottle_m & ~radio & ~((r > b + 40) & (r > g + 20))
    wood = (r > b + 40) & (r > g + 20) & (r < 200)
    door = _poly(canvas, DOOR_POLY) & opaque & ~bottle_m & ~radio & ~bag & ~wood
    cabinet = opaque & ~bottle_m & ~radio & ~bag & ~door
    return {"cabinet": cabinet, "door": door, "radio": radio, "bottle": bottle_m,
            "bag": bag}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the leaning-door pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    p = P
    prefix = "salvage_leaning_door_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _cabinet(p)
    centre = ((x0 + x1) / 2 + 0.2, (y0 + y1) / 2, h * 0.55)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 281 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 1.6), mask, (128, 256), 0.002,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Tall wooden cabinet with a radio, a bottle and a bag on top and a black glazed "
        "door leaning against it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
