"""Filing-door junk pile (DylansJunkstacks01_5) built from real parts.

A cream steel filing cabinet, drawers to +Y and its middle drawer pulled
out, stands in front of a glazed door standing on edge along Y behind its
-X side, face to +X, with a lavender board leaning in front of the door's
lower half. Every part takes the sprite through its own plane square to
the view, masked to that part. Dimensions are world-space tile units fitted
with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    flat_fill,
    make_plane,
    swatch,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_5"
CANVAS = [111, 684, 108, 206, 8, 47, 128, 256]

P = {
    # cabinet footprint and height; open drawer: bottom height, pull out
    "x0": -0.3025, "x1": 0.44, "y0": -0.38, "y1": 0.3275, "h": 1.21, "dz": 0.355, "do": 0.075,
    # glazed door: X, Y extent, height
    "gx": -0.355, "gy0": -0.4225, "gy1": 0.42, "gh": 1.9075,
    # board: X, Y extent, height
    "bx": -0.33, "by0": -0.2025, "by1": 0.45, "bh": 1.4225,
}

DOOR = 0.05
PARTS = ("cabinet", "door", "board")


def _cabinet(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.3), max(p["h"], 0.4)


def _slab(m, x, b0, b1, h, part):
    b1 = max(b1, b0 + 0.15)
    m.box(x - DOOR, x, b0, b1, 0, max(h, 0.3), part, {"*": part})


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _cabinet(p)
    m.box(x0, x1, y0, y1, 0, h, "cabinet", {"*": "cabinet"})
    dz = min(max(p["dz"], 0.05), h - 0.3)
    do = min(max(p["do"], 0.02), 0.5 - y1)
    m.box(x0 + 0.03, x1 - 0.03, y1, y1 + do, dz, dz + 0.3, "cabinet", {"*": "cabinet"})
    view_roles(m, start, "cabinet", "cabinet_plain")
    start = len(m.faces)
    gx = min(max(p["gx"], -0.5 + DOOR), x0)
    _slab(m, gx, max(p["gy0"], -0.5), min(p["gy1"], 0.5), p["gh"], "door")
    view_roles(m, start, "door", "door_plain")
    start = len(m.faces)
    bx = min(max(p["bx"], gx + DOOR), x0)
    _slab(m, bx, max(p["by0"], -0.5), min(p["by1"], 0.5), p["bh"], "board")
    view_roles(m, start, "board", "board_plain")
    return m


GLASS = [(14, 80), (62, 54), (62, 108), (14, 128)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    cream = (r > b + 25) & (g > b + 15)
    lavender = (b > r + 15) & (b > g + 10)
    xx = np.arange(canvas.shape[1])[None, :]
    yy = np.arange(canvas.shape[0])[:, None]
    # The cabinet's dark drawer handles are cabinet, not door.
    cabinet = opaque & (cream | (xx > 40) & (yy >= 128) & ~lavender)
    board = opaque & lavender & ~cabinet
    door = opaque & ~cabinet & ~board
    return {"cabinet": cabinet, "door": door, "board": board}


def glass_tint(canvas):
    """Median colour of the door's translucent pane as it reads over the dark
    floor of the sprite's scene."""
    a = canvas[..., 3]
    pane = _poly(canvas, GLASS) & (a >= 40) & (a < 200)
    alpha = a[pane][:, None] / 255.0
    seen = canvas[pane][:, :3] * alpha + 40 * (1 - alpha)
    return tuple(int(v) for v in np.median(seen, axis=0))


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the filing-door pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_filing_door_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _cabinet(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, 1.0)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 441 + k, tolerance=18)
        if part == "door":
            # The pane is translucent in the sprite: fill it with its own tint.
            plain = flat_fill(glass_tint(canvas))
        roles[part] = plane(part, view_plane(centre, 0.85, 1.35), mask, (128, 224), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Cream filing cabinet with a drawer pulled out in front of a glazed door and a "
        "lavender board",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
