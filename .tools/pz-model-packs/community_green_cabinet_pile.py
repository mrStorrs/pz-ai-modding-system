"""Green-cabinet junk pile (DylansJunkstacks01_26) built from real parts.

A green steel cabinet with a slatted grille and an open bottom bay on its +Y
side and stickers on its +X door carries, on its top, a striped wall clock
lying face up under a pale tray raised on four thin posts; a cardboard
carton with an orange box on it sits on the tray. The clutter on top takes
the sprite through a plane square to the view. Dimensions are world-space
tile units fitted with source_fit.
"""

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
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_26"
CANVAS = [126, 280, 123, 217, 5, 39, 128, 256]

P = {
    # cabinet footprint and height
    "x0": -0.4475, "x1": 0.4425, "y0": -0.2325, "y1": 0.465, "h": 1.5175,
    # clock on the top: centre and radius
    "cx": 0.0275, "cy": 0.175, "cr": 0.275,
    # tray: X and Y extent and height above the cabinet top
    "tx0": -0.4275, "tx1": 0.2775, "ty0": -0.2325, "ty1": 0.425, "tz": 0.1975,
    # carton on the tray: X and Y extent, height; orange box height
    "kx0": -0.2075, "kx1": 0.2, "ky0": -0.0775, "ky1": 0.24, "kh": 0.32, "oh": 0.2,
}

CLOCK_H = 0.07
TRAY_T = 0.02


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _cabinet(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.5), max(p["y0"], -0.5), min(p["y1"], 0.5),
            p["h"])


def _tray(p):
    """Tray extent, inside the tile, at least clear of the clock."""
    _, _, _, _, h = _cabinet(p)
    a0, a1 = max(p["tx0"], -0.5), min(p["tx1"], 0.5)
    b0, b1 = max(p["ty0"], -0.5), min(p["ty1"], 0.5)
    z0 = h + max(p["tz"], CLOCK_H + 0.03)
    return a0, max(a1, a0 + 0.2), b0, max(b1, b0 + 0.2), z0, z0 + TRAY_T


def _carton(p):
    a0, a1, b0, b1, _, z = _tray(p)
    k0, k1 = max(p["kx0"], a0), min(p["kx1"], a1)
    l0, l1 = max(p["ky0"], b0), min(p["ky1"], b1)
    k1, l1 = max(k1, k0 + 0.1), max(l1, l0 + 0.1)
    z1 = z + max(p["kh"], 0.08)
    return k0, k1, l0, l1, z, z1, z1 + max(p["oh"], 0.05)


def _clock(p):
    x0, x1, y0, y1, h = _cabinet(p)
    r = min(p["cr"], (x1 - x0) / 2, (y1 - y0) / 2)
    return min(max(p["cx"], x0 + r), x1 - r), min(max(p["cy"], y0 + r), y1 - r), r


def cabinet_faces(p):
    x0, x1, y0, y1, h = _cabinet(p)
    side = [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)]
    front = [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)]
    top = [(x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h)]
    return side, front, top


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = _cabinet(p)
    m.box(x0, x1, y0, y1, 0, h, "cabinet",
          {"*": "green", "+y": "side", "+x": "front", "+z": "top"})
    start = len(m.faces)
    cx, cy, r = _clock(p)
    m.cylinder((cx, cy, h), (cx, cy, h + CLOCK_H), r, "clutter", "clutter", sides=16)
    a0, a1, b0, b1, z0, z1 = _tray(p)
    # Posts at the tray corners, standing on the cabinet top where it reaches.
    for px in (a0 + 0.03, a1 - 0.03):
        for py in (b0 + 0.03, b1 - 0.03):
            qx, qy = min(max(px, x0 + 0.02), x1 - 0.02), min(max(py, y0 + 0.02), y1 - 0.02)
            m.box(qx - 0.012, qx + 0.012, qy - 0.012, qy + 0.012, h, z0, "clutter",
                  {"*": "clutter"})
    m.box(a0, a1, b0, b1, z0, z1, "clutter", {"*": "clutter"})
    k0, k1, l0, l1, za, zb, zc = _carton(p)
    m.box(k0, k1, l0, l1, za, zb, "clutter", {"*": "clutter"})
    m.box(k0 + 0.01, k1 - 0.01, l0 + 0.01, l1 - 0.01, zb, zc, "clutter", {"*": "clutter"})
    view_roles(m, start, "clutter", "card")
    return m


def classify(canvas):
    """1 green, 2 orange, 3 brown card, 4 pale/white, 5 grey-violet grille, 6 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (g > r + 8) & (g > b + 3)] = 1
    lab[op & (lab == 0) & (r > g + 50) & (mx >= 150)] = 2
    lab[op & (lab == 0) & (r > b + 35)] = 3
    lab[op & (lab == 0) & (mx >= 180)] = 4
    lab[op & (lab == 0) & (mx >= 80)] = 5
    lab[op & (lab == 0)] = 6
    return lab


CLUTTER = [(8, 82), (36, 62), (36, 38), (78, 38), (78, 64), (96, 88), (96, 112), (80, 112),
           (78, 120), (62, 128), (32, 122), (27, 112), (8, 112)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    clutter = _poly(canvas, CLUTTER) & opaque & (lab != 1)
    cabinet = opaque & ~clutter
    return {"cabinet": cabinet, "clutter": clutter}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the green-cabinet pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_green_cabinet_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    cabinet, clutter = parts["cabinet"], parts["clutter"]
    green = median(image, values, cabinet & (lab == 1) & opaque)
    side, front, top = cabinet_faces(p)
    card = swatch(canvas, clutter & (lab == 3), 32, 32, 111, tolerance=20)
    x0, x1, y0, y1, h = _cabinet(p)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h + 0.25)
    roles = {
        "side": plane("side", side, cabinet, (64, 128), 0.3, flat_fill(green)),
        "front": plane("front", front, cabinet, (64, 128), 0.3, flat_fill(green)),
        "top": plane("top", top, cabinet, (64, 64), 0.1, flat_fill(green)),
        "clutter": plane("clutter", view_plane(centre, 0.55, 0.5), clutter, (96, 96), 0.05,
                         card),
    }
    # Hidden panels: plain green from the door, without its stickers.
    images[prefix + "green"] = swatch(canvas, cabinet & (lab == 1), 48, 96, 112, tolerance=14)
    images[prefix + "card"] = card
    roles.update({"green": prefix + "green", "card": prefix + "card"})
    return (
        assemble(build(), roles, planes, prefix),
        "Green steel cabinet with a clock under a raised tray of boxes on top",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
