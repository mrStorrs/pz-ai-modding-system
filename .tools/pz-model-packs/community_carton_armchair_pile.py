"""Carton-armchair junk pile (DylansJunkstacks02_54) built from real parts.

A wicker armchair, back to -Y, rolled arms along Y at its X sides and a
grey cushion on its seat, holds a big carton; a grey metal chair, back to
-X, stands on the carton with a speaker on its seat. Every part takes the
sprite through its own plane square to the view, masked to that part.
Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_54"
CANVAS = [630, 0, 115, 253, 5, 0, 128, 256]

P = {
    # armchair footprint, seat height, arm height, back height, arm width, back depth
    "x0": -0.465, "x1": 0.375, "y0": -0.43, "y1": 0.3825, "sh": 0.3175, "ah": 0.6625, "bh": 0.67,
    "aw": 0.1425, "bd": 0.175,
    # carton on the seat: footprint and height
    "kx0": -0.3, "kx1": 0.3, "ky0": -0.3, "ky1": 0.3, "kh": 0.8,
    # metal chair on the carton: half size, seat height, back height
    "cs": 0.22, "csh": 0.3975, "cbh": 0.5475,
    # speaker on the metal chair: half width, height
    "ss": 0.085, "sh2": 0.3875,
}

LEG = 0.05
TUBE = 0.022
PARTS = ("armchair", "carton", "chair", "speaker")


def _arm(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    x1, y1 = max(x1, x0 + 0.4), max(y1, y0 + 0.4)
    sh = max(p["sh"], 0.15)
    aw = min(max(p["aw"], 0.08), 0.25)
    bd = min(max(p["bd"], 0.06), 0.3)
    return x0, x1, y0, y1, sh, max(p["ah"], sh + 0.12), max(p["bh"], sh + 0.25), aw, bd


def _carton(p):
    x0, x1, y0, y1, sh, _, _, aw, bd = _arm(p)
    a0, a1 = max(p["kx0"], x0 + aw - 0.05), min(p["kx1"], x1 - aw + 0.05)
    b0, b1 = max(p["ky0"], y0 + bd), min(p["ky1"], y1)
    return a0, max(a1, a0 + 0.2), b0, max(b1, b0 + 0.2), sh, sh + max(p["kh"], 0.2)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, sh, ah, bh, aw, bd = _arm(p)
    for lx in (x0 + 0.02, x1 - 0.02 - LEG):
        for ly in (y0 + 0.02, y1 - 0.02 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, 0.1, "armchair", {"*": "armchair"})
    m.box(x0, x1, y0, y1, 0.1, sh, "armchair", {"*": "armchair"})
    m.box(x0, x0 + aw, y0, y1, sh, ah, "armchair", {"*": "armchair"})
    m.box(x1 - aw, x1, y0, y1, sh, ah, "armchair", {"*": "armchair"})
    m.box(x0 + aw, x1 - aw, y0, y0 + bd, sh, bh, "armchair", {"*": "armchair"})
    view_roles(m, start, "armchair", "armchair_plain")
    start = len(m.faces)
    k = _carton(p)
    m.box(*k, "carton", {"*": "carton"})
    view_roles(m, start, "carton", "carton_plain")
    start = len(m.faces)
    cs = min(max(p["cs"], 0.12), 0.3)
    cx, cy, top = (k[0] + k[1]) / 2, (k[2] + k[3]) / 2, k[5]
    csh = max(p["csh"], 0.2)
    for lx in (cx - cs + TUBE, cx + cs - TUBE):
        for ly in (cy - cs + TUBE, cy + cs - TUBE):
            m.cylinder((lx, ly, top), (lx, ly, top + csh), TUBE, "chair", "chair", sides=6)
    m.box(cx - cs, cx + cs, cy - cs, cy + cs, top + csh, top + csh + 0.04, "chair",
          {"*": "chair"})
    cbh = max(p["cbh"], 0.15)
    for ly in (cy - cs + TUBE, cy + cs - TUBE):
        m.cylinder((cx - cs + TUBE, ly, top + csh), (cx - cs + TUBE, ly, top + csh + cbh),
                   TUBE, "chair", "chair", sides=6)
    m.box(cx - cs, cx - cs + 0.03, cy - cs, cy + cs, top + csh + cbh * 0.4,
          top + csh + cbh, "chair", {"*": "chair"})
    view_roles(m, start, "chair", "chair_plain")
    start = len(m.faces)
    ss = min(max(p["ss"], 0.05), cs)
    z = top + csh + 0.04
    m.box(cx - ss, cx + ss, cy - ss * 1.2, cy + ss * 1.2, z, z + max(p["sh2"], 0.1),
          "speaker", {"*": "speaker"})
    view_roles(m, start, "speaker", "speaker_plain")
    return m


SPEAKER = [(50, 72), (64, 66), (76, 72), (76, 100), (62, 106), (50, 100)]
CARTON = [(22, 134), (54, 118), (102, 134), (102, 168), (60, 192), (22, 180)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    grey = mx - mn < 30
    yy = np.arange(canvas.shape[0])[:, None]
    speaker = _poly(canvas, SPEAKER) & opaque
    chair = opaque & grey & (yy < 150) & ~speaker
    carton = _poly(canvas, CARTON) & opaque & ~grey & ~chair
    armchair = opaque & ~speaker & ~chair & ~carton
    return {"armchair": armchair, "carton": carton, "chair": chair, "speaker": speaker}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the carton-armchair pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_carton_armchair_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1 = _arm(P)[:4]
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, 1.1)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 491 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.6), mask, (128, 256), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Wicker armchair holding a big carton with a metal chair standing on it and a "
        "speaker on the chair",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
