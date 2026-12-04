"""Medical-cart junk pile (DylansJunkstacks01_61) built from real parts.

A table with floor rails between its four legs carrying a grey bin, a white medical
box with stickers standing on the bin, an orange item and a grey rag on its
lid, and an overbed-style steel side tray on a single post with a floor bar
off the table's -Y side, with a blue item on it. Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np

from fitted_parts import (
    Model,
    assemble,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_61"
CANVAS = [127, 332, 121, 137, 7, 114, 128, 256]

P = {
    # table footprint and top height
    "cx0": -0.4075, "cx1": 0.37, "cy0": -0.0175, "cy1": 0.49, "cz": 0.335,
    # bin insets from the table edges (-X, +X, -Y, +Y) and its height
    "bi0": 0.09, "bi1": 0.0425, "bj0": 0.0375, "bj1": 0.045, "bh": 0.5925,
    # white box on the bin: overhang past the bin and height
    "wo": 0.02, "wh": 0.315,
    # side tray off the -Y side: far Y edge, height, X extent, post X, base length
    "ty": -0.4725, "tz": 0.735, "tx0": -0.1525, "tx1": 0.36, "tp": 0.1825, "tb": 0.3,
    # orange item on the lid (x, y, size)
    "ox": -0.1825, "oy": 0.19, "os": 0.095,
}


RIM = 0.06


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _layout(p):
    """Platform, bin and box extents: ((x0, x1, y0, y1, z0, z1), ...)."""
    c0, c1, d0, d1, cz = p["cx0"], p["cx1"], p["cy0"], p["cy1"], p["cz"]
    deck = (c0, c1, d0, d1, cz - 0.03, cz)
    b = (c0 + p["bi0"], c1 - p["bi1"], d0 + p["bj0"], d1 - p["bj1"], cz, cz + p["bh"])
    o = p["wo"]
    w = (b[0] - o, b[1] + o, b[2] - o, b[3] + o, b[5], b[5] + p["wh"])
    return deck, b, w


def build(p=P):
    m = Model()
    deck, b, w = _layout(p)
    r = 0.016
    for x in (deck[0] + 0.03, deck[1] - 0.03):
        for y in (deck[2] + 0.03, deck[3] - 0.03):
            m.cylinder((x, y, 0.0), (x, y, deck[4]), r, "cart", "steel", sides=6)
    # Floor rails joining the legs.
    lx0, lx1, ly0, ly1 = deck[0] + 0.03, deck[1] - 0.03, deck[2] + 0.03, deck[3] - 0.03
    for a, b_ in (((lx0, ly0), (lx1, ly0)), ((lx0, ly1), (lx1, ly1)),
                  ((lx0, ly0), (lx0, ly1)), ((lx1, ly0), (lx1, ly1))):
        m.cylinder((a[0], a[1], 0.02), (b_[0], b_[1], 0.02), r, "cart", "steel", sides=6)
    m.box(*deck, "cart", {"*": "deck_plain", "+y": "deck_edge", "+x": "deck_edge",
                          "+z": "deck_top"})
    m.box(b[0], b[1], b[2], b[3], b[4], b[5] - RIM, "cart",
          {"*": "bin_plain", "+y": "bin_y", "+x": "bin_x"})
    m.box(b[0] - 0.008, b[1] + 0.008, b[2] - 0.008, b[3] + 0.008, b[5] - RIM, b[5], "cart",
          {"*": "rim"})
    # Box: body with a lid lip.
    lid = 0.04
    m.box(w[0], w[1], w[2], w[3], w[4], w[5] - lid, "box",
          {"*": "box_plain", "+y": "box_y", "+x": "box_x"})
    m.box(w[0] - 0.01, w[1] + 0.01, w[2] - 0.01, w[3] + 0.01, w[5] - lid, w[5], "box",
          {"*": "box_plain", "+y": "box_lid", "+x": "box_lid", "+z": "box_top"})
    # Side tray on a post: the post stands under the tray's far end.
    ty, tz, t0, t1 = p["ty"], p["tz"], p["tx0"], p["tx1"]
    m.box(t0, t1, ty, deck[2], tz - 0.025, tz, "tray",
          {"*": "steel", "+z": "tray_top"})
    # One post under the tray's far edge on a floor bar with casters.
    tp, tb = p["tp"], p["tb"]
    m.box(tp - 0.022, tp + 0.022, ty + 0.02, ty + 0.064, 0.04, tz - 0.025, "tray",
          {"*": "steel"})
    m.box(tp - 0.025, tp + 0.025, ty, ty + tb, 0.02, 0.05, "tray", {"*": "steel"})
    for y in (ty + 0.03, ty + tb - 0.03):
        m.cylinder((tp - 0.02, y, 0.02), (tp + 0.02, y, 0.02), 0.022, "tray", "rubber",
                   sides=8)
    # Blue item on the tray and the orange item with a rag on the box lid.
    m.box(t0 + 0.06, t1 - 0.08, ty + 0.05, ty + 0.2, tz, tz + 0.05, "tray",
          {"*": "blue"})
    ox, oy, s = p["ox"], p["oy"], p["os"]
    m.box(ox - s, ox + s, oy - s * 0.8, oy + s * 0.8, w[5], w[5] + 0.03, "items",
          {"*": "rag"})
    m.box(ox - s * 0.6, ox + s * 0.4, oy - s * 0.5, oy + s * 0.5, w[5] + 0.03,
          w[5] + 0.03 + s * 0.9, "items", {"*": "orange"})
    return m


def classify(canvas):
    """1 white box, 2 sticker colours, 3 grey, 4 blue, 5 orange, 6 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (b > r + 25)] = 4
    lab[op & (lab == 0) & (r > g + 40) & (r > 120)] = 5
    lab[op & (lab == 0) & (mx >= 160) & (mx - mn < 45)] = 1
    lab[op & (lab == 0) & (mx - mn >= 45)] = 2
    lab[op & (lab == 0) & (mx >= 70)] = 3
    lab[op & (lab == 0)] = 6
    return lab


def masks(canvas):
    lab = classify(canvas)
    xx, yy = _grid(canvas)
    side = xx >= 86
    top_items = (lab == 5) | ((yy < 132) & (xx < 50) & (lab == 3))
    box = (yy < 170) & ~side & (lab > 0) & ~top_items
    return {
        "box": box,
        "cart": (yy >= 170) & ~side & (lab > 0) & (lab != 4),
        "tray": side & (lab > 0),
        "items": top_items,
    }


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the medical-cart pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_medical_cart_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    deck, b, w = _layout(p)
    lid = 0.04
    white = median(image, values, parts["box"] & (lab == 1) & opaque)
    box_px = parts["box"] & (lab != 6)
    box_y = plane("box_y", [(w[0], w[3], w[4]), (w[1], w[3], w[4]), (w[1], w[3], w[5] - lid),
                            (w[0], w[3], w[5] - lid)], box_px, (64, 40), 0.3,
                  flat_fill(white))
    box_x = plane("box_x", [(w[1], w[3], w[4]), (w[1], w[2], w[4]), (w[1], w[2], w[5] - lid),
                            (w[1], w[3], w[5] - lid)], box_px, (56, 40), 0.3,
                  flat_fill(white))
    box_top = plane("box_top", [(w[0], w[2], w[5]), (w[1], w[2], w[5]), (w[1], w[3], w[5]),
                                (w[0], w[3], w[5])], parts["box"], (56, 56), 0.2,
                    flat_fill(white))
    clean = parts["box"] & (lab == 1)
    images[prefix + "box_plain"] = swatch(canvas, clean, 48, 40, 91)
    bin_px = parts["cart"] & (lab == 3)
    grey = median(image, values, bin_px & opaque)
    top = b[5] - RIM
    bin_y = plane("bin_y", [(b[0], b[3], b[4]), (b[1], b[3], b[4]), (b[1], b[3], top),
                            (b[0], b[3], top)], bin_px, (56, 40), 0.25, flat_fill(grey))
    bin_x = plane("bin_x", [(b[1], b[3], b[4]), (b[1], b[2], b[4]), (b[1], b[2], top),
                            (b[1], b[3], top)], bin_px, (48, 40), 0.25, flat_fill(grey))
    images[prefix + "bin_plain"] = weathered(images[bin_y], 48, 40, 92)
    steel = median(image, values, parts["tray"] & (lab == 3) & opaque)
    roles = {
        "box_y": box_y, "box_x": box_x, "box_top": box_top,
        "box_plain": prefix + "box_plain",
        "box_lid": flat(images, prefix + "box_lid", tuple(int(c * 0.92) for c in white)),
        "bin_y": bin_y, "bin_x": bin_x, "bin_plain": prefix + "bin_plain",
        "deck_top": flat(images, prefix + "deck_top", grey),
        "deck_edge": flat(images, prefix + "deck_edge", (200, 198, 184)),
        "deck_plain": flat(images, prefix + "deck_plain", tuple(int(c * 0.7) for c in grey)),
        "steel": flat(images, prefix + "steel", steel),
        "tray_top": prefix + "tray_top",
        "rubber": flat(images, prefix + "rubber", (40, 38, 38)),
        "rim": flat(images, prefix + "rim", (28, 27, 28)),
        "blue": flat(images, prefix + "blue", median(image, values, (lab == 4) & opaque)),
        "rag": flat(images, prefix + "rag", (174, 172, 162)),
        "orange": flat(images, prefix + "orange", median(image, values, (lab == 5) & opaque)),
    }
    images[prefix + "tray_top"] = swatch(canvas, parts["tray"] & (lab == 3), 32, 32, 93)
    return (
        assemble(build(), roles, planes, prefix),
        "Wheeled platform with a grey bin and a stickered white medical box, "
        "a steel side tray with a blue item, and odds on the lid",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
