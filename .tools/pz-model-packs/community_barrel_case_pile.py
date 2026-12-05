"""Barrel-case junk pile (DylansJunkstacks02_24) built from real parts.

A wooden barrel with a grey lid carries a glass display case holding a
bottle, with two books leaning on top; a stick leans on the barrel's
front, a tyre lies at its +Y foot and an open carton stands in front.
Every part takes the sprite through its own plane square to the view,
masked to that part. Dimensions are world-space tile units fitted with
source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles, bottle
from source_fit import source_canvas

NAME = "DylansJunkstacks02_24"
CANVAS = [929, 489, 90, 148, 9, 103, 128, 256]

P = {
    # barrel: centre, radius, height
    "ux": -0.1375, "uy": -0.13, "ur": 0.3425, "uh": 0.88,
    # case and books on the lid: case height, book height
    "ch": 0.2825, "gh": 0.0475,
    # tyre: centre
    "tx": -0.3225, "ty": 0.245,
    # carton: footprint and height
    "kx0": 0.045, "kx1": 0.3875, "ky0": 0.065, "ky1": 0.435, "kh": 0.265,
}

PARTS = ("barrel", "case", "tyre", "carton", "stick")


def _barrel(p):
    ur = min(max(p["ur"], 0.15), 0.45)
    ux = min(max(p["ux"], -0.5 + ur), 0.5 - ur)
    uy = min(max(p["uy"], -0.5 + ur), 0.5 - ur)
    return ux, uy, ur, max(p["uh"], 0.3)


def build(p=P):
    m = Model()
    start = len(m.faces)
    ux, uy, ur, uh = _barrel(p)
    m.cylinder((ux, uy, 0), (ux, uy, uh), ur, "barrel", "barrel", sides=16)
    view_roles(m, start, "barrel", "barrel_plain")
    start = len(m.faces)
    s = ur * 0.7
    ch = max(p["ch"], 0.05)
    m.box(ux - s, ux + s, uy - s, uy + s, uh, uh + ch, "case", {"*": "case"})
    gh = max(p["gh"], 0.05)
    m.box(ux - s, ux - s + 0.06, uy - s * 0.6, uy + s * 0.3, uh + ch, uh + ch + gh, "case",
          {"*": "case"})
    m.box(ux - s * 0.3, ux + s * 0.6, uy - s, uy - s * 0.2, uh + ch, uh + ch + gh * 0.5,
          "case", {"*": "case"})
    bottle(m, ux + 0.03, uy + 0.03, uh, 0.05, max(ch, 0.15) * 0.95, "case", "case")
    view_roles(m, start, "case", "case_plain")
    start = len(m.faces)
    tx = min(max(p["tx"], -0.55), 0.5)
    ty = min(max(p["ty"], -0.5), 0.55)
    m.cylinder((tx, ty, 0), (tx, ty, 0.12), 0.2, "tyre", "tyre", sides=14)
    view_roles(m, start, "tyre", "tyre_plain")
    start = len(m.faces)
    a0, a1 = max(p["kx0"], -0.5), min(p["kx1"], 0.55)
    b0, b1 = max(p["ky0"], -0.5), min(p["ky1"], 0.55)
    m.box(a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.1), 0, max(p["kh"], 0.05), "carton",
          {"*": "carton"})
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    a = 0.785
    sx, sy = ux + (ur + 0.03) * np.cos(a), uy + (ur + 0.03) * np.sin(a)
    m.cylinder((sx + 0.05, sy + 0.05, 0), (sx, sy, uh * 0.75), 0.025, "stick", "stick",
               sides=6)
    view_roles(m, start, "stick", "stick_plain")
    return m


CASE = [(30, 128), (40, 108), (62, 106), (84, 112), (96, 130), (96, 146), (64, 160),
        (30, 146)]
TYRE = [(10, 206), (40, 198), (50, 206), (48, 232), (30, 234), (10, 226)]
CARTON = [(34, 222), (58, 208), (84, 216), (84, 238), (60, 250), (34, 236)]
STICK = [(55, 160), (70, 160), (70, 212), (55, 212)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    rim = (g >= r) & (b >= r)
    carton = _poly(canvas, CARTON) & opaque & ((r > b + 30) | (b > r + 30))
    tyre = _poly(canvas, TYRE) & opaque & (mx < 70) & ~carton
    stick = _poly(canvas, STICK) & opaque & (mx < 110) & ~carton
    case = _poly(canvas, CASE) & opaque & ~rim
    barrel = opaque & ~carton & ~tyre & ~stick & ~case
    return {"barrel": barrel, "case": case, "tyre": tyre, "carton": carton,
            "stick": stick}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the barrel-case pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_barrel_case_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.6)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        # The case's hidden faces take its grey glass, not the books on it.
        grey = np.ptp(canvas[..., :3].astype(int), axis=2) < 30
        tone = mask & grey if part == "case" else mask
        plain = swatch(canvas, tone, 32, 32, 661 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 0.9), mask, (128, 136), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Wooden barrel carrying a glass case with a bottle and books, a tyre, "
        "a carton and a stick",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
