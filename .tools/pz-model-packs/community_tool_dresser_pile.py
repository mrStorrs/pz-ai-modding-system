"""Tool-dresser junk pile (DylansJunkstacks01_27) built from real parts.

A pale wooden dresser in two sections under one moulded top: a chest of three
drawers facing +X and, on its -X side, a cabinet that stands further out to
+Y. On top lie a green wheeled tub tipped on its side with rubbish showing in
its mouth (+Y), a garden gnome and a car battery with a handle and a red
terminal. Dimensions are world-space tile
units fitted with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
    tyre,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_27"
CANVAS = [0, 0, 128, 166, 0, 84, 128, 256]

P = {
    # carcass: X extent, back, chest front (+Y), cabinet front (+Y), the
    # step between the sections, body height, top thickness and overhang
    "x0": -0.5, "x1": 0.445, "y0": -0.47, "yf": 0.2875, "yl": 0.4625, "xs": -0.035,
    "h": 0.9525, "ts": 0.05, "to": 0.0425,
    # tipped tub: footprint, height, top inset
    "gx0": -0.48, "gx1": -0.0125, "gy0": -0.23, "gy1": 0.36, "gh": 0.48, "gi": 0.02,
    # battery: footprint and height
    "kx0": 0.03, "kx1": 0.2925, "ky0": -0.34, "ky1": 0.065, "kh": 0.335,
    # gnome: position and height
    "nx": 0.08, "ny": 0.275, "nh": 0.4425,
}

DRAWERS = 3


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _top(p):
    """Top slab extent (x0, x1, y0, y1, z0, z1), held inside the tile."""
    o = p["to"]
    return (max(p["x0"] - o, -0.5), min(p["x1"] + o, 0.5), max(p["y0"] - o, -0.5),
            min(max(p["yl"], p["yf"]) + o, 0.5), p["h"], p["h"] + p["ts"])


def _on_top(p, x0, x1, y0, y1):
    """Clamp an item footprint onto the top slab."""
    t = _top(p)
    x0, x1 = max(x0, t[0] + 0.01), min(x1, t[1] - 0.01)
    y0, y1 = max(y0, t[2] + 0.01), min(y1, t[3] - 0.01)
    return x0, x1, y0, y1


def faces(p):
    """World corners of the rectified faces: chest front (+X), chest side
    (+Y), cabinet side (+Y), cabinet end (+X), top."""
    x0, x1, y0, h = p["x0"], p["x1"], p["y0"], p["h"]
    yf, yl, xs = p["yf"], p["yl"], p["xs"]
    t = _top(p)
    front = [(x1, yf, 0), (x1, y0, 0), (x1, y0, h), (x1, yf, h)]
    chest = [(xs, yf, 0), (x1, yf, 0), (x1, yf, h), (xs, yf, h)]
    cab = [(x0, yl, 0), (xs, yl, 0), (xs, yl, h), (x0, yl, h)]
    end = [(xs, yl, 0), (xs, yf, 0), (xs, yf, h), (xs, yl, h)]
    top = [(t[0], t[3], t[5]), (t[1], t[3], t[5]), (t[1], t[2], t[5]), (t[0], t[2], t[5])]
    return front, chest, cab, end, top


def tarp_faces(p):
    """Bundle corners: +Y side, +X side, top."""
    z = p["h"] + p["ts"]
    x0, x1, y0, y1 = _on_top(p, p["gx0"], p["gx1"], p["gy0"], p["gy1"])
    i, zt = p["gi"], z + p["gh"]
    side_y = [(x0, y1, z), (x1, y1, z), (x1 - i, y1 - i, zt), (x0 + i, y1 - i, zt)]
    side_x = [(x1, y1, z), (x1, y0, z), (x1 - i, y0 + i, zt), (x1 - i, y1 - i, zt)]
    top = [(x0 + i, y1 - i, zt), (x1 - i, y1 - i, zt), (x1 - i, y0 + i, zt),
           (x0 + i, y0 + i, zt)]
    return (x0, x1, y0, y1, z, zt, i), side_y, side_x, top


def case_faces(p):
    """Black case corners: +Y side, +X side, top."""
    z = p["h"] + p["ts"]
    x0, x1, y0, y1 = _on_top(p, p["kx0"], p["kx1"], p["ky0"], p["ky1"])
    zt = z + p["kh"]
    side_y = [(x0, y1, z), (x1, y1, z), (x1, y1, zt), (x0, y1, zt)]
    side_x = [(x1, y1, z), (x1, y0, z), (x1, y0, zt), (x1, y1, zt)]
    top = [(x0, y1, zt), (x1, y1, zt), (x1, y0, zt), (x0, y0, zt)]
    return (x0, x1, y0, y1, z, zt), side_y, side_x, top


def _cone(m, c, r, height, part, role, sides=8):
    x, y, z = c
    ang = [math.tau * (i + 0.5) / sides for i in range(sides)]
    ring = [(x + r * math.cos(a), y + r * math.sin(a), z) for a in ang]
    apex = (x, y, z + height)
    for i in range(sides):
        j = (i + 1) % sides
        m.quad([ring[i], ring[j], apex], part, role, None,
               (math.cos(ang[i]), math.sin(ang[i]), 0.4))
    m.quad(ring, part, role, None, (0, 0, -1))


def build(p=P):
    m = Model()
    x0, x1, y0, h = p["x0"], p["x1"], p["y0"], p["h"]
    yf, yl, xs = p["yf"], p["yl"], p["xs"]
    # Chest of drawers and the side cabinet; a 3 cm reveal under the top.
    m.box(xs, x1, y0, yf, 0, h, "dresser",
          {"*": "hidden", "+x": "front", "+y": "chest", "+z": "hidden"})
    m.box(x0, xs, y0, yl, 0, h, "dresser",
          {"*": "hidden", "+x": "end", "+y": "cab", "+z": "hidden"})
    # Drawer fronts stand 1.5 cm proud of the chest front, with gaps.
    gap, kick = 0.025, 0.08
    span = (h - kick - gap * (DRAWERS + 1)) / DRAWERS
    for i in range(DRAWERS):
        z0 = kick + gap + i * (span + gap)
        m.box(x1, x1 + 0.015, y0 + 0.03, yf - 0.03, z0, z0 + span, "dresser",
              {"*": "edge", "+x": "front"})
    t = _top(p)
    m.box(*t, "dresser", {"*": "top_edge", "+z": "top", "-z": "hidden"})
    m.box(t[0] + 0.015, t[1] - 0.015, t[2] + 0.015, t[3] - 0.015, h - 0.03, h, "dresser",
          {"*": "top_edge", "-z": "hidden"})
    # Tipped tub: a tapered shell lying on its side, its wheel up at the back.
    (a0, a1, b0, b1, z, zt, i), side_y, side_x, top = tarp_faces(p)
    m.quad(side_y, "tarp", "tarp_y", None, (0, 1, 0.2))
    m.quad(side_x, "tarp", "tarp_x", None, (1, 0, 0.2))
    m.quad(top, "tarp", "tarp_top", None, (0, 0, 1))
    m.quad([(a0, b0, z), (a0, b1, z), (a0 + i, b1 - i, zt), (a0 + i, b0 + i, zt)], "tarp",
           "tarp_hidden", None, (-1, 0, 0.2))
    m.quad([(a1, b0, z), (a0, b0, z), (a0 + i, b0 + i, zt), (a1 - i, b0 + i, zt)], "tarp",
           "tarp_hidden", None, (0, -1, 0.2))
    wr = 0.06
    tyre(m, (a1 - i - wr, b0 + i + 0.04, zt + wr * 0.4), wr, 0.02, 0.04, "tarp", "wheel",
         sides=10, tilt=math.pi / 2, axis=0)
    # Battery: case, red terminal and a carrying handle along X.
    (c0, c1, d0, d1, z, zt), _, _, _ = case_faces(p)
    m.box(c0, c1, d0, d1, z, zt, "case",
          {"*": "case_plain", "+y": "case_y", "+x": "case_x", "+z": "case_top"})
    lx, ly = c1 - 0.05, d0 + 0.05
    m.box(lx - 0.02, lx + 0.02, ly - 0.02, ly + 0.02, zt, zt + 0.03, "case", {"*": "light"})
    hy, hz = (d0 + d1) / 2, zt + 0.07
    for hx in (c0 + 0.04, c1 - 0.04):
        m.cylinder((hx, hy, zt), (hx, hy, hz), 0.01, "case", "case_plain", sides=5)
    m.cylinder((c0 + 0.04, hy, hz), (c1 - 0.04, hy, hz), 0.01, "case", "case_plain",
               sides=5)
    # Garden gnome: boots, coat, beard and face, pointed red hat.
    nx, ny, n = p["nx"], p["ny"], p["nh"]
    z = p["h"] + p["ts"]
    r = n * 0.2
    m.box(nx - r * 0.7, nx + r * 0.7, ny - r * 0.8, ny + r * 0.8, z, z + n * 0.1, "gnome",
          {"*": "boots"})
    m.cylinder((nx, ny, z + n * 0.1), (nx, ny, z + n * 0.45), r, "gnome", "coat", sides=8)
    m.cylinder((nx, ny, z + n * 0.45), (nx, ny, z + n * 0.62), r * 0.85, "gnome", "beard",
               sides=8)
    _cone(m, (nx, ny, z + n * 0.62), r * 0.8, n * 0.38, "gnome", "hat")
    return m


def classify(canvas):
    """1 wood, 2 green, 3 black, 4 red, 5 white, 6 other."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (g > r + 12) & (g > b + 10)] = 2
    lab[op & (lab == 0) & (r > g + 60)] = 4
    lab[op & (lab == 0) & (mx < 62)] = 3
    lab[op & (lab == 0) & (mn >= 190)] = 5
    lab[op & (lab == 0) & (r > b + 20)] = 1
    lab[op & (lab == 0)] = 6
    return lab


GNOME = [(45, 125), (51, 121), (57, 136), (60, 150), (61, 161), (50, 165), (45, 152)]
CASE = [(61, 120), (74, 105), (90, 106), (104, 112), (104, 142), (80, 159), (61, 152)]
TARP = [(8, 104), (30, 92), (60, 88), (78, 96), (80, 118), (61, 128), (45, 160),
        (8, 140)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    gnome = _poly(canvas, GNOME) & opaque & (lab != 1)
    # The battery's orange label reads as wood by colour: keep it above the top.
    yy = _grid(canvas)[1]
    case = _poly(canvas, CASE) & opaque & ((lab != 1) | (yy < 145)) & ~gnome & (lab != 2)
    tarp = _poly(canvas, TARP) & opaque & (lab != 1) & ~gnome & ~case
    tarp |= (lab == 2) & ~gnome
    dresser = opaque & ~gnome & ~case & ~tarp
    return {"dresser": dresser, "tarp": tarp, "case": case, "gnome": gnome}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the tool-dresser pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_tool_dresser_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    wood = parts["dresser"]
    pale = median(image, values, wood & (lab == 1) & opaque)
    front, chest, cab, end, top = faces(p)
    roles = {
        "front": plane("front", front, wood, (96, 64), 0.3, flat_fill(pale)),
        "chest": plane("chest", chest, wood, (48, 64), 0.2, flat_fill(pale)),
        "cab": plane("cab", cab, wood, (48, 64), 0.3, flat_fill(pale)),
        "end": plane("end", end, wood, (24, 64), 0.1, flat_fill(pale)),
        "top": plane("top", top, wood & (lab == 1), (96, 64), 0.15, flat_fill(pale)),
    }
    images[prefix + "hidden"] = weathered(images[roles["cab"]], 48, 64, 81)
    green = median(image, values, (lab == 2) & opaque)
    _, side_y, side_x, ttop = tarp_faces(p)
    tarp = parts["tarp"]
    roles["tarp_y"] = plane("tarp_y", side_y, tarp, (48, 40), 0.3, flat_fill(green))
    roles["tarp_x"] = plane("tarp_x", side_x, tarp, (40, 40), 0.1, flat_fill(green))
    roles["tarp_top"] = plane("tarp_top", ttop, tarp, (48, 48), 0.2, flat_fill(green))
    # The tub's closed back and base are plain plastic.
    images[prefix + "tarp_hidden"] = swatch(canvas, tarp & (lab == 2), 48, 40, 82,
                                            tolerance=20)
    black = median(image, values, parts["case"] & (lab == 3))
    _, cy, cx, ctop = case_faces(p)
    case = parts["case"]
    roles["case_y"] = plane("case_y", cy, case, (40, 40), 0.3, flat_fill(black))
    roles["case_x"] = plane("case_x", cx, case, (48, 40), 0.3, flat_fill(black))
    roles["case_top"] = plane("case_top", ctop, case, (40, 40), 0.2, flat_fill(black))
    gnome = parts["gnome"]
    tone = lambda mask, fallback: median(image, values, gnome & mask & opaque) \
        if (gnome & mask).any() else fallback
    roles.update({
        "hidden": prefix + "hidden",
        "edge": flat(images, prefix + "edge", tuple(int(c * 0.8) for c in pale)),
        "top_edge": flat(images, prefix + "top_edge",
                         median(image, values, wood & (lab == 1) & (_grid(canvas)[1] < 180)
                                & (_grid(canvas)[1] > 165))),
        "tarp_hidden": prefix + "tarp_hidden",
        "case_plain": flat(images, prefix + "case_plain", black),
        "wheel": flat(images, prefix + "wheel", (28, 30, 28)),
        "light": flat(images, prefix + "light", (200, 30, 30)),
        "boots": flat(images, prefix + "boots", (40, 34, 30)),
        "coat": flat(images, prefix + "coat", tone(lab == 2, (40, 150, 60))),
        "beard": flat(images, prefix + "beard", tone(lab == 5, (230, 230, 225))),
        "hat": flat(images, prefix + "hat", tone(lab == 4, (200, 40, 40))),
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Two-section pale dresser with drawers, a tipped green tub, a garden gnome "
        "and a car battery on top",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
