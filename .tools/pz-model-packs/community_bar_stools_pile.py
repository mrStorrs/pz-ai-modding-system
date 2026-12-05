"""Bar-stools junk pile (DylansJunkstacks02_28) built from real parts.

Three dark wooden bar stools stand on the floor, one at the back with a
fourth stacked on its seat, one to +Y with a towel and a jar on its seat and
one to +X; a timber plank stands up in front of them, leaning back. Every
part takes the sprite through its own plane square to the view, masked to
that part. Dimensions are world-space tile units fitted with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, tyre, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_28"
CANVAS = [451, 486, 105, 155, 1, 95, 128, 256]

P = {
    # back stool: centre, seat radius, seat height; the stool stacked on it
    "mx": -0.28, "my": -0.2525, "mr": 0.2475, "mh": 0.6925, "th": 0.6,
    # stool to +Y (left on screen) and to +X (right on screen)
    "lx": -0.11, "ly": 0.255, "lr": 0.185, "lh": 0.655,
    "rx": 0.255, "ry": -0.1175, "rr": 0.18, "rh": 0.7075,
    # plank: foot (X, Y), top (X, Y, Z)
    "px": 0.315, "py": 0.39, "qx": 0.045, "qy": 0.0425, "qz": 0.985,
    # towel on the +Y stool: radius (fraction of the seat) and thickness
    "ts": 0.94, "tz": 0.0225,
    # legs: spread at the foot and at the seat (fractions of the seat radius),
    # seat thickness, leg radius, leg angle about the seat, rung height
    # (fraction of the leg)
    "sf": 0.9125, "ss": 0.5475, "sk": 0.11, "lw": 0.03, "la": 0.7875, "rg": 0.5525,
}

PLANK = 0.035
PARTS = ("stools", "plank", "towel")


def _stools(p):
    """Stools (x, y, z0, r, seat height above z0)."""
    out = []
    for k in ("m", "l", "r"):
        r = min(max(p[k + "r"], 0.1), 0.3)
        x = min(max(p[k + "x"], -0.5 + r), 0.5 - r)
        y = min(max(p[k + "y"], -0.5 + r), 0.5 - r)
        out.append((x, y, 0.0, r, max(p[k + "h"], 0.3)))
    m = out[0]
    out.append((m[0], m[1], m[4], m[3] * 0.95, max(p["th"], 0.25)))
    return out


def _stool(m, x, y, z0, r, h, p=P):
    top = z0 + h
    SEAT = min(max(p["sk"], 0.03), 0.1)
    lw = min(max(p["lw"], 0.015), 0.05)
    sf, ss = min(max(p["sf"], 0.4), 1.0), min(max(p["ss"], 0.3), 0.9)
    m.cylinder((x, y, top - SEAT), (x, y, top), r, "stools", "stools", sides=14)
    for k in range(4):
        a = p["la"] + k * math.pi / 2
        hi = (x + r * ss * math.cos(a), y + r * ss * math.sin(a), top - SEAT)
        lo = (x + r * sf * math.cos(a), y + r * sf * math.sin(a), z0)
        m.cylinder(lo, hi, lw, "stools", "stools", sides=6)
    # A round footring part way up the legs.
    t = min(max(p["rg"], 0.1), 0.8)
    rr = r * (sf + (ss - sf) * t)
    zr = z0 + (top - SEAT - z0) * t
    tyre(m, (x, y, zr), rr + lw * 0.8, rr - lw * 0.8, lw * 1.6, "stools", "stools", sides=14)


def _plank(p):
    foot = (min(max(p["px"], -0.45), 0.45), min(max(p["py"], -0.45), 0.45), 0.0)
    top = (min(max(p["qx"], -0.45), 0.45), min(max(p["qy"], -0.45), 0.45),
           max(p["qz"], 0.4))
    return foot, top


def _towel(p):
    """Cloth (x, y, z0, r, thickness) draped over the +Y stool's seat."""
    x, y, z0, r, h = _stools(p)[1]
    s = min(max(p["ts"], 0.5), 1.3) * r
    s = min(s, x + 0.5, 0.5 - x, y + 0.5, 0.5 - y)
    return x, y, z0 + h - 0.04, s, 0.04 + max(p["tz"], 0.01)


def build(p=P):
    m = Model()
    start = len(m.faces)
    for stool in _stools(p):
        _stool(m, *stool, p)
    view_roles(m, start, "stools", "stools_plain")
    start = len(m.faces)
    foot, top = _plank(p)
    m.cylinder(foot, top, PLANK * math.sqrt(2), "plank", "plank", sides=4)
    view_roles(m, start, "plank", "plank_plain")
    start = len(m.faces)
    x, y, z, r, t = _towel(p)
    m.cylinder((x, y, z), (x, y, z + t), r, "towel", "towel", sides=12)
    m.cylinder((x - 0.03, y, z + t), (x - 0.03, y, z + t + 0.1), 0.05, "towel", "towel",
               sides=10)
    view_roles(m, start, "towel", "towel_plain")
    return m


PLANK_POLY = [(56, 150), (64, 146), (71, 150), (71, 246), (63, 252), (56, 248)]
TOWEL_POLY = [(22, 175), (30, 164), (45, 163), (60, 170), (60, 180), (40, 190), (22, 186)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    light = (np.maximum(np.maximum(r, g), b) >= 120) | (g > r)
    plank = _poly(canvas, PLANK_POLY) & opaque & (g * 10 >= r * 7) & (r >= 70)
    towel = _poly(canvas, TOWEL_POLY) & opaque & light & ~plank
    stools = opaque & ~plank & ~towel
    return {"stools": stools, "plank": plank, "towel": towel}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the bar-stools pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    p = P
    prefix = "salvage_bar_stools_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.7)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 211 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 1.0), mask, (128, 160), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Four dark bar stools, one stacked on another, a towel and jar on one and a "
        "timber plank standing in front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
