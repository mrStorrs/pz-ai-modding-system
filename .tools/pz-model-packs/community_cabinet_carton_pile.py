"""Cabinet-carton junk pile (DylansJunkstacks02_1) built from real parts.

A dark green-grey cupboard with a pale overhanging top, its door to +Y,
carries a dark box at its -X end and a big carton at its +X end; a green
rolled rug stands on end against its -X side. Every part takes the sprite
through its own plane square to the view, masked to that part. Dimensions
are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_1"
CANVAS = [576, 840, 104, 137, 18, 100, 128, 256]

P = {
    # cupboard footprint and height
    "x0": -0.395, "x1": 0.3775, "y0": -0.38, "y1": 0.12, "h": 0.9575, "lh": 0.24,
    # dark box on top: footprint and height
    "bx0": -0.375, "bx1": -0.0825, "by0": -0.1125, "by1": 0.16, "bh": 0.375,
    # carton on top: footprint and height
    "kx0": -0.0825, "kx1": 0.3575, "ky0": -0.355, "ky1": 0.0825, "kh": 0.4425,
    # rug: centre, radius, height
    "ux": -0.17, "uy": 0.19, "ur": 0.1175, "uh": 0.7775,
}

TOP = 0.04
FOOT = 0.06
LIP = 0.05
PARTS = ("cupboard", "box", "carton", "rug")


def _cup(p):
    x0, x1 = max(p["x0"], -0.45), min(p["x1"], 0.45)
    y0, y1 = max(p["y0"], -0.45), min(p["y1"], 0.45)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.3), max(p["h"], 0.3)


def _on(p, k, h):
    x0, x1, y0, y1, _ = _cup(p)
    a0, a1 = max(p[k + "x0"], x0 - LIP), min(p[k + "x1"], x1 + LIP)
    b0, b1 = max(p[k + "y0"], y0 - LIP), min(p[k + "y1"], y1 + LIP)
    return a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.1), h, h + max(p[k + "h"], 0.05)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _cup(p)
    lh = min(max(p["lh"], 0.0), h * 0.4)
    m.box(x0, x1, y0, y1, lh, h - TOP, "cupboard", {"*": "cupboard"})
    for lx in (x0, x1 - FOOT):
        for ly in (y0, y1 - FOOT):
            m.box(lx, lx + FOOT, ly, ly + FOOT, 0, lh, "cupboard", {"*": "cupboard"})
    m.box(x0 - LIP, x1 + LIP, y0 - LIP, y1 + LIP, h - TOP, h, "cupboard",
          {"*": "cupboard"})
    view_roles(m, start, "cupboard", "cupboard_plain")
    start = len(m.faces)
    m.box(*_on(p, "b", h), "box", {"*": "box"})
    view_roles(m, start, "box", "box_plain")
    start = len(m.faces)
    m.box(*_on(p, "k", h), "carton", {"*": "carton"})
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    ur = min(max(p["ur"], 0.04), 0.15)
    ux = min(max(p["ux"], -0.5 + ur), 0.5 - ur)
    uy = min(max(p["uy"], -0.5 + ur), 0.5 - ur)
    m.cylinder((ux, uy, 0), (ux, uy, max(p["uh"], 0.2)), ur, "rug", "rug", sides=10)
    view_roles(m, start, "rug", "rug_plain")
    return m


CARTON = [(52, 112), (78, 100), (110, 112), (110, 150), (82, 166), (52, 152)]
BOX = [(30, 112), (46, 104), (56, 108), (56, 150), (44, 150), (30, 140)]
RUG = [(24, 160), (50, 160), (50, 240), (24, 240)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    carton = _poly(canvas, CARTON) & opaque & (r > b + 25)
    box = _poly(canvas, BOX) & opaque & ~carton
    rug = _poly(canvas, RUG) & opaque
    cupboard = opaque & ~carton & ~box & ~rug
    return {"cupboard": cupboard, "box": box, "carton": carton, "rug": rug}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the cabinet-carton pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_cabinet_carton_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.6)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 561 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 0.9), mask, (128, 136), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Dark cupboard carrying a dark box and a carton, a rolled rug standing "
        "at its side",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
