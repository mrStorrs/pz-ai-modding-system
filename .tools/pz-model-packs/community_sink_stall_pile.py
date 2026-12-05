"""Sink-stall junk pile (DylansJunkstacks02_52) built from real parts.

A grey washroom stall wall, a hollow box open at the top, stands at the
tile's +Y side with a black partition panel rising behind it along Y; a
white pedestal sink, a scrubbing brush in its basin, stands against the
wall's +X face. Every part takes the sprite through its own plane square
to the view, masked to that part. Dimensions are world-space tile units
fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import Model, assemble, make_plane, swatch, view_plane, view_roles
from source_fit import source_canvas

NAME = "DylansJunkstacks02_52"
CANVAS = [748, 0, 117, 216, 1, 29, 128, 256]

P = {
    # stall: footprint and height
    "x0": -0.49, "x1": 0.095, "y0": -0.47, "y1": 0.47, "h": 1.75,
    # panel: X, Y extent, height
    "px": 0.0925, "py0": -0.495, "py1": 0.42, "ph": 2.27,
    # sink: centre X and Y, basin height, basin half size
    "sx": 0.28, "sy": -0.0675, "sz": 0.8225, "ss": 0.2675,
}

WALL = 0.06
PANEL = 0.04
PARTS = ("stall", "panel", "sink")


def _stall(p):
    x0, x1 = max(p["x0"], -0.5), min(p["x1"], 0.5)
    y0, y1 = max(p["y0"], -0.5), min(p["y1"], 0.5)
    return x0, max(x1, x0 + 0.2), y0, max(y1, y0 + 0.2), max(p["h"], 0.5)


def _sink(p):
    s = min(max(p["ss"], 0.08), 0.3)
    return (min(max(p["sx"], -0.5 + s), 0.5 - s), min(max(p["sy"], -0.5 + s), 0.5 - s),
            max(p["sz"], 0.3), s)


def build(p=P):
    m = Model()
    start = len(m.faces)
    x0, x1, y0, y1, h = _stall(p)
    # Four walls round an open top, so the sprite's dark interior shows.
    m.box(x0, x1, y0, y0 + WALL, 0, h, "stall", {"*": "stall"})
    m.box(x0, x1, y1 - WALL, y1, 0, h, "stall", {"*": "stall"})
    m.box(x0, x0 + WALL, y0 + WALL, y1 - WALL, 0, h, "stall", {"*": "stall"})
    m.box(x1 - WALL, x1, y0 + WALL, y1 - WALL, 0, h, "stall", {"*": "stall"})
    m.box(x0 + WALL, x1 - WALL, y0 + WALL, y1 - WALL, 0, h * 0.4, "stall",
          {"*": "stall"})
    view_roles(m, start, "stall", "stall_plain")
    start = len(m.faces)
    px = min(max(p["px"], -0.5 + PANEL), 0.5)
    b0, b1 = max(p["py0"], -0.5), min(p["py1"], 0.5)
    m.box(px - PANEL, px, b0, max(b1, b0 + 0.1), 0, max(p["ph"], 0.5), "panel",
          {"*": "panel"})
    view_roles(m, start, "panel", "panel_plain")
    start = len(m.faces)
    sx, sy, sz, s = _sink(p)
    m.cylinder((sx, sy, 0), (sx, sy, sz - 0.1), 0.06, "sink", "sink", sides=10)
    m.cylinder((sx, sy, 0), (sx, sy, 0.05), 0.1, "sink", "sink", sides=10)
    m.box(sx - s, sx + s, sy - s * 1.2, sy + s * 1.2, sz - 0.15, sz, "sink", {"*": "sink"})
    m.box(x1, sx - s, sy - s * 0.8, sy + s * 0.8, sz - 0.02, sz + 0.12, "sink",
          {"*": "sink"})
    view_roles(m, start, "sink", "sink_plain")
    return m


SINK = [(44, 148), (68, 125), (92, 126), (118, 140), (118, 175), (100, 195), (98, 222),
        (96, 245), (72, 245), (72, 200), (44, 175)]
PANEL_POLY = [(36, 66), (100, 28), (102, 32), (104, 212), (96, 212), (92, 120), (40, 85)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    opaque = canvas[..., 3] >= 160
    r, g, b = (canvas[..., i].astype(int) for i in range(3))
    mx = np.maximum(np.maximum(r, g), b)
    sink = _poly(canvas, SINK) & opaque & ((mx >= 150) | (r > b + 30))
    panel = _poly(canvas, PANEL_POLY) & opaque & (mx < 50) & ~sink
    stall = opaque & ~sink & ~panel
    return {"stall": stall, "panel": panel, "sink": sink}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the sink-stall pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    prefix = "salvage_sink_stall_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = _stall(P)
    centre = ((x0 + x1) / 2, (y0 + y1) / 2, h * 0.55)
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask, 32, 32, 421 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centre, 0.85, 1.4), mask, (128, 224), 0.003,
                            plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Grey washroom stall wall with a black partition panel and a pedestal sink "
        "against it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
