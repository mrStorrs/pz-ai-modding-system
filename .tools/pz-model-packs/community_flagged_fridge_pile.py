"""Flagged-fridge junk pile (DylansJunkstacks01_42) built from real parts.

A white fridge with its door to +X carries a stars-and-stripes flag hung in
shallow folds over the door, a red stop sign propped against its +Y side and,
on its top, a standing green wine bottle, a squat brown whiskey bottle and a
white bottle lying with its neck raised. Dimensions are world-space tile
units fitted with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    bottle,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_42"
CANVAS = [901, 735, 95, 180, 6, 62, 128, 256]

P = {
    # fridge footprint and height
    "x0": -0.505, "x1": 0.0325, "y0": -0.4475, "y1": 0.3925, "h": 1.5225,
    # flag on the door: Y extent and bottom/top heights
    "fy0": -0.44, "fy1": 0.2975, "fz0": 0.425, "fz1": 1.44,
    # stop sign leaning on the +Y side: centre X, centre height, radius and
    # how far its foot stands out from the side
    "sx": -0.2, "sz": 0.19, "sr": 0.1925, "sl": 0.0775,
    # green bottle and whiskey bottle positions on the top
    "gx": -0.3975, "gy": 0.25, "wx": -0.275, "wy": 0.22,
    # lying bottle: neck-end X, Y, length along X and neck rise
    "lx": -0.4575, "ly": -0.19, "ll": 0.315, "lr": 0.0,
}

FLAG_T = 0.012
PLINTH = 0.08
FOLDS = 4


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _fridge(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.45), max(p["y0"], -0.5),
            min(p["y1"], 0.45), p["h"])


def _flag(p):
    """Flag extent, held on the door face."""
    x0, x1, y0, y1, h = _fridge(p)
    fy0, fy1 = max(p["fy0"], y0), min(p["fy1"], y1)
    fz0, fz1 = max(p["fz0"], 0.05), min(p["fz1"], h - 0.02)
    return x1, fy0, fy1, fz0, fz1


def _on_top(p, x, y, r):
    """Hold an item's centre on the fridge top, r from every edge."""
    x0, x1, y0, y1, _ = _fridge(p)
    return min(max(x, x0 + r), x1 - r), min(max(y, y0 + r), y1 - r)


def fridge_faces(p):
    """World corners of the fridge door (+X), side (+Y) and top."""
    x0, x1, y0, y1, h = _fridge(p)
    z = PLINTH
    door = [(x1, y1, z), (x1, y0, z), (x1, y0, h), (x1, y1, h)]
    side = [(x0, y1, z), (x1, y1, z), (x1, y1, h), (x0, y1, h)]
    top = [(x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h)]
    return door, side, top


def flag_face(p):
    x, y0, y1, z0, z1 = _flag(p)
    x += FLAG_T
    return [(x, y1, z0), (x, y0, z0), (x, y0, z1), (x, y1, z1)]


def sign_frame(p):
    """The sign's square frame in its plane, just off the +Y side."""
    _, x1, _, y1, _ = _fridge(p)
    r = p["sr"]
    cx = min(p["sx"], x1 - r)
    cz = max(p["sz"], r)
    yt = y1 + 0.02
    yb = min(yt + max(p["sl"], 0.0), 0.5)
    return [(cx - r, yb, cz - r), (cx + r, yb, cz - r), (cx + r, yt, cz + r),
            (cx - r, yt, cz + r)]


def _octagon(frame):
    (a, yb, b), (c, _, _), (_, yt, d), _ = frame
    pts = []
    for u, v in ((0.29, 0), (0.71, 0), (1, 0.29), (1, 0.71), (0.71, 1), (0.29, 1), (0, 0.71),
                 (0, 0.29)):
        pts.append((a + (c - a) * u, yb + (yt - yb) * v, b + (d - b) * v))
    return pts


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = _fridge(p)
    bz = PLINTH
    m.box(x0, x1, y0, y1, bz, h, "fridge",
          {"*": "enamel", "+x": "door", "+y": "side", "+z": "top"})
    # Recessed dark plinth.
    m.box(x0 + 0.015, x1 - 0.015, y0 + 0.015, y1 - 0.015, 0, bz, "fridge", {"*": "base"})
    # Flag in shallow vertical folds, proud of the door.
    fx, fy0, fy1, fz0, fz1 = _flag(p)
    ys = [fy1 - (fy1 - fy0) * k / FOLDS for k in range(FOLDS + 1)]
    xs = [fx + FLAG_T + (0.008 if k % 2 else -0.004) for k in range(FOLDS + 1)]
    for k in range(FOLDS):
        a, b = (xs[k], ys[k]), (xs[k + 1], ys[k + 1])
        m.quad([(a[0], a[1], fz0), (b[0], b[1], fz0), (b[0], b[1], fz1), (a[0], a[1], fz1)],
               "flag", "flag", None, (1, 0, 0))
        m.quad([(a[0] - 0.004, a[1], fz0), (b[0] - 0.004, b[1], fz0),
                (b[0] - 0.004, b[1], fz1), (a[0] - 0.004, a[1], fz1)],
               "flag", "flag_back", None, (-1, 0, 0))
    # Stop sign: an octagon plate with a metal back and rim.
    front = _octagon(sign_frame(p))
    back = [(q[0], q[1] - 0.01, q[2] + 0.002) for q in front]
    m.quad(front, "sign", "sign", None, (0, 1, 0))
    m.quad(back, "sign", "metal", None, (0, -1, 0))
    for i in range(8):
        j = (i + 1) % 8
        mid = [(front[i][k] + front[j][k]) / 2 for k in range(3)]
        c = [sum(q[k] for q in front) / 8 for k in range(3)]
        m.quad([front[i], front[j], back[j], back[i]], "sign", "metal", None,
               (mid[0] - c[0], 0, mid[2] - c[2]))
    # Bottles on the top.
    gx, gy = _on_top(p, p["gx"], p["gy"], 0.04)
    bottle(m, gx, gy, h, 0.034, 0.34, "items", "green", sides=8)
    wx, wy = _on_top(p, p["wx"], p["wy"], 0.06)
    m.box(wx - 0.05, wx + 0.05, wy - 0.035, wy + 0.035, h, h + 0.17, "items",
          {"*": "whiskey", "+y": "label"})
    m.cylinder((wx, wy, h + 0.17), (wx, wy, h + 0.24), 0.014, "items", "cork", sides=6)
    lx, ly = _on_top(p, p["lx"], p["ly"], 0.04)
    ll = min(p["ll"], x1 - 0.02 - lx)
    r = 0.035
    # Its base toward +X, the neck toward -X resting raised on the shoulder.
    lr = max(p["lr"], 0.0)
    base = (lx + ll, ly, h + r)
    body = (lx + ll * 0.3, ly, h + r + lr * 0.7)
    neck = (lx, ly, h + r + lr)
    m.cylinder(base, body, r, "items", "white_bottle", sides=8)
    m.cylinder(body, neck, r * 0.4, "items", "cork", sides=6)
    return m


def classify(canvas):
    """1 red, 2 blue, 3 green, 4 brown, 5 white/pale, 6 grey, 7 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 60) & (r > b + 40)] = 1
    lab[op & (lab == 0) & (b > r + 30)] = 2
    lab[op & (lab == 0) & (g > r + 10) & (g >= b)] = 3
    lab[op & (lab == 0) & (r > b + 40) & (mx < 200)] = 4
    lab[op & (lab == 0) & (mx >= 175)] = 5
    lab[op & (lab == 0) & (mx >= 80)] = 6
    lab[op & (lab == 0)] = 7
    return lab


FLAG = [(46, 118), (70, 114), (95, 95), (95, 178), (86, 184), (47, 198)]
SIGN = [(9, 209), (15, 199), (27, 201), (36, 216), (35, 232), (28, 238), (17, 236), (8, 222)]
ITEMS = [
    [(18, 61), (23, 61), (25, 82), (24, 99), (17, 99), (17, 80)],
    [(24, 84), (29, 78), (35, 84), (39, 96), (37, 107), (26, 107), (24, 96)],
    [(43, 71), (48, 70), (66, 85), (68, 93), (62, 97), (56, 93), (44, 78)],
]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    items = np.zeros(lab.shape, bool)
    for pts in ITEMS:
        items |= _poly(canvas, pts)
    items &= opaque
    sign = _poly(canvas, SIGN) & opaque & ~items
    flag = _poly(canvas, FLAG) & opaque & ~sign
    fridge = opaque & ~items & ~sign & ~flag
    return {"fridge": fridge, "flag": flag, "sign": sign, "items": items}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the flagged-fridge pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_flagged_fridge_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    fridge = parts["fridge"]
    white = median(image, values, fridge & (lab == 5) & opaque)
    door, side, top = fridge_faces(p)
    roles = {
        "door": plane("door", door, fridge, (64, 128), 0.3, flat_fill(white)),
        "side": plane("side", side, fridge, (64, 128), 0.3, flat_fill(white)),
        "top": plane("top", top, fridge, (48, 64), 0.2, flat_fill(white)),
        "flag": plane("flag", flag_face(p), parts["flag"], (64, 96), 0.3,
                      flat_fill(median(image, values, parts["flag"] & (lab == 1)))),
        "sign": plane("sign", sign_frame(p), parts["sign"], (48, 48), 0.3,
                      flat_fill(median(image, values, parts["sign"] & (lab == 1)))),
    }
    # Hidden enamel and the flag's reverse are plain swatches of what shows.
    images[prefix + "enamel"] = swatch(canvas, fridge & (lab == 5), 48, 96, 71, tolerance=16)
    images[prefix + "flag_back"] = swatch(canvas, parts["flag"] & (lab == 1), 32, 48, 72,
                                          tolerance=20)
    items = parts["items"]
    xx, _ = _grid(canvas)
    green = median(image, values, items & (lab == 3))
    brown = median(image, values, items & (lab == 4))
    roles.update({
        "enamel": prefix + "enamel",
        "flag_back": prefix + "flag_back",
        "base": flat(images, prefix + "base", (52, 50, 48)),
        "metal": flat(images, prefix + "metal", (150, 150, 152)),
        "green": flat(images, prefix + "green", green),
        "whiskey": flat(images, prefix + "whiskey", brown),
        "label": flat(images, prefix + "label",
                      median(image, values, items & (lab == 5) & (xx < 40))),
        "cork": flat(images, prefix + "cork", (150, 110, 70)),
        "white_bottle": flat(images, prefix + "white_bottle",
                             median(image, values, items & (lab == 5) & (xx > 40))),
    })
    return (
        assemble(build(), roles, planes, prefix),
        "White fridge with a flag hung over its door, a stop sign at its side and "
        "bottles on top",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
