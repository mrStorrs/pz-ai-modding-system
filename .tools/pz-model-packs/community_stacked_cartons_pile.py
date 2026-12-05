"""Stacked-cartons junk pile (DylansJunkstacks02_59) built from real parts.

Four courses of plain cardboard cartons with hand holes and taped top flaps,
each course two cartons by two, stacked a little out of true. Every carton
is its own box; the stack takes the sprite through one plane square to the
view, so each face toward the viewer reads its own pixels. Dimensions are
world-space tile units fitted with source_fit.
"""

import numpy as np

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_59"
CANVAS = [390, 0, 120, 203, 5, 53, 128, 256]

P = {
    # stack footprint and course height
    "x0": -0.4475, "x1": 0.495, "y0": -0.45, "y1": 0.4725, "ch": 0.46,
    # each course's shift from the footprint, bottom first
    "d0x": -0.015, "d0y": 0.0, "d1x": 0.0, "d1y": -0.015,
    "d2x": 0.0, "d2y": 0.0, "d3x": 0.03, "d3y": -0.0075,
}

COURSES = 4
NX, NY = 2, 2
GAP = 0.006


def _courses(p):
    """Cartons (x0, x1, y0, y1, z0, z1) of every course, held in the tile."""
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    w, d = x1 - x0, y1 - y0
    h = max(p["ch"], 0.1)
    out = []
    for k in range(COURSES):
        dx = min(max(p["d%dx" % k], -0.5 - x0), 0.5 - x1)
        dy = min(max(p["d%dy" % k], -0.5 - y0), 0.5 - y1)
        for i in range(NX):
            for j in range(NY):
                a0 = x0 + dx + w * i / NX
                b0 = y0 + dy + d * j / NY
                out.append((a0 + GAP, a0 + w / NX - GAP, b0 + GAP, b0 + d / NY - GAP,
                            k * h, (k + 1) * h - GAP))
    return out


def build(p=P):
    m = Model()
    for box in _courses(p):
        m.box(*box, "cartons", {"*": "card"})
    view_roles(m, 0, "card", "card_plain")
    return m


def masks(canvas):
    return {"cartons": canvas[..., 3] >= 160}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the stacked-cartons pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    p = P
    prefix = "salvage_stacked_cartons_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    # Plain card for hidden faces: one carton's side, away from its hand hole.
    plain = swatch(canvas, parts["cartons"], 32, 32, 191, box=(8, 34, 150, 185),
                   tolerance=12)
    h = max(p["ch"], 0.1) * COURSES
    centre = ((p["x0"] + p["x1"]) / 2, (p["y0"] + p["y1"]) / 2, h / 2)
    roles = {"card": plane("card", view_plane(centre, 0.75, 1.05), parts["cartons"],
                           (128, 192), 0.02, plain)}
    images[prefix + "card_plain"] = plain
    roles["card_plain"] = prefix + "card_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Four courses of cardboard cartons stacked a little out of true",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
