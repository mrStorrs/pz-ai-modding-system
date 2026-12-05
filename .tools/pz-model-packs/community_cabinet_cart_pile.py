"""Cabinet-cart junk pile (DylansJunkstacks02_29) built from real parts.

A grey steel filing cabinet, drawers to +X and papers taped to its +Y side,
rests across a dark kitchen bin at the +Y side and a steel trolley with a
tray top and castered base at the -Y side; a bag of greens lies on the bin
beside it. Every part takes the sprite through its own plane square to the
view, masked to that part. Dimensions are world-space tile units fitted
with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_29"
CANVAS = [0, 796, 109, 206, 4, 36, 128, 256]

P = {
    # bin: footprint and height
    "ax0": -0.4875, "ax1": 0.06, "ay0": -0.04, "ay1": 0.435, "ah": 0.795,
    # trolley: footprint and height
    "tx0": 0.085, "tx1": 0.315, "ty0": -0.4575, "ty1": -0.1075, "th": 0.665,
    # cabinet: footprint, height above its seat
    "cx0": -0.475, "cx1": 0.185, "cy0": -0.365, "cy1": 0.1275, "ch": 1.25,
    # greens on the bin: half size, height
    "gs": 0.085, "gh": 0.1525,
}

TUBE = 0.02
PARTS = ("cabinet", "bin", "trolley", "greens")


def _box(p, k, least=0.15):
    a0, a1 = max(p[k + "x0"], -0.5), min(p[k + "x1"], 0.5)
    b0, b1 = max(p[k + "y0"], -0.5), min(p[k + "y1"], 0.5)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def _seat(p):
    """The cabinet rests on the higher of the bin and trolley tops."""
    return max(max(p["ah"], 0.15), max(p["th"], 0.15))


def build(p=P):
    m = Model()
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "c", 0.25)
    z = _seat(p)
    m.box(a0, a1, b0, b1, z, z + max(p["ch"], 0.3), "cabinet", {"*": "cabinet"})
    view_roles(m, start, "cabinet", "cabinet_plain")
    start = len(m.faces)
    a0, a1, b0, b1 = _box(p, "a")
    ah = max(p["ah"], 0.15)
    m.box(a0, a1, b0, b1, 0, ah, "bin", {"*": "bin"})
    view_roles(m, start, "bin", "bin_plain")
    start = len(m.faces)
    t0, t1, u0, u1 = _box(p, "t")
    th = max(p["th"], 0.15)
    m.box(t0, t1, u0, u1, th - 0.04, th, "trolley", {"*": "trolley"})
    cx, cy = (t0 + t1) / 2, (u0 + u1) / 2
    m.cylinder((cx, cy, 0.06), (cx, cy, th - 0.04), TUBE, "trolley", "trolley", sides=6)
    m.cylinder((t0, cy, 0.06), (t1, cy, 0.06), TUBE, "trolley", "trolley", sides=6)
    m.cylinder((cx, u0, 0.06), (cx, u1, 0.06), TUBE, "trolley", "trolley", sides=6)
    for wx, wy in ((t0, cy), (t1, cy), (cx, u0), (cx, u1)):
        m.box(wx - 0.03, wx + 0.03, wy - 0.03, wy + 0.03, 0, 0.06, "trolley",
              {"*": "trolley"})
    view_roles(m, start, "trolley", "trolley_plain")
    start = len(m.faces)
    gs = min(max(p["gs"], 0.04), 0.2)
    gx, gy = a0 + gs, b1 - gs
    m.box(gx - gs, gx + gs, gy - gs, gy + gs, ah, ah + max(p["gh"], 0.04), "greens",
          {"*": "greens"})
    view_roles(m, start, "greens", "greens_plain")
    return m


BIN = [(4, 165), (30, 155), (70, 170), (70, 240), (38, 242), (4, 228)]
TROLLEY = [(68, 176), (98, 160), (106, 160), (108, 225), (80, 232), (66, 215)]
GREENS = [(4, 150), (18, 140), (46, 162), (46, 180), (24, 182), (4, 170)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    green = (g > r + 10) & (g > b + 10)
    tan = (r > b + 30)
    greens = _poly(canvas, GREENS) & opaque & (green | tan)
    bin_ = _poly(canvas, BIN) & opaque & ~greens
    trolley = _poly(canvas, TROLLEY) & opaque & ~bin_
    cabinet = opaque & ~greens & ~bin_ & ~trolley
    return {"cabinet": cabinet, "bin": bin_, "trolley": trolley, "greens": greens}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the cabinet-cart pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_cabinet_cart_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 1.0)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 451 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.35), mask, (128, 224), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Grey filing cabinet resting across a kitchen bin and a steel trolley, a bag of "
        "greens on the bin",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
