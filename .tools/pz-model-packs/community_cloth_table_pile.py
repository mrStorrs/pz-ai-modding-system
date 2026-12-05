"""Cloth-table junk pile (DylansJunkstacks01_59) built from real parts.

A wooden side table on four square legs, a white cloth spread over its top,
carries a taped cardboard carton with a red toolbox and a red can on it,
and three steel pipes, two below and one on them, lying along Y with their
open ends to +Y. Every part takes the sprite through its own plane square
to the view, masked to that part. Dimensions are world-space tile units
fitted with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, tyre, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_59"
CANVAS = [130, 0, 126, 166, 0, 89, 128, 256]

P = {
    # table top footprint and height
    "x0": -0.52, "x1": 0.425, "y0": -0.485, "y1": 0.4675, "h": 0.81,
    # table top thickness; cloth: overhang past the table edge
    "tt": 0.22, "co": 0.015,
    # carton: footprint and height
    "kx0": -0.4375, "kx1": 0.175, "ky0": -0.16, "ky1": 0.385, "kh": 0.4575,
    # toolbox on the carton: footprint and height
    "tx0": -0.385, "tx1": 0.19, "ty0": -0.35, "ty1": 0.1725, "th": 0.1975,
    # can on the carton: centre and height
    "ux": -0.24, "uy": 0.22, "uh": 0.2725,
    # pipes: centre X of the pair, Y extent, radius
    "px": 0.32, "py0": -0.2275, "py1": 0.405, "pr": 0.06,
}

LEG = 0.08
CAN_R = 0.07
PARTS = ("table", "cloth", "carton", "toolbox", "can", "pipes")


def _table(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.3), max(p["h"], 0.3)


def _cloth(p):
    x0, x1, y0, y1, h = _table(p)
    o = min(max(p["co"], 0.0), 0.06)
    return (max(x0 - o, -0.5), min(x1 + o, 0.5), max(y0 - o, -0.5), min(y1 + o, 0.5), h,
            h + 0.02)


def _on(lo, a0, a1, b0, b1, z, h, least=0.08):
    a0, a1 = max(a0, lo[0]), min(a1, lo[1])
    b0, b1 = max(b0, lo[2]), min(b1, lo[3])
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least), z, z + max(h, 0.04)


def _boxes(p):
    c = _cloth(p)
    carton = _on(c, p["kx0"], p["kx1"], p["ky0"], p["ky1"], c[5], p["kh"], 0.15)
    toolbox = _on(carton, p["tx0"], p["tx1"], p["ty0"], p["ty1"], carton[5], p["th"])
    return carton, toolbox


def _can(p):
    carton, _ = _boxes(p)
    x = min(max(p["ux"], carton[0] + CAN_R), carton[1] - CAN_R)
    y = min(max(p["uy"], carton[2] + CAN_R), carton[3] - CAN_R)
    return x, y, carton[5], max(p["uh"], 0.08)


def _pipes(p):
    """Pipe centres (x, y0, y1, z) and radius."""
    c = _cloth(p)
    r = min(max(p["pr"], 0.03), 0.1)
    x = min(max(p["px"], c[0] + 2 * r), c[1] - 2 * r)
    y0, y1 = max(p["py0"], -0.5), min(p["py1"], 0.5)
    y1 = max(y1, y0 + 0.2)
    z = c[5] + r
    return [(x - r, y0, y1, z), (x + r, y0, y1, z), (x, y0, y1, z + r * math.sqrt(3))], r


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _table(p)
    top = min(max(p["tt"], 0.03), 0.2)
    m.box(x0, x1, y0, y1, h - top, h, "table", {"*": "table"})
    for lx in (x0 + 0.03, x1 - 0.03 - LEG):
        for ly in (y0 + 0.03, y1 - 0.03 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, h - top, "table", {"*": "table"})
    view_roles(m, start, "table", "table_plain")
    start = len(m.faces)
    m.box(*_cloth(p), "cloth", {"*": "cloth"})
    view_roles(m, start, "cloth", "cloth_plain")
    for part, box in zip(("carton", "toolbox"), _boxes(p)):
        start = len(m.faces)
        m.box(*box, part, {"*": part})
        if part == "toolbox":
            cx, cy = (box[0] + box[1]) / 2, (box[2] + box[3]) / 2
            m.box(cx - 0.012, cx + 0.012, cy - 0.08, cy + 0.08, box[5], box[5] + 0.05, part,
                  {"*": part})
        view_roles(m, start, part, part + "_plain")
    start = len(m.faces)
    x, y, z, ch = _can(p)
    m.cylinder((x, y, z), (x, y, z + ch), CAN_R, "can", "can", sides=12)
    view_roles(m, start, "can", "can_plain")
    start = len(m.faces)
    pipes, r = _pipes(p)
    for px, py0, py1, pz in pipes:
        tyre(m, (px, (py0 + py1) / 2, pz), r, r * 0.75, py1 - py0, "pipes", "pipes",
             sides=10, tilt=math.pi / 2, axis=0)
    view_roles(m, start, "pipes", "pipes_plain")
    return m


TOOLBOX = [(36, 96), (52, 89), (84, 105), (84, 128), (70, 136), (40, 122)]
CAN = [(25, 99), (34, 97), (41, 100), (41, 119), (33, 122), (25, 119)]
PIPES = [(50, 172), (58, 164), (96, 144), (108, 150), (108, 166), (70, 188), (52, 186)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    opaque = a >= 160
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    can = _poly(canvas, CAN) & opaque
    toolbox = _poly(canvas, TOOLBOX) & opaque & ~can
    pipes = _poly(canvas, PIPES) & opaque & (mx - mn < 30) & (mx < 200)
    cloth = opaque & (mx >= 170) & (mx - mn < 40) & ~can & ~toolbox & ~pipes
    yy = np.arange(canvas.shape[0])[:, None]
    tan = (r > b + 35) & (g > b + 15) & (mx >= 90)
    carton = opaque & tan & (yy < 185) & ~can & ~toolbox & ~pipes & ~cloth
    table = opaque & ~can & ~toolbox & ~pipes & ~cloth & ~carton
    return {"table": table, "cloth": cloth, "carton": carton, "toolbox": toolbox,
            "can": can, "pipes": pipes}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the cloth-table pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    p = P
    prefix = "salvage_cloth_table_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _table(p)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 261 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 0.95), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Wooden side table under a white cloth with a carton, a toolbox, a can and three "
        "steel pipes",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
