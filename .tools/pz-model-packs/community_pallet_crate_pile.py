"""Pallet-crate junk pile (DylansJunkstacks02_9) built from real parts.

A wooden pallet carries an open pine crate on short feet; a grey plastic
bin stands in the crate, rising above it, with a carton and an orange soda
bottle on its lid. Every part takes the sprite through its own plane square
to the view, masked to that part. Dimensions are world-space tile units
fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, bottle, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_9"
CANVAS = [255, 0, 125, 160, 3, 92, 128, 256]

P = {
    # pallet footprint and height
    "x0": -0.475, "x1": 0.495, "y0": -0.3525, "y1": 0.4125, "h": 0.15,
    # crate footprint and height above the pallet
    "cx0": -0.4425, "cx1": 0.35, "cy0": -0.205, "cy1": 0.405, "ch": 0.7,
    # bin in the crate: footprint and height above the pallet
    "bx0": -0.35, "bx1": 0.2, "by0": -0.3, "by1": 0.195, "bh": 1.0075,
    # carton on the bin: footprint and height
    "kx0": -0.1925, "kx1": 0.1175, "ky0": -0.25, "ky1": 0.19, "kh": 0.2325,
}

FOOT = 0.08
WALL = 0.05
PARTS = ("pallet", "crate", "bin", "carton", "bottle")


def _box(p, k, least=0.15):
    a0, a1 = max(p[k + "x0"], -0.5), min(p[k + "x1"], 0.5)
    b0, b1 = max(p[k + "y0"], -0.5), min(p[k + "y1"], 0.5)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1 = _box(p, "", 0.4)
    ph = max(p["h"], 0.05)
    m.box(x0, x1, y0, y1, ph - 0.03, ph, "pallet", {"*": "pallet"})
    for by in (y0, (y0 + y1) / 2 - 0.04, y1 - 0.08):
        m.box(x0, x1, by, by + 0.08, 0, ph - 0.03, "pallet", {"*": "pallet"})
    view_roles(m, start, "pallet", "pallet_plain")
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "c", 0.3)
    ch = max(p["ch"], 0.2)
    for lx in (a0, a1 - FOOT):
        for ly in (b0, b1 - FOOT):
            m.box(lx, lx + FOOT, ly, ly + FOOT, ph, ph + 0.1, "crate", {"*": "crate"})
    z0, z1 = ph + 0.1, ph + ch
    m.box(a0, a1, b0, b1, z0, z0 + 0.04, "crate", {"*": "crate"})
    m.box(a0, a1, b0, b0 + WALL, z0, z1, "crate", {"*": "crate"})
    m.box(a0, a1, b1 - WALL, b1, z0, z1, "crate", {"*": "crate"})
    m.box(a0, a0 + WALL, b0 + WALL, b1 - WALL, z0, z1, "crate", {"*": "crate"})
    m.box(a1 - WALL, a1, b0 + WALL, b1 - WALL, z0, z1, "crate", {"*": "crate"})
    view_roles(m, start, "crate", "crate_plain")
    start = len(m.faces)
    c0, c1, d0, d1 = _box(p, "b", 0.2)
    c0, c1 = max(c0, a0 + WALL), min(c1, a1 - WALL)
    d0, d1 = max(d0, b0 + WALL), min(d1, b1 - WALL)
    top = ph + max(p["bh"], ch)
    m.box(c0, c1, d0, d1, z0 + 0.04, top, "bin", {"*": "bin"})
    view_roles(m, start, "bin", "bin_plain")
    start = len(m.faces)
    k0, k1, l0, l1 = _box(p, "k", 0.12)
    k0, k1 = max(k0, c0), min(k1, c1)
    l0, l1 = max(l0, d0), min(l1, d1)
    m.box(k0, max(k1, k0 + 0.12), l0, max(l1, l0 + 0.12), top, top + max(p["kh"], 0.08),
          "carton", {"*": "carton"})
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    bottle(m, c0 + 0.07, d1 - 0.07, top, 0.05, 0.3, "bottle", "bottle")
    view_roles(m, start, "bottle", "bottle_plain")
    return m


BOTTLE = [(32, 94), (46, 94), (48, 126), (32, 128)]
CARTON = [(40, 108), (68, 98), (82, 110), (82, 136), (58, 146), (40, 136)]
BIN = [(18, 124), (40, 118), (88, 136), (88, 172), (58, 186), (18, 170)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    yy = np.arange(canvas.shape[0])[:, None]
    grey = mx - mn < 30
    orange = (r > g + 50) & (r > b + 90)
    bottle_ = _poly(canvas, BOTTLE) & opaque & (orange | (mx >= 200))
    carton = _poly(canvas, CARTON) & opaque & ~bottle_ & (r > b + 30)
    bin_ = _poly(canvas, BIN) & opaque & ~bottle_ & ~carton & (grey | (mx < 40))
    xx = np.arange(canvas.shape[1])[None, :]
    # Below the crate's bottom edges, which meet at its front foot (60, 228).
    pallet = opaque & (yy > 228 - 0.48 * np.abs(xx - 60)) & ~bin_
    crate = opaque & ~bottle_ & ~carton & ~bin_ & ~pallet
    return {"pallet": pallet, "crate": crate, "bin": bin_, "carton": carton,
            "bottle": bottle_}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the pallet-crate pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_pallet_crate_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.6)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 501 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.0), mask, (128, 160), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Pine crate on a pallet holding a grey bin, a carton and a soda bottle on the "
        "bin's lid",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
