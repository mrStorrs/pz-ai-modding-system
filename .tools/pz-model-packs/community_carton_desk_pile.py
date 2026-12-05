"""Carton-desk junk pile (DylansJunkstacks02_20) built from real parts.

A dark-legged desk with a green apron carries a pine tray and a big
carton on it, with papers spilling out at the tray's +X end; a small
cabinet with an orange top, an orange box on it, stands in front of the
desk on its +Y side. Every part takes the sprite through its own plane
square to the view, masked to that part. Dimensions are world-space tile
units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_20"
CANVAS = [116, 378, 112, 197, 4, 49, 128, 256]

P = {
    # desk footprint, height, apron depth
    "x0": -0.52, "x1": 0.4725, "y0": -0.315, "y1": 0.345, "h": 1.2325, "ad": 0.44,
    # carton on the tray: footprint and height
    "kx0": -0.425, "kx1": 0.245, "ky0": -0.4, "ky1": 0.23, "kh": 0.7125,
    # cabinet in front: footprint, height; orange box on it: height
    "cx0": -0.4025, "cx1": 0.2625, "cy0": 0.17, "cy1": 0.485, "ch": 0.8, "bh": 0.195,
}

TRAY = 0.06
LEG = 0.05
SLAB = 0.04
PARTS = ("desk", "carton", "cabinet", "box")


def _desk(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    h = max(p["h"], 0.4)
    return x0, max(x1, x0 + 0.4), y0, max(y1, y0 + 0.4), h, min(max(p["ad"], 0.05), h - 0.2)


def _carton(p):
    x0, x1, y0, y1, h, _ = _desk(p)
    a0, a1 = max(p["kx0"], x0), min(p["kx1"], x1)
    b0, b1 = max(p["ky0"], y0), min(p["ky1"], y1)
    return a0, max(a1, a0 + 0.2), b0, max(b1, b0 + 0.2), h, h + max(p["kh"], 0.2)


def _cabinet(p):
    a0, a1 = max(p["cx0"], -0.5), min(p["cx1"], 0.5)
    b0, b1 = max(p["cy0"], -0.5), min(p["cy1"], 0.5)
    return a0, max(a1, a0 + 0.2), b0, max(b1, b0 + 0.15), max(p["ch"], 0.2)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h, ad = _desk(p)
    m.box(x0, x1, y0, y1, h - TRAY, h, "desk", {"*": "desk"})
    m.box(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, h - TRAY - ad, h - TRAY, "desk",
          {"*": "desk"})
    for lx in (x0 + 0.04, x1 - 0.04 - LEG):
        for ly in (y0 + 0.04, y1 - 0.04 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, h - TRAY - ad, "desk", {"*": "desk"})
    view_roles(m, start, "desk", "desk_plain")
    start = len(m.faces)
    m.box(*_carton(p), "carton", {"*": "carton"})
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    a0, a1, b0, b1, ch = _cabinet(p)
    m.box(a0, a1, b0, b1, ch - SLAB, ch, "cabinet", {"*": "cabinet"})
    m.box(a0 + 0.03, a1 - 0.03, b0 + 0.02, b1 - 0.02, 0.05, ch - SLAB, "cabinet",
          {"*": "cabinet"})
    for lx in (a0 + 0.02, a1 - 0.02 - LEG):
        for ly in (b0 + 0.02, b1 - 0.02 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, 0.05, "cabinet", {"*": "cabinet"})
    view_roles(m, start, "cabinet", "cabinet_plain")
    start = len(m.faces)
    w = min(0.22, (a1 - a0) * 0.6)
    m.box(a0 + 0.03, a0 + 0.03 + w, b0 + 0.03, min(b0 + 0.03 + w, b1), ch,
          ch + max(p["bh"], 0.05), "box", {"*": "box"})
    view_roles(m, start, "box", "box_plain")
    return m


CARTON = [(20, 68), (58, 48), (100, 68), (100, 120), (62, 140), (20, 120)]
CABINET = [(4, 158), (20, 150), (70, 172), (68, 205), (52, 246), (18, 230), (4, 180)]
BOX = [(10, 150), (24, 142), (36, 150), (36, 166), (24, 172), (10, 166)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    orange = (r > g + 40) & (r > b + 70)
    box = _poly(canvas, BOX) & opaque & orange
    carton = _poly(canvas, CARTON) & opaque
    cabinet = _poly(canvas, CABINET) & opaque & ~box & ~carton
    desk = opaque & ~box & ~carton & ~cabinet
    return {"desk": desk, "carton": carton, "cabinet": cabinet, "box": box}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the carton-desk pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_carton_desk_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h, _ = _desk(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 411 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.2), mask, (128, 192), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Big carton on a tray across a green-aproned desk, a small orange-topped cabinet "
        "with a box in front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
