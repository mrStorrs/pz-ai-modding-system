"""Carton-and-door junk pile (DylansJunkstacks01_6) built from real parts.

Three taped cardboard cartons are stacked a little out of true, the top one
crushed open; behind them a blue door with a glazed panel stands on end,
face to +X, leaning back and to -Y. Every part takes the sprite through its own plane
square to the view, masked to that part. Dimensions are world-space tile
units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_6"
CANVAS = [741, 500, 92, 193, 15, 56, 128, 256]

P = {
    # cartons, bottom first: footprint and height
    "ax0": -0.205, "ax1": 0.38, "ay0": -0.19, "ay1": 0.395, "ah": 0.405,
    "bx0": -0.2, "bx1": 0.345, "by0": -0.315, "by1": 0.3, "bh": 0.44,
    "cx0": -0.185, "cx1": 0.365, "cy0": -0.195, "cy1": 0.3, "ch": 0.545,
    # door: X of its foot, Y extent, lean of its top toward -X and toward -Y,
    # height
    "dx": -0.18, "dy0": -0.4, "dy1": 0.4375, "dl": 0.0, "dm": 0.1, "dh": 1.8575,
}

DOOR = 0.05
PARTS = ("cartons", "door")


def _cartons(p):
    out, z = [], 0.0
    for k in ("a", "b", "c"):
        a0, a1 = max(p[k + "x0"], -0.5), min(p[k + "x1"], 0.5)
        b0, b1 = max(p[k + "y0"], -0.5), min(p[k + "y1"], 0.5)
        h = max(p[k + "h"], 0.15)
        out.append((a0, max(a1, a0 + 0.15), b0, max(b1, b0 + 0.15), z, z + h - 0.006))
        z += h
    return out


def _door(p):
    """Door face corners: foot -Y, foot +Y, top +Y, top -Y; face to +X, behind
    the cartons."""
    lowest = min(c[0] for c in _cartons(p))
    x = min(max(p["dx"], -0.5 + DOOR), lowest)
    b0, b1 = max(p["dy0"], -0.5), min(p["dy1"], 0.5)
    b1 = max(b1, b0 + 0.3)
    lean = min(max(p["dl"], 0.0), x + 0.5 - DOOR)
    side = min(max(p["dm"], 0.0), b0 + 0.5)
    h = max(p["dh"], 0.5)
    return [(x, b0, 0), (x, b1, 0), (x - lean, b1 - side, h), (x - lean, b0 - side, h)]


def build(p=P):
    m = Model()
    start = len(m.faces)
    for box in _cartons(p):
        m.box(*box, "cartons", {"*": "cartons"})
    view_roles(m, start, "cartons", "cartons_plain")
    start = len(m.faces)
    f = _door(p)
    back = [(q[0] - DOOR, q[1], q[2]) for q in f]
    m.quad(f, "door", "door", None, (1, 0, 0.1))
    m.quad(back, "door", "door", None, (-1, 0, -0.1))
    for i, j, n in ((0, 3, (0, -1, 0)), (1, 2, (0, 1, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], "door", "door", None, n)
    view_roles(m, start, "door", "door_plain")
    return m


def masks(canvas):
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    opaque = a >= 160
    card = (r > b + 30) & (g > b + 10)
    yy = np.arange(canvas.shape[0])[:, None]
    xx = np.arange(canvas.shape[1])[None, :]
    door = opaque & ~card & ~((yy > 195) & (xx > 28))
    cartons = opaque & ~door
    return {"cartons": cartons, "door": door}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the carton-and-door pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_carton_door_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.9)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 291 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 1.3), mask, (128, 192), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Three stacked cartons in front of a blue glazed door standing on end",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
