"""Cage-tank junk pile (DylansJunkstacks02_56) built from real parts.

Two slatted metal cage crates are stacked to fill the tile; a big grey
tank stands on the back of the top crate and a bundle of three pipes,
ends to +X, lies along its front. Every part takes the sprite through its
own plane square to the view, masked to that part. Dimensions are
world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_56"
CANVAS = [512, 0, 116, 180, 9, 73, 128, 256]

P = {
    # cage stack footprint and height (two crates)
    "x0": -0.41, "x1": 0.4375, "y0": -0.49, "y1": 0.425, "h": 0.7275,
    # tank: centre, radius, height
    "ux": 0.05, "uy": -0.27, "ur": 0.3525, "uh": 0.89,
    # pipes: x span, y, radius
    "px0": -0.23, "px1": 0.3275, "py": 0.22, "pr": 0.09,
}

GAP = 0.012
PARTS = ("cages", "tank", "pipes")


def _stack(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.4), y0, max(y1, y0 + 0.4), max(p["h"], 0.3)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _stack(p)
    m.box(x0, x1, y0, y1, 0, h / 2 - GAP, "cages", {"*": "cages"})
    m.box(x0, x1, y0, y1, h / 2, h, "cages", {"*": "cages"})
    view_roles(m, start, "cages", "cages_plain")
    start = len(m.faces)
    ur = min(max(p["ur"], 0.1), 0.45)
    ux = min(max(p["ux"], x0 + ur * 0.7), x1 - ur * 0.7)
    uy = min(max(p["uy"], y0 + ur * 0.7), y1 - ur * 0.7)
    m.cylinder((ux, uy, h), (ux, uy, h + max(p["uh"], 0.2)), ur, "tank", "tank", sides=16)
    view_roles(m, start, "tank", "tank_plain")
    start = len(m.faces)
    pr = min(max(p["pr"], 0.03), 0.1)
    a0, a1 = max(p["px0"], x0), min(p["px1"], x1 + 0.05)
    a1 = max(a1, a0 + 0.2)
    py = min(max(p["py"], y0 + 2 * pr), y1 - pr)
    for dy, dz in ((-pr, pr), (pr, pr), (0, pr * 2.7)):
        m.cylinder((a0, py + dy, h + dz), (a1, py + dy, h + dz), pr, "pipes", "pipes",
                   sides=8)
    view_roles(m, start, "pipes", "pipes_plain")
    return m


TANK = [(50, 76), (114, 76), (116, 160), (96, 172), (72, 170), (50, 156)]
PIPES = [(26, 150), (36, 142), (56, 148), (76, 160), (76, 184), (58, 186), (26, 168)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    pipes = _poly(canvas, PIPES) & opaque
    tank = _poly(canvas, TANK) & opaque & ~pipes
    cages = opaque & ~tank & ~pipes
    return {"cages": cages, "tank": tank, "pipes": pipes}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the cage-tank pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_cage_tank_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.9)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 601 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.2), mask, (128, 176), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Two stacked metal cage crates carrying a grey tank and a bundle of "
        "pipes",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
