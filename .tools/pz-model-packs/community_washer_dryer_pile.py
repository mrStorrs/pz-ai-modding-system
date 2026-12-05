"""Washer-dryer junk pile (DylansJunkstacks01_14) built from real parts.

A white front-loading washing machine, its door to +X, has a white panel
leaning on its +Y side; a cream top-loader stands on it carrying two cage
crates side by side. Every part takes the sprite through its own plane
square to the view, masked to that part. Dimensions are world-space tile
units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_14"
CANVAS = [0, 600, 109, 204, 5, 48, 128, 256]

P = {
    # washer footprint and height
    "x0": -0.3475, "x1": 0.4025, "y0": -0.37, "y1": 0.3825, "h": 0.9025,
    # dryer on the washer: footprint and height
    "dx0": -0.3925, "dx1": 0.2925, "dy0": -0.4325, "dy1": 0.33, "dh": 0.8425,
    # crates on the dryer: footprint (split in two along y) and height
    "kx0": -0.23, "kx1": 0.35, "ky0": -0.325, "ky1": 0.25, "kh": 0.2825,
    # panel on the +Y side: x span, y, height
    "px0": -0.465, "px1": 0.0975, "py": 0.35, "ph": 0.84,
}

GAP = 0.02
PARTS = ("washer", "dryer", "crates", "panel")


def _box(p, k, least=0.1, lim=0.5):
    a0, a1 = max(p[k + "x0"], -lim), min(p[k + "x1"], lim)
    b0, b1 = max(p[k + "y0"], -lim), min(p[k + "y1"], lim)
    return a0, max(a1, a0 + least), b0, max(b1, b0 + least)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1 = _box(p, "", 0.3)
    h = max(p["h"], 0.3)
    m.box(x0, x1, y0, y1, 0, h, "washer", {"*": "washer"})
    view_roles(m, start, "washer", "washer_plain")
    start = len(m.faces)
    d0, d1, e0, e1 = _box(p, "d", 0.3)
    dh = h + max(p["dh"], 0.3)
    m.box(d0, d1, e0, e1, h, dh, "dryer", {"*": "dryer"})
    view_roles(m, start, "dryer", "dryer_plain")
    start = len(m.faces)
    k0, k1, l0, l1 = _box(p, "k", 0.2)
    k0, k1, l0, l1 = max(k0, d0), min(k1, d1), max(l0, e0), min(l1, e1)
    lm = (l0 + l1) / 2
    kh = dh + max(p["kh"], 0.08)
    m.box(k0, max(k1, k0 + 0.1), lm + GAP / 2, max(l1, lm + 0.1), dh, kh, "crates",
          {"*": "crates"})
    m.box(k0, max(k1, k0 + 0.1), l0, lm - GAP / 2, dh, kh, "crates", {"*": "crates"})
    view_roles(m, start, "crates", "crates_plain")
    start = len(m.faces)
    a0, a1 = max(p["px0"], -0.5), min(p["px1"], 0.5)
    py = min(max(p["py"], y1), 0.48)
    m.box(a0, max(a1, a0 + 0.15), py, py + 0.02, 0, max(p["ph"], 0.2), "panel",
          {"*": "panel"})
    view_roles(m, start, "panel", "panel_plain")
    return m


CRATES = [(18, 74), (34, 58), (74, 46), (110, 56), (110, 84), (68, 104), (30, 92)]
PANEL = [(5, 166), (18, 160), (45, 172), (45, 238), (36, 242), (5, 228)]


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mn = np.minimum(np.minimum(r, g), b)
    yy = np.arange(canvas.shape[0])[:, None]
    xx = np.arange(canvas.shape[1])[None, :]
    crates = _poly(canvas, CRATES) & opaque & (mn < 150)
    panel = _poly(canvas, PANEL) & opaque
    # Below the dryer's bottom edges, which meet at its front corner (60, 172).
    washer = opaque & (yy > 172 - 0.45 * np.abs(xx - 60)) & ~panel
    dryer = opaque & ~crates & ~panel & ~washer
    return {"washer": washer, "dryer": dryer, "crates": crates, "panel": panel}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the washer-dryer pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_washer_dryer_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 1.0)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        # The washer's hidden faces take its pale casing.
        pale = canvas[..., :3].min(axis=2) >= 140
        tone = mask & pale if part == "washer" else mask
        plain = swatch(canvas, tone, 32, 32, 641 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.3), mask, (128, 192), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Washing machine with a panel at its side carrying a top-loader and two "
        "cage crates",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
