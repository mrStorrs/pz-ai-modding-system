"""Fridge-and-cage junk pile (DylansJunkstacks02_21) built from real parts.

A white fridge with its door to +Y (a vent grille along the base and papers
on its top), a wire roll cage on castors standing against its +X side with a
grey sheet and a red cloth thrown over the cage top, and a blue plastic shell
chair on thin legs in front of the door, facing +X. Dimensions are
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
)
from source_fit import source_canvas

NAME = "DylansJunkstacks02_21"
CANVAS = [725, 429, 101, 192, 23, 61, 128, 256]

P = {
    # fridge footprint and height
    "x0": -0.5, "x1": 0.255, "y0": -0.5, "y1": 0.1175, "h": 1.635,
    # cage depth past the fridge, back and front (Y) edges, height, base height
    "cd": 0.2, "cy0": -0.465, "cy1": 0.1875, "ch": 1.685, "cz": 0.045,
    # grey sheet: where it starts on the fridge top (X) and its front edge (Y)
    "sx0": -0.085, "sy1": 0.0175,
    # chair: seat centre, seat height, seat width, back height above the seat
    "cx": 0.255, "cy": 0.34, "sz": 0.36, "sw": 0.3, "bh": 0.56,
}

ROD = 0.012
ROWS = 26
COLS = 9


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _cage(p):
    """Cage extent (x0, x1, y0, y1, z0, z1), held inside the tile."""
    x0 = p["x1"] + 0.01
    return (x0, min(x0 + p["cd"], 0.5), max(p["cy0"], -0.5), min(p["cy1"], 0.5), p["cz"],
            p["ch"])


def _chair(p):
    """Chair (cx, cy, seat height, width, back height): it stands clear in
    front of the fridge door, inside the tile, and beside the cage wherever
    it reaches back past the cage front."""
    a = p["sw"] / 2
    cy = min(max(p["cy"], p["y1"] + a + 0.03), 0.5 - a)
    c = _cage(p)
    cx = p["cx"]
    if cy - a < c[3]:
        cx = min(cx, c[0] - a - 0.02)
    return cx, cy, p["sz"], p["sw"], p["bh"]


def fridge_faces(p):
    """World corners of the fridge door face (+Y) and top."""
    x0, x1, y0, y1, h = p["x0"], p["x1"], p["y0"], p["y1"], p["h"]
    door = [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)]
    top = [(x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h)]
    return door, top


def sheet_corners(p):
    """The grey sheet: from the fridge top at sx0 over the cage top, sloping
    if the two heights differ."""
    c = _cage(p)
    y0, y1 = c[2] + 0.02, p["sy1"]
    za, zb = p["h"] + 0.01, max(p["h"], c[5]) + 0.02
    return [(p["sx0"], y1, za), (c[1], y1, zb), (c[1], y0, zb), (p["sx0"], y0, za)]


def _rod(m, a, b, role="rod"):
    """A thin square rod along one axis between two points."""
    lo = [min(a[i], b[i]) - ROD / 2 for i in range(3)]
    hi = [max(a[i], b[i]) + ROD / 2 for i in range(3)]
    m.box(lo[0], hi[0], lo[1], hi[1], lo[2], hi[2], "cage", {"*": role})


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = p["x0"], p["x1"], p["y0"], p["y1"], p["h"]
    # Fridge: one body, door face and top rectified; vent grille is painted.
    m.box(x0, x1, y0, y1, 0, h, "fridge",
          {"*": "fridge_plain", "+y": "door", "+z": "fridge_top", "+x": "fridge_side"})
    # Roll cage: grids on its +X, +Y and -Y sides, a base frame on castors.
    c0, c1, d0, d1, z0, z1 = _cage(p)
    for k in range(ROWS + 1):
        z = z0 + (z1 - z0) * k / ROWS
        _rod(m, (c1, d0, z), (c1, d1, z))
        _rod(m, (c0, d1, z), (c1, d1, z))
        _rod(m, (c0, d0, z), (c1, d0, z))
    for k in range(COLS + 1):
        y = d0 + (d1 - d0) * k / COLS
        _rod(m, (c1, y, z0), (c1, y, z1))
    for x in (c0, (c0 + c1) / 2, c1):
        for y in (d0, d1):
            _rod(m, (x, y, z0), (x, y, z1))
    m.box(c0, c1, d0, d1, z0 - 0.03, z0, "cage", {"*": "rod"})
    for x in (c0 + 0.04, c1 - 0.04):
        for y in (d0 + 0.05, d1 - 0.05):
            m.cylinder((x - 0.015, y, 0.035), (x + 0.015, y, 0.035), 0.035, "cage", "castor",
                       sides=8)
    # Grey sheet over the cage top and a red cloth over its front.
    s = sheet_corners(p)
    m.quad(s, "cover", "sheet", None, (0, 0, 1))
    m.quad([(q[0], q[1], q[2] - 0.015) for q in s], "cover", "sheet_under", None, (0, 0, -1))
    # Its front hem hangs 5 cm.
    hem = [(q[0], q[1], q[2] - 0.05) for q in s[:2]]
    m.quad([hem[0], hem[1], s[1], s[0]], "cover", "sheet_under", None, (0, 1, 0))
    # The cloth lies over the sheet and hangs down the cage's +Y face.
    rx0, rx1, rz = x1 - 0.06, c1 - 0.04, s[1][2]
    m.box(rx0, rx1, d1 - 0.14, d1 + 0.012, rz, rz + 0.012, "cover", {"*": "red"})
    m.box(rx0, rx1, d1 + 0.004, d1 + 0.016, rz - 0.16, rz, "cover", {"*": "red"})
    # Shell chair facing +X: four legs, seat, backrest with a hand hole.
    cx, cy, sz, w, bh = _chair(p)
    a, t = w / 2, 0.03
    for lx in (cx - a + 0.04, cx + a - 0.04):
        for ly in (cy - a + 0.04, cy + a - 0.04):
            ox, oy = (0.02 if lx > cx else -0.02), (0.02 if ly > cy else -0.02)
            m.cylinder((lx + ox, ly + oy, 0), (lx, ly, sz - t), 0.01, "chair", "legs",
                       sides=5)
    m.box(cx - a, cx + a, cy - a, cy + a, sz - t, sz, "chair", {"*": "shell"})
    bx0, bx1 = cx - a, cx - a + t
    zb0, zb1 = sz, sz + bh
    hole = (cy - 0.07, cy + 0.07, zb0 + bh * 0.25, zb0 + bh * 0.5)
    for ya, yb, za, zb in ((cy - a, cy + a, zb0, hole[2]), (cy - a, cy + a, hole[3], zb1),
                           (cy - a, hole[0], hole[2], hole[3]),
                           (hole[1], cy + a, hole[2], hole[3])):
        m.box(bx0, bx1, ya, yb, za, zb, "chair", {"*": "shell"})
    return m


def classify(canvas):
    """1 blue, 2 red, 3 brown card, 4 white/pale, 5 grey, 6 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (b > r + 40) & (b > g + 15)] = 1
    lab[op & (lab == 0) & (r > g + 70)] = 2
    lab[op & (lab == 0) & (r > b + 30)] = 3
    lab[op & (lab == 0) & (mx >= 175)] = 4
    lab[op & (lab == 0) & (mx >= 85)] = 5
    lab[op & (lab == 0)] = 6
    return lab


CHAIR = [(37, 165), (50, 162), (60, 172), (62, 192), (86, 202), (88, 216), (70, 226),
         (56, 236), (38, 240), (36, 205)]
COVER = [(60, 92), (78, 80), (100, 82), (121, 86), (121, 100), (95, 104), (90, 112),
         (70, 118), (62, 112)]
CAGE = [(64, 108), (72, 100), (121, 88), (122, 232), (70, 253), (58, 252), (62, 200)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    chair = _poly(canvas, CHAIR) & opaque & ((lab == 1) | (lab == 6))
    cover = _poly(canvas, COVER) & opaque & (lab != 4) & ~chair
    cover |= (lab == 2)
    # Only the dark rods are cage: the grey between them is the fridge side.
    cage = _poly(canvas, CAGE) & (lab == 6) & ~chair & ~cover
    fridge = opaque & ~chair & ~cover & ~cage
    return {"fridge": fridge, "cage": cage, "cover": cover, "chair": chair}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the fridge-and-cage pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_fridge_cage_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    fridge = parts["fridge"]
    white = median(image, values, fridge & (lab == 4) & opaque)
    door, top = fridge_faces(p)
    roles = {
        "door": plane("door", door, fridge, (64, 128), 0.3, flat_fill(white)),
        "fridge_top": plane("fridge_top", top, fridge | parts["cover"], (64, 64), 0.2,
                            flat_fill(white)),
        "sheet": plane("sheet", sheet_corners(p), parts["cover"], (48, 48), 0.2,
                       flat_fill(median(image, values, parts["cover"] & (lab == 5)))),
    }
    # Hidden enamel: the door's plain white without its handle and grille.
    images[prefix + "fridge_plain"] = swatch(canvas, fridge & (lab == 4), 48, 96, 51,
                                             tolerance=16)
    # The side behind the cage shows as shadowed enamel between the rods.
    gaps = _poly(canvas, CAGE) & (lab == 5) & fridge
    roles.update({
        "fridge_plain": prefix + "fridge_plain",
        "fridge_side": flat(images, prefix + "fridge_side", median(image, values, gaps)),
        "rod": flat(images, prefix + "rod", median(image, values, parts["cage"] & (lab == 6))),
        "castor": flat(images, prefix + "castor", (30, 30, 32)),
        "sheet_under": flat(images, prefix + "sheet_under", (96, 96, 96)),
        "red": flat(images, prefix + "red", median(image, values, (lab == 2) & opaque)),
        "shell": prefix + "shell",
        "legs": flat(images, prefix + "legs", (50, 36, 30)),
    })
    images[prefix + "shell"] = swatch(canvas, parts["chair"] & (lab == 1), 32, 32, 52,
                                      tolerance=14)
    return (
        assemble(build(), roles, planes, prefix),
        "White fridge with a wire roll cage on castors at its side under a grey sheet "
        "and a red cloth, and a blue shell chair in front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
