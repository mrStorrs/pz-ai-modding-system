"""Wicker-armchair junk pile (DylansJunkstacks01_57) built from real parts.

Three wooden pallets stacked on the floor, each a deck of slats on three
stringers, with a string of red, white and blue bunting hung along the two
visible top edges. A wicker armchair stands on them facing east: short dark
legs, woven sides, rolled arms, a back and grey seat and back cushions, with a
green bottle, a brown bottle and a can on the seat. Dimensions are world-space
tile units fitted with source_fit.
"""

import math

import numpy as np

from fitted_parts import (
    Model,
    assemble,
    bottle,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_57"
CANVAS = [258, 0, 126, 164, 0, 88, 128, 256]

P = {
    # pallet stack footprint and height of one pallet
    "px0": -0.48, "px1": 0.48, "py0": -0.48, "py1": 0.48, "ph": 0.22,
    # bunting: how far each flag hangs
    "fd": 0.52,
    # armchair footprint, leg height, seat height above the legs
    "ax0": -0.4675, "ax1": 0.33, "ay0": -0.435, "ay1": 0.3875, "al": 0.11, "as": 0.3375,
    # arm width and height above the seat, back thickness and height
    "aw": 0.0825, "ah": 0.2425, "bt": 0.07, "bh": 0.375,
    # bottles on the seat: green and brown bottle and the can (x, y)
    "g1x": -0.005, "g1y": -0.21, "g2x": 0.0775, "g2y": -0.235, "cnx": 0.125, "cny": -0.0075,
}

# Flag colours along each edge, left to right in the sprite.
FLAGS_Y = ("red", "white", "blue")
FLAGS_X = ("blue", "white", "red")


PALLETS = 3


def pallet_top(p=P):
    return PALLETS * p["ph"]


def flags(p=P):
    """Bunting triangles: (points, colour) along the +Y then the +X top edge."""
    x0, x1, y0, y1 = p["px0"], p["px1"], p["py0"], p["py1"]
    top = pallet_top(p) - 0.01
    d = p["fd"]
    out = []
    o = 0.012
    n = len(FLAGS_Y)
    for i, colour in enumerate(FLAGS_Y):
        a = x0 + (x1 - x0) * i / n + 0.02
        b = x0 + (x1 - x0) * (i + 1) / n - 0.02
        sag = 0.012 * math.sin(math.pi * (i + 0.5) / n)
        out.append(([(a, y1 + o, top - sag), ((a + b) / 2, y1 + o, top - sag - d),
                     (b, y1 + o, top - sag)], colour, (0, 1, 0)))
    for i, colour in enumerate(FLAGS_X):
        a = y1 - (y1 - y0) * i / n - 0.02
        b = y1 - (y1 - y0) * (i + 1) / n + 0.02
        sag = 0.012 * math.sin(math.pi * (i + 0.5) / n)
        out.append(([(x1 + o, a, top - sag), (x1 + o, (a + b) / 2, top - sag - d),
                     (x1 + o, b, top - sag)], colour, (1, 0, 0)))
    return out


def build(p=P):
    m = Model()
    x0, x1, y0, y1, ph = p["px0"], p["px1"], p["py0"], p["py1"], p["ph"]
    wood = {"*": "wood_plain", "+x": "pallet_x", "+y": "pallet_y", "+z": "deck_top"}
    t = 0.035
    sw = 0.1
    for k in range(PALLETS):
        z = k * ph
        # Three stringers along X under a deck of slats running along Y.
        for yc in (y0 + sw / 2, (y0 + y1) / 2, y1 - sw / 2):
            m.box(x0 + 0.01, x1 - 0.01, yc - sw / 2, yc + sw / 2, z, z + ph - t,
                  "pallet", wood)
        n = 6
        gap = 0.035
        width = ((x1 - x0) - gap * (n - 1)) / n
        for i in range(n):
            a = x0 + i * (width + gap)
            m.box(a, a + width, y0, y1, z + ph - t, z + ph, "pallet", wood)
    for pts, colour, nrm in flags(p):
        m.quad(pts, "flags", "flag_" + colour, None, nrm)
    # Armchair on the pallets.
    base = pallet_top(p)
    a0, a1, b0, b1 = p["ax0"], p["ax1"], p["ay0"], p["ay1"]
    al, sh = p["al"], p["as"]
    for x in (a0 + 0.04, a1 - 0.04):
        for y in (b0 + 0.04, b1 - 0.04):
            m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, base, base + al, "chair",
                  {"*": "leg"})
    seat = base + al + sh
    aw, ah, bt, bh = p["aw"], p["ah"], p["bt"], p["bh"]
    wick = {"*": "wicker_plain", "+x": "wicker_x", "+y": "wicker_y"}
    # Body under the seat.
    m.box(a0, a1, b0 + aw, b1 - aw, base + al, seat - 0.08, "chair", wick)
    # Sides with the arms on top; the arm roll is a cylinder along X.
    r = aw / 2
    for ya, yb in ((b1 - aw, b1), (b0, b0 + aw)):
        m.box(a0 + bt * 0.5, a1, ya, yb, base + al, seat + ah - r, "chair", wick)
        m.cylinder((a0 + bt * 0.5, (ya + yb) / 2, seat + ah - r),
                   (a1 + 0.01, (ya + yb) / 2, seat + ah - r), r * 1.08, "chair",
                   "wicker_roll", sides=10)
    # Back.
    m.box(a0, a0 + bt, b0, b1, base + al, seat + bh, "chair",
          {"*": "wicker_plain", "+y": "wicker_y", "+x": "wicker_plain"})
    # Grey seat and back cushions.
    grey = {"*": "cushion", "+z": "cushion_top"}
    m.box(a0 + bt, a1 - 0.02, b0 + aw, b1 - aw, seat - 0.08, seat, "cushion", grey)
    m.box(a0 + bt, a0 + bt + 0.12, b0 + aw, b1 - aw, seat, seat + bh - 0.04, "cushion",
          {"*": "cushion", "+x": "cushion_back"})
    # Bottles and a can on the seat.
    bottle(m, p["g1x"], p["g1y"], seat, 0.03, 0.3, "bottles", "green_glass",
           cap_role="cap")
    bottle(m, p["g2x"], p["g2y"], seat, 0.045, 0.22, "bottles", "brown_glass",
           cap_role="cap")
    m.cylinder((p["cnx"], p["cny"], seat), (p["cnx"], p["cny"], seat + 0.1), 0.04,
               "bottles", "can", sides=10)
    return m


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _below_deck(canvas):
    """Pixels below the pallet stack's top-front edges on the sprite."""
    xx, yy = _grid(canvas)
    edge = np.where(xx <= 60, 173 + (xx - 2) * (199 - 173) / 58,
                    199 + (xx - 60) * (169 - 199) / 63)
    return yy >= edge


def classify(canvas):
    """1 wood/wicker, 2 grey cushion, 3 red, 4 white, 5 blue, 6 bottle, 7 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 200
    xx, yy = _grid(canvas)
    lab = np.zeros(r.shape, int)
    lab[op & (r > 140) & (r > g + 70)] = 3
    lab[op & (lab == 0) & (b > r + 40)] = 5
    lab[op & (lab == 0) & (mx > 180) & (mx - mn < 35) & (yy > 165)] = 4
    bottles = (xx >= 64) & (xx <= 92) & (yy >= 88) & (yy <= 146)
    lab[op & (lab == 0) & bottles & ((mx - mn >= 12) | (mx > 170))] = 6
    lab[op & (lab == 0) & (mx - mn < 14) & (mx > 50) & ~_below_deck(canvas)] = 2
    lab[op & (lab == 0)] = 1
    return lab


def masks(canvas):
    lab = classify(canvas)
    below = _below_deck(canvas)
    return {
        "pallet": (lab == 1) & below,
        "flags": (lab == 3) | (lab == 4) | (lab == 5),
        "chair": (lab == 1) & ~below,
        "cushion": lab == 2,
        "bottles": lab == 6,
    }


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the wicker-chair pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    lab = classify(canvas)
    parts = masks(canvas)
    opaque = canvas[..., 3] >= 200
    p = P
    prefix = "salvage_wicker_chair_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, ph = p["px0"], p["px1"], p["py0"], p["py1"], p["ph"]
    top = pallet_top(p)
    wood = median(image, values, parts["pallet"] & opaque)
    pallet_y = plane("pallet_y", [(x0, y1, 0), (x1, y1, 0), (x1, y1, top), (x0, y1, top)],
                     parts["pallet"], (96, 32), 0.25, flat_fill(wood))
    pallet_x = plane("pallet_x", [(x1, y1, 0), (x1, y0, 0), (x1, y0, top), (x1, y1, top)],
                     parts["pallet"], (96, 32), 0.25, flat_fill(wood))
    images[prefix + "wood_plain"] = weathered(images[pallet_y], 64, 32, 61)
    images[prefix + "deck_top"] = swatch(canvas, parts["pallet"], 64, 64, 62)
    a0, a1, b0, b1 = p["ax0"], p["ax1"], p["ay0"], p["ay1"]
    seat = top + p["al"] + p["as"]
    aw, ah = p["aw"], p["ah"]
    wick = median(image, values, parts["chair"] & opaque)
    wicker_y = plane("wicker_y", [(a0, b1, top), (a1, b1, top), (a1, b1, seat + ah),
                                  (a0, b1, seat + ah)], parts["chair"], (72, 48), 0.25,
                     flat_fill(wick))
    wicker_x = plane("wicker_x", [(a1, b1, top), (a1, b0, top), (a1, b0, seat + ah),
                                  (a1, b1, seat + ah)], parts["chair"], (72, 48), 0.1,
                     flat_fill(wick))
    images[prefix + "wicker_plain"] = weathered(images[wicker_y], 48, 48, 63)
    images[prefix + "wicker_roll"] = swatch(canvas, parts["chair"], 48, 24, 64,
                                            box=(0, 128, 0, 140))
    grey = median(image, values, parts["cushion"] & opaque)
    cushion_top = plane("cushion_top", [(a0, b0, seat), (a1, b0, seat), (a1, b1, seat),
                                        (a0, b1, seat)], parts["cushion"], (48, 48), 0.1,
                        flat_fill(grey))
    bt, bh = p["bt"], p["bh"]
    bx = a0 + bt + 0.12
    cushion_back = plane("cushion_back", [(bx, b1, seat), (bx, b0, seat),
                                          (bx, b0, seat + bh), (bx, b1, seat + bh)],
                         parts["cushion"], (48, 40), 0.1, flat_fill(grey))
    images[prefix + "cushion"] = swatch(canvas, parts["cushion"], 32, 32, 65)
    roles = {
        "pallet_x": pallet_x, "pallet_y": pallet_y, "wood_plain": prefix + "wood_plain",
        "deck_top": prefix + "deck_top",
        "leg": flat(images, prefix + "leg", (51, 37, 38)),
        "wicker_x": wicker_x, "wicker_y": wicker_y, "wicker_plain": prefix + "wicker_plain",
        "wicker_roll": prefix + "wicker_roll",
        "cushion": prefix + "cushion", "cushion_top": cushion_top,
        "cushion_back": cushion_back,
        "green_glass": flat(images, prefix + "green_glass", (86, 112, 84)),
        "brown_glass": flat(images, prefix + "brown_glass", (176, 108, 46)),
        "cap": flat(images, prefix + "cap", (60, 50, 40)),
        "can": flat(images, prefix + "can", (70, 120, 80)),
    }
    for colour, label in (("red", 3), ("white", 4), ("blue", 5)):
        cloth = (lab == label) & opaque
        roles["flag_" + colour] = prefix + "flag_" + colour
        images[prefix + "flag_" + colour] = swatch(canvas, cloth, 16, 24, 66 + label,
                                                   tolerance=40)
    return (
        assemble(build(), roles, planes, prefix),
        "Wicker armchair with grey cushions on three stacked pallets hung with red, "
        "white and blue bunting, bottles and a can on the seat",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
