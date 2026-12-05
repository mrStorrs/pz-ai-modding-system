"""Mailbox-bin junk pile (DylansJunkstacks01_22) built from real parts.

A blue street mailbox, its arched front to +Y, stands at the tile's +Y
side beside a green wheelie bin at the -Y side with a carton and a can on
its lid; a tyre, bags and a pink packet lie on the floor between them.
Every part takes the sprite through its own plane square to the view,
masked to that part. Dimensions are world-space tile units fitted with
source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_22"
CANVAS = [256, 267, 122, 136, 3, 113, 128, 256]

P = {
    # mailbox: footprint and height of its straight sides (the arch rises above)
    "mx0": -0.495, "mx1": 0.0075, "my0": -0.1675, "my1": 0.45, "mh": 0.9725,
    # bin: footprint and height
    "bx0": -0.15, "bx1": 0.455, "by0": -0.46, "by1": 0.09, "bh": 0.9575,
    # carton on the bin: half size, height
    "ks": 0.1425, "kh": 0.245,
    # floor junk: centre
    "fx": 0.1825, "fy": 0.2975,
}

PARTS = ("mailbox", "bin", "carton", "floor")


def _box(p, k, least=0.2):
    a0, a1 = max(p[k + "x0"], -0.5), min(p[k + "x1"], 0.5)
    b0, b1 = max(p[k + "y0"], -0.5), min(p[k + "y1"], 0.5)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def build(p=P):
    m = Model()
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "m")
    mh = max(p["mh"], 0.3)
    r = (a1 - a0) / 2
    m.box(a0, a1, b0, b1, 0.06, mh, "mailbox", {"*": "mailbox"})
    m.cylinder(((a0 + a1) / 2, b0, mh), ((a0 + a1) / 2, b1, mh), r, "mailbox", "mailbox",
               sides=12)
    for lx in (a0 + 0.02, a1 - 0.06):
        for ly in (b0 + 0.02, b1 - 0.06):
            m.box(lx, lx + 0.04, ly, ly + 0.04, 0, 0.06, "mailbox", {"*": "mailbox"})
    view_roles(m, start, "mailbox", "mailbox_plain")
    start = len(m.faces)
    c0, c1, d0, d1 = _box(p, "b")
    bh = max(p["bh"], 0.3)
    m.box(c0 + 0.03, c1 - 0.03, d0 + 0.03, d1 - 0.03, 0, bh - 0.06, "bin", {"*": "bin"})
    m.box(c0, c1, d0, d1, bh - 0.06, bh, "bin", {"*": "bin"})
    view_roles(m, start, "bin", "bin_plain")
    start = len(m.faces)
    ks = min(max(p["ks"], 0.06), 0.25)
    kx, ky = c0 + (c1 - c0) * 0.6, d0 + (d1 - d0) * 0.4
    m.box(kx - ks, kx + ks, ky - ks, ky + ks, bh, bh + max(p["kh"], 0.06), "carton",
          {"*": "carton"})
    m.cylinder((c0 + 0.08, d1 - 0.1, bh), (c0 + 0.08, d1 - 0.1, bh + 0.12), 0.05, "carton",
               "carton", sides=8)
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    fx, fy = min(max(p["fx"], -0.35), 0.35), min(max(p["fy"], -0.35), 0.35)
    m.box(fx - 0.15, fx + 0.15, fy - 0.12, fy + 0.12, 0, 0.05, "floor", {"*": "floor"})
    m.cylinder((fx - 0.12, fy - 0.2, 0.12), (fx + 0.0, fy - 0.2, 0.12), 0.12, "floor",
               "floor", sides=10)
    view_roles(m, start, "floor", "floor_plain")
    return m


CARTON = [(66, 140), (76, 124), (98, 118), (112, 128), (110, 152), (96, 158), (66, 150)]
FLOOR = [(20, 222), (40, 216), (64, 210), (90, 222), (90, 248), (60, 248), (20, 236)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    blue = (b > r + 40) & (b > g + 20)
    green = (g > r + 15) & (g > b + 10)
    carton = _poly(canvas, CARTON) & opaque & ~blue & ~(green & (g > 100))
    floor = _poly(canvas, FLOOR) & opaque & ~blue & ~carton
    mailbox = opaque & blue & ~floor
    bin_ = opaque & ~mailbox & ~carton & ~floor
    return {"mailbox": mailbox, "bin": bin_, "carton": carton, "floor": floor}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the mailbox-bin pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_mailbox_bin_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.6)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 511 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 0.85), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Blue street mailbox beside a green wheelie bin with a carton on it, a tyre and "
        "bags on the floor",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
