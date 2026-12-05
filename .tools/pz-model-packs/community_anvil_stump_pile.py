"""Anvil-stump junk pile (DylansJunkstacks01_51) built from real parts.

A sawn tree stump carries a dark iron anvil, horn to +X, with a pink cake
box and a sweet packet on it; a glass jar stands behind the stump, a framed
picture, face to +Y, leans against its front and a plank and scraps lie on
the floor. Every part takes the sprite through its own plane square to the
view, masked to that part. Dimensions are world-space tile units fitted
with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_51"
CANVAS = [901, 608, 102, 125, 8, 127, 128, 256]

P = {
    # stump: centre, radius, height
    "sx": 0.0425, "sy": -0.0275, "sr": 0.2525, "sh": 0.7175,
    # anvil: half length along X, half width, height, horn length
    "al": 0.3425, "aw": 0.08, "ah": 0.3, "hl": 0.215,
    # cake box on the anvil: footprint and height
    "kx0": -0.2175, "kx1": 0.07, "ky0": -0.115, "ky1": 0.13, "kh": 0.09,
    # jar behind the stump: centre, radius, height
    "jx": 0.2675, "jy": -0.25, "jr": 0.085, "jh": 0.535,
    # picture: X extent, foot Y, height, lean back toward -Y
    "fx0": -0.1975, "fx1": 0.3275, "fy": 0.3575, "fh": 0.67, "fl": 0.1,
    # plank on the floor: centre
    "px": 0.3175, "py": 0.06,
}

FRAME = 0.03
PARTS = ("stump", "anvil", "items", "jar", "frame", "floor")


def _stump(p):
    r = min(max(p["sr"], 0.1), 0.45)
    return (min(max(p["sx"], -0.5 + r), 0.5 - r), min(max(p["sy"], -0.5 + r), 0.5 - r), r,
            max(p["sh"], 0.2))


def _anvil(p):
    sx, sy, _, sh = _stump(p)
    al, aw = min(max(p["al"], 0.1), 0.4), min(max(p["aw"], 0.06), 0.25)
    return sx, sy, al, aw, sh, sh + max(p["ah"], 0.12)


def _box(p):
    sx, sy, al, aw, _, top = _anvil(p)
    a0, a1 = max(sx + p["kx0"], sx - al), min(sx + p["kx1"], sx + al)
    b0, b1 = sy + p["ky0"], sy + p["ky1"]
    return a0, max(a1, a0 + 0.08), b0, max(b1, b0 + 0.08), top, top + max(p["kh"], 0.03)


def _frame(p):
    a0, a1 = max(p["fx0"], -0.5), min(p["fx1"], 0.5)
    y = min(max(p["fy"], -0.4), 0.5)
    return a0, max(a1, a0 + 0.15), y, max(p["fh"], 0.2), min(max(p["fl"], 0.0), 0.3)


def build(p=P):
    m = Model()
    start = len(m.faces)
    sx, sy, sr, sh = _stump(p)
    m.cylinder((sx, sy, 0), (sx, sy, sh), sr, "stump", "stump", sides=12)
    view_roles(m, start, "stump", "stump_plain")
    start = len(m.faces)
    ax, ay, al, aw, z0, z1 = _anvil(p)
    mid = z0 + (z1 - z0) * 0.45
    m.box(ax - al * 0.55, ax + al * 0.55, ay - aw * 0.8, ay + aw * 0.8, z0, z0 + 0.05,
          "anvil", {"*": "anvil"})
    m.box(ax - al * 0.35, ax + al * 0.35, ay - aw * 0.5, ay + aw * 0.5, z0 + 0.05, mid,
          "anvil", {"*": "anvil"})
    m.box(ax - al, ax + al, ay - aw, ay + aw, mid, z1, "anvil", {"*": "anvil"})
    hl = min(max(p["hl"], 0.05), 0.3)
    hz = (mid + z1) / 2 + 0.02
    m.cylinder((ax + al, ay, hz), (ax + al + hl, ay, hz + 0.03), (z1 - mid) * 0.45,
               "anvil", "anvil", sides=6)
    view_roles(m, start, "anvil", "anvil_plain")
    start = len(m.faces)
    k = _box(p)
    m.box(*k, "items", {"*": "items"})
    m.box(k[1] - 0.02, k[1] + 0.12, k[3] - 0.04, k[3] + 0.06, k[4], k[4] + 0.05, "items",
          {"*": "items"})
    view_roles(m, start, "items", "items_plain")
    start = len(m.faces)
    jr = min(max(p["jr"], 0.05), 0.25)
    jx, jy = min(max(p["jx"], -0.5 + jr), 0.5 - jr), min(max(p["jy"], -0.5 + jr), 0.5 - jr)
    m.cylinder((jx, jy, 0), (jx, jy, max(p["jh"], 0.1)), jr, "jar", "jar", sides=10)
    view_roles(m, start, "jar", "jar_plain")
    start = len(m.faces)
    a0, a1, y, h, lean = _frame(p)
    f = [(a0, y, 0), (a1, y, 0), (a1, y - lean, h), (a0, y - lean, h)]
    back = [(q[0], q[1] - FRAME, q[2]) for q in f]
    m.quad(f, "frame", "frame", None, (0, 1, 0.1))
    m.quad(back, "frame", "frame", None, (0, -1, -0.1))
    for i, j, n in ((0, 3, (-1, 0, 0)), (1, 2, (1, 0, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], "frame", "frame", None, n)
    view_roles(m, start, "frame", "frame_plain")
    start = len(m.faces)
    px, py = min(max(p["px"], -0.38), 0.38), min(max(p["py"], -0.4), 0.4)
    m.box(px - 0.12, px + 0.12, py - 0.07, py + 0.07, 0, 0.04, "floor", {"*": "floor"})
    m.box(a0 - 0.12, a0 + 0.02, y - 0.05, y + 0.08, 0, 0.03, "floor", {"*": "floor"})
    view_roles(m, start, "floor", "floor_plain")
    return m


ITEMS = [(40, 136), (64, 126), (82, 136), (88, 146), (72, 158), (60, 156), (40, 146)]
ANVIL = [(38, 136), (64, 128), (100, 150), (110, 168), (86, 176), (52, 166), (38, 150)]
JAR = [(90, 172), (106, 178), (107, 232), (92, 238)]
FRAME_POLY = [(36, 172), (70, 189), (61, 252), (26, 233)]
FLOOR = [[(70, 228), (100, 222), (102, 244), (72, 244)],
         [(16, 210), (34, 210), (34, 238), (16, 238)]]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    iron = (mx < 120) & (mx - mn < 40)
    frame = _poly(canvas, FRAME_POLY) & opaque
    floor = np.zeros(opaque.shape, bool)
    for pts in FLOOR:
        floor |= _poly(canvas, pts)
    floor &= opaque & ~frame
    items = _poly(canvas, ITEMS) & opaque & ~iron
    anvil = _poly(canvas, ANVIL) & opaque & ~items & iron
    jar = _poly(canvas, JAR) & opaque & ~frame & ~floor
    stump = opaque & ~frame & ~floor & ~items & ~anvil & ~jar
    return {"stump": stump, "anvil": anvil, "items": items, "jar": jar, "frame": frame,
            "floor": floor}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the anvil-stump pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_anvil_stump_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    sx, sy, _, sh = _stump(P)
    centre = (sx, sy, sh * 0.8)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 361 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 0.8), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Anvil on a tree stump with a cake box on it, a glass jar behind and a framed "
        "picture leaning in front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
