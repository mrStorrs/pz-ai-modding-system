"""Jukebox junk pile (DylansJunkstacks01_49) built from real parts.

A dark jukebox, its arched glowing front to +X, has newspapers heaped on
its top; a red can stands on the floor at its front and a carton with a
crowbar laid across it sits at its +X foot. Every part takes the sprite
through its own plane square to the view, masked to that part. Dimensions
are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_49"
CANVAS = [130, 168, 124, 162, 2, 83, 128, 256]

P = {
    # jukebox: footprint and height of its straight sides (the arch rises above)
    "x0": -0.42, "x1": 0.22, "y0": -0.335, "y1": 0.495, "h": 1.145,
    # papers on top: half size, height
    "ps": 0.215, "ph": 0.0675,
    # can: centre; carton: footprint and height
    "ux": 0.25, "uy": 0.32, "kx0": 0.15, "kx1": 0.4875, "ky0": -0.38, "ky1": -0.1, "kh": 0.37,
}

CAN_R = 0.06
PARTS = ("jukebox", "papers", "can", "carton")


def _juke(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.25), y0, max(y1, y0 + 0.3), max(p["h"], 0.4)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _juke(p)
    r = (y1 - y0) / 2
    m.box(x0, x1, y0, y1, 0, h, "jukebox", {"*": "jukebox"})
    m.cylinder((x0, (y0 + y1) / 2, h), (x1, (y0 + y1) / 2, h), r, "jukebox", "jukebox",
               sides=12)
    view_roles(m, start, "jukebox", "jukebox_plain")
    start = len(m.faces)
    ps = min(max(p["ps"], 0.05), 0.3)
    cx, cy = x0 + ps + 0.03, (y0 + y1) / 2 - 0.05
    z = h + r * 0.85
    m.box(cx - ps, cx + ps, cy - ps, cy + ps, z, z + max(p["ph"], 0.02), "papers",
          {"*": "papers"})
    view_roles(m, start, "papers", "papers_plain")
    start = len(m.faces)
    ux = min(max(p["ux"], x1 + CAN_R), 0.5 - CAN_R)
    uy = min(max(p["uy"], -0.5 + CAN_R), 0.5 - CAN_R)
    m.cylinder((ux, uy, 0), (ux, uy, 0.16), CAN_R, "can", "can", sides=10)
    view_roles(m, start, "can", "can_plain")
    start = len(m.faces)
    a0, a1 = max(p["kx0"], x1), min(p["kx1"], 0.5)
    b0, b1 = max(p["ky0"], -0.5), min(p["ky1"], 0.5)
    kh = max(p["kh"], 0.08)
    m.box(a0, max(a1, a0 + 0.12), b0, max(b1, b0 + 0.12), 0, kh, "carton", {"*": "carton"})
    m.cylinder((a0 - 0.05, b1 + 0.05, 0.02), (a1, b0 - 0.05, kh + 0.06), 0.02, "carton",
               "carton", sides=6)
    view_roles(m, start, "carton", "carton_plain")
    return m


PAPERS = [(26, 92), (52, 84), (72, 92), (70, 104), (48, 112), (26, 104)]
CAN = [(54, 222), (68, 222), (70, 246), (54, 246)]
CARTON = [(68, 214), (84, 196), (104, 190), (120, 200), (118, 232), (96, 236), (68, 244)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    pale = (mx >= 150) & (mx - mn < 50)
    papers = _poly(canvas, PAPERS) & opaque & pale
    can = _poly(canvas, CAN) & opaque & (r > g + 40)
    carton = _poly(canvas, CARTON) & opaque & ~can & ((r > b + 40) | (mx < 50))
    jukebox = opaque & ~papers & ~can & ~carton
    return {"jukebox": jukebox, "papers": papers, "can": can, "carton": carton}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the jukebox pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_jukebox_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _juke(P)
    centre = ((x0 + x1) / 2 + 0.2, (y0 + y1) / 2, h * 0.6)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        # The jukebox's hidden faces take its plain dark side, not its lit front.
        box = (6, 40, 100, 210) if part == "jukebox" else None
        plain = swatch(canvas, mask, 32, 32, 521 + k, box=box, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.0), mask, (128, 160), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Dark jukebox with newspapers on top, a can at its front and a carton with a "
        "crowbar at its foot",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
