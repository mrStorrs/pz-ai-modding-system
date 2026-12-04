"""Generator-table junk pile (DylansJunkstacks01_50) built from real parts.

A white generator (red sockets and a grip on its +X face) carries one end of
a square board; a bent yellow pipe on a round foot holds up the other. On
the board stand a large cardboard box and a smaller one on it, topped with
two small boxes, a jar and a white roll; a can stands on the board's free
corner. Dimensions are world-space tile units fitted with source_fit.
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

NAME = "DylansJunkstacks01_50"
CANVAS = [346, 724, 111, 177, 12, 70, 128, 256]

P = {
    # generator footprint and height
    "gx0": -0.1275, "gx1": 0.4425, "gy0": -0.4025, "gy1": 0.2975, "gh": 0.5,
    # grey engine block on its -X end: width, front (+Y) edge and height
    "ew": 0.2, "ey1": 0.1, "eh": 0.42,
    # board footprint (it lies on the generator) and thickness
    "bx0": -0.395, "bx1": 0.4, "by0": -0.4575, "by1": 0.365, "bt": 0.04,
    # yellow leg position (under the board's -X end)
    "lx": -0.1425, "ly": 0.375,
    # large box: footprint and height
    "ax0": -0.295, "ax1": 0.35, "ay0": -0.3475, "ay1": 0.28, "ah": 0.6625,
    # small box on it: insets from the large box's -X/+X/-Y/+Y and height
    "ci0": 0.01, "ci1": 0.055, "cj0": -0.04, "cj1": 0.12, "ch": 0.3475,
    # items on top: small-box stack position and size, can position
    "sx": 0.02, "sy": 0.06, "ss": 0.195, "kx": -0.38, "ky": 0.295,
}


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _clip(v, lo=-0.5, hi=0.5):
    return min(max(v, lo), hi)


def _layout(p):
    """(x0, x1, y0, y1, z0, z1) of generator, board, large box, small box."""
    g = (p["gx0"], p["gx1"], p["gy0"], p["gy1"], 0.0, p["gh"])
    bz = p["gh"]
    # The board covers the generator and stays inside the tile.
    b = (_clip(min(p["bx0"], g[0])), _clip(max(p["bx1"], g[1])), _clip(min(p["by0"], g[2])),
         _clip(max(p["by1"], g[3])), bz, bz + p["bt"])
    z = b[5]
    a = (max(p["ax0"], b[0]), min(p["ax1"], b[1]), max(p["ay0"], b[2]), min(p["ay1"], b[3]),
         z, z + p["ah"])
    # The small box may overhang the large one by at most 4 cm a side.
    i0, i1, j0, j1 = (max(p[k], -0.04) for k in ("ci0", "ci1", "cj0", "cj1"))
    c = (a[0] + i0, a[1] - i1, a[2] + j0, a[3] - j1, a[5], a[5] + p["ch"])
    return g, b, a, c


def _box_faces(e):
    """+Y, +X and top corners of an axis box."""
    x0, x1, y0, y1, z0, z1 = e
    fy = [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
    fx = [(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)]
    top = [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)]
    return fy, fx, top


def _items(p, c):
    """Small boxes on the small box: (x0, x1, y0, y1, z0, z1)."""
    s = p["ss"]
    x = min(max(p["sx"], c[0] + s / 2), c[1] - s / 2)
    y = min(max(p["sy"], c[2] + s / 2), c[3] - s / 2)
    z = c[5]
    return [(x - s / 2, x + s / 2, y - s / 2, y + s / 2, z, z + s * 0.8),
            (x - s * 0.4, x + s * 0.45, y - s * 0.45, y + s * 0.4, z + s * 0.8, z + s * 1.5)]


def build(p=P):
    m = Model()
    g, b, a, c = _layout(p)
    m.box(*g, "generator", {"*": "gen_plain", "+y": "gen_y", "+x": "gen_x", "+z": "gen_plain"})
    m.box(g[0] - p["ew"], g[0], g[2] + 0.04, min(p["ey1"], g[3]), 0.02,
          min(p["eh"], g[5] - 0.02), "generator", {"*": "engine"})
    m.box(*b, "board", {"*": "board_edge", "+z": "board_top", "-z": "board_under"})
    # Bent yellow pipe leg on a round foot under the board's free end.
    # The leg stands under the board, its bent top reaching the underside.
    r = 0.03
    lx = min(max(p["lx"], b[0] + 0.04), b[1] - 0.12)
    ly = min(max(p["ly"], b[2] + 0.04), b[3] - 0.025)
    if lx + 0.11 > g[0]:
        # In front of the generator it stands clear of the casing.
        ly = max(ly, g[3] + 0.035)
    knee = b[4] - 0.12
    m.cylinder((lx, ly, 0.03), (lx, ly, knee), r, "leg", "yellow", sides=8)
    m.cylinder((lx, ly, knee), (lx + 0.08, ly, b[4] - 0.03), r, "leg", "yellow", sides=8)
    m.cylinder((lx + 0.08, ly, b[4] - 0.03), (lx + 0.08, ly, b[4]), r, "leg", "yellow",
               sides=8)
    m.cylinder((lx, ly, 0), (lx, ly, 0.03), 0.09, "leg", "foot", sides=12)
    m.box(*a, "boxes", {"*": "card_hidden", "+y": "big_y", "+x": "big_x", "+z": "big_top"})
    m.box(*c, "boxes", {"*": "card_hidden", "+y": "small_y", "+x": "small_x",
                        "+z": "small_top"})
    for e in _items(p, c):
        m.box(*e, "items", {"*": "card_plain"})
    # Jar and a white roll on the small box's +X half.
    z = c[5]
    jx, jy = c[1] - 0.16, (c[2] + c[3]) / 2 + 0.05
    m.cylinder((jx, jy, z), (jx, jy, z + 0.12), 0.045, "items", "jar", sides=10,
               cap_role="lid")
    ry = c[2] + 0.08
    m.cylinder((c[1] - 0.2, ry, z + 0.04), (c[1] - 0.02, ry, z + 0.04), 0.04, "items",
               "roll", sides=10)
    # Can on the board's free corner.
    kx = max(p["kx"], b[0] + 0.05)
    ky = min(p["ky"], b[3] - 0.05)
    m.cylinder((kx, ky, b[5]), (kx, ky, b[5] + 0.11), 0.04, "items", "can", sides=10,
               cap_role="lid")
    return m


def classify(canvas):
    """1 cardboard/wood, 2 white, 3 grey, 4 yellow, 5 red, 6 green, 7 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 60) & (r > b + 60)] = 5
    lab[op & (lab == 0) & (g > r + 10) & (g > b + 10)] = 6
    lab[op & (lab == 0) & (r > 150) & (g > 130) & (b < 90) & (r - b > 90)] = 4
    lab[op & (lab == 0) & (r > b + 30)] = 1
    lab[op & (lab == 0) & (mn >= 170)] = 2
    lab[op & (lab == 0) & (mx >= 80)] = 3
    lab[op & (lab == 0)] = 7
    return lab


BIG = [(27, 128), (36, 124), (108, 134), (108, 181), (68, 201), (27, 181)]
SMALL = [(36, 97), (60, 86), (90, 82), (111, 94), (111, 135), (70, 152), (36, 136)]
STACK = [(46, 86), (58, 79), (78, 82), (80, 100), (62, 110), (46, 104)]
ITEMS = [(46, 86), (58, 79), (78, 82), (90, 84), (108, 90), (108, 100), (88, 110),
         (60, 113), (46, 106)]
CAN = [(17, 168), (29, 168), (29, 186), (17, 186)]
LEG = [(28, 206), (31, 198), (42, 196), (42, 203), (36, 207), (36, 226), (40, 229),
       (40, 237), (23, 237), (23, 229), (28, 226)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    xx, yy = _grid(canvas)
    opaque = lab > 0
    items = _poly(canvas, STACK) & opaque
    items |= _poly(canvas, ITEMS) & opaque & (lab != 1)
    items |= _poly(canvas, CAN) & opaque & (lab != 1)
    leg = _poly(canvas, LEG) & opaque
    small = _poly(canvas, SMALL) & opaque & ~items
    big = _poly(canvas, BIG) & opaque & ~small & ~items
    boxes = (small | big)
    generator = opaque & (yy > 190) & ((lab != 1) | (yy > 205)) & ~leg & ~items
    board = opaque & ~boxes & ~items & ~leg & ~generator
    return {"generator": generator, "board": board, "leg": leg, "boxes": boxes,
            "items": items}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the generator-table pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_generator_table_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    g, b, a, c = _layout(p)
    gen = parts["generator"]
    white = median(image, values, gen & (lab == 2) & opaque)
    gy, gx, _ = _box_faces(g)
    roles = {
        "gen_y": plane("gen_y", gy, gen, (48, 40), 0.2, flat_fill(white)),
        "gen_x": plane("gen_x", gx, gen, (64, 40), 0.3, flat_fill(white)),
    }
    images[prefix + "gen_plain"] = swatch(canvas, gen & (lab == 2), 48, 40, 31, tolerance=16)
    board = parts["board"]
    wood = median(image, values, board & (lab == 1) & opaque)
    _, _, btop = _box_faces(b)
    roles["board_top"] = plane("board_top", btop, board, (64, 64), 0.05, flat_fill(wood))
    boxes = parts["boxes"]
    card = median(image, values, boxes & (lab == 1) & opaque)
    for key, e in (("big", a), ("small", c)):
        fy, fx, top = _box_faces(e)
        roles[key + "_y"] = plane(key + "_y", fy, boxes, (48, 48), 0.3, flat_fill(card))
        roles[key + "_x"] = plane(key + "_x", fx, boxes, (48, 48), 0.3, flat_fill(card))
        roles[key + "_top"] = plane(key + "_top", top, boxes | parts["items"], (48, 48), 0.1,
                                    flat_fill(card))
    images[prefix + "card_hidden"] = weathered(images[roles["big_y"]], 48, 48, 32)
    items = parts["items"]
    roles.update({
        "gen_plain": prefix + "gen_plain",
        "board_edge": flat(images, prefix + "board_edge", tuple(int(v * 0.85) for v in wood)),
        "board_under": flat(images, prefix + "board_under", tuple(int(v * 0.6) for v in wood)),
        "yellow": flat(images, prefix + "yellow",
                       median(image, values, parts["leg"] & (lab == 1) & opaque)),
        "foot": flat(images, prefix + "foot", (120, 120, 118)),
        "engine": flat(images, prefix + "engine",
                       median(image, values, gen & (lab == 3) & (_grid(canvas)[0] < 48))),
        "card_hidden": prefix + "card_hidden",
        "card_plain": prefix + "card_plain",
        "jar": flat(images, prefix + "jar", median(image, values, items & (lab == 6) & opaque)
                    if (items & (lab == 6)).any() else (110, 130, 60)),
        "lid": flat(images, prefix + "lid", (150, 150, 140)),
        "roll": flat(images, prefix + "roll", (225, 225, 220)),
        "can": flat(images, prefix + "can", (60, 140, 70)),
    })
    images[prefix + "card_plain"] = swatch(canvas, items & (lab == 1), 24, 24, 33,
                                           tolerance=12)
    return (
        assemble(build(), roles, planes, prefix),
        "Board on a white generator and a yellow pipe leg, with stacked cardboard boxes, "
        "small boxes, a jar and a can",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
