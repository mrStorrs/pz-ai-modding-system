"""Carton-mirror junk pile (DylansJunkstacks02_35) built from real parts.

Two layers of four cartons fill the tile; a green tarp bundle lies on the
back of the top layer, a mirror stands on end facing +X in front of it,
and a side table with a tray top stands on the cartons at the +X side.
Every part takes the sprite through its own plane square to the view,
masked to that part. Dimensions are world-space tile units fitted with
source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_35"
CANVAS = [125, 183, 122, 188, 4, 65, 128, 256]

P = {
    # carton stack footprint and height (two layers)
    "x0": -0.51, "x1": 0.4325, "y0": -0.51, "y1": 0.4325, "h": 0.8725,
    # tarp bundle: footprint and height
    "tx0": -0.445, "tx1": 0.1, "ty0": -0.33, "ty1": 0.2625, "th": 0.445,
    # mirror: x, y span, height
    "mx": 0.17, "my0": -0.045, "my1": 0.2725, "mh": 0.5025,
    # table: tray footprint and height above the cartons
    "qx0": -0.335, "qx1": 0.2425, "qy0": -0.38, "qy1": 0.0775, "qh": 0.8375,
}

GAP = 0.012
PARTS = ("cartons", "tarp", "mirror", "table")


def _stack(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.4), y0, max(y1, y0 + 0.4), max(p["h"], 0.3)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _stack(p)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for z0, z1 in ((0, h / 2 - GAP), (h / 2, h)):
        for a0, a1 in ((x0, xm - GAP), (xm, x1)):
            for b0, b1 in ((y0, ym - GAP), (ym, y1)):
                m.box(a0, a1, b0, b1, z0, z1, "cartons", {"*": "cartons"})
    view_roles(m, start, "cartons", "cartons_plain")
    start = len(m.faces)
    a0, a1 = max(p["tx0"], x0), min(p["tx1"], x1)
    b0, b1 = max(p["ty0"], y0), min(p["ty1"], y1)
    m.box(a0, max(a1, a0 + 0.15), b0, max(b1, b0 + 0.15), h, h + max(p["th"], 0.1), "tarp",
          {"*": "tarp"})
    view_roles(m, start, "tarp", "tarp_plain")
    start = len(m.faces)
    mx = min(max(p["mx"], x0), x1 - 0.03)
    b0, b1 = max(p["my0"], y0), min(p["my1"], y1)
    m.box(mx, mx + 0.03, b0, max(b1, b0 + 0.1), h, h + max(p["mh"], 0.15), "mirror",
          {"*": "mirror"})
    view_roles(m, start, "mirror", "mirror_plain")
    start = len(m.faces)
    a0, a1 = max(p["qx0"], -0.5), min(p["qx1"], 0.5)
    b0, b1 = max(p["qy0"], -0.5), min(p["qy1"], 0.5)
    a1, b1 = max(a1, a0 + 0.15), max(b1, b0 + 0.15)
    qz = h + max(p["qh"], 0.3)
    m.box(a0, a1, b0, b1, qz - 0.03, qz, "table", {"*": "table"})
    px, py = a1 - 0.06, b0 + 0.06
    px, py = min(px, x1 - 0.04), max(py, y0 + 0.04)
    m.cylinder((px, py, h), (px, py, qz - 0.03), 0.02, "table", "table", sides=6)
    m.box(px - 0.12, px + 0.03, py - 0.03, py + 0.03, h, h + 0.03, "table", {"*": "table"})
    view_roles(m, start, "table", "table_plain")
    return m


MIRROR = [(55, 130), (79, 118), (81, 160), (59, 173)]
TRAY = [(36, 82), (64, 64), (108, 80), (80, 106)]
POLE = [(88, 96), (100, 96), (112, 150), (82, 150)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    green = (g > r + 10) & (g > b + 5)
    tan = r > b + 35
    mirror = _poly(canvas, MIRROR) & opaque & ~green & ~tan
    table = (_poly(canvas, TRAY) | _poly(canvas, POLE)) & opaque & ~green & ~tan & ~mirror
    tarp = opaque & green
    cartons = opaque & ~tarp & ~mirror & ~table
    return {"cartons": cartons, "tarp": tarp, "mirror": mirror, "table": table}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the carton-mirror pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_carton_mirror_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.9)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 591 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.2), mask, (128, 176), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Two layers of cartons under a green tarp bundle, a mirror and a "
        "tray-top side table",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
