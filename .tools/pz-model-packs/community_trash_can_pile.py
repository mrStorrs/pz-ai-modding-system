"""Trash-can junk pile (DylansJunkstacks02_12) built from real parts.

A galvanised ribbed trash can, overflowing: a white bag, orange scrap and a
green street sign lie heaped across its mouth; a spade leans against its +X
side, blade on the floor, and a garden gnome stands at its -X+Y foot. Every
part takes the sprite through its own plane square to the view, masked to
that part. Dimensions are world-space tile units fitted with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    flat,
    make_plane,
    median,
    swatch,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks02_12"
CANVAS = [846, 843, 83, 118, 21, 119, 128, 256]

P = {
    # can: centre, radius, height
    "cx": -0.075, "cy": -0.075, "cr": 0.2675, "ch": 0.88,
    # heap on the mouth: half size along X and Y, height, lean of the sign
    "hx": 0.4175, "hy": 0.3525, "hh": 0.33, "sl": 0.04,
    # spade: blade foot (X, Y), handle top (X, Y, Z)
    "bx": 0.32, "by": -0.1125, "tx": 0.0675, "ty": -0.285, "tz": 1.02,
    # gnome: centre and height
    "gx": -0.125, "gy": 0.28, "gh": 0.3525,
}

SIDES = 16
PARTS = ("can", "heap", "spade", "gnome")


def _can(p):
    r = min(max(p["cr"], 0.12), 0.4)
    x = min(max(p["cx"], -0.5 + r), 0.5 - r)
    y = min(max(p["cy"], -0.5 + r), 0.5 - r)
    return x, y, r, max(p["ch"], 0.3)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x, y, r, h = _can(p)
    m.cylinder((x, y, 0), (x, y, h * 0.06), r * 0.93, "can", "can", sides=SIDES)
    m.cylinder((x, y, h * 0.06), (x, y, h), r, "can", "can", sides=SIDES)
    m.cylinder((x, y, h - 0.03), (x, y, h + 0.01), r * 1.05, "can", "can", sides=SIDES)
    view_roles(m, start, "can", "can_plain")
    start = len(m.faces)
    hx = min(max(p["hx"], 0.1), 0.45)
    hy = min(max(p["hy"], 0.1), 0.45)
    hh = max(p["hh"], 0.08)
    z = h + 0.01
    # A mound of scrap over the mouth in three uneven courses, a bag on it and
    # the sign tilted across.
    for k, (f, dx, dy) in enumerate(((1.0, 0, 0), (0.75, -0.04, 0.03), (0.45, -0.08, -0.02))):
        # Each course stays inside the tile, so no point is clamped onto another.
        rx = min(hx * f, 0.49 - abs(x + dx))
        ry = min(hy * f, 0.49 - abs(y + dy))
        z0 = z + hh * 0.18 * k
        ring = [(x + dx + rx * math.cos(t), y + dy + ry * math.sin(t))
                for t in (math.tau * (i + 0.3 * (i % 2)) / 9 for i in range(9))]
        lo = [(u, v, z0) for u, v in ring]
        hi = [(u, v, z0 + hh * 0.2) for u, v in ring]
        for i in range(9):
            j = (i + 1) % 9
            m.quad([lo[i], lo[j], hi[j], hi[i]], "heap", "heap", None,
                   (ring[i][0] - x, ring[i][1] - y, 0))
        m.quad(hi, "heap", "heap", None, (0, 0, 1))
        m.quad(lo, "heap", "heap", None, (0, 0, -1))
    sl = min(max(p["sl"], 0.0), 0.6)
    a, b = (min(x + hx, 0.5), y - hy * 0.2), (x - hx * 0.2, min(y + hy, 0.5))
    m.quad([(a[0], a[1], z), (b[0], b[1], z), (b[0] - sl * 0.3, b[1] - sl * 0.3,
            z + hh), (a[0] - sl * 0.3, a[1] - sl * 0.3, z + hh)], "heap", "heap", None,
           (1, 1, 0.5))
    m.quad([(a[0], a[1], z), (a[0] - sl * 0.3, a[1] - sl * 0.3, z + hh),
            (b[0] - sl * 0.3, b[1] - sl * 0.3, z + hh), (b[0], b[1], z)], "heap", "sign",
           None, (-1, -1, -0.5))
    view_roles(m, start, "heap", "heap_plain")
    # The street sign's back is plain green.
    pts, part, _, plane = m.faces[-1]
    m.faces[-1] = (pts, part, "sign", plane)
    start = len(m.faces)
    bx, by = min(max(p["bx"], -0.45), 0.45), min(max(p["by"], -0.45), 0.45)
    top = (min(max(p["tx"], -0.45), 0.45), min(max(p["ty"], -0.45), 0.45),
           max(p["tz"], 0.4))
    neck = (bx, by, 0.3)
    # Blade: a flat plate from the floor to its neck, face to +X.
    m.quad([(bx, by - 0.1, 0.0), (bx, by + 0.1, 0.0), (bx, by + 0.08, 0.3),
            (bx, by - 0.08, 0.3)], "spade", "spade", None, (1, 0, 0))
    m.quad([(bx, by - 0.1, 0.0), (bx, by - 0.08, 0.3), (bx, by + 0.08, 0.3),
            (bx, by + 0.1, 0.0)], "spade", "spade", None, (-1, 0, 0))
    m.cylinder(neck, top, 0.018, "spade", "spade", sides=6)
    view_roles(m, start, "spade", "spade_plain")
    start = len(m.faces)
    gx, gy = min(max(p["gx"], -0.42), 0.42), min(max(p["gy"], -0.42), 0.42)
    gh = min(max(p["gh"], 0.15), 0.6)
    m.cylinder((gx, gy, 0), (gx, gy, gh * 0.55), 0.07, "gnome", "gnome", sides=10)
    ang = [math.tau * (i + 0.5) / 10 for i in range(10)]
    ring = [(gx + 0.065 * math.cos(t), gy + 0.065 * math.sin(t), gh * 0.55) for t in ang]
    for i in range(10):
        j = (i + 1) % 10
        m.quad([ring[i], ring[j], (gx, gy, gh)], "gnome", "gnome", None,
               (math.cos(ang[i]), math.sin(ang[i]), 0.4))
    view_roles(m, start, "gnome", "gnome_plain")
    return m


HEAP = [(22, 145), (40, 128), (56, 120), (70, 121), (96, 135), (104, 150), (92, 165),
        (60, 175), (35, 165)]
SPADE = [(84, 150), (92, 150), (100, 190), (102, 232), (88, 246), (84, 200)]
GNOME = [(30, 205), (42, 205), (46, 240), (28, 240)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    opaque = a >= 160
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    grey = mx - mn < 28
    gnome = _poly(canvas, GNOME) & opaque
    spade = _poly(canvas, SPADE) & opaque & ~gnome & ((r > b + 15) | grey)
    yy = np.arange(canvas.shape[0])[:, None]
    heap = _poly(canvas, HEAP) & opaque & ~spade & (~grey | (mx >= 200) | (yy < 150))
    can = opaque & ~gnome & ~spade & ~heap
    return {"can": can, "heap": heap, "spade": spade, "gnome": gnome}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the trash-can pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_trash_can_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x, y, r, h = _can(P)
    centre = (x, y, h * 0.7)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 271 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.7, 0.8), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    green = parts["heap"] & (g > r + 30) & (g > b + 20)
    roles["sign"] = flat(images, prefix + "sign", median(image, values, green))
    return (
        assemble(build(), roles, planes, prefix),
        "Overflowing galvanised trash can with a spade leaning on it and a garden gnome",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
