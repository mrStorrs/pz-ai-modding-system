"""Flag-locker junk pile (DylansJunkstacks02_34) built from real parts.

A tall blue steel locker has a flag hung over the light-blue door on its +X
face; two cartons are
stacked against its +Y side with a wicker basket on top, and a planked
wooden door leans against its +X face. Every part takes the sprite through
its own plane square to the view, masked to that part. Dimensions are
world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_34"
CANVAS = [113, 794, 108, 206, 7, 47, 128, 256]

P = {
    # locker footprint and height
    "x0": -0.34, "x1": 0.1225, "y0": -0.385, "y1": 0.115, "h": 1.94,
    # flag: Y extent, bottom and top heights on the +X face
    "fy0": -0.4, "fy1": 0.12, "fz0": 0.0, "fz1": 1.855,
    # cartons: footprint, height of each
    "cx0": -0.405, "cx1": 0.0825, "cy0": 0.36, "cy1": 0.5, "ch": 0.5125,
    # basket on the cartons: radius, height
    "br": 0.15, "bh": 0.1525,
    # door: Y extent, foot out from the locker, height
    "dy0": -0.4675, "dy1": 0.1475, "df": 0.185, "dh": 0.7025,
}

FLAG = 0.02
DOOR = 0.05
PARTS = ("locker", "flag", "cartons", "basket", "door")


def _locker(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.45)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.25), y0, max(y1, y0 + 0.25), max(p["h"], 0.8)


def _cartons(p):
    a0, a1 = max(p["cx0"], -0.5), min(p["cx1"], 0.5)
    b0, b1 = max(p["cy0"], -0.5), min(p["cy1"], 0.5)
    # Real cartons, not slabs: at least 0.3 deep.
    return a0, max(a1, a0 + 0.3), min(b0, b1 - 0.3), b1, max(p["ch"], 0.15)


def _door(p):
    x0, x1, y0, y1, h = _locker(p)
    b0, b1 = max(p["dy0"], -0.5), min(p["dy1"], 0.5)
    foot = min(max(p["df"], 0.0), 0.5 - x1 - DOOR)
    return b0, max(b1, b0 + 0.15), x1, foot, min(max(p["dh"], 0.3), h)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _locker(p)
    m.box(x0, x1, y0, y1, 0, h, "locker", {"*": "locker"})
    view_roles(m, start, "locker", "locker_plain")
    start = len(m.faces)
    f0, f1 = max(p["fy0"], y0), min(p["fy1"], y1)
    z0 = min(max(p["fz0"], 0.0), h - 0.2)
    z1 = min(max(p["fz1"], z0 + 0.2), h)
    m.box(x1, x1 + FLAG, f0, max(f1, f0 + 0.1), z0, z1, "flag", {"*": "flag"})
    view_roles(m, start, "flag", "flag_plain")
    start = len(m.faces)
    a0, a1, b0, b1, ch = _cartons(p)
    m.box(a0, a1, b0, b1, 0, ch, "cartons", {"*": "cartons"})
    m.box(a0 + 0.01, a1 - 0.01, b0 + 0.01, b1 - 0.01, ch, 2 * ch, "cartons",
          {"*": "cartons"})
    view_roles(m, start, "cartons", "cartons_plain")
    start = len(m.faces)
    br = min(max(p["br"], 0.05), 0.2)
    bx, by = (a0 + a1) / 2, (b0 + b1) / 2
    m.cylinder((bx, by, 2 * ch), (bx, by, 2 * ch + max(p["bh"], 0.04)), br, "basket",
               "basket", sides=10)
    view_roles(m, start, "basket", "basket_plain")
    start = len(m.faces)
    d0, d1, x, foot, dh = _door(p)
    f = [(x + DOOR + foot, d0, 0), (x + DOOR + foot, d1, 0), (x + DOOR, d1, dh),
         (x + DOOR, d0, dh)]
    back = [(q[0] - DOOR, q[1], q[2]) for q in f]
    m.quad(f, "door", "door", None, (1, 0, 0.1))
    m.quad(back, "door", "door", None, (-1, 0, -0.1))
    for i, j, n in ((1, 2, (0, 1, 0)), (0, 3, (0, -1, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], "door", "door", None, n)
    view_roles(m, start, "door", "door_plain")
    return m


FLAG_POLY = [(46, 98), (96, 68), (99, 160), (70, 180), (66, 252), (50, 252)]
CARTONS = [(6, 106), (28, 98), (48, 104), (50, 248), (40, 250), (6, 230)]
BASKET = [(18, 138), (32, 130), (48, 138), (48, 152), (26, 156), (18, 150)]
DOOR_POLY = [(66, 176), (106, 150), (114, 228), (68, 252)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    blue_ish = (b > r + 25)
    brown = (r > b + 25)
    door = _poly(canvas, DOOR_POLY) & opaque & brown
    flag = _poly(canvas, FLAG_POLY) & opaque & ~door
    basket = _poly(canvas, BASKET) & opaque & brown
    cartons = _poly(canvas, CARTONS) & opaque & ~blue_ish & ~basket & ~flag & ~door
    locker = opaque & ~door & ~flag & ~basket & ~cartons
    return {"locker": locker, "flag": flag, "cartons": cartons, "basket": basket,
            "door": door}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the flag-locker pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_flag_locker_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _locker(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h * 0.5)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 381 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.35), mask, (128, 224), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Blue steel locker with a flag hung on its door, cartons stacked beside it and a "
        "wooden door leaning on it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
