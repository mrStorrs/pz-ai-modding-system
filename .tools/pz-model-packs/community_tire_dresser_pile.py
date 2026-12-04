"""Tyre-and-dresser junk pile (DylansJunkstacks01_52) built from real parts.

A beige chest of three drawers faces +X under a weathered wooden slab
strewn with scraps, a car tyre lying flat on the slab; a brown board stands
on edge at the chest's +X side leaning back a little, and an orange soda
bottle stands on the floor in front of the drawers. Dimensions are
world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
    tyre,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_52"
CANVAS = [687, 790, 103, 123, 3, 116, 128, 256]

P = {
    # chest footprint and height
    "x0": -0.5, "x1": 0.01, "y0": -0.1175, "y1": 0.365, "h": 0.92,
    # slab over the chest: overhang past the +X and +Y edges, thickness
    "sox": 0.025, "soy": 0.06, "st": 0.0525,
    # tyre on the slab: centre and outer radius, tread width
    "tx": -0.185, "ty": 0.01, "to": 0.2125, "tw": 0.16,
    # board: X of its foot, Y extent, height, thickness, lean back at the top
    "bx": 0.335, "by0": -0.295, "by1": 0.1425, "bh": 1.3125, "bt": 0.03, "bl": 0.1,
    # soda bottle on the floor: position, height
    "ox": 0.14, "oy": 0.21, "oh": 0.42,
}


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _chest(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.4), max(p["y0"], -0.5), min(p["y1"], 0.45),
            p["h"])


def _slab(p):
    """The slab covers the chest top, overhanging +X and +Y, inside the tile."""
    x0, x1, y0, y1, h = _chest(p)
    ox, oy = min(max(p["sox"], 0.0), 0.08), min(max(p["soy"], 0.0), 0.12)
    return x0, min(x1 + ox, 0.5), y0, min(y1 + oy, 0.5), h, h + p["st"]


def _tyre(p):
    """Tyre centre (x, y), outer radius and width, held on the slab."""
    a0, a1, b0, b1, _, z = _slab(p)
    r = min(p["to"], (a1 - a0) / 2, (b1 - b0) / 2 + 0.06)
    x = min(max(p["tx"], a0 + r), a1 - r)
    y = min(max(p["ty"], b0 + r - 0.06), b1 - r + 0.06)
    return x, y, z, r, p["tw"]


def _board(p):
    """Board foot (x, y0, y1), height, thickness and lean, clear of the chest."""
    _, x1, _, _, _ = _chest(p)
    t = min(max(p["bt"], 0.02), 0.12)
    x = min(max(p["bx"], x1 + p["sox"] + t + 0.01), 0.5)
    return x, max(p["by0"], -0.5), min(p["by1"], 0.5), p["bh"], t, max(p["bl"], 0.0)


def _bottle(p):
    _, x1, _, y1, _ = _chest(p)
    r = 0.058
    x = min(max(p["ox"], x1 + r + 0.01), 0.5 - r)
    y = min(p["oy"], 0.5 - r)
    return x, y, r, p["oh"]


def chest_faces(p):
    x0, x1, y0, y1, h = _chest(p)
    front = [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)]
    side = [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)]
    return front, side


def slab_faces(p):
    a0, a1, b0, b1, z0, z1 = _slab(p)
    top = [(a0, b1, z1), (a1, b1, z1), (a1, b0, z1), (a0, b0, z1)]
    sy = [(a0, b1, z0), (a1, b1, z0), (a1, b1, z1), (a0, b1, z1)]
    sx = [(a1, b1, z0), (a1, b0, z0), (a1, b0, z1), (a1, b1, z1)]
    return top, sy, sx


def board_face(p):
    x, y0, y1, h, _, lean = _board(p)
    return [(x, y1, 0), (x, y0, 0), (x - lean, y0, h), (x - lean, y1, h)]


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = _chest(p)
    m.box(x0, x1, y0, y1, 0, h, "chest", {"*": "beige", "+x": "front", "+y": "side"})
    a0, a1, b0, b1, z0, z1 = _slab(p)
    m.box(a0, a1, b0, b1, z0, z1, "slab",
          {"*": "wood", "+z": "slab_top", "+y": "slab_y", "+x": "slab_x"})
    tx, ty, tz, r, w = _tyre(p)
    tyre(m, (tx, ty, tz + w / 2), r, r * 0.6, w, "tyre", "rubber", sides=16)
    # Board: its +X face rectified, then its back and four edges.
    f = board_face(p)
    t = _board(p)[4]
    back = [(q[0] - t, q[1], q[2]) for q in f]
    m.quad(f, "board", "board", None, (1, 0, 0))
    m.quad(back, "board", "board_back", None, (-1, 0, 0))
    for i, j, n in ((0, 3, (0, 1, 0)), (1, 2, (0, -1, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], "board", "board_edge", None, n)
    ox, oy, r, oh = _bottle(p)
    # Soda bottle: a straight body, a short shoulder, a neck and a cap.
    m.cylinder((ox, oy, 0), (ox, oy, oh * 0.78), r, "bottle", "soda", sides=10)
    m.cylinder((ox, oy, oh * 0.78), (ox, oy, oh * 0.9), r * 0.7, "bottle", "soda", sides=10)
    m.cylinder((ox, oy, oh * 0.9), (ox, oy, oh), r * 0.38, "bottle", "cap", sides=8)
    return m


def classify(canvas):
    """1 orange, 2 beige, 3 brown, 4 dark, 5 pale grey/white."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 40) & (g > b + 30) & (mx >= 170)] = 1
    lab[op & (lab == 0) & (r > b + 25) & (mx >= 150)] = 2
    lab[op & (lab == 0) & (r > b + 15) & (mx >= 60)] = 3
    lab[op & (lab == 0) & (mx < 75)] = 4
    lab[op & (lab == 0)] = 5
    return lab


TYRE = [(30, 128), (40, 119), (55, 116), (68, 120), (72, 130), (70, 145), (58, 153),
        (40, 153), (31, 145)]
BOARD = [(72, 131), (96, 118), (98, 118), (105, 224), (97, 227), (84, 239), (72, 239)]
BOTTLE = [(53, 204), (58, 202), (63, 204), (66, 212), (66, 240), (53, 240)]
CHEST = [(7, 152), (40, 165), (72, 149), (72, 224), (40, 240), (7, 224)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    bottle_m = _poly(canvas, BOTTLE) & opaque
    board = _poly(canvas, BOARD) & opaque & ~bottle_m
    tyre_m = _poly(canvas, TYRE) & opaque & (lab == 4) & ~board
    chest = _poly(canvas, CHEST) & opaque & ~bottle_m & ~board & ~tyre_m
    slab = opaque & ~bottle_m & ~board & ~tyre_m & ~chest
    return {"chest": chest, "slab": slab, "tyre": tyre_m, "board": board, "bottle": bottle_m}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the tyre-and-dresser pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_tire_dresser_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    chest, slab, board = parts["chest"], parts["slab"], parts["board"]
    beige = median(image, values, chest & (lab == 2) & opaque)
    wood = median(image, values, slab & (lab == 3) & opaque)
    brown = median(image, values, board & opaque)
    front, side = chest_faces(p)
    top, sy, sx = slab_faces(p)
    roles = {
        "front": plane("front", front, chest, (64, 64), 0.3, flat_fill(beige)),
        "side": plane("side", side, chest, (64, 64), 0.3, flat_fill(beige)),
        "slab_top": plane("slab_top", top, slab, (64, 64), 0.2, flat_fill(wood)),
        "slab_y": plane("slab_y", sy, slab, (64, 16), 0.2, flat_fill(wood)),
        "slab_x": plane("slab_x", sx, slab, (64, 16), 0.2, flat_fill(wood)),
        "board": plane("board", board_face(p), board, (32, 128), 0.3, flat_fill(brown)),
    }
    # Hidden faces: plain swatches of the paint and wood that show.
    # The chest's side, left of its front corner, has no drawer grooves.
    xx, _ = _grid(canvas)
    images[prefix + "beige"] = swatch(canvas, chest & (lab == 2) & (xx < 36), 48, 48, 81,
                                      tolerance=14)
    images[prefix + "wood"] = swatch(canvas, slab & (lab == 3), 48, 48, 82, tolerance=24)
    images[prefix + "board_back"] = swatch(canvas, board & (lab == 3), 32, 128, 83,
                                           tolerance=20)
    roles.update({
        "beige": prefix + "beige",
        "wood": prefix + "wood",
        "board_back": prefix + "board_back",
        "board_edge": flat(images, prefix + "board_edge",
                           tuple(min(255, int(v * 1.2)) for v in brown)),
        "rubber": flat(images, prefix + "rubber",
                       median(image, values, parts["tyre"] & opaque)),
        "soda": flat(images, prefix + "soda",
                     median(image, values, parts["bottle"] & (lab == 1))),
        "cap": flat(images, prefix + "cap", (225, 225, 225)),
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Beige chest of drawers under a wooden slab with a tyre on top, a board at its "
        "side and a soda bottle",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
