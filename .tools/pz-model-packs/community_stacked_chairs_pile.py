"""Stacked-chairs junk pile (DylansJunkstacks01_20) built from real parts.

Two dark wooden slat-back dining chairs, both facing -X with their backs at
+X: one stands on the floor, the other is propped up behind it, its seat
higher and its long legs reaching to the floor. Each chair has a solid seat,
four square legs, two back posts, a top rail, a lower back rail and five
vertical slats. Every part takes the sprite through a plane square to the
view. Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_20"
CANVAS = [835, 567, 74, 244, 23, 0, 128, 256]

P = {
    # chair back X, Y extent, seat depth toward -X, seat height, back height
    "x1": 0.19, "y0": -0.21, "y1": 0.27, "d": 0.34, "h": 0.525, "bh": 0.6075,
    # the propped chair: shift toward -X and its seat height
    "dx": 0.13, "tz": 0.835,
    # leg and post width
    "lw": 0.0625,
}

SEAT = 0.04
RAIL = 0.07
SLATS = 5


def _chairs(p):
    """Chairs (x0, x1, y0, y1, seat height, back height)."""
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    y1 = max(y1, y0 + 0.25)
    d = min(max(p["d"], 0.25), 0.6)
    x1 = min(p["x1"], 0.5)
    x1 = max(x1, -0.5 + d + max(p["dx"], 0.0))
    bh = max(p["bh"], 0.2)
    lo = (x1 - d, x1, y0, y1, max(p["h"], 0.25), bh)
    dx = min(max(p["dx"], 0.0), x1 - d + 0.5)
    hi = (x1 - d - dx, x1 - dx, y0, y1, max(p["tz"], lo[4] + 0.1), bh)
    return lo, hi


def _chair(m, x0, x1, y0, y1, h, bh, w):
    m.box(x0, x1, y0, y1, h - SEAT, h, "chairs", {"*": "chairs"})
    for lx in (x0, x1 - w):
        for ly in (y0, y1 - w):
            top = h + bh if lx == x1 - w else h - SEAT
            m.box(lx, lx + w, ly, ly + w, 0, top, "chairs", {"*": "chairs"})
    # Back: top rail, lower rail and slats between the posts.
    a0, a1 = x1 - w * 0.8, x1 - w * 0.2
    m.box(a0, a1, y0 + w, y1 - w, h + bh - RAIL, h + bh, "chairs", {"*": "chairs"})
    m.box(a0, a1, y0 + w, y1 - w, h + 0.06, h + 0.06 + RAIL * 0.6, "chairs",
          {"*": "chairs"})
    span = (y1 - y0 - 2 * w)
    for k in range(SLATS):
        c = y0 + w + span * (k + 0.5) / SLATS
        m.box(a0 + 0.005, a1 - 0.005, c - 0.012, c + 0.012, h + 0.06, h + bh - RAIL,
              "chairs", {"*": "chairs"})


def build(p=P):
    m = Model()
    start = len(m.faces)
    w = min(max(p["lw"], 0.025), 0.08)
    for chair in _chairs(p):
        _chair(m, *chair, w)
    view_roles(m, start, "chairs", "chairs_plain")
    return m


def masks(canvas):
    return {"chairs": canvas[..., 3] >= 160}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the stacked-chairs pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_stacked_chairs_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    lo, _ = _chairs(P)
    centre = (lo[1] - 0.2, (lo[2] + lo[3]) / 2, 0.75)
    plain = swatch(canvas, parts["chairs"], 32, 32, 221, tolerance=18)
    roles = {"chairs": plane("chairs", view_plane(centre, 0.7, 1.0), parts["chairs"],
                             (128, 160), 0.01, plain)}
    images[prefix + "chairs_plain"] = plain
    roles["chairs_plain"] = prefix + "chairs_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Two dark slat-back dining chairs, one propped up behind the other",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
