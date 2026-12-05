"""Toilet-TV junk pile (DylansJunkstacks02_36) built from real parts.

A white toilet, cistern to -Y and bowl to +Y, has a plank standing in its
bowl leaning back against the cistern and a soda bottle on the bowl rim; an
old beige TV, screen to +X, sits on the floor at the toilet's +X side with
a whisky bottle on it and a green bottle behind. Every part takes the sprite
through its own plane square to the view, masked to that part. Dimensions
are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, bottle, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_36"
CANVAS = [223, 886, 96, 125, 17, 118, 128, 256]

P = {
    # toilet: centre X and Y, bowl radius, bowl height, cistern height
    "tx": -0.1125, "ty": 0.1325, "br": 0.275, "bh": 0.55, "ch": 1.035,
    # TV: footprint and height
    "vx0": 0.1675, "vx1": 0.4475, "vy0": -0.295, "vy1": 0.2225, "vh": 0.455,
    # plank: top height, lean back toward -Y
    "ph": 1.1875, "pl": 0.2575,
}

PLANK = 0.04
PARTS = ("toilet", "tv", "plank", "bottles")


def _toilet(p):
    br = min(max(p["br"], 0.1), 0.3)
    tx, ty = min(max(p["tx"], -0.5 + br), 0.5 - br), min(max(p["ty"], -0.5 + br), 0.5 - br)
    return tx, ty, br, max(p["bh"], 0.2), max(p["ch"], p["bh"] + 0.1)


def _tv(p):
    a0, a1 = max(p["vx0"], -0.5), min(p["vx1"], 0.5)
    b0, b1 = max(p["vy0"], -0.5), min(p["vy1"], 0.5)
    return a0, max(a1, a0 + 0.15), b0, max(b1, b0 + 0.15), max(p["vh"], 0.1)


def build(p=P):
    m = Model()
    start = len(m.faces)
    tx, ty, br, bh, ch = _toilet(p)
    m.cylinder((tx, ty, 0), (tx, ty, bh * 0.6), br * 0.5, "toilet", "toilet", sides=10)
    m.cylinder((tx, ty, bh * 0.6), (tx, ty, bh), br, "toilet", "toilet", sides=12)
    m.box(tx - br * 1.1, tx + br * 1.1, ty - br - 0.12, ty - br + 0.02, bh * 0.6, ch,
          "toilet", {"*": "toilet"})
    view_roles(m, start, "toilet", "toilet_plain")
    start = len(m.faces)
    v = _tv(p)
    m.box(*v[:4], 0, v[4], "tv", {"*": "tv"})
    view_roles(m, start, "tv", "tv_plain")
    start = len(m.faces)
    ph, pl = max(p["ph"], bh + 0.1), min(max(p["pl"], 0.0), br + 0.1)
    m.cylinder((tx - 0.03, ty + 0.03, bh * 0.6), (tx - 0.03, ty + 0.03 - pl, ph), PLANK,
               "plank", "plank", sides=4)
    view_roles(m, start, "plank", "plank_plain")
    start = len(m.faces)
    bottle(m, tx - br * 0.2, ty + br * 0.6, bh, 0.045, 0.22, "bottles", "bottles")
    bottle(m, (v[0] + v[1]) / 2, (v[2] + v[3]) / 2, v[4], 0.045, 0.2, "bottles", "bottles")
    bottle(m, v[0] + 0.03, v[2] + 0.06, v[4], 0.035, 0.3, "bottles", "bottles")
    view_roles(m, start, "bottles", "bottles_plain")
    return m


TV = [(60, 197), (100, 186), (112, 196), (112, 235), (90, 250), (60, 240)]
PLANK_POLY = [(44, 188), (58, 122), (68, 124), (58, 196)]
BOTTLES = [[(28, 162), (38, 160), (44, 168), (44, 196), (28, 196)],
           [(76, 154), (86, 154), (86, 196), (76, 196)],
           [(84, 172), (96, 172), (98, 200), (84, 200)]]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    white = (mx >= 150) & (mx - mn < 35) & (b >= r - 5)
    bottles = np.zeros(opaque.shape, bool)
    for pts in BOTTLES:
        bottles |= _poly(canvas, pts)
    bottles &= opaque & ~white
    plank = _poly(canvas, PLANK_POLY) & opaque & (r > b + 20) & ~bottles
    tv = _poly(canvas, TV) & opaque & ~bottles
    toilet = opaque & ~bottles & ~plank & ~tv
    return {"toilet": toilet, "tv": tv, "plank": plank, "bottles": bottles}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the toilet-TV pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_toilet_tv_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    tx, ty, _, bh, _ = _toilet(P)
    centre = (tx, ty, bh)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 461 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 0.8), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "White toilet with a plank standing in it and bottles round it, an old TV "
        "beside it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
