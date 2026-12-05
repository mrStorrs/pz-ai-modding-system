"""Red-stove junk pile (DylansJunkstacks01_29) built from real parts.

A red enamel stove, oven window on its +X face and steel trim round its top
and base, carries a white pedestal at its +Y end and a planked wooden panel
standing on end behind it, face to +X; an orange road cone stands on top of
the two, a stop sign leans against the pedestal's +Y face and a scrap of
cardboard lies on the floor at the stove's foot. Every part takes the
sprite through its own plane square to the view, masked to that part.
Dimensions are world-space tile units fitted with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    make_plane,
    swatch,
    traffic_cone,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_29"
CANVAS = [334, 504, 103, 206, 8, 36, 128, 256]

P = {
    # stove: footprint and height
    "x0": -0.51, "x1": 0.1275, "y0": -0.525, "y1": 0.2625, "h": 0.825,
    # pedestal on the stove: footprint and height
    "ax0": -0.225, "ax1": -0.0375, "ay0": 0.0675, "ay1": 0.42, "ah": 0.9425,
    # panel: X, Y extent, height above the stove
    "px": -0.0125, "py0": -0.43, "py1": 0.1225, "ph": 0.945,
    # cone height; sign: centre Y, centre height above the stove, radius
    "ch": 0.5425, "sy": 0.25, "sz": 0.2375, "sr": 0.2675,
    # cardboard on the floor: centre
    "fx": 0.28, "fy": -0.24,
}

PANEL = 0.05
PARTS = ("stove", "pedestal", "panel", "cone", "sign", "floor")


def _stove(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.3), max(p["h"], 0.3)


def _pedestal(p):
    x0, x1, y0, y1, h = _stove(p)
    a0, a1 = max(p["ax0"], x0), min(p["ax1"], x1)
    b0, b1 = max(p["ay0"], y0), min(p["ay1"], y1)
    return a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.1), h, h + max(p["ah"], 0.1)


def _panel(p):
    x0, x1, y0, y1, h = _stove(p)
    px = min(max(p["px"], x0 + PANEL), x1)
    b0, b1 = max(p["py0"], y0), min(p["py1"], y1)
    return px - PANEL, px, b0, max(b1, b0 + 0.1), h, h + max(p["ph"], 0.2)


def _cone(p):
    """Cone (x, y, z, height) on the higher of the pedestal and panel tops."""
    a, b = _pedestal(p), _panel(p)
    top = max(a[5], b[5])
    src = a if a[5] >= b[5] else b
    return (src[0] + src[1]) / 2, (src[2] + src[3]) / 2, top, max(p["ch"], 0.2)


def _sign(p):
    """Octagon centre (x, y, z) and radius, face to +Y, against the pedestal."""
    a0, a1, b0, b1, z0, z1 = _pedestal(p)
    r = min(max(p["sr"], 0.08), 0.3)
    y = min(max(p["sy"], b1 + 0.02), 0.5 - 0.02)
    z = z0 + min(max(p["sz"], r), z1 - z0)
    return (a0 + a1) / 2, y, z, r


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _stove(p)
    m.box(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, 0, 0.06, "stove", {"*": "stove"})
    m.box(x0, x1, y0, y1, 0.06, h - 0.08, "stove", {"*": "stove"})
    m.box(x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, h - 0.08, h, "stove", {"*": "stove"})
    view_roles(m, start, "stove", "stove_plain")
    start = len(m.faces)
    m.box(*_pedestal(p), "pedestal", {"*": "pedestal"})
    view_roles(m, start, "pedestal", "pedestal_plain")
    start = len(m.faces)
    m.box(*_panel(p), "panel", {"*": "panel"})
    view_roles(m, start, "panel", "panel_plain")
    start = len(m.faces)
    cx, cy, cz, ch = _cone(p)
    traffic_cone(m, cx, cy, cz, ch, 0.17, 0.12, 0.04, "cone", "cone", "cone")
    view_roles(m, start, "cone", "cone_plain")
    start = len(m.faces)
    sx, sy, sz, r = _sign(p)
    pts = [(sx + r * math.cos(math.pi / 8 + k * math.pi / 4), sy,
            sz + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    m.quad(pts, "sign", "sign", None, (0, 1, 0))
    m.quad([(q[0], q[1] - 0.015, q[2]) for q in pts], "sign", "sign", None, (0, -1, 0))
    view_roles(m, start, "sign", "sign_plain")
    start = len(m.faces)
    fx, fy = min(max(p["fx"], -0.4), 0.4), min(max(p["fy"], -0.4), 0.4)
    m.box(fx - 0.09, fx + 0.09, fy - 0.08, fy + 0.08, 0, 0.012, "floor", {"*": "floor"})
    view_roles(m, start, "floor", "floor_plain")
    return m


PEDESTAL = [(28, 85), (42, 78), (58, 86), (58, 160), (40, 168), (28, 160)]
PANEL_POLY = [(54, 92), (100, 70), (103, 75), (100, 165), (54, 168)]
CONE = [(45, 78), (66, 36), (76, 36), (95, 78), (70, 95)]
SIGN = [(24, 128), (36, 122), (50, 128), (50, 156), (38, 162), (24, 156)]
FLOOR = [(82, 217), (98, 214), (111, 218), (108, 234), (84, 234)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    orange = (r > g + 40) & (g > b + 15) & (r >= 160)
    red = (r > g + 50) & (r > b + 50)
    pale = (mx >= 170) & (mx - mn < 45)
    floor = _poly(canvas, FLOOR) & opaque
    sign = _poly(canvas, SIGN) & opaque & (red | pale) & ~floor
    cone = _poly(canvas, CONE) & opaque & orange & ~sign
    pedestal = _poly(canvas, PEDESTAL) & opaque & pale & ~sign & ~cone
    brown = (r > b + 20) & (mx < 150) & ~red
    panel = _poly(canvas, PANEL_POLY) & opaque & brown & ~cone
    stove = opaque & ~floor & ~sign & ~cone & ~pedestal & ~panel
    return {"stove": stove, "pedestal": pedestal, "panel": panel, "cone": cone,
            "sign": sign, "floor": floor}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the red-stove pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_red_stove_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _stove(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 341 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 1.3), mask, (128, 192), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Red enamel stove with a white pedestal, a wooden panel and a road cone on top "
        "and a stop sign leaning on it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
