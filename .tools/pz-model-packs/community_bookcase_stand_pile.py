"""Bookcase-stand junk pile (DylansJunkstacks02_2) built from real parts.

A tall whitewashed bookcase, open to +Y with two shelves, has a lace cloth
heaped on its top; a pine nightstand, drawer to +Y and an open shelf below,
stands in front of it with a heap of cans, packets and papers on its top.
Every part takes the sprite through its own plane square to the view,
masked to that part. Dimensions are world-space tile units fitted with
source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_2"
CANVAS = [0, 439, 116, 220, 7, 31, 128, 256]

P = {
    # bookcase footprint and height
    "x0": -0.4925, "x1": 0.42, "y0": -0.48, "y1": 0.12, "h": 2.06,
    # nightstand footprint and height
    "nx0": -0.3825, "nx1": 0.3275, "ny0": -0.1825, "ny1": 0.44, "nh": 0.8275,
    # junk heap on the nightstand: height; cloth on the bookcase: half size, height
    "jh": 0.075, "cs": 0.1975, "ch": 0.17,
}

PANEL = 0.04
PARTS = ("bookcase", "cloth", "stand", "junk")


def _case(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.2), max(p["h"], 0.6)


def _stand(p):
    a0, a1 = max(p["nx0"], -0.5), min(p["nx1"], 0.5)
    b0, b1 = max(p["ny0"], -0.5), min(p["ny1"], 0.5)
    return a0, max(a1, a0 + 0.25), b0, max(b1, b0 + 0.25), max(p["nh"], 0.25)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _case(p)
    m.box(x0, x0 + PANEL, y0, y1, 0, h, "bookcase", {"*": "bookcase"})
    m.box(x1 - PANEL, x1, y0, y1, 0, h, "bookcase", {"*": "bookcase"})
    m.box(x0 + PANEL, x1 - PANEL, y0, y0 + PANEL, 0, h, "bookcase", {"*": "bookcase"})
    for z in (0.0, h / 3, 2 * h / 3, h - PANEL):
        m.box(x0 + PANEL, x1 - PANEL, y0 + PANEL, y1, z, z + PANEL, "bookcase",
              {"*": "bookcase"})
    view_roles(m, start, "bookcase", "bookcase_plain")
    start = len(m.faces)
    cs = min(max(p["cs"], 0.05), 0.3)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    m.cylinder((cx, cy, h), (cx, cy, h + max(p["ch"], 0.05)), cs, "cloth", "cloth", sides=9)
    view_roles(m, start, "cloth", "cloth_plain")
    start = len(m.faces)
    a0, a1, b0, b1, nh = _stand(p)
    m.box(a0, a1, b0, b1, nh - PANEL, nh, "stand", {"*": "stand"})
    m.box(a0, a0 + PANEL, b0, b1, 0, nh - PANEL, "stand", {"*": "stand"})
    m.box(a1 - PANEL, a1, b0, b1, 0, nh - PANEL, "stand", {"*": "stand"})
    m.box(a0 + PANEL, a1 - PANEL, b0, b0 + PANEL, 0, nh - PANEL, "stand", {"*": "stand"})
    m.box(a0 + PANEL, a1 - PANEL, b0 + PANEL, b1, nh * 0.6, nh - PANEL, "stand",
          {"*": "stand"})
    m.box(a0 + PANEL, a1 - PANEL, b0 + PANEL, b1, 0.03, 0.03 + PANEL, "stand",
          {"*": "stand"})
    view_roles(m, start, "stand", "stand_plain")
    start = len(m.faces)
    jh = max(p["jh"], 0.03)
    m.box(a0 + 0.04, a1 - 0.04, b0 + 0.04, b1 - 0.04, nh, nh + jh * 0.5, "junk",
          {"*": "junk"})
    m.box(a0 + 0.1, a1 - 0.12, b0 + 0.08, b1 - 0.15, nh + jh * 0.5, nh + jh, "junk",
          {"*": "junk"})
    view_roles(m, start, "junk", "junk_plain")
    return m


CLOTH = [(48, 40), (62, 32), (82, 40), (88, 52), (66, 62), (48, 56)]
JUNK = [(20, 160), (48, 146), (70, 148), (88, 160), (86, 172), (60, 182), (40, 178),
        (20, 168)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    pine = (r > b + 45) & (g > b + 20)
    cloth = _poly(canvas, CLOTH) & opaque
    junk = _poly(canvas, JUNK) & opaque & ~pine
    stand = opaque & pine & ~cloth & ~junk
    bookcase = opaque & ~cloth & ~junk & ~stand
    return {"bookcase": bookcase, "cloth": cloth, "stand": stand, "junk": junk}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the bookcase-stand pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_bookcase_stand_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _case(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2 + 0.15, h * 0.5)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 481 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.4), mask, (128, 224), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Tall whitewashed bookcase with a lace cloth on top, a pine nightstand heaped "
        "with junk in front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
