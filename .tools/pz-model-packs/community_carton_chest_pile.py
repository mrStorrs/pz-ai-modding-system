"""Carton-chest junk pile (DylansJunkstacks01_1) built from real parts.

A big carton fills the tile; a dark metal chest with two cans on its lid
stands on the back of it, a stack of small orange boxes sits at its +Y
front corner and a green board-game box stands beside them. Every part
takes the sprite through its own plane square to the view, masked to that
part. Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_1"
CANVAS = [860, 357, 111, 153, 7, 99, 128, 256]

P = {
    # carton footprint and height
    "x0": -0.4475, "x1": 0.4125, "y0": -0.42, "y1": 0.435, "h": 0.7875,
    # chest on the carton: footprint and height
    "cx0": -0.465, "cx1": 0.2775, "cy0": -0.415, "cy1": 0.0325, "ch": 0.435,
    # orange boxes: corner and size
    "bx": -0.3775, "by": 0.1575, "bs": 0.155,
    # game box: footprint and height
    "gx0": -0.1725, "gx1": 0.18, "gy0": 0.02, "gy1": 0.3, "gh": 0.155,
}

PARTS = ("carton", "chest", "boxes", "game")


def _box(p, k, least=0.1, lim=0.5):
    a0, a1 = max(p[k + "x0"], -lim), min(p[k + "x1"], lim)
    b0, b1 = max(p[k + "y0"], -lim), min(p[k + "y1"], lim)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1 = _box(p, "", 0.4)
    h = max(p["h"], 0.3)
    m.box(x0, x1, y0, y1, 0, h, "carton", {"*": "carton"})
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    c0, c1, d0, d1 = _box(p, "c", 0.2)
    ch = h + max(p["ch"], 0.1)
    m.box(c0, c1, d0, d1, h, ch, "chest", {"*": "chest"})
    for cx in (c0 + (c1 - c0) * 0.3, c0 + (c1 - c0) * 0.7):
        m.cylinder((cx, d0 + 0.05, ch + 0.05), (cx, d1 - 0.05, ch + 0.05), 0.05, "chest",
                   "chest", sides=8)
    view_roles(m, start, "chest", "chest_plain")
    start = len(m.faces)
    bs = min(max(p["bs"], 0.06), 0.25)
    bx = min(max(p["bx"], x0), x1 - 2 * bs)
    by = min(max(p["by"], y0), y1 - bs)
    m.box(bx, bx + bs, by, by + bs, h, h + bs, "boxes", {"*": "boxes"})
    m.box(bx + bs, bx + 2 * bs, by, by + bs, h, h + bs, "boxes", {"*": "boxes"})
    m.box(bx + bs * 0.5, bx + bs * 1.5, by, by + bs, h + bs, h + 2 * bs, "boxes",
          {"*": "boxes"})
    view_roles(m, start, "boxes", "boxes_plain")
    start = len(m.faces)
    g0, g1, e0, e1 = _box(p, "g")
    m.box(g0, g1, e0, e1, h, h + max(p["gh"], 0.03), "game", {"*": "game"})
    view_roles(m, start, "game", "game_plain")
    return m


CHEST = [(32, 112), (56, 100), (108, 118), (108, 160), (80, 172), (32, 150)]
BOXES = [(20, 146), (36, 132), (48, 140), (48, 166), (36, 170), (20, 160)]
GAME = [(39, 160), (52, 142), (72, 150), (72, 168), (56, 178), (39, 170)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    orange = (r > g + 20) & (r > b + 60) & (g > 90)
    game = _poly(canvas, GAME) & opaque & ~orange
    boxes = _poly(canvas, BOXES) & opaque & orange & ~game
    chest = _poly(canvas, CHEST) & opaque & ~game & ~boxes & ~((r > b + 30) & (r > 150))
    carton = opaque & ~chest & ~boxes & ~game
    return {"carton": carton, "chest": chest, "boxes": boxes, "game": game}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the carton-chest pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_carton_chest_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.6)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 621 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 0.9), mask, (128, 136), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Big carton carrying a metal chest with cans, small orange boxes and a "
        "board-game box",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
