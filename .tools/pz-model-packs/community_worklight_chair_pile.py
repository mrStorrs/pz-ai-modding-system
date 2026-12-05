"""Worklight-chair junk pile (DylansJunkstacks01_21) built from real parts.

A white plastic garden chair, back to -X and arms along X, holds a few
scraps on its seat; a yellow tripod work-light stand rises behind it, its
pole carrying a T bar along X with a lamp at each end, and timber boards
lean against the chair's -X back. Every part takes the sprite through its
own plane square to the view, masked to that part. Dimensions are
world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_21"
CANVAS = [543, 503, 97, 238, 27, 6, 128, 256]

P = {
    # chair footprint, seat height, arm height, back height
    "x0": -0.0125, "x1": 0.43, "y0": -0.375, "y1": 0.225, "sh": 0.4475, "ah": 0.675, "bh": 1.0275,
    # stand: pole foot, height, tripod reach; bar half length, lamp rise
    "px": 0.1, "py": -0.15, "ph": 2.115, "pr": 0.4775, "bl": 0.465, "lz": 0.195,
    # boards: Y extent, X of the foot, lean toward +X, height
    "gy0": -0.1075, "gy1": 0.2375, "gx": -0.2025, "gl": 0.145, "gh": 1.3375,
}

LEG = 0.06
SEAT = 0.05
BOARD = 0.06
PARTS = ("chair", "stand", "boards")


def _chair(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    sh = max(p["sh"], 0.2)
    return x0, max(x1, x0 + 0.3), y0, max(y1, y0 + 0.3), sh, max(p["ah"], sh + 0.1), \
        max(p["bh"], sh + 0.2)


def _stand(p):
    px, py = min(max(p["px"], -0.4), 0.4), min(max(p["py"], -0.4), 0.4)
    return px, py, max(p["ph"], 0.8), min(max(p["pr"], 0.1), 0.45), \
        min(max(p["bl"], 0.1), 0.6), max(p["lz"], 0.05)


def _boards(p):
    x0 = _chair(p)[0]
    b0, b1 = max(p["gy0"], -0.5), min(p["gy1"], 0.5)
    b1 = max(b1, b0 + 0.1)
    x = min(max(p["gx"], -0.5 + BOARD), x0)
    lean = min(max(p["gl"], 0.0), x0 - x)
    return x, lean, b0, b1, max(p["gh"], 0.3)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, sh, ah, bh = _chair(p)
    for lx in (x0, x1 - LEG):
        for ly in (y0, y1 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, sh - SEAT, "chair", {"*": "chair"})
    m.box(x0, x1, y0, y1, sh - SEAT, sh, "chair", {"*": "chair"})
    m.box(x0, x0 + SEAT, y0, y1, sh, bh, "chair", {"*": "chair"})
    for ay in (y0, y1 - LEG):
        m.box(x0, x1, ay, ay + LEG, ah - SEAT, ah, "chair", {"*": "chair"})
        m.box(x1 - LEG, x1, ay, ay + LEG, sh, ah - SEAT, "chair", {"*": "chair"})
    view_roles(m, start, "chair", "chair_plain")
    start = len(m.faces)
    px, py, ph, pr, bl, lz = _stand(p)
    m.cylinder((px, py, 0.12), (px, py, ph), 0.025, "stand", "stand", sides=8)
    for dx, dy in ((pr, 0), (-pr / 2, pr * 0.87), (-pr / 2, -pr * 0.87)):
        m.cylinder((px, py, 0.15), (px + dx, py + dy, 0.0), 0.018, "stand", "stand",
                   sides=6)
    m.cylinder((px - bl, py, ph), (px + bl, py, ph), 0.03, "stand", "stand", sides=8)
    for lx in (px - bl * 0.8, px + bl * 0.8):
        m.cylinder((lx, py, ph), (lx, py, ph + lz), 0.012, "stand", "stand", sides=4)
        m.box(lx - 0.13, lx + 0.13, py - 0.1, py + 0.1, ph + lz, ph + lz + 0.18, "stand",
              {"*": "stand"})
    view_roles(m, start, "stand", "stand_plain")
    start = len(m.faces)
    x, lean, b0, b1, h = _boards(p)
    for c0, c1, hh in ((b0, (b0 + b1) / 2 - 0.01, h), ((b0 + b1) / 2 + 0.01, b1, h * 0.9)):
        f = [(x, c0, 0), (x, c1, 0), (x + lean, c1, hh), (x + lean, c0, hh)]
        back = [(q[0] - BOARD, q[1], q[2]) for q in f]
        m.quad(f, "boards", "boards", None, (1, 0, -0.1))
        m.quad(back, "boards", "boards", None, (-1, 0, 0.1))
        for i, j, n in ((0, 3, (0, -1, 0)), (1, 2, (0, 1, 0)), (2, 3, (0, 0, 1)),
                        (0, 1, (0, 0, -1))):
            m.quad([f[i], f[j], back[j], back[i]], "boards", "boards", None, n)
    view_roles(m, start, "boards", "boards_plain")
    return m


STAND = [(40, 5), (75, 5), (122, 40), (122, 75), (84, 75), (84, 140), (74, 140),
         (74, 75), (40, 40)]
STAND_FOOT = [[(46, 205), (72, 205), (72, 230), (46, 230)],
              [(80, 205), (106, 205), (106, 232), (80, 232)]]
BOARDS_POLY = [(26, 115), (66, 112), (66, 230), (26, 230)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    yellow = (r > b + 50) & (g > b + 30)
    stand = _poly(canvas, STAND) & opaque
    foot = np.zeros(opaque.shape, bool)
    for pts in STAND_FOOT:
        foot |= _poly(canvas, pts)
    stand |= foot & opaque & yellow
    pale = (mx >= 150) & (mx - mn < 60)
    brown = (r > b + 20) & (mx < 150)
    boards = _poly(canvas, BOARDS_POLY) & opaque & brown & ~pale & ~stand
    chair = opaque & ~stand & ~boards
    return {"chair": chair, "stand": stand, "boards": boards}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the worklight-chair pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_worklight_chair_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1 = _chair(P)[:4]
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, 1.2)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 351 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 1.6), mask, (128, 256), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "White plastic chair under a yellow tripod work-light stand, boards leaning "
        "behind it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
