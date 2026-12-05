"""Microwave-and-pallet junk pile (DylansJunkstacks02_38) built from real parts.

A white steel counter, open below on its +X side, stands at the back; in
front of it, to +Y, two white microwaves are stacked, doors to +Y. A wooden
pallet lies across the tops of the upper microwave and the counter, with a
blue bottle on the microwave, and a low side table with a white sheet
folded on its top stands on the pallet. Every part takes the sprite
through its own plane square to the view, masked to that part. Dimensions
are world-space tile units fitted with source_fit.
"""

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

NAME = "DylansJunkstacks02_38"
CANVAS = [255, 162, 122, 149, 4, 98, 128, 256]

P = {
    # counter: footprint, height and the top of the opening below it
    "fx0": -0.09, "fx1": 0.4475, "fy0": -0.4775, "fy1": -0.005, "fh": 0.865, "fo": 0.315,
    # lower microwave: footprint and height
    "ax0": -0.4425, "ax1": 0.2375, "ay0": -0.015, "ay1": 0.485, "ah": 0.465,
    # upper microwave: footprint and height
    "bx0": -0.43, "bx1": 0.24, "by0": -0.03, "by1": 0.4, "bh": 0.4,
    # pallet: footprint and thickness
    "px0": -0.39, "px1": 0.31, "py0": -0.4425, "py1": 0.215, "pt": 0.14,
    # side table on the pallet: footprint and height
    "sx0": -0.4, "sx1": 0.32, "sy0": -0.45, "sy1": 0.0875, "st": 0.2575,
}

PARTS = ("counter", "microwaves", "pallet", "sheet")
LEG = 0.035


def _rect(p, k, lo=-0.5, hi=0.5, least=0.15):
    a0, a1 = max(p[k + "x0"], lo), min(p[k + "x1"], hi)
    b0, b1 = max(p[k + "y0"], lo), min(p[k + "y1"], hi)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def _boxes(p):
    counter = _rect(p, "f") + (0.0, max(p["fh"], 0.3))
    lower = _rect(p, "a") + (0.0, max(p["ah"], 0.15))
    a0, a1, b0, b1 = _rect(p, "b")
    a0, a1 = max(a0, lower[0] - 0.05), min(a1, lower[1] + 0.05)
    b0, b1 = max(b0, lower[2] - 0.05), min(b1, lower[3] + 0.05)
    upper = (a0, max(a1, a0 + 0.15), b0, max(b1, b0 + 0.15), lower[5],
             lower[5] + max(p["bh"], 0.15))
    z = max(counter[5], upper[5])
    pallet = _rect(p, "p") + (z, z + max(p["pt"], 0.05))
    s = _rect(p, "s", least=0.1)
    s0, s1 = max(s[0], pallet[0]), min(s[1], pallet[1])
    t0, t1 = max(s[2], pallet[2]), min(s[3], pallet[3])
    sheet = (s0, max(s1, s0 + 0.1), t0, max(t1, t0 + 0.1), pallet[5],
             pallet[5] + max(p["st"], 0.08))
    return {"counter": [counter], "microwaves": [lower, upper], "pallet": [pallet],
            "sheet": [sheet]}


def build(p=P):
    m = Model()
    boxes = _boxes(p)
    start = len(m.faces)
    x0, x1, y0, y1, _, h = boxes["counter"][0]
    o = min(max(p["fo"], 0.1), h - 0.15)
    # Shell above the opening, the +Y side panel to the floor, and legs at
    # the +X corners.
    m.box(x0, x1, y0, y1, o, h, "counter", {"*": "counter"})
    m.box(x0, x1, y1 - 0.03, y1, 0, o, "counter", {"*": "counter"})
    m.box(x0, x0 + 0.03, y0, y1, 0, o, "counter", {"*": "counter"})
    for ly in (y0, y1 - LEG):
        m.box(x1 - LEG, x1, ly, ly + LEG, 0, o, "counter", {"*": "counter"})
    view_roles(m, start, "counter", "counter_plain")
    for part in ("microwaves", "pallet"):
        start = len(m.faces)
        for box in boxes[part]:
            m.box(*box, part, {"*": part})
        view_roles(m, start, part, part + "_plain")
    start = len(m.faces)
    a0, a1, b0, b1, z0, z1 = boxes["sheet"][0]
    m.box(a0, a1, b0, b1, z1 - 0.05, z1, "sheet", {"*": "sheet"})
    for lx in (a0 + 0.02, a1 - 0.02 - LEG):
        for ly in (b0 + 0.02, b1 - 0.02 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, z0, z1 - 0.05, "sheet", {"*": "legs"})
    view_roles(m, start, "sheet", "sheet_plain")
    # The side table's thin black legs keep their own colour all round.
    for k in range(start, len(m.faces)):
        pts, part, role, plane = m.faces[k]
        if all(q[2] < z1 - 0.05 + 1e-9 for q in pts):
            m.faces[k] = (pts, part, "legs", plane)
    return m


SHEET = [(38, 108), (60, 97), (72, 98), (121, 128), (121, 139), (90, 142), (60, 128),
         (38, 120)]
COUNTER = [(80, 160), (122, 150), (122, 240), (80, 240)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    opaque = a >= 160
    mx = np.maximum(np.maximum(r, g), b)
    brown = (r > b + 30) & (r > g + 10)
    blue = b > r + 25
    dark = mx < 90
    yy = np.arange(canvas.shape[0])[:, None]
    sheet = (_poly(canvas, SHEET) | ((yy < 160) & dark)) & opaque & ~brown
    pallet = opaque & ~sheet & (brown | (blue & (yy < 180)))
    counter = _poly(canvas, COUNTER) & opaque & ~sheet & ~pallet
    microwaves = opaque & ~sheet & ~pallet & ~counter
    return {"counter": counter, "microwaves": microwaves, "pallet": pallet, "sheet": sheet}


def _centre(boxes):
    lo = [min(b[i] for b in boxes) for i in (0, 2, 4)]
    hi = [max(b[i] for b in boxes) for i in (1, 3, 5)]
    return tuple((lo[i] + hi[i]) / 2 for i in range(3))


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the microwave-and-pallet pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_microwave_pallet_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    boxes = _boxes(P)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 241 + k, tolerance=18)
        roles[part] = plane(part, view_plane(_centre(boxes[part]), 0.8, 0.8), mask,
                            (128, 128), 0.005, plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    dark = (canvas[..., :3].max(axis=2) < 90) & parts["sheet"]
    roles["legs"] = flat(images, prefix + "legs", median(image, values, dark))
    return (
        assemble(build(), roles, planes, prefix),
        "Two stacked microwaves beside a white steel counter, a pallet and a side "
        "table with a folded sheet on top",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
