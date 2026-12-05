"""Wardrobe-stool junk pile (DylansJunkstacks02_47) built from real parts.

A tall wooden wardrobe stands at the back of the tile with a basket on its
top and red, white and blue bunting hung along its +X top edge; a grey bin
heaped with a white cloth stands at the +X side and a round wooden bar
stool stands in front. Every part takes the sprite through its own plane
square to the view, masked to that part. Dimensions are world-space tile
units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_47"
CANVAS = [0, 153, 123, 223, 1, 27, 128, 256]

P = {
    # wardrobe footprint and height
    "x0": -0.51, "x1": -0.015, "y0": -0.4625, "y1": 0.47, "h": 2.03,
    # basket on the wardrobe: footprint and height
    "bx0": -0.445, "bx1": -0.05, "by0": -0.3275, "by1": 0.07, "bh": 0.1625,
    # bunting drop
    "ph": 0.16,
    # bin: footprint and height (cloth heaped on it)
    "ux0": 0.0175, "ux1": 0.4725, "uy0": -0.45, "uy1": 0.01, "uh": 0.7925,
    # stool: centre, seat height
    "sx": 0.105, "sy": 0.27, "sh": 0.66,
}

STOOL_R = 0.15
PARTS = ("wardrobe", "basket", "bunting", "bin", "stool")


def _box(p, k, least=0.1, lim=0.5):
    a0, a1 = max(p[k + "x0"], -lim), min(p[k + "x1"], lim)
    b0, b1 = max(p[k + "y0"], -lim), min(p[k + "y1"], lim)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1 = _box(p, "", 0.3)
    h = max(p["h"], 0.5)
    m.box(x0, x1, y0, y1, 0, h, "wardrobe", {"*": "wardrobe"})
    view_roles(m, start, "wardrobe", "wardrobe_plain")
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "b", 0.15)
    a0, a1, b0, b1 = max(a0, x0), min(a1, x1), max(b0, y0), min(b1, y1)
    m.box(a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.1), h, h + max(p["bh"], 0.05),
          "basket", {"*": "basket"})
    view_roles(m, start, "basket", "basket_plain")
    start = len(m.faces)
    ph = min(max(p["ph"], 0.1), 0.6)
    w = (y1 - y0) / 3
    for i in range(3):
        c = y0 + w * (i + 0.5)
        m.box(x1, x1 + 0.01, c - w * 0.4, c + w * 0.4, h - ph, h, "bunting",
              {"*": "bunting"})
    view_roles(m, start, "bunting", "bunting_plain")
    start = len(m.faces)
    c0, c1, d0, d1 = _box(p, "u", 0.2)
    uh = max(p["uh"], 0.3)
    m.box(c0, c1, d0, d1, 0, uh, "bin", {"*": "bin"})
    m.box(c0 + 0.05, c1 - 0.05, d0 + 0.05, d1 - 0.05, uh, uh + 0.12, "bin", {"*": "bin"})
    view_roles(m, start, "bin", "bin_plain")
    start = len(m.faces)
    sx = min(max(p["sx"], -0.5 + STOOL_R), 0.5 - STOOL_R)
    sy = min(max(p["sy"], -0.5 + STOOL_R), 0.5 - STOOL_R)
    sh = max(p["sh"], 0.2)
    m.cylinder((sx, sy, sh - 0.05), (sx, sy, sh), STOOL_R, "stool", "stool", sides=12)
    for dx, dy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        lx, ly = sx + dx * STOOL_R * 0.6, sy + dy * STOOL_R * 0.6
        m.cylinder((lx, ly, 0), (lx, ly, sh - 0.05), 0.018, "stool", "stool", sides=6)
    m.box(sx - STOOL_R * 0.6, sx + STOOL_R * 0.6, sy - STOOL_R * 0.6, sy + STOOL_R * 0.6,
          sh * 0.4, sh * 0.4 + 0.02, "stool", {"*": "stool"})
    view_roles(m, start, "stool", "stool_plain")
    return m


BASKET = [(28, 40), (56, 28), (82, 36), (82, 52), (56, 64), (28, 52)]
BUNTING = [(28, 56), (92, 44), (92, 64), (66, 76), (44, 102), (28, 66)]
BIN = [(56, 160), (90, 144), (124, 154), (124, 226), (96, 238), (56, 222)]
SEAT = [(40, 182), (60, 174), (82, 182), (82, 196), (60, 204), (40, 196)]
LEGS = [(40, 196), (82, 196), (82, 250), (40, 250)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    flag = (b > r + 40) | ((r > g + 80) & (r > 150)) | (mn > 170)
    basket = _poly(canvas, BASKET) & opaque
    bunting = _poly(canvas, BUNTING) & opaque & flag & ~basket
    stool = (_poly(canvas, SEAT) | (_poly(canvas, LEGS) & (mx < 70))) & opaque
    bin_ = _poly(canvas, BIN) & opaque & ~stool & ((mx - mn < 30) | (mn > 150))
    wardrobe = opaque & ~basket & ~bunting & ~stool & ~bin_
    return {"wardrobe": wardrobe, "basket": basket, "bunting": bunting, "bin": bin_,
            "stool": stool}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the wardrobe-stool pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_wardrobe_stool_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 1.0)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 651 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.3), mask, (128, 192), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Tall wardrobe with a basket and bunting on top, a grey bin heaped "
        "with cloth and a bar stool",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
