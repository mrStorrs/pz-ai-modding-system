"""Bin-armchair junk pile (DylansJunkstacks02_32) built from real parts.

A wicker armchair, back to -X and rolled arms along X, has a grey cushion
on its seat; a green wheelie bin with a hinged lid stands on the cushion,
and two planks lean against the chair's +Y arm. Every part takes the sprite
through its own plane square to the view, masked to that part. Dimensions
are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_32"
CANVAS = [249, 313, 118, 159, 7, 91, 128, 256]

P = {
    # chair footprint, seat height, arm height, back height, arm width, back depth
    "x0": -0.46, "x1": 0.35, "y0": -0.4425, "y1": 0.375, "sh": 0.4025, "ah": 0.685, "bh": 0.715,
    "aw": 0.0825, "bd": 0.15,
    # cushion thickness
    "ct": 0.0875,
    # bin: footprint and height; lid height
    "bx0": -0.3625, "bx1": 0.2425, "by0": -0.2125, "by1": 0.1625, "bh2": 0.915, "lh": 0.22,
    # planks: X of the two feet, foot Y, height, lean toward -Y
    "ga": 0.0175, "gb": 0.1075, "gy": 0.41, "gh": 1.3, "gl": 0.0025,
}

LEG = 0.06
PLANK = 0.045
PARTS = ("chair", "cushion", "bin", "planks")


def _chair(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    x1, y1 = max(x1, x0 + 0.4), max(y1, y0 + 0.4)
    sh = max(p["sh"], 0.15)
    aw = min(max(p["aw"], 0.06), 0.25)
    bd = min(max(p["bd"], 0.06), 0.3)
    return x0, x1, y0, y1, sh, max(p["ah"], sh + 0.12), max(p["bh"], sh + 0.25), aw, bd


def _cushion(p):
    x0, x1, y0, y1, sh, _, _, aw, bd = _chair(p)
    return x0 + bd, x1, y0 + aw, y1 - aw, sh, sh + min(max(p["ct"], 0.02), 0.2)


def _bin(p):
    a0, a1, b0, b1, _, z0 = _cushion(p)
    c0, c1 = max(p["bx0"], a0 - 0.05), min(p["bx1"], a1)
    d0, d1 = max(p["by0"], b0), min(p["by1"], b1)
    return c0, max(c1, c0 + 0.2), d0, max(d1, d0 + 0.2), z0, z0 + max(p["bh2"], 0.3)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, sh, ah, bh, aw, bd = _chair(p)
    for lx in (x0 + 0.02, x1 - 0.02 - LEG):
        for ly in (y0 + 0.02, y1 - 0.02 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, 0.1, "chair", {"*": "chair"})
    m.box(x0, x1, y0, y1, 0.1, sh, "chair", {"*": "chair"})
    m.box(x0, x1, y0, y0 + aw, sh, ah, "chair", {"*": "chair"})
    m.box(x0, x1, y1 - aw, y1, sh, ah, "chair", {"*": "chair"})
    m.box(x0, x0 + bd, y0 + aw, y1 - aw, sh, bh, "chair", {"*": "chair"})
    view_roles(m, start, "chair", "chair_plain")
    start = len(m.faces)
    m.box(*_cushion(p), "cushion", {"*": "cushion"})
    view_roles(m, start, "cushion", "cushion_plain")
    start = len(m.faces)
    c0, c1, d0, d1, z0, z1 = _bin(p)
    lh = min(max(p["lh"], 0.03), 0.2)
    m.box(c0 + 0.03, c1 - 0.03, d0 + 0.03, d1 - 0.03, z0, z1 - lh, "bin", {"*": "bin"})
    m.box(c0, c1, d0, d1, z1 - lh, z1, "bin", {"*": "bin"})
    m.box(c0 - 0.05, c0, d0 + 0.05, d1 - 0.05, z1 - 0.02, z1 + 0.03, "bin", {"*": "bin"})
    view_roles(m, start, "bin", "bin_plain")
    start = len(m.faces)
    gy = min(max(p["gy"], y1), 0.5 - PLANK)
    gh, gl = max(p["gh"], 0.3), min(max(p["gl"], 0.0), 0.3)
    for gx in (p["ga"], p["gb"]):
        gx = min(max(gx, -0.45), 0.45)
        m.cylinder((gx, gy, 0), (gx, gy - gl, gh), PLANK, "planks", "planks", sides=4)
    view_roles(m, start, "planks", "planks_plain")
    return m


PLANKS = [(28, 132), (49, 134), (50, 246), (30, 246)]
CUSHION = [(36, 155), (104, 160), (104, 195), (70, 212), (48, 205), (36, 175)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    green = (g > r + 15) & (g > b + 10)
    grey = (mx - mn < 25) & (mx >= 50)
    planks = _poly(canvas, PLANKS) & opaque & ~green & ~grey
    bin_ = opaque & green & ~planks
    cushion = _poly(canvas, CUSHION) & opaque & grey & ~planks
    chair = opaque & ~planks & ~bin_ & ~cushion
    return {"chair": chair, "cushion": cushion, "bin": bin_, "planks": planks}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the bin-armchair pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_bin_armchair_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1 = _chair(P)[:4]
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, 0.7)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 371 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.0), mask, (128, 160), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Green wheelie bin standing on the cushion of a wicker armchair, two planks "
        "leaning on it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
