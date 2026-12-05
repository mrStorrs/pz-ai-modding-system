"""Armchair-and-crate junk pile (DylansJunkstacks01_35) built from real parts.

A brown upholstered armchair, back to -X and arms along X, holds a slatted
wooden crate on its seat; a white tray lies on the crate under a glass
hot-dog warmer with a white roof, and two timber boards lean against the
chair's +X front. Every part takes the sprite through its own plane square
to the view, masked to that part. Dimensions are world-space tile units
fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_35"
CANVAS = [0, 661, 115, 168, 6, 85, 128, 256]

P = {
    # chair footprint, seat height, arm height, back height, arm width, back depth
    "x0": -0.495, "x1": 0.3125, "y0": -0.49, "y1": 0.33, "sh": 0.505, "ah": 0.53, "bh": 0.6375,
    "aw": 0.03, "bd": 0.125,
    # crate on the seat: footprint and height
    "kx0": -0.37, "kx1": 0.31, "ky0": -0.0525, "ky1": 0.22, "kh": 0.5225,
    # tray on the crate: footprint
    "tx0": -0.3575, "tx1": 0.195, "ty0": -0.275, "ty1": 0.1775,
    # warmer on the tray: footprint and height
    "wx0": -0.2825, "wx1": 0.2, "wy0": -0.3, "wy1": 0.0875, "wh": 0.4825,
    # boards: Y extent, X of the foot, lean back toward -X, height
    "gy0": -0.4275, "gy1": -0.0175, "gx": 0.4025, "gl": 0.1, "gh": 1.1775,
}

ROOF = 0.08
TRAY = 0.03
BOARD = 0.04
PARTS = ("chair", "crate", "tray", "warmer", "boards")


def _chair(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.4), y0, max(y1, y0 + 0.4)


def _inner(p):
    """The seat between the arms and in front of the back."""
    x0, x1, y0, y1 = _chair(p)
    aw = min(max(p["aw"], 0.1), 0.25)
    bd = min(max(p["bd"], 0.05), 0.3)
    return x0 + bd, x1, y0 + aw, y1 - aw, max(p["sh"], 0.15)


def _stack(p):
    s0, s1, t0, t1, sh = _inner(p)
    k0, k1 = max(p["kx0"], s0), min(p["kx1"], s1)
    l0, l1 = max(p["ky0"], t0), min(p["ky1"], t1)
    crate = (k0, max(k1, k0 + 0.15), l0, max(l1, l0 + 0.15), sh, sh + max(p["kh"], 0.1))
    a0, a1 = max(p["tx0"], -0.5), min(p["tx1"], 0.5)
    b0, b1 = max(p["ty0"], -0.5), min(p["ty1"], 0.5)
    tray = (a0, max(a1, a0 + 0.15), b0, max(b1, b0 + 0.15), crate[5], crate[5] + TRAY)
    w0, w1 = max(p["wx0"], tray[0]), min(p["wx1"], tray[1])
    v0, v1 = max(p["wy0"], tray[2]), min(p["wy1"], tray[3])
    warmer = (w0, max(w1, w0 + 0.15), v0, max(v1, v0 + 0.15), tray[5],
              tray[5] + max(p["wh"], 0.2))
    return crate, tray, warmer


def _boards(p):
    _, x1, _, _ = _chair(p)
    b0, b1 = max(p["gy0"], -0.5), min(p["gy1"], 0.5)
    b1 = max(b1, b0 + 0.1)
    x = min(max(p["gx"], x1 + BOARD), 0.5)
    lean = min(max(p["gl"], 0.0), x - x1 - BOARD)
    h = max(p["gh"], 0.3)
    return [(x, b0, 0), (x, b1, 0), (x - lean, b1, h), (x - lean, b0, h)]


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1 = _chair(p)
    s0, s1, t0, t1, sh = _inner(p)
    # Arms and back stand clear of the seat, so it reads as an armchair.
    ah, bh = max(p["ah"], sh + 0.15), max(p["bh"], sh + 0.35)
    m.box(x0, x1, y0, y1, 0.05, sh, "chair", {"*": "chair"})
    m.box(x0, x1, y0, t0, sh, ah, "chair", {"*": "chair"})
    m.box(x0, x1, t1, y1, sh, ah, "chair", {"*": "chair"})
    m.box(x0, s0, t0, t1, sh, bh, "chair", {"*": "chair"})
    for lx in (x0 + 0.03, x1 - 0.08):
        for ly in (y0 + 0.03, y1 - 0.08):
            m.box(lx, lx + 0.05, ly, ly + 0.05, 0, 0.05, "chair", {"*": "chair"})
    view_roles(m, start, "chair", "chair_plain")
    for part, box in zip(("crate", "tray"), _stack(p)):
        start = len(m.faces)
        m.box(*box, part, {"*": part})
        view_roles(m, start, part, part + "_plain")
    start = len(m.faces)
    a0, a1, b0, b1, z0, z1 = _stack(p)[2]
    m.box(a0 + 0.02, a1 - 0.02, b0 + 0.02, b1 - 0.02, z0, z1 - ROOF, "warmer",
          {"*": "warmer"})
    m.box(a0, a1, b0, b1, z1 - ROOF, z1, "warmer", {"*": "warmer"})
    view_roles(m, start, "warmer", "warmer_plain")
    start = len(m.faces)
    f = _boards(p)
    back = [(q[0] - BOARD, q[1], q[2]) for q in f]
    m.quad(f, "boards", "boards", None, (1, 0, 0.1))
    m.quad(back, "boards", "boards", None, (-1, 0, -0.1))
    for i, j, n in ((0, 3, (0, -1, 0)), (1, 2, (0, 1, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], "boards", "boards", None, n)
    view_roles(m, start, "boards", "boards_plain")
    return m


WARMER_POLY = [(40, 92), (60, 84), (95, 100), (95, 145), (72, 155), (40, 128)]
TRAY_POLY = [(25, 128), (42, 122), (80, 140), (80, 165), (55, 168), (25, 150)]
BOARDS_POLY = [(85, 130), (108, 120), (114, 124), (117, 236), (100, 244), (88, 240)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    pale = (mx >= 150) & (mx - mn < 60)
    warmer = _poly(canvas, WARMER_POLY) & opaque
    boards = _poly(canvas, BOARDS_POLY) & opaque & ~warmer
    tray = _poly(canvas, TRAY_POLY) & opaque & pale & ~warmer & ~boards
    yy = np.arange(canvas.shape[0])[:, None]
    xx = np.arange(canvas.shape[1])[None, :]
    crate = opaque & ~warmer & ~boards & ~tray & (yy < 200) & (xx >= 24) & (xx <= 90) \
        & ~((yy > 165) & (xx < 34))
    chair = opaque & ~warmer & ~boards & ~tray & ~crate
    return {"chair": chair, "crate": crate, "tray": tray, "warmer": warmer, "boards": boards}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the armchair-and-crate pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_armchair_crate_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1 = _chair(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, 0.8)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 311 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.0), mask, (128, 160), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Brown armchair holding a crate with a tray and a hot-dog warmer, two boards "
        "leaning on it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
