"""Toilet-washer junk pile (DylansJunkstacks01_11) built from real parts.

A white toilet, its bowl to +Y and a plank stuck in it, stands at the
tile's +Y side beside a grey washing machine at the +X side carrying a
radio, a cassette deck and green rags. Every part takes the sprite through
its own plane square to the view, masked to that part. Dimensions are
world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_11"
CANVAS = [753, 159, 112, 124, 4, 119, 128, 256]

P = {
    # bowl: centre, radius, rim height
    "tx": -0.38, "ty": 0.2325, "tr": 0.2575, "th": 0.52,
    # cistern: footprint and top
    "cx0": -0.5, "cx1": -0.075, "cy0": -0.215, "cy1": 0.005, "cz": 1.05,
    # washer: footprint and height
    "wx0": -0.045, "wx1": 0.4125, "wy0": -0.39, "wy1": 0.16, "wh": 0.695,
    # clutter on the washer: footprint and height
    "rx0": -0.06, "rx1": 0.32, "ry0": -0.3025, "ry1": 0.0475, "rh": 0.305,
}

PARTS = ("toilet", "washer", "clutter", "plank")


def _box(p, k, least=0.1):
    a0, a1 = max(p[k + "x0"], -0.5), min(p[k + "x1"], 0.5)
    b0, b1 = max(p[k + "y0"], -0.5), min(p[k + "y1"], 0.5)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def _bowl(p):
    tr = min(max(p["tr"], 0.08), 0.32)
    # The bowl overhangs the tile's -X edge in the source.
    tx = min(max(p["tx"], -0.6 + tr), 0.5 - tr)
    ty = min(max(p["ty"], -0.6 + tr), 0.6 - tr)
    return tx, ty, tr, max(p["th"], 0.2)


def build(p=P):
    m = Model()
    start = len(m.faces)
    tx, ty, tr, th = _bowl(p)
    m.cylinder((tx, ty, 0), (tx, ty, th * 0.6), tr * 0.55, "toilet", "toilet", sides=10)
    m.cylinder((tx, ty, th * 0.6), (tx, ty, th), tr, "toilet", "toilet", sides=12)
    c0, c1, d0, d1 = _box(p, "c")
    m.box(c0, c1, d0, d1, th * 0.8, max(p["cz"], th + 0.1), "toilet", {"*": "toilet"})
    view_roles(m, start, "toilet", "toilet_plain")
    start = len(m.faces)
    w0, w1, v0, v1 = _box(p, "w", 0.3)
    wh = max(p["wh"], 0.3)
    m.box(w0, w1, v0, v1, 0, wh, "washer", {"*": "washer"})
    view_roles(m, start, "washer", "washer_plain")
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "r")
    a0, a1, b0, b1 = max(a0, w0), min(a1, w1), max(b0, v0), min(b1, v1)
    m.box(a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.1), wh, wh + max(p["rh"], 0.05),
          "clutter", {"*": "clutter"})
    view_roles(m, start, "clutter", "clutter_plain")
    start = len(m.faces)
    m.cylinder((tx, ty, th * 0.7), (tx - 0.05, ty + 0.12, th + 0.3), 0.035, "plank",
               "plank", sides=4)
    view_roles(m, start, "plank", "plank_plain")
    return m


PLANK = [(10, 156), (20, 150), (28, 178), (22, 184), (14, 180)]
CLUTTER = [(58, 144), (76, 132), (84, 138), (104, 146), (104, 168), (84, 180), (58, 170)]
TOILET = [(2, 166), (30, 116), (78, 124), (80, 150), (50, 172), (50, 232), (2, 232)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    plank = _poly(canvas, PLANK) & opaque & (r > b + 25)
    clutter = _poly(canvas, CLUTTER) & opaque & ~plank
    toilet = _poly(canvas, TOILET) & opaque & ~plank & ~clutter
    washer = opaque & ~plank & ~clutter & ~toilet
    return {"toilet": toilet, "washer": washer, "clutter": clutter, "plank": plank}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the toilet-washer pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_toilet_washer_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.5)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 571 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 0.85), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "White toilet with a plank in it beside a washing machine carrying a "
        "radio and rags",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
