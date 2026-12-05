"""Bin-chair junk pile (DylansJunkstacks01_17) built from real parts.

A green wheelie bin with a carton on its lid stands at the tile's -X side;
a blue plastic school chair, back to -X, stands in front of it at the +X
side with a small road cone under its seat. Every part takes the sprite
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
    traffic_cone,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_17"
CANVAS = [0, 806, 107, 132, 0, 119, 128, 256]

P = {
    # bin: footprint and height
    "bx0": -0.4175, "bx1": 0.135, "by0": -0.1825, "by1": 0.42, "bh": 0.89,
    # carton on the bin: footprint and height
    "kx0": -0.41, "kx1": -0.0975, "ky0": -0.0325, "ky1": 0.3075, "kh": 0.275,
    # chair: footprint, seat height, back height
    "cx0": 0.08, "cx1": 0.45, "cy0": -0.155, "cy1": 0.3125, "sh": 0.375, "ch": 0.465,
    # cone: height
    "oh": 0.285,
}

LEG = 0.018
PARTS = ("bin", "carton", "chair", "cone")


def _box(p, k, least=0.15):
    a0, a1 = max(p[k + "x0"], -0.5), min(p[k + "x1"], 0.5)
    b0, b1 = max(p[k + "y0"], -0.5), min(p[k + "y1"], 0.5)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def build(p=P):
    m = Model()
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "b", 0.3)
    bh = max(p["bh"], 0.3)
    m.box(a0 + 0.03, a1 - 0.03, b0 + 0.03, b1 - 0.03, 0.04, bh - 0.06, "bin", {"*": "bin"})
    m.box(a0, a1, b0, b1, bh - 0.06, bh, "bin", {"*": "bin"})
    for wy in (b0 + 0.06, b1 - 0.06):
        m.cylinder((a0 + 0.02, wy - 0.03, 0.06), (a0 + 0.02, wy + 0.03, 0.06), 0.06, "bin",
                   "bin", sides=8)
    view_roles(m, start, "bin", "bin_plain")
    start = len(m.faces)
    k0, k1, l0, l1 = _box(p, "k", 0.12)
    k0, k1, l0, l1 = max(k0, a0), min(k1, a1), max(l0, b0), min(l1, b1)
    m.box(k0, max(k1, k0 + 0.12), l0, max(l1, l0 + 0.12), bh, bh + max(p["kh"], 0.08),
          "carton", {"*": "carton"})
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    c0, c1, d0, d1 = _box(p, "c")
    sh, ch = max(p["sh"], 0.15), max(p["ch"], 0.1)
    for lx in (c0 + 0.03, c1 - 0.03):
        for ly in (d0 + 0.03, d1 - 0.03):
            m.cylinder((lx, ly, 0), (lx, ly, sh - 0.03), LEG, "chair", "chair", sides=6)
    m.box(c0, c1, d0, d1, sh - 0.03, sh, "chair", {"*": "chair"})
    m.box(c0, c0 + 0.03, d0, d1, sh, sh + ch, "chair", {"*": "chair"})
    view_roles(m, start, "chair", "chair_plain")
    start = len(m.faces)
    traffic_cone(m, (c0 + c1) / 2, (d0 + d1) / 2, 0, max(p["oh"], 0.1), 0.09, 0.06, 0.015,
                 "cone", "cone", "cone", sides=10)
    view_roles(m, start, "cone", "cone_plain")
    return m


CARTON = [(18, 128), (38, 118), (58, 124), (60, 150), (38, 160), (18, 152)]
CHAIR = [(50, 170), (64, 160), (72, 168), (76, 190), (100, 200), (100, 240), (70, 244),
         (52, 224)]
CONE = [(54, 214), (64, 210), (72, 220), (66, 232), (54, 232)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    blue = (b > r + 30) & (b > g + 10)
    orange = (r > g + 40) & (r > b + 40)
    pale = np.minimum(np.minimum(r, g), b) >= 150
    cone = _poly(canvas, CONE) & opaque & (orange | pale)
    carton = _poly(canvas, CARTON) & opaque & (r > b + 30)
    chair = _poly(canvas, CHAIR) & opaque & ~cone & (blue | (g < 60) & (r < 60))
    bin_ = opaque & ~cone & ~carton & ~chair
    return {"bin": bin_, "carton": carton, "chair": chair, "cone": cone}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the bin-chair pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_bin_chair_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.6)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 531 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 0.85), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Green wheelie bin with a carton on it, a blue plastic chair in front with a "
        "cone under it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
