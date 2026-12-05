"""Toolbox-crate junk pile (DylansJunkstacks01_23) built from real parts.

A low slatted timber crate with a white dust sheet over its top carries a
blue paint tin and a red toolbox at its +Y end and a big carton at its -Y
end, with a pink book and a brown box standing on the carton. Every part
takes the sprite through its own plane square to the view, masked to that
part. Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_23"
CANVAS = [0, 312, 124, 136, 2, 118, 128, 256]

P = {
    # crate footprint and height
    "x0": -0.51, "x1": 0.43, "y0": -0.51, "y1": 0.45, "h": 0.3675,
    # carton: footprint and height
    "kx0": -0.285, "kx1": 0.42, "ky0": -0.385, "ky1": 0.0, "kh": 0.505,
    # toolbox: footprint and height
    "tx0": -0.26, "tx1": 0.275, "ty0": 0.08, "ty1": 0.325, "th": 0.215,
    # tin: centre, radius, height
    "ux": -0.3825, "uy": 0.2025, "ur": 0.12, "uh": 0.345,
    # books on the carton: height
    "gh": 0.2825,
}

SHEET = 0.02
PARTS = ("crate", "carton", "toolbox", "tin", "books")


def _crate(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.4), y0, max(y1, y0 + 0.4), max(p["h"], 0.15)


def _on(p, k, least=0.1):
    x0, x1, y0, y1, h = _crate(p)
    a0, a1 = max(p[k + "x0"], x0), min(p[k + "x1"], x1)
    b0, b1 = max(p[k + "y0"], y0), min(p[k + "y1"], y1)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least), h + SHEET, \
        h + SHEET + max(p[k + "h"], 0.05)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _crate(p)
    m.box(x0, x1, y0, y1, 0, h, "crate", {"*": "crate"})
    m.box(x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, h, h + SHEET, "crate",
          {"*": "crate"})
    view_roles(m, start, "crate", "crate_plain")
    start = len(m.faces)
    k = _on(p, "k", 0.2)
    m.box(*k, "carton", {"*": "carton"})
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    m.box(*_on(p, "t"), "toolbox", {"*": "toolbox"})
    view_roles(m, start, "toolbox", "toolbox_plain")
    start = len(m.faces)
    ur = min(max(p["ur"], 0.05), 0.2)
    ux = min(max(p["ux"], x0 + ur), x1 - ur)
    uy = min(max(p["uy"], y0 + ur), y1 - ur)
    m.cylinder((ux, uy, h + SHEET), (ux, uy, h + SHEET + max(p["uh"], 0.05)), ur, "tin",
               "tin", sides=12)
    view_roles(m, start, "tin", "tin_plain")
    start = len(m.faces)
    gh = max(p["gh"], 0.08)
    cx = (k[0] + k[1]) / 2
    m.box(k[0] + 0.05, cx, k[2] + 0.05, k[2] + 0.1, k[5], k[5] + gh, "books",
          {"*": "books"})
    m.box(cx, k[1] - 0.03, k[2] + 0.05, k[2] + 0.2, k[5], k[5] + gh * 0.7, "books",
          {"*": "books"})
    view_roles(m, start, "books", "books_plain")
    return m


CARTON = [(46, 150), (60, 144), (100, 140), (122, 152), (120, 190), (84, 210), (46, 196)]
TOOLBOX = [(26, 186), (48, 172), (78, 192), (78, 208), (60, 220), (26, 200)]
TIN = [(14, 160), (24, 154), (36, 158), (36, 196), (24, 200), (14, 192)]
BOOKS = [(56, 128), (66, 122), (76, 126), (96, 124), (106, 130), (106, 150), (76, 152),
         (60, 150)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    red = (r > g + 50) & (r > b + 40)
    books = _poly(canvas, BOOKS) & opaque
    # Blue and silver: everything in the tin's outline but the crate's timber.
    tin = _poly(canvas, TIN) & opaque & ~(r > b + 25)
    toolbox = _poly(canvas, TOOLBOX) & opaque & (red | (np.minimum(np.minimum(r, g), b)
                                                        > 120)) & ~tin
    carton = _poly(canvas, CARTON) & opaque & ~books & ~toolbox & (r > b + 30)
    crate = opaque & ~books & ~tin & ~toolbox & ~carton
    return {"crate": crate, "carton": carton, "toolbox": toolbox, "tin": tin,
            "books": books}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the toolbox-crate pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_toolbox_crate_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.5)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 541 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 0.85), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Slatted crate with a dust sheet carrying a paint tin, a red toolbox and a "
        "carton with books on it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
