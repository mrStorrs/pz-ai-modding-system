"""Cage-TV junk pile (DylansJunkstacks01_30) built from real parts.

Three slatted metal cage crates are stacked to fill the tile; an old
computer monitor stands in the back of the top crate, its screen to +Y,
and the rest of the top crate is heaped with card, paper and rags. Every
part takes the sprite through its own plane square to the view, masked to
that part. Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_30"
CANVAS = [511, 0, 122, 182, 2, 71, 128, 256]

P = {
    # cage stack footprint and height (three crates)
    "x0": -0.51, "x1": 0.42, "y0": -0.39, "y1": 0.45, "h": 1.17,
    # monitor: footprint and height above the crate floor
    "tx0": -0.51, "tx1": 0.095, "ty0": -0.43, "ty1": -0.0175, "th": 0.7,
    # junk heap height above the crate floor
    "jh": 0.3,
}

GAP = 0.012
LAYERS = 3
PARTS = ("cages", "monitor", "junk")


def _box(p, k, least=0.1, lim=0.5):
    a0, a1 = max(p[k + "x0"], -lim), min(p[k + "x1"], lim)
    b0, b1 = max(p[k + "y0"], -lim), min(p[k + "y1"], lim)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1 = _box(p, "", 0.4)
    h = max(p["h"], 0.3)
    step = h / LAYERS
    for i in range(LAYERS):
        m.box(x0, x1, y0, y1, i * step, (i + 1) * step - GAP, "cages", {"*": "cages"})
    view_roles(m, start, "cages", "cages_plain")
    floor = h - step * 0.8
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "t", 0.2)
    m.box(a0, a1, b0, b1, floor, floor + max(p["th"], 0.2), "monitor", {"*": "monitor"})
    view_roles(m, start, "monitor", "monitor_plain")
    start = len(m.faces)
    m.box(x0 + 0.04, x1 - 0.04, y0 + 0.04, y1 - 0.04, floor, floor + max(p["jh"], 0.05),
          "junk", {"*": "junk"})
    view_roles(m, start, "junk", "junk_plain")
    return m


MONITOR = [(30, 84), (56, 70), (100, 88), (100, 124), (72, 128), (30, 120)]
JUNK = [(18, 142), (44, 124), (96, 122), (96, 150), (70, 160), (18, 152)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    vivid = (mx - mn > 28) | (mn > 190)
    junk = _poly(canvas, JUNK) & opaque & vivid
    monitor = _poly(canvas, MONITOR) & opaque & ~junk
    cages = opaque & ~junk & ~monitor
    return {"cages": cages, "monitor": monitor, "junk": junk}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the cage-TV pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_cage_tv_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.9)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        # The monitor's hidden faces take its pale casing.
        pale = canvas[..., :3].min(axis=2) >= 140
        tone = mask & pale if part == "monitor" else mask
        plain = swatch(canvas, tone, 32, 32, 631 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.2), mask, (128, 176), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Three stacked metal cage crates holding an old monitor and a heap of "
        "card and rags",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
