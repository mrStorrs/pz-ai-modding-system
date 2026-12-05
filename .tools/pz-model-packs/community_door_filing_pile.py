"""Door-filing junk pile (DylansJunkstacks02_63) built from real parts.

A green wheelie bin stands on a second filing cabinet at the back; a panelled wooden
door stands on end in front of it, its face to +Y, and a cream filing
cabinet, drawers to +X, stands at the tile's +X side. Every part takes the
sprite through its own plane square to the view, masked to that part.
Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_63"
CANVAS = [747, 136, 105, 222, 8, 27, 128, 256]

P = {
    # bin: footprint and height
    "bx0": -0.51, "bx1": -0.1, "by0": -0.51, "by1": 0.1475, "bz": 1.035, "bh": 1.05,
    # door: x span, y, height
    "dx0": -0.45, "dx1": 0.335, "dy": 0.3075, "dh": 1.975,
    # filing cabinet: footprint and height
    "fx0": 0.075, "fx1": 0.4275, "fy0": -0.315, "fy1": 0.13, "fh": 1.41,
}

DOOR = 0.05
PARTS = ("bin", "door", "cabinet")


def _box(p, k, least=0.15):
    a0, a1 = max(p[k + "x0"], -0.5), min(p[k + "x1"], 0.5)
    b0, b1 = max(p[k + "y0"], -0.5), min(p[k + "y1"], 0.5)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def build(p=P):
    m = Model()
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "b", 0.3)
    bz = min(max(p["bz"], 0.0), 1.2)
    bh = bz + max(p["bh"], 0.4)
    m.box(a0 + 0.03, a1 - 0.03, b0 + 0.03, b1 - 0.03, bz, bh - 0.06, "bin", {"*": "bin"})
    m.box(a0, a1, b0, b1, bh - 0.06, bh, "bin", {"*": "bin"})
    view_roles(m, start, "bin", "bin_plain")
    # The bin stands on a second filing cabinet, hidden behind the door.
    start = len(m.faces)
    m.box(a0 + 0.02, a1 - 0.02, b0 + 0.02, b1 - 0.02, 0, bz, "cabinet",
          {"*": "cabinet_plain"})
    start = len(m.faces)
    d0, d1 = max(p["dx0"], -0.5), min(p["dx1"], 0.5)
    dy = min(max(p["dy"], -0.5), 0.5 - DOOR)
    m.box(d0, max(d1, d0 + 0.3), dy, dy + DOOR, 0, max(p["dh"], 0.5), "door",
          {"*": "door"})
    view_roles(m, start, "door", "door_plain")
    start = len(m.faces)
    m.box(*_box(p, "f"), 0, max(p["fh"], 0.3), "cabinet", {"*": "cabinet"})
    view_roles(m, start, "cabinet", "cabinet_plain")
    return m


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mn = np.minimum(np.minimum(r, g), b)
    xx = np.arange(canvas.shape[1])[None, :]
    green = (g > r + 15) & (g > b + 10)
    cream = (mn >= 120) | ((xx >= 66) & ~green & ~(r > b + 60))
    bin_ = opaque & green
    door = opaque & ~bin_ & ~(cream & (xx >= 62)) & (xx < 70)
    cabinet = opaque & ~bin_ & ~door
    return {"bin": bin_, "door": door, "cabinet": cabinet}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the door-filing pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_door_filing_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 1.0)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 581 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.3), mask, (128, 192), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Tall green wheelie bin behind a wooden door stood on end and a cream "
        "filing cabinet",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
