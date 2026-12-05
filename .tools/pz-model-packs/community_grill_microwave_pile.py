"""Grill-and-microwave junk pile (DylansJunkstacks01_4) built from real parts.

A white microwave, door to +Y, stands on the floor; a dark gas grill
cabinet, knobs to +Y, stands on it with its lidded hood on top and slatted
wooden side shelves out to -X and +X, and a chrome toaster hangs under the
+X shelf. Every part takes the sprite through its own plane square to the
view, masked to that part. Dimensions are world-space tile units fitted
with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_4"
CANVAS = [753, 0, 117, 157, 0, 93, 128, 256]

P = {
    # microwave: footprint and height
    "ax0": -0.2275, "ax1": 0.4, "ay0": -0.0175, "ay1": 0.41, "ah": 0.45,
    # grill cabinet on it: footprint and height; hood height
    "bx0": -0.27, "bx1": 0.36, "by0": -0.1075, "by1": 0.4075, "bh": 0.7225, "hh": 0.3625,
    # side shelves: reach out from the cabinet, Y extent, drop below its top
    "sw": 0.4, "sy0": -0.1025, "sy1": 0.2925, "sd": 0.095,
    # toaster under the -Y shelf: height
    "th": 0.31,
}

SHELF = 0.03
PARTS = ("microwave", "grill", "shelves", "toaster")


def _box(p, k, z, least=0.15):
    a0, a1 = max(p[k + "x0"], -0.5), min(p[k + "x1"], 0.5)
    b0, b1 = max(p[k + "y0"], -0.5), min(p[k + "y1"], 0.5)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least), z, z + max(p[k + "h"], 0.1)


def _parts(p):
    micro = _box(p, "a", 0.0)
    body = _box(p, "b", micro[5])
    hood = (body[0] + 0.02, body[1] - 0.02, body[2], body[3], body[5],
            body[5] + max(p["hh"], 0.08))
    sw = min(max(p["sw"], 0.05), 0.45)
    b0, b1 = max(p["sy0"], body[2]), min(p["sy1"], body[3])
    b1 = max(b1, b0 + 0.1)
    z = body[5] - min(max(p["sd"], 0.0), 0.3)
    shelves = [(max(body[0] - sw, -0.5), body[0], b0, b1, z - SHELF, z),
               (body[1], min(body[1] + sw, 0.5), b0, b1, z - SHELF, z)]
    t = shelves[1]
    toaster = (t[0] + 0.02, t[1] - 0.02, t[2], t[3], z - SHELF - max(p["th"], 0.1),
               z - SHELF)
    return {"microwave": [micro], "grill": [body, hood], "shelves": shelves,
            "toaster": [toaster]}


def build(p=P):
    m = Model()
    for part, boxes in _parts(p).items():
        start = len(m.faces)
        for box in boxes:
            m.box(*box, part, {"*": part})
        view_roles(m, start, part, part + "_plain")
    return m


GRILL = [(20, 110), (35, 95), (60, 92), (95, 112), (92, 140), (90, 210), (62, 222),
         (22, 202)]
SHELVES = [[(0, 128), (22, 116), (28, 120), (28, 140), (8, 146), (0, 140)],
           [(66, 160), (96, 146), (112, 156), (112, 166), (82, 180), (66, 172)]]
TOASTER = [(66, 172), (92, 160), (112, 168), (112, 196), (90, 206), (66, 196)]
MICRO = [(20, 200), (44, 196), (90, 205), (90, 240), (60, 252), (20, 236)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    wood = (r > b + 40) & (r > g + 15)
    shelves = np.zeros(opaque.shape, bool)
    for pts in SHELVES:
        shelves |= _poly(canvas, pts)
    shelves &= opaque & wood
    toaster = _poly(canvas, TOASTER) & opaque & ~shelves & (mx >= 90)
    micro = _poly(canvas, MICRO) & opaque & ~toaster & ((mx >= 110) | (np.arange(
        canvas.shape[0])[:, None] >= 205))
    grill = opaque & ~shelves & ~toaster & ~micro
    return {"microwave": micro, "grill": grill, "shelves": shelves, "toaster": toaster}


def _centre(boxes):
    lo = [min(b[i] for b in boxes) for i in (0, 2, 4)]
    hi = [max(b[i] for b in boxes) for i in (1, 3, 5)]
    return tuple((lo[i] + hi[i]) / 2 for i in range(3))


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the grill-and-microwave pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_grill_microwave_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    boxes = _parts(P)
    centre = _centre([b for bs in boxes.values() for b in bs])
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 331 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.8, 1.0), mask, (128, 160), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Gas grill cabinet with wooden side shelves standing on a microwave, a toaster "
        "under one shelf",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
