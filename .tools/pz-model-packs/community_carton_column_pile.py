"""Carton-column junk pile (DylansJunkstacks01_38) built from real parts.

Three cardboard cartons stacked into a column, a fourth, crushed and taped,
on top; two dark timber boards lean against the column's +Y face, a small
black picture frame leans at their foot, and a green bottle and a scrap of
paper lie on the floor beside them. Every part takes the sprite through its
own plane square to the view, masked to that part. Dimensions are
world-space tile units fitted with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_38"
CANVAS = [465, 510, 111, 185, 11, 62, 128, 256]

P = {
    # column footprint and course height
    "x0": -0.225, "x1": 0.4275, "y0": -0.455, "y1": 0.06, "ch": 0.4275,
    # top carton: footprint and height
    "tx0": -0.1125, "tx1": 0.415, "ty0": -0.42, "ty1": 0.15, "th": 0.57,
    # boards: X extent, how far the foot stands out, height (wide one, narrow one)
    "ax0": -0.04, "ax1": 0.325, "af": 0.0425, "ah": 1.565,
    "bx0": -0.135, "bx1": 0.0475, "bf": 0.145, "bh": 1.0,
    # picture frame: X extent, foot Y, height
    "fx0": -0.03, "fx1": 0.27, "fy": 0.355, "fh": 0.1775,
    # bottle on the floor: centre; paper: centre
    "ux": -0.3275, "uy": 0.1425, "px": -0.335, "py": 0.37,
}

COURSES = 3
BOARD = 0.035
PARTS = ("cartons", "boards", "frame", "debris")


def _column(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.2), y0, max(y1, y0 + 0.2), max(p["ch"], 0.15)


def _top(p):
    x0, x1, y0, y1, ch = _column(p)
    a0, a1 = max(p["tx0"], x0 - 0.05), min(p["tx1"], x1 + 0.05)
    b0, b1 = max(p["ty0"], y0 - 0.05), min(p["ty1"], y1 + 0.05)
    z = ch * COURSES
    return a0, max(a1, a0 + 0.15), b0, max(b1, b0 + 0.15), z, z + max(p["th"], 0.15)


def _slab(m, a0, a1, y, foot, h, part, role, t=BOARD):
    """A board leaning back against the plane Y = y, foot `foot` out from it."""
    f = [(a0, y + t + foot, 0), (a1, y + t + foot, 0), (a1, y + t, h), (a0, y + t, h)]
    back = [(q[0], q[1] - t, q[2]) for q in f]
    m.quad(f, part, role, None, (0, 1, 0.3))
    m.quad(back, part, role, None, (0, -1, -0.3))
    for i, j, n in ((1, 2, (1, 0, 0)), (0, 3, (-1, 0, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], part, role, None, n)


def _boards(p):
    x0, x1, y0, y1, ch = _column(p)
    out = []
    for k in ("a", "b"):
        a0, a1 = max(p[k + "x0"], -0.5), min(p[k + "x1"], 0.5)
        h = min(max(p[k + "h"], 0.3), ch * COURSES + 0.3)
        foot = min(max(p[k + "f"], 0.02), 0.5 - y1 - BOARD)
        out.append((a0, max(a1, a0 + 0.06), y1, foot, h))
    # The narrow board leans on the wide one where they overlap.
    a = out[0]
    b = out[1]
    if b[1] > a[0] and b[0] < a[1]:
        out[1] = (b[0], b[1], y1 + BOARD, max(b[3] - BOARD, 0.02), b[4])
    return out


def _frame(p):
    a0, a1 = max(p["fx0"], -0.5), min(p["fx1"], 0.5)
    fy = min(max(p["fy"], -0.4), 0.47)
    h = min(max(p["fh"], 0.1), 0.4)
    return a0, max(a1, a0 + 0.1), fy, h


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, ch = _column(p)
    for k in range(COURSES):
        m.box(x0, x1, y0, y1, k * ch, (k + 1) * ch - 0.006, "cartons", {"*": "cartons"})
    m.box(*_top(p), "cartons", {"*": "cartons"})
    view_roles(m, start, "cartons", "cartons_plain")
    start = len(m.faces)
    for a0, a1, y, foot, h in _boards(p):
        _slab(m, a0, a1, y, foot, h, "boards", "boards")
    view_roles(m, start, "boards", "boards_plain")
    start = len(m.faces)
    a0, a1, fy, h = _frame(p)
    lean = 0.08
    _slab(m, a0, a1, fy - lean - 0.02, lean, h, "frame", "frame", 0.02)
    view_roles(m, start, "frame", "frame_plain")
    start = len(m.faces)
    ux = min(max(p["ux"], -0.4), 0.4)
    uy = min(max(p["uy"], -0.4), 0.4)
    m.cylinder((ux - 0.1, uy + 0.05, 0.04), (ux + 0.08, uy - 0.04, 0.04), 0.04, "debris",
               "debris", sides=8)
    px = min(max(p["px"], -0.42), 0.42)
    py = min(max(p["py"], -0.42), 0.42)
    m.box(px - 0.08, px + 0.08, py - 0.07, py + 0.07, 0, 0.01, "debris", {"*": "debris"})
    view_roles(m, start, "debris", "debris_plain")
    return m


BOARDS = [(40, 144), (52, 128), (56, 128), (80, 138), (80, 244), (60, 244), (36, 232)]
FRAME = [(42, 214), (50, 214), (64, 226), (64, 247), (56, 247), (40, 236)]
DEBRIS = [(10, 220), (24, 210), (40, 200), (42, 236), (10, 232)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    opaque = a >= 160
    card = (r > b + 40) & (g > b + 25) & (r < g + 60)
    debris = _poly(canvas, DEBRIS) & opaque
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    frame = _poly(canvas, FRAME) & opaque & ~debris & ~card & (mx - mn < 30)
    boards = _poly(canvas, BOARDS) & opaque & ~debris & ~frame & ~card
    cartons = opaque & ~debris & ~frame & ~boards
    return {"cartons": cartons, "boards": boards, "frame": frame, "debris": debris}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the carton-column pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    p = P
    prefix = "salvage_carton_column_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, ch = _column(p)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, ch * 2)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 251 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 1.2), mask, (128, 192), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Column of stacked cartons with timber boards and a picture frame leaning on it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
