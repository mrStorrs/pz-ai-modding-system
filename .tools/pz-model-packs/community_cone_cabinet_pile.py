"""Cone-cabinet junk pile (DylansJunkstacks01_40) built from real parts.

A low white kitchen unit, open underneath at its +X end, stands in front;
a tall white display cabinet, glass door to +X, stands behind it on the -X
side with cartons and a jar on its top; a road cone and a garden gnome
stand on the low unit and two timber posts lean against its +Y side.
Every part takes the sprite through its own plane square to the view,
masked to that part. Dimensions are world-space tile units fitted with
source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    make_plane,
    swatch,
    traffic_cone,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_40"
CANVAS = [855, 413, 106, 193, 16, 53, 128, 256]

P = {
    # low unit: footprint, height, depth of the opening under its +X end
    "x0": -0.15, "x1": 0.475, "y0": -0.42, "y1": 0.26, "h": 0.98, "od": 0.315,
    # tall cabinet: footprint and height
    "tx0": -0.36, "tx1": -0.015, "ty0": -0.335, "ty1": 0.29, "th": 1.715,
    # cartons on the cabinet: height; cone: centre and height; gnome: centre
    "kh": 0.11, "cx": 0.2275, "cy": -0.0875, "ch": 0.5875, "gx": 0.015, "gy": 0.15,
    # posts: Y of the two feet, foot X, height, lean toward -X
    "pa": 0.4225, "pb": 0.25, "px": 0.035, "ph": 1.2325, "pl": 0.0475,
}

POST = 0.045
PARTS = ("unit", "cabinet", "cartons", "cone", "gnome", "posts")


def _unit(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.4), y0, max(y1, y0 + 0.3), max(p["h"], 0.3)


def _cabinet(p):
    a0, a1 = max(p["tx0"], -0.5), min(p["tx1"], 0.5)
    b0, b1 = max(p["ty0"], -0.5), min(p["ty1"], 0.5)
    return a0, max(a1, a0 + 0.2), b0, max(b1, b0 + 0.2), max(p["th"], 0.5)


def _on_unit(p, kx, ky, r):
    x0, x1, y0, y1, h = _unit(p)
    return min(max(p[kx], x0 + r), x1 - r), min(max(p[ky], y0 + r), y1 - r), h


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _unit(p)
    od = min(max(p["od"], 0.0), x1 - x0 - 0.15)
    m.box(x0, x1, y0, y1, 0.45, h, "unit", {"*": "unit"})
    m.box(x0, x1 - od, y0, y1, 0, 0.45, "unit", {"*": "unit"})
    m.box(x1 - 0.06, x1, y0, y0 + 0.06, 0, 0.45, "unit", {"*": "unit"})
    m.box(x1 - 0.06, x1, y1 - 0.06, y1, 0, 0.45, "unit", {"*": "unit"})
    view_roles(m, start, "unit", "unit_plain")
    start = len(m.faces)
    a0, a1, b0, b1, th = _cabinet(p)
    m.box(a0, a1, b0, b1, 0, th - 0.05, "cabinet", {"*": "cabinet"})
    m.box(a0 - 0.02, a1 + 0.02, b0 - 0.02, b1 + 0.02, th - 0.05, th, "cabinet",
          {"*": "cabinet"})
    view_roles(m, start, "cabinet", "cabinet_plain")
    start = len(m.faces)
    kh = max(p["kh"], 0.08)
    cx, cy = (a0 + a1) / 2 + 0.03, (b0 + b1) / 2
    m.box(cx - 0.15, cx + 0.12, cy - 0.15, cy + 0.12, th, th + kh, "cartons",
          {"*": "cartons"})
    m.box(cx - 0.12, cx + 0.08, cy - 0.12, cy + 0.06, th + kh, th + 2 * kh * 0.8, "cartons",
          {"*": "cartons"})
    m.cylinder((cx - 0.02, b1 - 0.07, th), (cx - 0.02, b1 - 0.07, th + 0.16), 0.05,
               "cartons", "cartons", sides=8)
    view_roles(m, start, "cartons", "cartons_plain")
    start = len(m.faces)
    kx, ky, z = _on_unit(p, "cx", "cy", 0.15)
    traffic_cone(m, kx, ky, z, max(p["ch"], 0.2), 0.2, 0.13, 0.03, "cone", "cone", "cone")
    view_roles(m, start, "cone", "cone_plain")
    start = len(m.faces)
    gx, gy, z = _on_unit(p, "gx", "gy", 0.06)
    m.cylinder((gx, gy, z), (gx, gy, z + 0.16), 0.06, "gnome", "gnome", sides=8)
    traffic_cone(m, gx, gy, z + 0.16, 0.16, 0.06, 0.05, 0.005, "gnome", "gnome", "gnome",
                 sides=8)
    view_roles(m, start, "gnome", "gnome_plain")
    start = len(m.faces)
    px = min(max(p["px"], -0.5), 0.5)
    ph, pl = max(p["ph"], 0.3), min(max(p["pl"], 0.0), 0.4)
    for py in (p["pa"], p["pb"]):
        py = min(max(py, y1 + POST), 0.5 - POST)
        m.cylinder((px, py, 0), (px - pl, py, ph), POST, "posts", "posts", sides=6)
    view_roles(m, start, "posts", "posts_plain")
    return m


CARTONS = [(34, 82), (50, 64), (66, 64), (76, 72), (74, 92), (50, 98), (34, 92)]
CONE = [(62, 150), (76, 118), (78, 100), (90, 98), (96, 120), (108, 150), (88, 166),
        (62, 160)]
GNOME = [(50, 125), (56, 122), (64, 140), (66, 152), (60, 160), (50, 158)]
POSTS = [(18, 140), (52, 134), (52, 236), (34, 236), (18, 222)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    orange = (r > g + 40) & (r > b + 60)
    brown = (r > b + 20) & (mx < 170)
    pale = (mx >= 150) & (mx - mn < 50)
    cone = _poly(canvas, CONE) & opaque & orange
    gnome = _poly(canvas, GNOME) & opaque & ~pale & ~cone | (_poly(canvas, GNOME) & opaque
                                                            & pale & (mx > 225))
    gnome &= ~cone
    posts = _poly(canvas, POSTS) & opaque & brown & ~pale & ~gnome
    cartons = _poly(canvas, CARTONS) & opaque & ~pale
    yy = np.arange(canvas.shape[0])[:, None]
    xx = np.arange(canvas.shape[1])[None, :]
    rest = opaque & ~cone & ~gnome & ~posts & ~cartons
    # The cabinet ends at canvas x 88 and where the unit's top edge, from
    # (19, 142) rising gently to the right, hides its foot.
    unit = rest & ((yy > 142 + (xx - 19) * 0.2) | (xx > 88))
    cabinet = rest & ~unit
    return {"unit": unit, "cabinet": cabinet, "cartons": cartons, "cone": cone,
            "gnome": gnome, "posts": posts}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the cone-cabinet pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_cone_cabinet_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _unit(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 431 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.2), mask, (128, 192), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Low white kitchen unit with a road cone and a gnome, a tall glass cabinet with "
        "cartons behind it and two posts leaning on it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
