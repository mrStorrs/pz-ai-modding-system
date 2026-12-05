"""Monitor-chair junk pile (DylansJunkstacks02_44) built from real parts.

A small brown club armchair, back to -Y and arms along Y at its X sides,
holds an old beige monitor on its seat, screen to +Y, with a green keyboard
laid across the monitor's top. Every part takes the sprite through its own
plane square to the view, masked to that part. Dimensions are world-space
tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_44"
CANVAS = [757, 808, 87, 130, 29, 112, 128, 256]

P = {
    # chair footprint, seat height, arm height, back height, arm width, back depth
    "x0": -0.3225, "x1": 0.29, "y0": -0.42, "y1": 0.15, "sh": 0.4875, "ah": 0.8625, "bh": 1.055,
    "aw": 0.04, "bd": 0.27,
    # monitor on the seat: footprint and height
    "mx0": -0.2025, "mx1": 0.21, "my0": -0.2, "my1": 0.2, "mh": 0.5425,
    # keyboard on the monitor: length along X, width, overhang to +X
    "kl": 0.625, "kw": 0.24, "ko": 0.26,
}

LEG = 0.05
PARTS = ("chair", "monitor", "keyboard")


def _chair(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    x1, y1 = max(x1, x0 + 0.35), max(y1, y0 + 0.35)
    sh = max(p["sh"], 0.15)
    # Club-chair proportions: padded arms a little above the seat.
    aw = min(max(p["aw"], 0.08), 0.2)
    bd = min(max(p["bd"], 0.05), 0.25)
    ah = min(max(p["ah"], sh + 0.1), sh + 0.25)
    return x0, x1, y0, y1, sh, ah, max(p["bh"], sh + 0.2), aw, bd


def _monitor(p):
    x0, x1, y0, y1, sh, _, _, aw, bd = _chair(p)
    a0, a1 = max(p["mx0"], x0 + aw), min(p["mx1"], x1 - aw)
    b0, b1 = max(p["my0"], y0 + bd), min(p["my1"], y1)
    return a0, max(a1, a0 + 0.15), b0, max(b1, b0 + 0.15), sh, sh + max(p["mh"], 0.15)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, sh, ah, bh, aw, bd = _chair(p)
    for lx in (x0 + 0.02, x1 - 0.02 - LEG):
        for ly in (y0 + 0.02, y1 - 0.02 - LEG):
            m.box(lx, lx + LEG, ly, ly + LEG, 0, 0.12, "chair", {"*": "chair"})
    m.box(x0, x1, y0, y1, 0.12, sh, "chair", {"*": "chair"})
    m.box(x0, x0 + aw, y0, y1, sh, ah, "chair", {"*": "chair"})
    m.box(x1 - aw, x1, y0, y1, sh, ah, "chair", {"*": "chair"})
    m.box(x0 + aw, x1 - aw, y0, y0 + bd, sh, bh, "chair", {"*": "chair"})
    view_roles(m, start, "chair", "chair_plain")
    start = len(m.faces)
    mon = _monitor(p)
    m.box(*mon, "monitor", {"*": "monitor"})
    view_roles(m, start, "monitor", "monitor_plain")
    start = len(m.faces)
    kl, kw = min(max(p["kl"], 0.2), 0.7), min(max(p["kw"], 0.08), 0.3)
    ko = min(max(p["ko"], 0.0), 0.3)
    cy = (mon[2] + mon[3]) / 2
    k1 = min(mon[1] + ko, 0.5)
    m.box(k1 - kl, k1, cy - kw / 2, cy + kw / 2, mon[5], mon[5] + 0.035, "keyboard",
          {"*": "keyboard"})
    view_roles(m, start, "keyboard", "keyboard_plain")
    return m


MONITOR = [(40, 146), (56, 138), (74, 146), (74, 175), (70, 200), (36, 186), (36, 160)]
KEYBOARD = [(52, 128), (62, 122), (98, 154), (98, 162), (84, 164), (52, 136)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    green = (g > r + 10) & (g > b)
    keyboard = _poly(canvas, KEYBOARD) & opaque & (green | (mx >= 160))
    # Everything in the monitor's outline but the chair's brown upholstery.
    monitor = _poly(canvas, MONITOR) & opaque & ~keyboard & ~((r > b + 12) & (mx < 120))
    chair = opaque & ~keyboard & ~monitor
    return {"chair": chair, "monitor": monitor, "keyboard": keyboard}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the monitor-chair pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_monitor_chair_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1 = _chair(P)[:4]
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, 0.5)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 471 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.7, 0.7), mask, (128, 128), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Brown club armchair holding an old monitor with a keyboard laid on top",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
