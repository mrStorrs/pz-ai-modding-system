"""Shelf-and-bin junk pile (DylansJunkstacks01_47) built from real parts.

A tall open-fronted wooden shelf unit (open to +Y, stickers on its +X side)
with a closed base, snack boxes on its upper shelf, rubbish on the lower one
and three steel pipes stacked across its top, and a green wheelie bin in
front of it with its handle and wheels on the -X side. Dimensions are
world-space tile units fitted with source_fit.
"""

import math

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
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_47"
CANVAS = [235, 494, 114, 207, 8, 32, 128, 256]

P = {
    # shelf footprint and height, shelf heights (top faces)
    "x0": -0.5, "x1": 0.455, "y0": -0.45, "y1": 0.0, "h": 1.9725, "s1": 1.4775, "s2": 0.8075,
    # pipes on top: radius, X extent, centre Y
    "pr": 0.07, "px0": -0.3, "px1": 0.28, "py": -0.23,
    # wheelie bin: footprint, height, base inset
    "bx0": -0.395, "bx1": 0.225, "by0": 0.03, "by1": 0.445, "bh": 1.03, "bi": 0.03,
    # boxes on the upper shelf and rubbish on the lower shelf: heights
    "ih": 0.1125, "ix": -0.0625, "rh": 0.14,
}

T = 0.03      # board thickness
LID = 0.05


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _bin(p):
    """Bin body corners: top rectangle (under the lid) and inset base."""
    x0, x1, y1, bh, bi = p["bx0"], p["bx1"], p["by1"], p["bh"], p["bi"]
    # The bin stands in front of the shelf: its lid lip clears the shelf front.
    y0 = max(p["by0"], p["y1"] + 0.03)
    top = (x0, x1, y0, y1, bh - LID)
    base = (x0 + bi, x1 - bi, y0 + bi, y1 - bi, 0.03)
    return top, base


def bin_faces(p):
    """World corners of the bin's +Y, +X faces and lid top."""
    (a0, a1, b0, b1, zt), (c0, c1, d0, d1, zb) = _bin(p)
    face_y = [(c0, d1, zb), (c1, d1, zb), (a1, b1, zt), (a0, b1, zt)]
    face_x = [(c1, d1, zb), (c1, d0, zb), (a1, b0, zt), (a1, b1, zt)]
    o = 0.02
    lid = [(a0 - o, b1 + o, p["bh"]), (a1 + 0.04, b1 + o, p["bh"]),
           (a1 + 0.04, b0 - o, p["bh"]), (a0 - o, b0 - o, p["bh"])]
    return face_y, face_x, lid


def shelf_faces(p):
    """World corners of the shelf's +X side, top, inner back, inner -X side
    and closed base front."""
    x0, x1, y0, y1, h = p["x0"], p["x1"], p["y0"], p["y1"], p["h"]
    side = [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)]
    top = [(x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h)]
    back = [(x0 + T, y0 + T, 0), (x1 - T, y0 + T, 0), (x1 - T, y0 + T, h - T),
            (x0 + T, y0 + T, h - T)]
    inner = [(x0 + T, y1, 0), (x0 + T, y0, 0), (x0 + T, y0, h - T), (x0 + T, y1, h - T)]
    base = [(x0 + T, y1 - 0.02, 0), (x1 - T, y1 - 0.02, 0),
            (x1 - T, y1 - 0.02, p["s2"] - T), (x0 + T, y1 - 0.02, p["s2"] - T)]
    return side, top, back, inner, base


def _items(p):
    """Upper-shelf boxes: (x0, x1, y0, y1, height, role)."""
    y1, s, x = p["y1"] + 0.01, p["ih"], p["ix"]
    y0 = y1 - 0.22
    return [(x - 0.2, x, y0, y1 - 0.03, s * 1.3, "red"),
            (x + 0.02, x + 0.24, y0, y1, s * 0.8, "blue"),
            (x + 0.26, min(x + 0.5, p["x1"] - T), y0, y1, s * 0.9, "blue")]


def _rubbish(p):
    """Lumps of rubbish on the lower shelf: (x0, x1, y0, y1, height)."""
    y1, r = p["y1"], p["rh"]
    return [(-0.34, -0.12, y1 - 0.26, y1 - 0.02, r), (-0.14, 0.08, y1 - 0.3, y1 - 0.04, r * 0.8),
            (0.06, 0.24, y1 - 0.22, y1 - 0.01, r * 1.1), (0.22, 0.37, y1 - 0.25, y1 - 0.03,
                                                          r * 0.7)]


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = p["x0"], p["x1"], p["y0"], p["y1"], p["h"]
    # Carcass: two sides, top, back, two shelves and a closed base.
    m.box(x0, x0 + T, y0, y1, 0, h - T, "shelf",
          {"*": "board_hidden", "+x": "inner", "+y": "edge"})
    m.box(x1 - T, x1, y0, y1, 0, h - T, "shelf",
          {"*": "board_plain", "+x": "side", "+y": "edge", "-y": "board_hidden"})
    m.box(x0, x1, y0, y1, h - T, h, "shelf",
          {"*": "board_plain", "+z": "top", "+y": "edge", "+x": "side",
           "-y": "board_hidden", "-x": "board_hidden"})
    m.box(x0 + T, x1 - T, y0, y0 + T, 0, h - T, "shelf",
          {"*": "board_hidden", "+y": "back"})
    for z in (p["s1"], p["s2"]):
        m.box(x0 + T, x1 - T, y0 + T, y1, z - T, z, "shelf",
              {"*": "board_plain", "+z": "shelf_top", "+y": "edge"})
    m.box(x0 + T, x1 - T, y1 - 0.04, y1 - 0.02, 0, p["s2"] - T, "shelf",
          {"*": "board_plain", "+y": "base"})
    # Boxes on the upper shelf, rubbish on the lower one.
    for bx0, bx1, by0, by1, bh, role in _items(p):
        m.box(bx0, bx1, by0, by1, p["s1"], p["s1"] + bh, "items", {"*": role})
    for rx0, rx1, ry0, ry1, rh in _rubbish(p):
        m.box(rx0, rx1, ry0, ry1, p["s2"], p["s2"] + rh, "rubbish", {"*": "rubbish"})
    # Three pipes across the top: two side by side and one in the groove.
    r, a, b, py = p["pr"], p["px0"], p["px1"], p["py"]
    for cy, cz in ((py - r, h + r), (py + r, h + r), (py, h + r * (1 + math.sqrt(3)))):
        m.cylinder((a, cy, cz), (b, cy, cz), r, "pipes", "pipe", sides=10, cap_role="pipe_end")
    # Wheelie bin: tapered body, lid with a front lip, handle and wheels at -X.
    (a0, a1, b0, b1, zt), (c0, c1, d0, d1, zb) = _bin(p)
    face_y, face_x, lid = bin_faces(p)
    m.quad(face_y, "bin", "bin_y", None, (0, 1, 0))
    m.quad(face_x, "bin", "bin_x", None, (1, 0, 0))
    m.quad([(c0, d0, zb), (c0, d1, zb), (a0, b1, zt), (a0, b0, zt)], "bin", "bin_hidden",
           None, (-1, 0, 0))
    m.quad([(c1, d0, zb), (c0, d0, zb), (a0, b0, zt), (a1, b0, zt)], "bin", "bin_hidden",
           None, (0, -1, 0))
    m.quad([(c0, d0, zb), (c1, d0, zb), (c1, d1, zb), (c0, d1, zb)], "bin", "bin_hidden",
           None, (0, 0, -1))
    o, bh = 0.02, p["bh"]
    m.box(a0 - o, a1 + 0.04, b0 - o, b1 + o, zt, bh, "bin",
          {"*": "bin_plain", "+z": "lid"})
    m.box(a1 + 0.02, a1 + 0.04, b0 - o, b1 + o, zt - 0.07, zt, "bin", {"*": "bin_plain"})
    hz = bh - 0.06
    m.cylinder((a0 - 0.05, b0 + 0.04, hz), (a0 - 0.05, b1 - 0.04, hz), 0.016, "bin",
               "bin_plain", sides=6)
    for y in (b0 + 0.05, b1 - 0.05):
        m.box(a0 - 0.06, a0, y - 0.015, y + 0.015, hz - 0.02, hz + 0.02, "bin",
              {"*": "bin_plain"})
    wr = 0.09
    for y in (b0 + 0.03, b1 - 0.03):
        tyre(m, (a0 + 0.02, y, wr), wr, 0.03, 0.05, "bin", "wheel", sides=12,
             tilt=math.pi / 2, axis=0)
    m.cylinder((a0 + 0.02, b0 + 0.03, wr), (a0 + 0.02, b1 - 0.03, wr), 0.02, "bin", "wheel",
               sides=6)
    m.box(a0 + 0.02, c0 + 0.08, d0, d1, 0.03, wr, "bin", {"*": "bin_hidden"})
    return m


def classify(canvas):
    """1 green, 2 red, 3 blue, 4 light board, 5 grey, 6 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (g > r + 18) & (g > b + 10)] = 1
    lab[op & (lab == 0) & (r > g + 50)] = 2
    lab[op & (lab == 0) & (b > r + 30)] = 3
    lab[op & (lab == 0) & (mx >= 150)] = 4
    lab[op & (lab == 0) & (mx >= 70)] = 5
    lab[op & (lab == 0)] = 6
    del mn
    return lab


PIPES = [(50, 30), (60, 30), (103, 50), (103, 70), (88, 72), (50, 50)]
RUBBISH = [(47, 136), (78, 136), (92, 146), (92, 172), (74, 172), (47, 152)]
BIN = [(6, 137), (33, 129), (79, 151), (77, 229), (48, 241), (5, 233)]
ITEMS = [(48, 90), (54, 83), (60, 84), (68, 89), (80, 95), (91, 100), (91, 117), (87, 117),
         (60, 103), (48, 98)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    xx, yy = _grid(canvas)
    opaque = lab > 0
    binm = _poly(canvas, BIN) & opaque & ((lab != 4) | (xx < 68))
    pipes = _poly(canvas, PIPES) & (lab >= 5) & ~binm
    items = _poly(canvas, ITEMS) & opaque & ~binm
    rubbish = _poly(canvas, RUBBISH) & opaque & ~binm & (xx < 89)
    shelf = opaque & ~binm & ~pipes & ~items & ~rubbish
    return {"shelf": shelf, "pipes": pipes, "items": items, "rubbish": rubbish, "bin": binm}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the shelf-and-bin pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_shelf_bin_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    shelf = parts["shelf"]
    board = median(image, values, shelf & (lab == 4) & opaque)
    side, top, back, inner, base = shelf_faces(p)
    roles = {
        "side": plane("side", side, shelf, (48, 128), 0.3, flat_fill(board)),
        "top": plane("top", top, shelf, (64, 32), 0.2, flat_fill(board)),
        "back": plane("back", back, shelf, (64, 128), 0.15, flat_fill(board)),
        "inner": plane("inner", inner, shelf, (32, 128), 0.15, flat_fill(board)),
        "base": plane("base", base, shelf, (64, 48), 0.05, flat_fill(board)),
    }
    images[prefix + "board_plain"] = swatch(canvas, shelf & (lab == 4), 48, 48, 71,
                                            tolerance=14)
    # Hidden boards take the +X side's wood below its stickers.
    xx, yy = _grid(canvas)
    side_wood = shelf & (lab >= 4) & (xx >= 94) & (yy >= 122)
    images[prefix + "board_hidden"] = swatch(canvas, side_wood, 48, 128, 72, tolerance=14)
    green = median(image, values, parts["bin"] & (lab == 1) & opaque)
    face_y, face_x, lid = bin_faces(p)
    roles["bin_y"] = plane("bin_y", face_y, parts["bin"], (48, 64), 0.3, flat_fill(green))
    roles["bin_x"] = plane("bin_x", face_x, parts["bin"], (40, 64), 0.3, flat_fill(green))
    roles["lid"] = plane("lid", lid, parts["bin"], (48, 40), 0.2, flat_fill(green))
    images[prefix + "bin_hidden"] = weathered(images[roles["bin_y"]], 48, 64, 73)
    images[prefix + "rubbish"] = swatch(canvas, parts["rubbish"], 32, 32, 74, tolerance=60)
    # Snack packs keep their printed labels: each takes its own pixels.
    images[prefix + "red"] = swatch(canvas, parts["items"] & (xx < 62), 32, 24, 75,
                                    tolerance=90)
    images[prefix + "blue"] = swatch(canvas, parts["items"] & (xx >= 64), 32, 24, 76,
                                     tolerance=90)
    pipe = median(image, values, parts["pipes"] & (lab == 5))
    roles.update({
        "board_plain": prefix + "board_plain",
        "board_hidden": prefix + "board_hidden",
        "edge": flat(images, prefix + "edge", tuple(min(255, int(c * 1.05)) for c in board)),
        "shelf_top": flat(images, prefix + "shelf_top", tuple(int(c * 0.9) for c in board)),
        "bin_hidden": prefix + "bin_hidden",
        "bin_plain": flat(images, prefix + "bin_plain", tuple(int(c * 0.85) for c in green)),
        "wheel": flat(images, prefix + "wheel", (30, 30, 30)),
        "rubbish": prefix + "rubbish",
        "pipe": flat(images, prefix + "pipe", pipe),
        "pipe_end": flat(images, prefix + "pipe_end", (40, 40, 44)),
        "red": prefix + "red",
        "blue": prefix + "blue",
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Open wooden shelf unit with snack boxes, rubbish and pipes on top, "
        "and a green wheelie bin in front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
