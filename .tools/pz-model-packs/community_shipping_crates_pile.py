"""Shipping-crates junk pile (DylansJunkstacks02_7) built from real parts.

A large open-topped braced wooden crate. A cardboard box sits down in its
-X/+Y corner on the contents, topped with a red toolbox, a dark case, a white
jug, a blue jar and two small boxes; loose planks stand in its back half and
two weathered poles lean on its +Y side. Dimensions are world-space tile
units fitted with source_fit.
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
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks02_7"
CANVAS = [0, 831, 113, 178, 13, 73, 128, 256]

P = {
    # crate footprint and height
    "x0": -0.43, "x1": 0.4525, "y0": -0.49, "y1": 0.3325, "h": 1.09,
    # cardboard box in the crate: footprint and top height
    "bx0": -0.29, "bx1": 0.16, "by0": -0.225, "by1": 0.255, "bz": 1.5275,
    # planks: first plank X, their Y and top height
    "px": 0.0, "py": -0.25, "ph": 1.5175,
    # poles: X of the two poles and how far out their feet stand (Y)
    "qx": 0.21, "qy": 0.4575,
    # items on the box: scale
    "isz": 1.015,
}

T = 0.03      # crate board thickness
SINK = 0.3    # how far the box sits down inside the crate


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _crate(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.5), max(p["y0"], -0.5), min(p["y1"], 0.5),
            p["h"])


def _box(p):
    """Cardboard box extent: inside the crate, sitting on its contents."""
    x0, x1, y0, y1, h = _crate(p)
    bx0 = max(p["bx0"], x0 + T + 0.005)
    bx1 = min(p["bx1"], x1 - T - 0.005)
    by0 = max(p["by0"], y0 + T + 0.005)
    by1 = min(p["by1"], y1 - T - 0.005)
    return bx0, bx1, by0, by1, h - SINK, max(p["bz"], h + 0.05)


def _planks(p):
    """Planks (x0, x1, y0, y1, z1) standing in the crate behind the box."""
    x0, x1, y0, y1, h = _crate(p)
    b = _box(p)
    out = []
    for k, (dy, tall) in enumerate(((0.0, 0.9), (0.03, 0.95), (0.06, 1.0), (0.09, 0.97))):
        a = max(p["px"], b[1] + 0.01) + k * 0.1
        a = min(a, x1 - T - 0.14)
        y = min(max(p["py"] + dy, y0 + T + 0.005), y1 - T - 0.03)
        out.append((a, a + 0.13, y, y + 0.025, 0.06 + (p["ph"] - 0.06) * tall))
    return out


def faces(p):
    """Rectified faces: crate +Y and +X, box +Y, +X and top."""
    x0, x1, y0, y1, h = _crate(p)
    cy = [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)]
    cx = [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)]
    a0, a1, b0, b1, z0, z1 = _box(p)
    box_y = [(a0, b1, z0), (a1, b1, z0), (a1, b1, z1), (a0, b1, z1)]
    box_x = [(a1, b1, z0), (a1, b0, z0), (a1, b0, z1), (a1, b1, z1)]
    box_top = [(a0, b1, z1), (a1, b1, z1), (a1, b0, z1), (a0, b0, z1)]
    return cy, cx, box_y, box_x, box_top


def _items(p):
    """Items on the box top: (x0, x1, y0, y1, height, role)."""
    x0, x1, y0, y1, _, z = _box(p)
    s = p["isz"]
    w, d = x1 - x0, y1 - y0
    return [
        (x0 + 0.02, x0 + w * 0.62, y1 - d * 0.5, y1 - 0.02, 0.11 * s, "red"),
        (x0 + w * 0.2, x1 - 0.03, y0 + d * 0.32, y1 - d * 0.5, 0.08 * s, "case"),
        (x0 + 0.02, x0 + w * 0.35, y0 + 0.04, y0 + d * 0.35, 0.1 * s, "card_plain"),
        (x0 + w * 0.55, x1 - 0.02, y0 + 0.02, y0 + d * 0.3, 0.14 * s, "card_plain"),
        (x0 + w * 0.15, x0 + w * 0.55, y0 + d * 0.1, y0 + d * 0.32, 0.26 * s, "jug"),
    ]


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = _crate(p)
    inner = {"*": "inside"}
    m.box(x0, x1, y0, y1, 0, 0.06, "crate", {"*": "rim"})
    m.box(x0, x1, y1 - T, y1, 0, h, "crate", {**inner, "+y": "crate_y", "+z": "rim",
                                              "+x": "rim", "-x": "rim"})
    m.box(x0, x1, y0, y0 + T, 0, h, "crate", {**inner, "-y": "crate_hidden", "+z": "rim",
                                              "+x": "rim", "-x": "rim"})
    m.box(x1 - T, x1, y0 + T, y1 - T, 0, h, "crate", {**inner, "+x": "crate_x", "+z": "rim"})
    m.box(x0, x0 + T, y0 + T, y1 - T, 0, h, "crate", {**inner, "-x": "crate_hidden",
                                                      "+z": "rim"})
    # Contents fill the crate up to the box's base.
    a0, a1, b0, b1, z0, z1 = _box(p)
    m.box(x0 + T, x1 - T, y0 + T, y1 - T, 0.06, z0, "crate", {"*": "inside"})
    m.box(a0, a1, b0, b1, z0, z1, "box",
          {"*": "card_hidden", "+y": "box_y", "+x": "box_x", "+z": "box_top"})
    for ix0, ix1, iy0, iy1, ih, role in _items(p):
        m.box(ix0, ix1, iy0, iy1, z1, z1 + ih, "items", {"*": role})
    jx, jy = a0 + (a1 - a0) * 0.75, b0 + (b1 - b0) * 0.6
    m.cylinder((jx, jy, z1), (jx, jy, z1 + 0.12 * p["isz"]), 0.04, "items", "jar", sides=10,
               cap_role="case")
    for px0, px1, py0, py1, top in _planks(p):
        m.box(px0, px1, py0, py1, z0, top, "planks", {"*": "plank", "+y": "plank_y"})
    # Two poles lean from the floor onto the crate's +Y top edge.
    fy = min(max(p["qy"], y1 + 0.05), 0.5)
    for k, dx in enumerate((0.0, 0.07)):
        qx = min(max(p["qx"] + dx, x0 + 0.05), x1 - 0.05)
        m.cylinder((qx, fy, 0), (qx, y1 + 0.03, h + 0.08), 0.03, "poles", "pole", sides=6)
    return m


def classify(canvas):
    """1 wood, 2 cardboard, 3 grey, 4 red, 5 white/blue, 6 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 50) & (r > b + 50) & (g < 90)] = 4
    lab[op & (lab == 0) & ((b > r + 15) | (mn >= 175))] = 5
    lab[op & (lab == 0) & (mx < 60)] = 6
    lab[op & (lab == 0) & (r > b + 45) & (g > b + 25) & (mx >= 150)] = 2
    lab[op & (lab == 0) & (r > b + 35)] = 1
    lab[op & (lab == 0)] = 3
    return lab


BOX = [(29, 98), (50, 104), (88, 92), (88, 148), (62, 158), (49, 158), (29, 140)]
ITEMS = [(31, 88), (44, 82), (49, 73), (66, 73), (66, 82), (87, 82), (88, 100),
         (60, 118), (39, 110), (31, 102)]
POLES = [(46, 148), (64, 146), (64, 250), (40, 250)]
PLANKS = [(70, 128), (76, 120), (108, 106), (116, 104), (116, 133), (74, 152), (70, 152)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    items = _poly(canvas, ITEMS) & opaque & ((lab != 2) | (_grid(canvas)[1] < 100))
    box = _poly(canvas, BOX) & opaque & ~items
    planks = _poly(canvas, PLANKS) & opaque & ~box & ~items
    poles = _poly(canvas, POLES) & opaque & (lab == 3) & ~box
    crate = opaque & ~items & ~box & ~planks & ~poles
    return {"crate": crate, "box": box, "items": items, "planks": planks, "poles": poles}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the shipping-crates pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_shipping_crates_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    crate = parts["crate"]
    wood = median(image, values, crate & (lab == 1) & opaque)
    cy, cx, box_y, box_x, box_top = faces(p)
    roles = {
        "crate_y": plane("crate_y", cy, crate, (96, 128), 0.3, flat_fill(wood)),
        "crate_x": plane("crate_x", cx, crate, (96, 128), 0.3, flat_fill(wood)),
    }
    images[prefix + "crate_hidden"] = weathered(images[roles["crate_x"]], 96, 128, 41)
    box = parts["box"]
    card = median(image, values, box & opaque)
    roles["box_y"] = plane("box_y", box_y, box, (40, 48), 0.2, flat_fill(card))
    roles["box_x"] = plane("box_x", box_x, box, (48, 48), 0.2, flat_fill(card))
    roles["box_top"] = plane("box_top", box_top, box | parts["items"], (40, 48), 0.05,
                             flat_fill(card))
    images[prefix + "card_hidden"] = swatch(canvas, box, 40, 48, 42, tolerance=16)
    items = parts["items"]
    plank = median(image, values, parts["planks"] & (lab == 1) & opaque)
    images[prefix + "plank_y"] = swatch(canvas, parts["planks"] & (lab == 1), 16, 64, 43,
                                        tolerance=24)

    def tone(mask, fallback):
        sel = items & mask & opaque
        return median(image, values, sel) if sel.any() else fallback

    roles.update({
        "crate_hidden": prefix + "crate_hidden",
        "inside": flat(images, prefix + "inside", tuple(int(v * 0.55) for v in wood)),
        "rim": flat(images, prefix + "rim", wood),
        "card_hidden": prefix + "card_hidden",
        "card_plain": flat(images, prefix + "card_plain", tone(lab == 2, (196, 150, 100))),
        "red": flat(images, prefix + "red", tone(lab == 4, (140, 40, 40))),
        "case": flat(images, prefix + "case", tone(lab == 6, (40, 46, 52))),
        "jug": flat(images, prefix + "jug", (214, 218, 228)),
        "jar": flat(images, prefix + "jar", tone((lab == 5) & ~(canvas[..., 0] > 170),
                                                 (70, 80, 150))),
        "plank": flat(images, prefix + "plank", tuple(int(v * 0.8) for v in plank)),
        "plank_y": prefix + "plank_y",
        "pole": flat(images, prefix + "pole",
                     median(image, values, parts["poles"] & opaque)),
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Open wooden crate with loose planks, leaning poles and a cardboard box "
        "topped with a toolbox, a case, a jug and small boxes",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
