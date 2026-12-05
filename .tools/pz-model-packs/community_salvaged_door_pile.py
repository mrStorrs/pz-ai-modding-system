"""Salvaged-door junk pile (DylansJunkstacks01_32) built from real parts.

A tall grey steel cabinet stands with an old brown door leaning on its +Y
side: the door has a wired window and a lever handle, a thin rod stands
behind its far edge, and on the cabinet top a wooden tray carries a stack of
cardboard boxes and a bottle. The tray load takes the sprite through a plane
square to the view, so each box shows the print it covers. Dimensions are
world-space tile units fitted with source_fit.

`cabinet_door` and `door_face` are shared with the other salvaged-door pile
(community_door_books_pile.py).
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
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_32"
CANVAS = [465, 697, 109, 220, 16, 34, 128, 256]

P = {
    # cabinet footprint and height
    "x0": -0.51, "x1": 0.52, "y0": -0.415, "y1": 0.1275, "h": 1.9325,
    # door: X extent, foot out from the cabinet side, height, top lean back
    "dx0": -0.42, "dx1": 0.35, "df": 0.095, "dh": 1.7825, "dl": 0.06,
    # rod behind the door's far edge: X and height
    "rx": -0.48, "rh": 1.45,
    # tray on the cabinet top: X and Y extent
    "tx0": -0.3825, "tx1": 0.205, "ty0": -0.2625, "ty1": 0.27,
    # load on the tray: height of the box stack
    "lh": 0.26,
}

DOOR_T = 0.045
TRAY_T = 0.06


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _cabinet(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.5), max(p["y0"], -0.5), min(p["y1"], 0.45),
            p["h"])


def door_face(p):
    """Door +Y face corners: its foot out from the cabinet side, its top
    leaning back toward it, held inside the tile."""
    _, _, _, y1, _ = _cabinet(p)
    lean = min(max(p["dl"], 0.0), 0.25)
    top = y1 + DOOR_T + 0.005
    foot = min(top + max(p["df"], lean), 0.5)
    top = foot - lean
    x0, x1 = max(p["dx0"], -0.5), min(p["dx1"], 0.5)
    return [(x0, foot, 0), (x1, foot, 0), (x1, top, p["dh"]), (x0, top, p["dh"])]


def cabinet_faces(p):
    x0, x1, y0, y1, h = _cabinet(p)
    side = [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)]
    front = [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)]
    top = [(x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h)]
    return side, front, top


def cabinet_door(m, p, handle=True, rod_r=0.012):
    """The cabinet, its plinth, the leaning door with its handle, and the rod."""
    x0, x1, y0, y1, h = _cabinet(p)
    m.box(x0, x1, y0, y1, 0.06, h, "cabinet",
          {"*": "steel", "+x": "front", "+y": "side", "+z": "top"})
    m.box(x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, 0, 0.06, "cabinet", {"*": "plinth"})
    f = door_face(p)
    back = [(q[0], q[1] - DOOR_T, q[2]) for q in f]
    m.quad(f, "door", "door", None, (0, 1, 0))
    m.quad(back, "door", "door_back", None, (0, -1, 0))
    for i, j, n in ((1, 2, (1, 0, 0)), (0, 3, (-1, 0, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], "door", "door_edge", None, n)
    if handle:
        # Lever handle near the door's +X edge.
        hx = f[1][0] - 0.1
        t = 0.42
        hy = f[0][1] + (f[3][1] - f[0][1]) * t
        hz = p["dh"] * t + 0.6
        m.box(hx - 0.02, hx + 0.02, hy, hy + 0.04, hz - 0.08, hz + 0.08, "door", {"*": "metal"})
        m.box(hx - 0.12, hx + 0.02, hy + 0.04, hy + 0.06, hz - 0.015, hz + 0.015, "door",
              {"*": "metal"})
    if not rod_r:
        return
    # Rod standing behind the door's far edge.
    ry = (f[0][1] + y1) / 2
    rx = min(max(p["rx"], -0.49), f[0][0] + 0.03)
    m.cylinder((rx, ry, 0), (rx, ry, p["rh"]), rod_r, "rod", "metal", sides=6)


def _tray(p):
    x0, x1, y0, y1, h = _cabinet(p)
    a0, a1 = max(p["tx0"], -0.5), min(p["tx1"], x1)
    b0, b1 = max(p["ty0"], y0), min(p["ty1"], 0.5)
    return a0, max(a1, a0 + 0.2), b0, max(b1, b0 + 0.2), h, h + TRAY_T


def _load_boxes(p):
    """Cardboard boxes on the tray, in two courses: (x0, x1, y0, y1, z0, z1)."""
    a0, a1, b0, b1, _, z = _tray(p)
    w, d = a1 - a0, b1 - b0
    lh = max(p["lh"], 0.1)
    c = lh * 0.55
    return [
        (a0 + 0.02, a0 + w * 0.45, b0 + d * 0.5, b1 - 0.02, z, z + c),
        (a0 + w * 0.5, a1 - 0.02, b0 + d * 0.45, b1 - 0.03, z, z + c),
        (a0 + w * 0.45, a1 - 0.03, b0 + 0.02, b0 + d * 0.42, z, z + c * 0.9),
        (a0 + w * 0.3, a0 + w * 0.75, b0 + d * 0.3, b0 + d * 0.75, z + c, z + lh),
    ]


def build(p=P):
    m = Model()
    cabinet_door(m, p)
    a0, a1, b0, b1, z0, z1 = _tray(p)
    start = len(m.faces)
    m.box(a0, a1, b0, b1, z0, z1, "load", {"*": "load"})
    for x0, x1, y0, y1, za, zb in _load_boxes(p):
        m.box(x0, x1, y0, y1, za, zb, "load", {"*": "load"})
    # Bottle standing at the tray's front corner between the boxes.
    bx, by = a0 + (a1 - a0) * 0.35, b0 + (b1 - b0) * 0.42
    m.cylinder((bx, by, z1), (bx, by, z1 + 0.22), 0.035, "load", "load", sides=8)
    m.cylinder((bx, by, z1 + 0.22), (bx, by, z1 + 0.3), 0.014, "load", "load", sides=6)
    view_roles(m, start, "load", "card")
    return m


def classify(canvas):
    """1 tan card/wood, 2 dark brown door, 3 grey/white, 4 other colour."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > b + 40) & (mx >= 110)] = 1
    lab[op & (lab == 0) & (r > b + 8) & (mx < 110)] = 2
    lab[op & (lab == 0) & (mx - mn < 40)] = 3
    lab[op & (lab == 0)] = 4
    return lab


DOOR = [(22, 76), (73, 98), (73, 254), (64, 255), (15, 231), (15, 230), (22, 229)]
ROD = [(16, 98), (23, 98), (23, 233), (16, 233)]
LOAD = [(20, 64), (44, 36), (60, 34), (88, 46), (98, 62), (98, 70), (60, 90), (20, 72)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    load = _poly(canvas, LOAD) & opaque & (lab != 3)
    rod = _poly(canvas, ROD) & opaque & (lab == 3)
    door = _poly(canvas, DOOR) & opaque & ~load & ~rod
    cabinet = opaque & ~door & ~load & ~rod
    return {"cabinet": cabinet, "door": door, "rod": rod, "load": load}


def cabinet_roles(images, prefix, plane, image, values, canvas, parts, lab, p):
    """Rectified cabinet and door faces with their hidden finishes."""
    opaque = canvas[..., 3] >= 160
    cabinet, door = parts["cabinet"], parts["door"]
    grey = median(image, values, cabinet & (lab == 3) & opaque)
    brown = median(image, values, door & (lab == 2) & opaque)
    side, front, top = cabinet_faces(p)
    roles = {
        "side": plane("side", side, cabinet, (48, 128), 0.02, flat_fill(grey)),
        "front": plane("front", front, cabinet, (64, 128), 0.3, flat_fill(grey)),
        "top": plane("top", top, cabinet, (64, 64), 0.1, flat_fill(grey)),
        "door": plane("door", door_face(p), door, (64, 128), 0.3, flat_fill(brown)),
    }
    images[prefix + "steel"] = swatch(canvas, cabinet & (lab == 3), 48, 96, 101, tolerance=16)
    images[prefix + "door_back"] = swatch(canvas, door & (lab == 2), 48, 96, 102,
                                          tolerance=14)
    roles.update({
        "steel": prefix + "steel",
        "door_back": prefix + "door_back",
        "door_edge": flat(images, prefix + "door_edge",
                          tuple(min(255, int(v * 1.2)) for v in brown)),
        "plinth": flat(images, prefix + "plinth", tuple(int(v * 0.6) for v in grey)),
        "metal": flat(images, prefix + "metal", (150, 150, 155)),
    })
    return roles


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the salvaged-door pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    p = P
    prefix = "salvage_door_boxes_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    roles = cabinet_roles(images, prefix, plane, image, values, canvas, parts, lab, p)
    load = parts["load"]
    a0, a1, b0, b1, _, z = _tray(p)
    centre = ((a0 + a1) / 2, (b0 + b1) / 2, z + 0.1)
    card = swatch(canvas, load & (lab == 1), 48, 48, 103, tolerance=20)
    roles["load"] = plane("load", view_plane(centre, 0.55, 0.45), load, (96, 80), 0.05, card)
    images[prefix + "card"] = card
    roles["card"] = prefix + "card"
    return (
        assemble(build(), roles, planes, prefix),
        "Grey steel cabinet with an old door leaning on it and boxes on a tray on top",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
