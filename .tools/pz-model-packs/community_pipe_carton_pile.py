"""Pipe-and-carton junk pile (DylansJunkstacks01_28) built from real parts.

A white chest freezer with a blue lid carries an open cardboard carton;
three steel pipes lie along X across the carton's rim, two below and one
on them, their open ends to +X, and an orange gift box tied with string
stands in the carton behind them. Dimensions are world-space tile units
fitted with source_fit.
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
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_28"
CANVAS = [872, 0, 113, 179, 0, 68, 128, 256]

P = {
    # freezer footprint and height (to the top of its lid)
    "x0": -0.38, "x1": 0.295, "y0": -0.445, "y1": 0.39, "h": 0.8125,
    # carton on the lid: X and Y extent, height
    "cx0": -0.38, "cx1": 0.135, "cy0": -0.4, "cy1": 0.32, "ch": 0.65,
    # pipes: +X end, length, Y of the middle pipe, radius
    "px": 0.1975, "pl": 0.5925, "py": 0.1575, "pr": 0.07,
    # gift box in the carton: X and Y extent, top height above the carton rim
    "ox0": -0.265, "ox1": 0.02, "oy0": -0.32, "oy1": -0.07, "oz": 0.28,
}

LID = 0.06
WALL = 0.012


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _freezer(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.5), max(p["y0"], -0.5), min(p["y1"], 0.5),
            p["h"])


def _carton(p):
    x0, x1, y0, y1, h = _freezer(p)
    a0, a1 = max(p["cx0"], x0), min(p["cx1"], x1)
    b0, b1 = max(p["cy0"], y0), min(p["cy1"], y1)
    return a0, max(a1, a0 + 0.2), b0, max(b1, b0 + 0.2), h, h + max(p["ch"], 0.2)


def _pipes(p):
    """Pipe centres (x0, x1, y, z) and radius: the lower pair lies across the
    carton's rim, the third in their groove."""
    a0, a1, b0, b1, z0, z1 = _carton(p)
    r = min(max(p["pr"], 0.03), 0.12)
    x1 = min(p["px"], 0.5)
    x0 = max(x1 - max(p["pl"], 0.2), -0.5)
    yc = min(max(p["py"], b0 + WALL + 2 * r), b1 - WALL - 2 * r)
    zl = z1 + r
    out = [(x0, x1, yc - r, zl), (x0, x1, yc + r, zl)]
    out.append((x0, x1, yc, out[0][3] + r * math.sqrt(3)))
    return out, r


def _gift(p):
    a0, a1, b0, b1, z0, z1 = _carton(p)
    g0, g1 = max(p["ox0"], a0 + WALL), min(p["ox1"], a1 - WALL)
    k0, k1 = max(p["oy0"], b0 + WALL), min(p["oy1"], b1 - WALL)
    return g0, max(g1, g0 + 0.08), k0, max(k1, k0 + 0.08), z1 - 0.2, z1 + max(p["oz"], 0.03)


def faces(p):
    x0, x1, y0, y1, h = _freezer(p)
    z = h - LID
    side = [(x0, y1, 0), (x1, y1, 0), (x1, y1, z), (x0, y1, z)]
    front = [(x1, y1, 0), (x1, y0, 0), (x1, y0, z), (x1, y1, z)]
    a0, a1, b0, b1, z0, z1 = _carton(p)
    c_y = [(a0, b1, z0), (a1, b1, z0), (a1, b1, z1), (a0, b1, z1)]
    c_x = [(a1, b1, z0), (a1, b0, z0), (a1, b0, z1), (a1, b1, z1)]
    return {"side": side, "front": front, "carton_y": c_y, "carton_x": c_x}


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = _freezer(p)
    m.box(x0, x1, y0, y1, 0, h - LID, "freezer",
          {"*": "enamel", "+y": "side", "+x": "front"})
    m.box(x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, h - LID, h, "freezer", {"*": "lid"})
    a0, a1, b0, b1, z0, z1 = _carton(p)
    m.box(a0, a1, b1 - WALL, b1, z0, z1, "carton", {"*": "card", "+y": "carton_y"})
    m.box(a0, a1, b0, b0 + WALL, z0, z1, "carton", {"*": "card", "+x": "carton_x"})
    m.box(a1 - WALL, a1, b0 + WALL, b1 - WALL, z0, z1, "carton", {"*": "card", "+x": "carton_x"})
    m.box(a0, a0 + WALL, b0 + WALL, b1 - WALL, z0, z1, "carton", {"*": "card"})
    m.box(a0 + WALL, a1 - WALL, b0 + WALL, b1 - WALL, z0, z0 + 0.02, "carton",
          {"*": "card_inside"})
    pipes, r = _pipes(p)
    for px0, px1, py, pz in pipes:
        tyre(m, ((px0 + px1) / 2, py, pz), r, r * 0.8, px1 - px0, "pipes", "pipe", sides=10,
             tilt=math.pi / 2, axis=1)
    start = len(m.faces)
    g0, g1, k0, k1, za, zb = _gift(p)
    m.box(g0, g1, k0, k1, za, zb, "gift", {"*": "gift"})
    view_roles(m, start, "gift", "gift_plain")
    return m


def classify(canvas):
    """1 white, 2 blue, 3 tan card, 4 orange, 5 grey, 6 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (b > r + 30)] = 2
    lab[op & (lab == 0) & (r > g + 50) & (r > b + 80)] = 4
    lab[op & (lab == 0) & (r > b + 30)] = 3
    lab[op & (lab == 0) & (mx >= 175) & (mx - mn < 45)] = 1
    lab[op & (lab == 0) & (mx >= 80)] = 5
    lab[op & (lab == 0)] = 6
    return lab


PIPES = [(19, 92), (24, 81), (36, 81), (68, 95), (77, 105), (77, 123), (58, 127), (19, 112)]
GIFT = [(51, 70), (70, 67), (88, 74), (88, 101), (70, 111), (51, 99)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    _, yy = _grid(canvas)
    pipes = _poly(canvas, PIPES) & opaque & ((lab == 5) | (lab == 6))
    gift = _poly(canvas, GIFT) & opaque & ~pipes & (lab != 3)
    freezer = opaque & ((lab == 1) | (lab == 2) | (yy > 172)) & ~pipes & ~gift
    carton = opaque & ~pipes & ~gift & ~freezer
    return {"freezer": freezer, "carton": carton, "pipes": pipes, "gift": gift}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the pipe-and-carton pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_pipe_carton_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    f = faces(p)
    freezer, carton, gift = parts["freezer"], parts["carton"], parts["gift"]
    white = median(image, values, freezer & (lab == 1) & opaque)
    card = median(image, values, carton & (lab == 3) & opaque)
    roles = {
        "side": plane("side", f["side"], freezer, (64, 64), 0.3, flat_fill(white)),
        "front": plane("front", f["front"], freezer, (64, 64), 0.3, flat_fill(white)),
        "carton_y": plane("carton_y", f["carton_y"], carton, (64, 64), 0.3, flat_fill(card)),
        "carton_x": plane("carton_x", f["carton_x"], carton, (64, 64), 0.3, flat_fill(card)),
    }
    g0, g1, k0, k1, za, zb = _gift(p)
    orange = median(image, values, gift & (lab == 4) & opaque)
    roles["gift"] = plane("gift", view_plane(((g0 + g1) / 2, (k0 + k1) / 2, (za + zb) / 2),
                                             0.3, 0.3), gift, (48, 48), 0.1,
                          flat_fill(orange))
    # Hidden faces: the enamel and card without their prints.
    images[prefix + "enamel"] = swatch(canvas, freezer & (lab == 1), 48, 48, 141, tolerance=14)
    images[prefix + "card"] = swatch(canvas, carton & (lab == 3), 48, 48, 142, tolerance=16)
    roles.update({
        "enamel": prefix + "enamel",
        "card": prefix + "card",
        "card_inside": flat(images, prefix + "card_inside", tuple(int(v * 0.6) for v in card)),
        "lid": flat(images, prefix + "lid", median(image, values, freezer & (lab == 2))),
        "pipe": flat(images, prefix + "pipe",
                     median(image, values, parts["pipes"] & (lab == 5))),
        "gift_plain": flat(images, prefix + "gift_plain", orange),
    })
    return (
        assemble(build(), roles, planes, prefix),
        "White chest freezer with an open carton of steel pipes and a gift box on top",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
