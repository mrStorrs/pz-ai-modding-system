"""Door-and-books junk pile (DylansJunkstacks01_43) built from real parts.

The second salvaged-door pile: a tall grey steel cabinet with a panelled
brown door leaning on its +Y side (a six-light window and a knob, "AJ"
sprayed on its lower panel), a dark glazed panel standing behind the
door's far edge, and on the cabinet top a pink folder leaning against a
stack of brown books. The cabinet, door and strip come from
community_salvaged_door_pile.py; the top's clutter takes the sprite through
a plane square to the view. Dimensions are world-space tile units fitted
with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from community_salvaged_door_pile import cabinet_door, cabinet_roles, door_face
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

NAME = "DylansJunkstacks01_43"
CANVAS = [351, 510, 112, 212, 10, 41, 128, 256]

P = {
    # cabinet footprint and height
    "x0": -0.5, "x1": 0.4325, "y0": -0.45, "y1": 0.1375, "h": 1.8525,
    # door: X extent, foot out from the cabinet side, height, top lean back
    "dx0": -0.3475, "dx1": 0.44, "df": 0.15, "dh": 1.9475, "dl": 0.005,
    # glazed panel behind the door's far edge: height
    "rh": 1.6975,
    # books on the top: X and Y extent, stack height
    "bx0": 0.01, "bx1": 0.295, "by0": -0.445, "by1": -0.0975, "bh": 0.1175,
    # folder: X and Y of its foot, height
    "fx": 0.175, "fy": 0.06, "fh": 0.2825,
}

GLAZE_W = 0.05   # least width of the glazed panel


def _cabinet(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.5), max(p["y0"], -0.5), min(p["y1"], 0.45),
            p["h"])


def _books(p):
    x0, x1, y0, y1, h = _cabinet(p)
    a0, a1 = max(p["bx0"], x0), min(p["bx1"], x1)
    b0, b1 = max(p["by0"], y0), min(p["by1"], y1)
    return a0, max(a1, a0 + 0.12), b0, max(b1, b0 + 0.1), h, h + max(p["bh"], 0.04)


def _folder(p):
    """Folder: a thin board in the XZ plane, its foot on the top at (fx, fy),
    leaning back (-Y) onto the books."""
    x0, x1, y0, y1, h = _cabinet(p)
    w = 0.3
    fx = min(max(p["fx"], x0 + w / 2), x1 - w / 2)
    fy = min(max(p["fy"], y0 + 0.1), y1 - 0.02)
    return fx, fy, h, max(p["fh"], 0.1), w


def _glaze_face(p):
    """The glazed panel's +Y face corners: from the tile edge to the door's
    far edge, just behind the door's top."""
    f = door_face(p)
    gx0 = -0.5
    gx1 = max(f[0][0], gx0 + GLAZE_W)
    gy = f[3][1] - 0.01
    return [(gx0, gy, 0), (gx1, gy, 0), (gx1, gy, p["rh"]), (gx0, gy, p["rh"])]


def build(p=P):
    m = Model()
    # Its knob is in the door print; no lever.
    cabinet_door(m, p, handle=False, rod_r=0)
    # Glazed panel standing behind the door's far (-X) edge.
    g = _glaze_face(p)
    m.box(g[0][0], g[1][0], g[0][1] - 0.03, g[0][1], 0, p["rh"], "rod",
          {"*": "glaze_frame", "+y": "glaze"})
    start = len(m.faces)
    a0, a1, b0, b1, z0, z1 = _books(p)
    # Three books, each a little offset.
    for k in range(3):
        za = z0 + (z1 - z0) * k / 3
        zb = z0 + (z1 - z0) * (k + 1) / 3
        dx = (0.01, -0.012, 0.006)[k]
        m.box(a0 + dx, a1 + dx, b0, b1, za, zb, "clutter", {"*": "clutter"})
    fx, fy, h, fh, w = _folder(p)
    lean = 0.08
    t = 0.02
    f = [(fx - w / 2, fy, h), (fx + w / 2, fy, h), (fx + w / 2, fy - lean, h + fh),
         (fx - w / 2, fy - lean, h + fh)]
    back = [(q[0], q[1] - t, q[2]) for q in f]
    m.quad(f, "clutter", "clutter", None, (0, 1, 0))
    m.quad(back, "clutter", "clutter", None, (0, -1, 0))
    for i, j, n in ((1, 2, (1, 0, 0)), (0, 3, (-1, 0, 0)), (2, 3, (0, 0, 1))):
        m.quad([f[i], f[j], back[j], back[i]], "clutter", "clutter", None, n)
    view_roles(m, start, "clutter", "pages")
    return m


def classify(canvas):
    """1 pink/tan clutter, 2 door brown, 3 grey/white, 4 other (dark, glass)."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 40) & (b > g + 20)] = 1
    lab[op & (lab == 0) & (r > b + 25)] = 2
    lab[op & (lab == 0) & (mx - mn < 40) & (mx >= 90)] = 3
    lab[op & (lab == 0)] = 4
    return lab


DOOR = [(19, 66), (73, 95), (73, 251), (64, 256), (19, 229)]
ROD = [(10, 86), (19, 86), (19, 228), (10, 228)]
CLUTTER = [(58, 76), (66, 56), (80, 54), (104, 52), (114, 60), (114, 75), (96, 84),
           (80, 92), (60, 86)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    clutter = _poly(canvas, CLUTTER) & opaque & (lab != 3)
    rod = _poly(canvas, ROD) & opaque
    door = _poly(canvas, DOOR) & opaque & ~clutter & ~rod
    cabinet = opaque & ~door & ~clutter & ~rod
    return {"cabinet": cabinet, "door": door, "rod": rod, "clutter": clutter}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the door-and-books pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    p = P
    prefix = "salvage_door_books_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    roles = cabinet_roles(images, prefix, plane, image, values, canvas, parts, lab, p)
    clutter = parts["clutter"]
    a0, a1, b0, b1, _, z1 = _books(p)
    centre = ((a0 + a1) / 2, (b0 + b1) / 2, z1)
    pages = swatch(canvas, clutter & (lab == 2), 32, 32, 131, tolerance=20)
    roles["clutter"] = plane("clutter", view_plane(centre, 0.45, 0.35), clutter, (80, 64),
                             0.05, pages)
    images[prefix + "pages"] = pages
    roles["pages"] = prefix + "pages"
    rod = parts["rod"]
    roles["glaze"] = plane("glaze", _glaze_face(p), rod, (16, 96), 0.2,
                           flat_fill(median(image, values, rod)))
    roles["glaze_frame"] = flat(images, prefix + "glaze_frame", (40, 38, 38))
    return (
        assemble(build(), roles, planes, prefix),
        "Grey steel cabinet with a panelled door leaning on it and books on top",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
