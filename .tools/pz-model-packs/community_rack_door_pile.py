"""Shelf-rack-and-door junk pile (DylansJunkstacks01_58) built from real parts.

A tall black steel shelving rack (four corner posts, shelf plates and a
diagonal brace per bay on its open sides) with a tyre lying on top and a
traffic cone standing on the tyre, and a red door with a grey kick
plate and a narrow window slot propped against the rack's east side, its foot
out on the floor and its top leaning back on the rack. Dimensions are
world-space tile units fitted with source_fit.
"""

import numpy as np

from fitted_parts import (
    Model,
    assemble,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
    traffic_cone,
    tyre,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_58"
CANVAS = [118, 644, 113, 224, 3, 28, 128, 256]

P = {
    # rack footprint and height; z1, z2 are the two middle shelf heights
    "rx0": -0.475, "rx1": 0.26, "ry0": -0.39, "ry1": 0.455, "rh": 1.9, "z1": 0.8125, "z2": 1.59,
    # door: foot of its back face (X), Y extent, height; the top leans back
    "dx": 0.3525, "dy0": -0.375, "dy1": 0.36, "dh": 1.8675,
    # tyre lying on the rack top (centre, outer radius, width) and the
    # traffic cone standing on it
    "tx": 0.0975, "ty": 0.165, "to": 0.19, "tw": 0.095,
    "kx": 0.1175, "ky": 0.0475, "kh": 0.5125, "kb": 0.175, "kr0": 0.085, "kr1": 0.035,
}

DOOR_T = 0.045


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def shelves(p=P):
    """Shelf plate centre heights: bottom, two fitted middles, top."""
    return [0.08, p["z1"], p["z2"], p["rh"] - 0.02]


def _door(p):
    """Door corners: back face at the foot is at dx, the top rests on the rack."""
    x_top = p["rx1"] + 0.005
    return p["dx"], x_top, p["dy0"], p["dy1"], p["dh"]


def door_front(p=P):
    """The door's east face as (bottom-left, bottom-right, top-right, top-left)."""
    xb, xt, y0, y1, h = _door(p)
    return [(xb + DOOR_T, y1, 0.0), (xb + DOOR_T, y0, 0.0), (xt + DOOR_T, y0, h),
            (xt + DOOR_T, y1, h)]


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = p["rx0"], p["rx1"], p["ry0"], p["ry1"], p["rh"]
    post = 0.035
    for x in (x0, x1 - post):
        for y in (y0, y1 - post):
            m.box(x, x + post, y, y + post, 0, h, "rack", {"*": "steel"})
    levels = shelves(p)
    for z in levels:
        m.box(x0, x1, y0, y1, z - 0.02, z + 0.02, "rack",
              {"*": "steel", "+z": "plate", "+y": "steel_edge", "+x": "steel_edge"})
    # One diagonal brace per bay on each long side.
    r = 0.01
    for za, zb in zip(levels, levels[1:]):
        for y in (y0 + 0.005, y1 - 0.005):
            m.cylinder((x0 + post, y, zb), (x1 - post, y, za), r, "rack", "steel", sides=4)
    tw = p["tw"]
    tyre(m, (p["tx"], p["ty"], h + tw / 2), p["to"], p["to"] * 0.55, tw, "tyre", "rubber")
    traffic_cone(m, p["kx"], p["ky"], h + tw, p["kh"], p["kb"], p["kr0"], p["kr1"], "cone",
                 "cone", "cone_inside")
    # Door: a slab whose foot stands out on the floor and whose top rests on
    # the rack, so its faces are sheared boxes, not an axis box.
    xb, xt, d0, d1, dh = _door(p)
    t = DOOR_T

    def at(x, y, z):
        return (x + (xt - xb) * z / dh, y, z)

    corners = {(i, j, k): at(xb + t * i, (d0, d1)[j], dh * k)
               for i in (0, 1) for j in (0, 1) for k in (0, 1)}
    c = corners
    lean = (dh, 0.0, -(xt - xb))
    norm = (lean[0] / (dh ** 2 + (xt - xb) ** 2) ** 0.5, 0.0,
            lean[2] / (dh ** 2 + (xt - xb) ** 2) ** 0.5)
    m.quad([c[1, 1, 0], c[1, 0, 0], c[1, 0, 1], c[1, 1, 1]], "door", "door_front", None, norm)
    m.quad([c[0, 0, 0], c[0, 1, 0], c[0, 1, 1], c[0, 0, 1]], "door", "door_back", None,
           (-norm[0], 0, -norm[2]))
    m.quad([c[0, 1, 0], c[1, 1, 0], c[1, 1, 1], c[0, 1, 1]], "door", "door_edge", None,
           (0, 1, 0))
    m.quad([c[1, 0, 0], c[0, 0, 0], c[0, 0, 1], c[1, 0, 1]], "door", "door_edge", None,
           (0, -1, 0))
    m.quad([c[0, 1, 1], c[1, 1, 1], c[1, 0, 1], c[0, 0, 1]], "door", "door_edge", None,
           (0, 0, 1))
    return m


def classify(canvas):
    """1 red, 2 orange cone, 3 grey, 4 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 40) & (r > b + 40) & ~((r > 150) & (g > 80))] = 1
    lab[op & (lab == 0) & (r > 150) & (r > g + 50)] = 2
    lab[op & (lab == 0) & (mx >= 80) & (mx - mn < 25)] = 3
    lab[op & (lab == 0)] = 4
    return lab


def masks(canvas):
    lab = classify(canvas)
    xx, yy = _grid(canvas)
    # Right of the door's left edge, measured on the sprite: (56,97)-(64,247).
    door_side = xx >= 56 + (yy - 97) * 8 / 150
    cone_zone = (yy < 92) & (xx >= 40) & (xx <= 90)
    door = ((lab == 1) | (lab == 3)) & door_side & ~cone_zone
    cone = (lab == 2) & cone_zone
    tyre_px = (lab == 4) & cone_zone & (yy >= 70) & (yy < 92) & ~door
    return {
        "rack": (lab > 0) & ~door & ~cone & ~tyre_px,
        "door": door,
        "cone": cone,
        "tyre": tyre_px,
    }


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the rack-and-door pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_rack_door_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    red = median(image, values, (lab == 1) & opaque)
    front = door_front(p)
    kick = median(image, values, parts["door"] & (lab == 3) & opaque)
    fill = flat_fill(red, (40, 96))
    fill.paste(tuple(kick) + (255,), (0, 72, 40, 96))
    door_front_key = plane("door_front", front, parts["door"], (40, 96), 0.4, fill)
    # The back is the same painted door without its window and kick plate.
    red_panel = swatch(canvas, (lab == 1) & parts["door"], 40, 96, 81)
    images[prefix + "door_back"] = red_panel
    steel = median(image, values, parts["rack"] & opaque)
    x0, x1, y0, y1, h = p["rx0"], p["rx1"], p["ry0"], p["ry1"], p["rh"]
    plates = parts["rack"] & (lab == 3)
    images[prefix + "plate"] = swatch(canvas, plates if plates.sum() > 30 else parts["rack"],
                                      48, 48, 82)
    images[prefix + "steel"] = swatch(canvas, parts["rack"] & (lab >= 3), 16, 32, 83)
    orange = median(image, values, (lab == 2) & opaque)
    images[prefix + "rubber"] = swatch(canvas, parts["tyre"], 24, 24, 84)
    roles = {
        "door_front": door_front_key,
        "door_back": prefix + "door_back",
        "door_edge": flat(images, prefix + "door_edge", (166, 80, 80)),
        "steel": prefix + "steel",
        "steel_edge": prefix + "steel",
        "plate": prefix + "plate",
        "cone": flat(images, prefix + "cone", orange),
        "rubber": prefix + "rubber",
        "cone_inside": flat(images, prefix + "cone_inside",
                            tuple(int(c * 0.45) for c in orange)),
    }
    del steel, x0, x1, y0, y1, h
    return (
        assemble(build(), roles, planes, prefix),
        "Black steel shelving rack with a traffic cone on top and a red door "
        "propped against its side",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
