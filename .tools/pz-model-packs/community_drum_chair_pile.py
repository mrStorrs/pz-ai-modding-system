"""Drum-chair junk pile (DylansJunkstacks02_0) built from real parts.

A grey steel drum carries a square board laid across its top; a folding
metal chair lies on the board with its seat flat at the +Y side, its back
standing up behind it and its tube legs reaching out to -Y, and a carton,
plates and a cloth are heaped beside it. Every part takes the sprite
through its own plane square to the view, masked to that part. Dimensions
are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_0"
CANVAS = [578, 673, 107, 165, 4, 78, 128, 256]

P = {
    # drum: centre, radius, height
    "dx": 0.02, "dy": 0.05, "dr": 0.3525, "dh": 0.895,
    # board: half size, thickness
    "bs": 0.425, "bt": 0.0975,
    # chair seat: X extent, Y extent; back height; leg reach toward -Y, leg rise
    "sx0": -0.4, "sx1": 0.135, "sy0": -0.03, "sy1": 0.49, "ch": 0.405, "lr": 0.33, "lz": 0.3375,
    # carton: X extent, Y extent, height
    "kx0": 0.1325, "kx1": 0.3475, "ky0": -0.225, "ky1": -0.015, "kh": 0.17,
}

SEAT = 0.03
TUBE = 0.02
PARTS = ("drum", "board", "chair", "items")


def _drum(p):
    r = min(max(p["dr"], 0.15), 0.48)
    return (min(max(p["dx"], -0.5 + r), 0.5 - r), min(max(p["dy"], -0.5 + r), 0.5 - r), r,
            max(p["dh"], 0.3))


def _board(p):
    x, y, _, h = _drum(p)
    s = min(max(p["bs"], 0.2), 0.5)
    return (max(x - s, -0.5), min(x + s, 0.5), max(y - s, -0.5), min(y + s, 0.5), h,
            h + min(max(p["bt"], 0.02), 0.12))


def build(p=P):
    m = Model()
    start = len(m.faces)
    x, y, r, h = _drum(p)
    m.cylinder((x, y, 0), (x, y, h), r, "drum", "drum", sides=14)
    for z in (h * 0.33, h * 0.66):
        m.cylinder((x, y, z - 0.015), (x, y, z + 0.015), r + 0.012, "drum", "drum", sides=14)
    view_roles(m, start, "drum", "drum_plain")
    start = len(m.faces)
    b = _board(p)
    m.box(*b, "board", {"*": "board"})
    view_roles(m, start, "board", "board_plain")
    top = b[5]
    start = len(m.faces)
    a0, a1 = max(p["sx0"], b[0]), min(p["sx1"], b[1])
    a1 = max(a1, a0 + 0.15)
    c0, c1 = max(p["sy0"], b[2]), min(p["sy1"], b[3])
    c1 = max(c1, c0 + 0.15)
    m.box(a0, a1, c0, c1, top, top + SEAT, "chair", {"*": "chair"})
    ch = max(p["ch"], 0.1)
    m.box(a0, a1, c0 - SEAT, c0, top, top + ch, "chair", {"*": "chair"})
    lr, lz = min(max(p["lr"], 0.05), 0.6), min(max(p["lz"], 0.02), ch)
    for lx in (a0 + 0.03, a1 - 0.03):
        m.cylinder((lx, c0, top + lz), (lx, max(c0 - lr, -0.5), top + lz + 0.12), TUBE,
                   "chair", "chair", sides=6)
        m.cylinder((lx, c0, top + ch), (lx, max(c0 - lr * 0.6, -0.5), top + ch + 0.08),
                   TUBE, "chair", "chair", sides=6)
    view_roles(m, start, "chair", "chair_plain")
    start = len(m.faces)
    k0, k1 = max(p["kx0"], b[0]), min(p["kx1"], b[1])
    l0, l1 = max(p["ky0"], b[2]), min(p["ky1"], b[3])
    m.box(k0, max(k1, k0 + 0.08), l0, max(l1, l0 + 0.08), top, top + max(p["kh"], 0.04),
          "items", {"*": "items"})
    # Plates stacked near the board's -Y edge and a cloth by the seat.
    m.cylinder((b[1] - 0.12, b[2] + 0.14, top), (b[1] - 0.12, b[2] + 0.14, top + 0.05), 0.1,
               "items", "items", sides=10)
    m.box(a1 + 0.02, a1 + 0.22, c1 - 0.15, c1, top, top + 0.03, "items", {"*": "items"})
    view_roles(m, start, "items", "items_plain")
    return m


CHAIR = [(4, 152), (40, 128), (40, 98), (72, 84), (96, 104), (72, 122), (70, 150),
         (46, 170), (14, 166)]
ITEMS = [(52, 136), (68, 130), (84, 134), (108, 128), (108, 150), (80, 160), (72, 170),
         (22, 172), (22, 158), (40, 154)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    wood = (r > b + 35) & (r > g + 5)
    grey = (mx - mn < 35)
    yy = np.arange(canvas.shape[0])[:, None]
    chair = _poly(canvas, CHAIR) & opaque & grey & ~wood
    items = _poly(canvas, ITEMS) & opaque & ~chair & ~(wood & (mx < 150))
    drum = opaque & grey & (yy >= 172) & ~chair & ~items
    board = opaque & ~chair & ~items & ~drum
    return {"drum": drum, "board": board, "chair": chair, "items": items}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the drum-chair pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_drum_chair_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x, y, _, h = _drum(P)
    centre = (x, y, h)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 401 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.0), mask, (128, 160), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Steel drum with a board across its top, a folding chair lying on it and a "
        "carton and plates beside the chair",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
