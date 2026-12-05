"""Dresser-register junk pile (DylansJunkstacks01_3) built from real parts.

A dark wooden chest of drawers, its drawers to +Y, carries an open carton
at its -X end and a green cash register in the middle of its top; two
white door panels lean against its drawer front. Every part takes the
sprite through its own plane square to the view, masked to that part.
Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_3"
CANVAS = [434, 722, 97, 141, 19, 111, 128, 256]

P = {
    # dresser footprint and height
    "x0": -0.425, "x1": 0.4725, "y0": -0.315, "y1": 0.285, "h": 0.875,
    # carton on top: footprint and height
    "kx0": -0.41, "kx1": -0.1725, "ky0": -0.4, "ky1": 0.16, "kh": 0.28,
    # register on top: footprint and height
    "rx0": -0.0725, "rx1": 0.1975, "ry0": -0.0925, "ry1": 0.2, "rh": 0.1425,
    # panels against the drawer front: x span, y, height
    "px0": -0.1, "px1": 0.4175, "py": 0.24, "pz": 0.7125,
}

TOP = 0.04
PANEL = 0.03
PARTS = ("dresser", "carton", "register", "panels")


def _dresser(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5 - PANEL)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.25), max(p["h"], 0.3)


def _on(p, k, h, least=0.1):
    x0, x1, y0, y1, _ = _dresser(p)
    a0, a1 = max(p[k + "x0"], x0), min(p[k + "x1"], x1)
    b0, b1 = max(p[k + "y0"], y0), min(p[k + "y1"], y1)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least), h, h + max(p[k + "h"], 0.04)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _dresser(p)
    m.box(x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.02, 0, h - TOP, "dresser",
          {"*": "dresser"})
    m.box(x0, x1, y0, y1, h - TOP, h, "dresser", {"*": "dresser"})
    view_roles(m, start, "dresser", "dresser_plain")
    start = len(m.faces)
    m.box(*_on(p, "k", h), "carton", {"*": "carton"})
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    m.box(*_on(p, "r", h), "register", {"*": "register"})
    view_roles(m, start, "register", "register_plain")
    start = len(m.faces)
    a0, a1 = max(p["px0"], -0.5), min(p["px1"], 0.5)
    a1 = max(a1, a0 + 0.15)
    py = min(max(p["py"], y1 - 0.02), 0.5 - PANEL)
    pz = max(p["pz"], 0.2)
    m.box(a0, a1, py, py + PANEL, 0, pz, "panels", {"*": "panels"})
    m.box(a0 + 0.04, a1 + 0.04, py + PANEL, py + 2 * PANEL, 0, pz * 0.95, "panels",
          {"*": "panels"})
    view_roles(m, start, "panels", "panels_plain")
    return m


CARTON = [(26, 124), (46, 110), (78, 116), (76, 146), (50, 160), (26, 146)]
REGISTER = [(44, 152), (64, 134), (82, 150), (82, 166), (60, 180), (44, 170)]
PANELS = [(34, 176), (48, 172), (76, 190), (76, 252), (64, 252), (34, 232)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    pale = (mx >= 140) & (mx - mn < 40)
    green = (g > r + 20) & (g > b + 10)
    panels = _poly(canvas, PANELS) & opaque & pale
    register = _poly(canvas, REGISTER) & opaque & (green | pale | (mx < 50))
    carton = _poly(canvas, CARTON) & opaque & ~register & ((r > b + 30) | (b > r + 20))
    dresser = opaque & ~panels & ~register & ~carton
    return {"dresser": dresser, "carton": carton, "register": register,
            "panels": panels}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the dresser-register pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_dresser_register_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.5)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        # The carton's outer faces are brown card, not its blue-lit inside.
        brown = canvas[..., 0].astype(int) > canvas[..., 2].astype(int) + 30
        tone = mask & brown if part == "carton" else mask
        plain = swatch(canvas, tone, 32, 32, 551 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 0.9), mask, (128, 136), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Chest of drawers carrying an open carton and a cash register, with two white "
        "door panels leaning on its front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
