"""Laundry-cart junk pile (DylansJunkstacks02_40) built from real parts.

A grey tubular steel cart frame holds an open yellow canvas bag; in the bag
stand a pale board leaning to +X, an orange road cone and two timber posts
sticking up out of its +X end. Every part takes the sprite through its own
plane square to the view, masked to that part. Dimensions are world-space
tile units fitted with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    make_plane,
    swatch,
    traffic_cone,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks02_40"
CANVAS = [762, 668, 97, 138, 26, 104, 128, 256]

P = {
    # frame footprint and height
    "x0": -0.51, "x1": 0.4025, "y0": -0.48, "y1": 0.1125, "h": 0.73,
    # board: X extent, Y, top height at its -X and +X ends
    "bx0": -0.3425, "bx1": 0.055, "by": -0.22, "ba": 1.07, "bb": 0.89,
    # cone: centre and height
    "cx": -0.1275, "cy": -0.08, "ch": 0.6825,
    # posts: foot X, Y; tops (X, Y, Z) of the two
    "fx": 0.085, "fy": -0.075,
    "ax": 0.395, "ay": -0.4, "az": 1.355, "bx": 0.345, "by2": -0.275, "bz": 1.485,
}

TUBE = 0.022
WALL = 0.015
POST = 0.035
PARTS = ("frame", "bag", "board", "cone", "posts")


def _frame(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.3), max(p["h"], 0.4)


def _inside(p, x, y, pad=0.05):
    x0, x1, y0, y1, _ = _frame(p)
    return min(max(x, x0 + pad), x1 - pad), min(max(y, y0 + pad), y1 - pad)


def _board(p):
    x0, x1, y0, y1, h = _frame(p)
    a0, a1 = max(p["bx0"], x0 + 0.03), min(p["bx1"], x1 - 0.03)
    a1 = max(a1, a0 + 0.1)
    _, by = _inside(p, 0, p["by"])
    za, zb = max(p["ba"], h * 0.5), max(p["bb"], h * 0.5)
    return [(a0, by, 0.12), (a1, by, 0.12), (a1, by, zb), (a0, by, za)]


def _posts(p):
    fx, fy = _inside(p, p["fx"], p["fy"])
    tops = []
    for x, y, z in ((p["ax"], p["ay"], p["az"]), (p["bx"], p["by2"], p["bz"])):
        tops.append((min(max(x, -0.47), 0.47), min(max(y, -0.47), 0.47), max(z, 0.5)))
    return [((fx, fy, 0.12), t) for t in tops]


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _frame(p)
    t = TUBE
    for cx in (x0, x1 - t):
        for cy in (y0, y1 - t):
            m.box(cx, cx + t, cy, cy + t, 0.03, h, "frame", {"*": "frame"})
    for z in (0.06, h - t):
        m.box(x0, x1, y0, y0 + t, z, z + t, "frame", {"*": "frame"})
        m.box(x0, x1, y1 - t, y1, z, z + t, "frame", {"*": "frame"})
        m.box(x0, x0 + t, y0, y1, z, z + t, "frame", {"*": "frame"})
        m.box(x1 - t, x1, y0, y1, z, z + t, "frame", {"*": "frame"})
    view_roles(m, start, "frame", "frame_plain")
    start = len(m.faces)
    a0, a1, b0, b1 = x0 + t, x1 - t, y0 + t, y1 - t
    top = h - 0.01
    m.box(a0, a1, b1 - WALL, b1, 0.1, top, "bag", {"*": "bag"})
    m.box(a0, a1, b0, b0 + WALL, 0.1, top, "bag", {"*": "bag"})
    m.box(a1 - WALL, a1, b0 + WALL, b1 - WALL, 0.1, top, "bag", {"*": "bag"})
    m.box(a0, a0 + WALL, b0 + WALL, b1 - WALL, 0.1, top, "bag", {"*": "bag"})
    m.box(a0 + WALL, a1 - WALL, b0 + WALL, b1 - WALL, 0.1, 0.12, "bag", {"*": "bag"})
    view_roles(m, start, "bag", "bag_plain")
    start = len(m.faces)
    f = _board(p)
    back = [(q[0], q[1] - 0.02, q[2]) for q in f]
    m.quad(f, "board", "board", None, (0, 1, 0))
    m.quad(back, "board", "board", None, (0, -1, 0))
    m.quad([f[1], f[2], back[2], back[1]], "board", "board", None, (1, 0, 0))
    m.quad([f[0], f[3], back[3], back[0]], "board", "board", None, (-1, 0, 0))
    m.quad([f[2], f[3], back[3], back[2]], "board", "board", None, (0, 0, 1))
    view_roles(m, start, "board", "board_plain")
    start = len(m.faces)
    cx, cy = _inside(p, p["cx"], p["cy"], 0.1)
    traffic_cone(m, cx, cy, 0.12, max(p["ch"], 0.3), 0.09, 0.08, 0.035, "cone", "cone",
                 "cone")
    view_roles(m, start, "cone", "cone_plain")
    start = len(m.faces)
    for foot, tip in _posts(p):
        m.cylinder(foot, tip, POST * math.sqrt(2), "posts", "posts", sides=4)
    view_roles(m, start, "posts", "posts_plain")
    return m


def classify(canvas):
    """1 yellow canvas, 2 orange, 3 brown timber, 4 pale board, 5 grey steel."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 50) & (r > b + 80)] = 2
    lab[op & (lab == 0) & (r > b + 20) & (r > g + 15) & (mx < 150)] = 3
    lab[op & (lab == 0) & (g > b + 12) & (r > b + 12)] = 1
    lab[op & (lab == 0) & (mx >= 150) & (mx - mn < 40)] = 4
    lab[op & (lab == 0)] = 5
    return lab


BOARD = [(57, 122), (64, 124), (90, 149), (88, 168), (60, 170), (52, 150), (52, 133)]
POSTS = [(94, 108), (104, 104), (122, 116), (121, 124), (90, 178), (79, 176), (80, 150)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    posts = _poly(canvas, POSTS) & opaque & (lab == 3)
    cone = opaque & (lab == 2)
    board = _poly(canvas, BOARD) & opaque & (lab == 4) & ~cone
    bag = opaque & (lab == 1) & ~posts & ~board
    frame = opaque & ~posts & ~cone & ~board & ~bag
    return {"frame": frame, "bag": bag, "board": board, "cone": cone, "posts": posts}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the laundry-cart pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    p = P
    prefix = "salvage_laundry_cart_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _frame(p)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h * 0.8)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 231 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 0.9), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Steel laundry cart with a canvas bag holding a board, a road cone and two "
        "timber posts",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
