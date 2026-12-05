"""Steel-shelf junk pile (DylansJunkstacks02_8) built from real parts.

A dark steel shelving unit, four angle posts with X bracing on its Y sides
and three shelves, carries a glass hot-dog warmer on its top; a grey
speaker, a blue jug and a bottle stand on its middle shelf, and a timber
board leans against its +X front. Every part takes the sprite through its
own plane square to the view, masked to that part. Dimensions are
world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_8"
CANVAS = [878, 172, 117, 219, 10, 33, 128, 256]

P = {
    # unit footprint, the heights of its three shelves (the top one last) and
    # how far the posts stand above the top shelf
    "x0": -0.38, "x1": 0.29, "y0": -0.495, "y1": 0.425,
    "s1": 0.03, "s2": 0.7925, "s3": 1.54, "pe": 0.26,
    # warmer on the top: footprint and height
    "wx0": -0.235, "wx1": 0.255, "wy0": -0.3825, "wy1": 0.3025, "wh": 0.64,
    # speaker on the middle shelf: footprint and height
    "kx0": 0.02, "kx1": 0.2225, "ky0": -0.36, "ky1": -0.16, "kh": 0.33,
    # jug on the middle shelf: footprint and height
    "jx0": -0.2025, "jx1": -0.12, "jy0": -0.005, "jy1": 0.44, "jh": 0.2375,
    # board: Y extent, foot out from the front, height
    "by0": -0.04, "by1": 0.375, "bf": 0.105, "bh": 1.2525,
}

POST = 0.055
SHELF = 0.03
ROOF = 0.08
BOARD = 0.04
PARTS = ("shelf", "warmer", "items", "board")


def _unit(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    s1 = max(p["s1"], 0.05)
    s2 = max(p["s2"], s1 + 0.2)
    s3 = max(p["s3"], s2 + 0.2)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.3), (s1, s2, s3)


def _on(p, k, z, least=0.08):
    x0, x1, y0, y1, _ = _unit(p)
    a0, a1 = max(p[k + "x0"], x0), min(p[k + "x1"], x1)
    b0, b1 = max(p[k + "y0"], y0), min(p[k + "y1"], y1)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least), z, z + max(p[k + "h"], 0.05)


def _board(p):
    x0, x1, y0, y1, shelves = _unit(p)
    b0, b1 = max(p["by0"], -0.5), min(p["by1"], 0.5)
    foot = min(max(p["bf"], 0.0), 0.5 - x1 - BOARD)
    h = min(max(p["bh"], 0.3), shelves[2])
    return b0, max(b1, b0 + 0.08), x1, foot, h


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, shelves = _unit(p)
    top = shelves[2]
    for px in (x0, x1 - POST):
        for py in (y0, y1 - POST):
            m.box(px, px + POST, py, py + POST, 0, top + min(max(p["pe"], 0.0), 0.5),
                  "shelf", {"*": "shelf"})
    for z in shelves:
        m.box(x0, x1, y0, y1, z - SHELF, z, "shelf", {"*": "shelf"})
    # X bracing on the two Y sides, between each pair of shelves.
    levels = (0.0,) + shelves
    for py in (y0 + POST / 2, y1 - POST / 2):
        for lo, hi in zip(levels, levels[1:]):
            m.cylinder((x0 + POST, py, lo), (x1 - POST, py, hi), 0.008, "shelf", "shelf",
                       sides=4)
            m.cylinder((x1 - POST, py, lo), (x0 + POST, py, hi), 0.008, "shelf", "shelf",
                       sides=4)
    view_roles(m, start, "shelf", "shelf_plain")
    start = len(m.faces)
    a0, a1, b0, b1, z0, z1 = _on(p, "w", top, 0.2)
    m.box(a0 + 0.02, a1 - 0.02, b0 + 0.02, b1 - 0.02, z0, z1 - ROOF, "warmer",
          {"*": "warmer"})
    m.box(a0, a1, b0, b1, z1 - ROOF, z1, "warmer", {"*": "warmer"})
    view_roles(m, start, "warmer", "warmer_plain")
    start = len(m.faces)
    m.box(*_on(p, "k", shelves[1]), "items", {"*": "items"})
    j0, j1, k0, k1, z0, z1 = _on(p, "j", shelves[1])
    m.box(j0, j1, k0, k1, z0, z1, "items", {"*": "items"})
    m.cylinder((j1 + 0.06, (k0 + k1) / 2, z0), (j1 + 0.06, (k0 + k1) / 2, z0 + 0.32), 0.04,
               "items", "items", sides=8)
    view_roles(m, start, "items", "items_plain")
    start = len(m.faces)
    b0, b1, x, foot, h = _board(p)
    f = [(x + BOARD + foot, b0, 0), (x + BOARD + foot, b1, 0), (x + BOARD, b1, h),
         (x + BOARD, b0, h)]
    back = [(q[0] - BOARD, q[1], q[2]) for q in f]
    m.quad(f, "board", "board", None, (1, 0, 0.1))
    m.quad(back, "board", "board", None, (-1, 0, -0.1))
    for i, j, n in ((1, 2, (0, 1, 0)), (0, 3, (0, -1, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], "board", "board", None, n)
    view_roles(m, start, "board", "board_plain")
    return m


WARMER = [(30, 50), (75, 33), (101, 46), (101, 98), (62, 120), (30, 104)]
ITEMS = [[(24, 140), (32, 136), (38, 140), (38, 168), (24, 168)],
         [(40, 124), (54, 124), (54, 168), (40, 168)],
         [(76, 130), (88, 124), (100, 130), (100, 160), (88, 166), (76, 160)]]
BOARD_POLY = [(60, 145), (86, 133), (90, 140), (96, 236), (74, 250), (62, 250)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    warmer = _poly(canvas, WARMER) & opaque
    board = _poly(canvas, BOARD_POLY) & opaque & (r > b + 25) & ~warmer
    items = np.zeros(opaque.shape, bool)
    for pts in ITEMS:
        items |= _poly(canvas, pts)
    items &= opaque & ~warmer & ~board & (mx >= 70)
    shelf = opaque & ~warmer & ~board & ~items
    return {"shelf": shelf, "warmer": warmer, "items": items, "board": board}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the steel-shelf pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_steel_shelf_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, shelves = _unit(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, shelves[2] * 0.6)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 321 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 1.35), mask, (128, 224), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Dark steel shelving unit with a hot-dog warmer on top, a speaker and a jug on "
        "a shelf and a board leaning in front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
