"""Signed-dresser junk pile (DylansJunkstacks01_41) built from real parts.

A white chest of drawers, drawers and knobs to +Y, carries a grey CRT
television with a cracked screen to +Y; a tall red-edged sign of cut-out
orange letters stands on end at its front corner, face to +X, and a framed
landscape painting leans against its drawers. Every part takes the sprite
through its own plane square to the view, masked to that part. Dimensions
are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    make_plane,
    swatch,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_41"
CANVAS = [796, 777, 100, 159, 22, 93, 128, 256]

P = {
    # dresser footprint and height
    "x0": -0.4025, "x1": 0.4325, "y0": -0.39, "y1": 0.155, "h": 0.935,
    # television: footprint and height
    "vx0": -0.42, "vx1": 0.275, "vy0": -0.255, "vy1": 0.09, "vh": 0.5075,
    # sign: X of its face, Y extent, height
    "sx": 0.44, "sy0": 0.14, "sy1": 0.445, "sh": 1.225,
    # painting: X extent, how far its foot stands out, height
    "px0": -0.38, "px1": 0.29, "pf": 0.1275, "ph": 0.4025,
}

PANEL = 0.03
PARTS = ("dresser", "tv", "sign", "painting")


def _dresser(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.5), max(p["y0"], -0.5), min(p["y1"], 0.5),
            max(p["h"], 0.2))


def _tv(p):
    x0, x1, y0, y1, h = _dresser(p)
    a0, a1 = max(p["vx0"], x0), min(p["vx1"], x1)
    b0, b1 = max(p["vy0"], y0), min(p["vy1"], y1)
    return a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.1), h, h + max(p["vh"], 0.1)


def _sign(p):
    """Sign board (x0, x1, y0, y1, height): face to +X, in front of the
    dresser's +X face where the two share Y."""
    x0, x1, y0, y1, h = _dresser(p)
    b0, b1 = max(p["sy0"], -0.5), min(p["sy1"], 0.5)
    b1 = max(b1, b0 + 0.1)
    sx = min(p["sx"], 0.5)
    if b0 < y1:
        sx = max(sx, x1 + PANEL)
    return sx - PANEL, sx, b0, b1, max(p["sh"], 0.2)


def _painting(p):
    """Painting (x0, x1, foot y, top y, height) leaning on the drawers."""
    x0, x1, y0, y1, h = _dresser(p)
    a0, a1 = max(p["px0"], x0), min(p["px1"], x1)
    ph = min(max(p["ph"], 0.2), h)
    foot = min(y1 + PANEL + max(p["pf"], 0.02), 0.5)
    return a0, max(a1, a0 + 0.1), foot, y1 + PANEL, ph


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _dresser(p)
    m.box(x0, x1, y0, y1, 0.03, h, "dresser", {"*": "dresser"})
    m.box(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, 0, 0.03, "dresser", {"*": "dresser"})
    view_roles(m, start, "dresser", "dresser_plain")
    start = len(m.faces)
    m.box(*_tv(p), "tv", {"*": "tv"})
    view_roles(m, start, "tv", "tv_plain")
    start = len(m.faces)
    m.box(*_sign(p)[:4], 0, _sign(p)[4], "sign", {"*": "sign"})
    view_roles(m, start, "sign", "sign_plain")
    start = len(m.faces)
    a0, a1, foot, top, ph = _painting(p)
    f = [(a0, foot, 0), (a1, foot, 0), (a1, top, ph), (a0, top, ph)]
    back = [(q[0], q[1] - PANEL, q[2]) for q in f]
    m.quad(f, "painting", "painting", None, (0, 1, 0.3))
    m.quad(back, "painting", "painting", None, (0, -1, -0.3))
    for i, j, n in ((1, 2, (1, 0, 0)), (0, 3, (-1, 0, 0)), (2, 3, (0, 0, 1))):
        m.quad([f[i], f[j], back[j], back[i]], "painting", "painting", None, n)
    view_roles(m, start, "painting", "painting_plain")
    return m


def classify(canvas):
    """1 orange/red, 2 white, 3 grey, 4 dark, 5 green/blue/brown picture."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 50) & (r > b + 60)] = 1
    lab[op & (lab == 0) & ((g > r + 10) | (b > r + 30) | (r > b + 30))] = 5
    lab[op & (lab == 0) & (mx >= 180) & (mx - mn < 40)] = 2
    lab[op & (lab == 0) & (mx >= 70)] = 3
    lab[op & (lab == 0)] = 4
    return lab


SIGN = [(64, 148), (72, 143), (80, 146), (89, 152), (89, 240), (78, 251), (66, 251),
        (62, 232), (63, 160)]
PAINT = [(22, 183), (28, 184), (63, 203), (63, 247), (58, 250), (22, 223)]
TV = [(30, 98), (47, 93), (99, 107), (99, 152), (86, 160), (62, 153), (30, 141)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    sign = _poly(canvas, SIGN) & opaque & ((lab == 1) | (lab == 2) | (lab == 5))
    painting = _poly(canvas, PAINT) & opaque & ~sign
    tv = _poly(canvas, TV) & opaque & ((lab == 3) | (lab == 4)) & ~sign
    dresser = opaque & ~sign & ~painting & ~tv
    return {"dresser": dresser, "tv": tv, "sign": sign, "painting": painting}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the signed-dresser pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    p = P
    prefix = "salvage_signed_dresser_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _dresser(p)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h * 0.8)
    tones = {"dresser": 2, "tv": 3, "sign": 1, "painting": 5}
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask & (lab == tones[part]), 32, 32, 181 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.75, 0.8), mask, (128, 128), 0.02,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "White chest of drawers with a CRT television on top, a letter sign and a "
        "painting leaning on it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
