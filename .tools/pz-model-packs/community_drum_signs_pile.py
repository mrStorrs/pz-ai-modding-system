"""Drum-signs junk pile (DylansJunkstacks01_12) built from real parts.

A green oil drum is filled with junk: a white vent panel leans out of it
facing +Y, a yellow-striped sign stands up facing +X, and a black stick
rises between them over a heap of blue and tan scraps. Every part takes
the sprite through its own plane square to the view, masked to that part.
Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks01_12"
CANVAS = [434, 865, 84, 147, 21, 109, 128, 256]

P = {
    # drum: centre, radius, height
    "ux": -0.03, "uy": -0.0075, "ur": 0.3625, "uh": 0.66,
    # heap on the drum, vent panel, sign and stick heights above the rim
    "jh": 0.265, "ah": 0.35, "bh": 0.64, "sh": 0.5925,
}

PANEL = 0.02
PARTS = ("drum", "junk", "panels")


def _drum(p):
    ur = min(max(p["ur"], 0.12), 0.45)
    ux = min(max(p["ux"], -0.5 + ur), 0.5 - ur)
    uy = min(max(p["uy"], -0.5 + ur), 0.5 - ur)
    return ux, uy, ur, max(p["uh"], 0.3)


def build(p=P):
    m = Model()
    start = len(m.faces)
    ux, uy, ur, uh = _drum(p)
    m.cylinder((ux, uy, 0), (ux, uy, uh), ur, "drum", "drum", sides=16)
    view_roles(m, start, "drum", "drum_plain")
    start = len(m.faces)
    s = ur * 0.7
    # A low round heap inside the rim; the tall junk is the panels and stick.
    jh = min(max(p["jh"], 0.02), 0.2)
    m.cylinder((ux, uy, uh - 0.05), (ux, uy, uh + jh), ur * 0.92, "junk", "junk",
               sides=16)
    m.cylinder((ux - 0.02, uy - 0.02, uh), (ux - 0.02, uy - 0.02, uh + max(p["sh"], 0.1)),
               0.025, "junk", "junk", sides=6)
    view_roles(m, start, "junk", "junk_plain")
    start = len(m.faces)
    m.box(ux - s, ux + 0.05, uy + 0.05, uy + 0.05 + PANEL, uh - 0.1,
          uh + max(p["ah"], 0.1), "panels", {"*": "panels"})
    m.box(ux + 0.08, ux + 0.08 + PANEL, uy - s, uy - 0.02, uh - 0.1,
          uh + max(p["bh"], 0.1), "panels", {"*": "panels"})
    view_roles(m, start, "panels", "panels_plain")
    return m


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mn = np.minimum(np.minimum(r, g), b)
    yy = np.arange(canvas.shape[0])[:, None]
    # The drum's front rim curves down from y 180 at its sides to y 190 mid.
    drum = opaque & (yy >= 186)
    panels = opaque & ~drum & ((mn >= 140) | ((r > b + 60) & (g > b + 40)))
    junk = opaque & ~drum & ~panels
    return {"drum": drum, "junk": junk, "panels": panels}


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the drum-signs pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_drum_signs_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    centre = (0.0, 0.0, 0.8)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 611 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.7, 1.0), mask, (128, 176), 0.005,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Green oil drum filled with a vent panel, a sign, a stick and scraps",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
