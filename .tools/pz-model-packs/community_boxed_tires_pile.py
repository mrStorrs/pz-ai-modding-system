"""Boxed-tyres junk pile (DylansJunkstacks01_46) built from real parts.

A grey road case with black rubber bumpers round its top edge and steel
corner caps carries a large cardboard box, a smaller yellowed box on that,
and on top two car tyres: one standing on its tread, axis along Y, and one
lying flat. Every part takes the sprite through its own plane square to the
view, masked to that part. Dimensions are world-space tile units fitted with
source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    make_plane,
    swatch,
    tyre,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_46"
CANVAS = [635, 0, 121, 246, 0, 7, 128, 256]

P = {
    # road case footprint and height
    "x0": -0.435, "x1": 0.435, "y0": -0.435, "y1": 0.435, "h": 0.3925,
    # large box: footprint and height
    "ax0": -0.4225, "ax1": 0.315, "ay0": -0.46, "ay1": 0.3325, "ah": 0.685,
    # small box: footprint and height
    "bx0": -0.295, "bx1": 0.3, "by0": -0.3, "by1": 0.3125, "bh": 0.4925,
    # standing tyre: centre X, Y; flat tyre: centre X, Y; outer radius, width
    "sx": -0.2, "sy": 0.0825, "fx": -0.08, "fy": -0.1, "tr": 0.24, "tw": 0.15,
}

BUMPER = 0.06
PARTS = ("case", "box", "tyres")


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _case(p):
    return (max(p["x0"], -0.5 + BUMPER), min(p["x1"], 0.5 - BUMPER),
            max(p["y0"], -0.5 + BUMPER), min(p["y1"], 0.5 - BUMPER), max(p["h"], 0.1))


def _on(lo, a0, a1, b0, b1, h):
    """A box held on the top of `lo` (x0, x1, y0, y1, z0, z1)."""
    a0, a1 = max(a0, lo[0]), min(a1, lo[1])
    b0, b1 = max(b0, lo[2]), min(b1, lo[3])
    return a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.1), lo[5], lo[5] + max(h, 0.05)


def _boxes(p):
    c = _case(p)
    big = _on(c[:4] + (0, c[4]), p["ax0"], p["ax1"], p["ay0"], p["ay1"], p["ah"])
    small = _on(big, p["bx0"], p["bx1"], p["by0"], p["by1"], p["bh"])
    return big, small


def _tyres(p):
    """Standing tyre (x, y, z) and flat tyre (x, y, z), outer radius, width.
    Both stand on the small box's top, their centres over it."""
    _, s = _boxes(p)
    r = min(max(p["tr"], 0.15), 0.4)
    w = min(max(p["tw"], 0.1), 0.3)
    hold = lambda v, lo, hi: min(max(v, lo), hi)
    sx = hold(p["sx"], s[0] + r * 0.5, s[1] - r * 0.5)
    sy = hold(p["sy"], s[2] + w / 2, s[3] - w / 2)
    fx = hold(p["fx"], s[0], s[1])
    fy = hold(p["fy"], s[2], s[3])
    # Keep the flat tyre clear of the standing one.
    if abs(fy - sy) < r + w / 2 and abs(fx - sx) < r * 2:
        fy = min(fy, sy - w / 2 - r - 0.01)
    return (sx, sy, s[5] + r), (fx, fy, s[5] + w / 2), r, w


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _case(p)
    m.box(x0, x1, y0, y1, 0, h - BUMPER, "case", {"*": "case"})
    m.box(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, h - BUMPER, h, "case", {"*": "case"})
    view_roles(m, start, "case", "case_plain")
    start = len(m.faces)
    for k, (a0, a1, b0, b1, z0, z1) in enumerate(_boxes(p)):
        start = len(m.faces)
        m.box(a0, a1, b0, b1, z0, z1, "box", {"*": "box"})
        view_roles(m, start, "box", ("box_plain", "small_plain")[k])
    start = len(m.faces)
    st, fl, r, w = _tyres(p)
    tyre(m, st, r, r * 0.6, w, "tyres", "tyres", sides=16, tilt=math.pi / 2, axis=0)
    tyre(m, fl, r, r * 0.6, w, "tyres", "tyres", sides=16)
    view_roles(m, start, "tyres", "tyres_plain")
    return m


def classify(canvas):
    """1 tan card, 2 grey/steel, 3 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > b + 30)] = 1
    lab[op & (lab == 0) & (mx >= 70)] = 2
    lab[op & (lab == 0)] = 3
    return lab


TYRES = [(30, 62), (50, 56), (64, 68), (100, 68), (101, 96), (60, 104), (30, 98)]
CASE = [(4, 188), (62, 212), (123, 186), (123, 232), (62, 254), (4, 232)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    tyres = _poly(canvas, TYRES) & opaque & (lab != 1)
    case = _poly(canvas, CASE) & opaque & (lab != 1)
    box = opaque & ~tyres & ~case
    return {"case": case, "box": box, "tyres": tyres}


def _centre(boxes):
    lo = [min(b[i] for b in boxes) for i in (0, 2, 4)]
    hi = [max(b[i] for b in boxes) for i in (1, 3, 5)]
    return tuple((lo[i] + hi[i]) / 2 for i in range(3))


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the boxed-tyres pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    p = P
    prefix = "salvage_boxed_tires_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    c = _case(p)
    big, small = _boxes(p)
    st, _, r, _ = _tyres(p)
    centres = {
        "case": _centre([c[:4] + (0, c[4])]),
        "box": _centre([big, small]),
        "tyres": (st[0], st[1], st[2]),
    }
    tones = {"case": 2, "box": 1, "tyres": 3}
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask & (lab == tones[part]), 32, 32, 171 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centres[part], 0.75, 0.75), mask, (128, 128),
                            0.02, plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    # Each box's hidden faces take its own card: the big one below the small.
    for key, area, seed in (("box_plain", (15, 112, 152, 200), 174),
                            ("small_plain", (26, 100, 100, 140), 175)):
        images[prefix + key] = swatch(canvas, parts["box"] & (lab == 1), 32, 32, seed,
                                      box=area, tolerance=18)
        roles[key] = prefix + key
    return (
        assemble(build(), roles, planes, prefix),
        "Grey road case with two cardboard boxes and two tyres stacked on it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
