"""Mailbox-and-toilet junk pile (DylansJunkstacks01_44) built from real parts.

A blue street mail drop-box with a rounded top on four short legs, a toilet in
front of it facing east (pedestal, bowl, seat and cistern), three tyres stacked
on the toilet seat with the top one tipped, and a bottle on the cistern.
Dimensions are world-space tile units fitted with source_fit; the box's two
visible faces carry the sprite's pixels and its hidden faces the same paint.
"""

import math

import numpy as np

from fitted_parts import (
    Model,
    assemble,
    bottle,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
    tyre,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_44"
CANVAS = [115, 870, 111, 133, 4, 112, 128, 256]

P = {
    # mail box body (X long side, Y depth) and height of its straight sides
    "mx0": -0.3725, "mx1": 0.2675, "my0": -0.51, "my1": -0.05, "mz": 0.9625,
    # toilet: bowl centre, bowl radius and seat height; cistern behind it
    "tx": 0.01, "ty": 0.195, "tr": 0.325, "th": 0.515,
    "kw": 0.19, "kd": 0.4, "kh": 0.8925,
    # tyre stack: offset of the stack from the bowl centre, tyre size, top tilt
    "yx": 0.065, "yy": -0.0075, "yo": 0.25, "yi": 0.1, "yw": 0.16, "yt": 0.4025,
}


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = p["mx0"], p["mx1"], p["my0"], p["my1"], p["mz"]
    legs = 0.07
    for x in (x0 + 0.04, x1 - 0.04):
        for y in (y0 + 0.04, y1 - 0.04):
            m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, legs, "box",
                  {"*": "box_dark"})
    m.box(x0, x1, y0, y1, legs, h, "box",
          {"*": "box_plain", "+y": "box_y", "+x": "box_x", "+z": "box_dark"})
    # Rounded top: a half cylinder along X over the box's depth.
    r = (y1 - y0) / 2
    yc = (y0 + y1) / 2
    n = 10
    arc = [(yc + r * math.cos(math.pi * i / n), h + r * 0.8 * math.sin(math.pi * i / n))
           for i in range(n + 1)]
    for i in range(n):
        (ya, za), (yb, zb) = arc[i], arc[i + 1]
        out = (0, (ya + yb) / 2 - yc, ((za + zb) / 2 - h) / 0.8)
        m.quad([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], "box",
               "box_top", None, out)
    for x, nx, role in ((x1, 1, "box_x_top"), (x0, -1, "box_plain")):
        for i in range(n):
            (ya, za), (yb, zb) = arc[i], arc[i + 1]
            m.quad([(x, yc, h), (x, ya, za), (x, yb, zb)], "box", role, None, (nx, 0, 0))
    # Toilet: pedestal, bowl, seat ring, cistern.
    tx, ty, tr, th = p["tx"], p["ty"], p["tr"], p["th"]
    m.cylinder((tx - 0.02, ty, 0), (tx - 0.02, ty, th * 0.55), tr * 0.62, "toilet",
               "porcelain_shade", sides=12)
    m.cylinder((tx, ty, th * 0.5), (tx, ty, th - 0.03), tr, "toilet", "porcelain",
               sides=14)
    m.cylinder((tx, ty, th - 0.03), (tx, ty, th), tr * 1.04, "toilet", "seat", sides=14)
    kw, kd, kh = p["kw"], p["kd"], p["kh"]
    back = tx - tr * 0.9
    m.box(back - kw, back, ty - kd / 2, ty + kd / 2, th * 0.55, kh - 0.04, "toilet",
          {"*": "porcelain_shade", "+y": "tank_y", "+x": "porcelain"})
    m.box(back - kw - 0.012, back + 0.012, ty - kd / 2 - 0.012, ty + kd / 2 + 0.012,
          kh - 0.04, kh, "toilet", {"*": "porcelain"})
    # Tyres on the seat; the top one has slid and tipped.
    yo, yi, yw = p["yo"], p["yi"], p["yw"]
    cx, cy = tx + p["yx"], ty + p["yy"]
    z = th + yw / 2
    for k in range(3):
        tilt = p["yt"] if k == 2 else 0.0
        shift = 0.05 * k
        tyre(m, (cx - shift, cy + shift * 0.4, z + k * yw), yo, yi, yw, "tyres",
             "rubber", tilt=tilt, axis=1)
    bottle(m, back - kw / 2, ty - kd * 0.15, kh, 0.03, 0.17, "bottle", "glass",
           cap_role="cap")
    return m


def classify(canvas):
    """1 blue box, 2 porcelain, 3 rubber, 4 bottle."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 200
    lab = np.zeros(r.shape, int)
    lab[op & (b > r + 30) & (b > g + 20)] = 1
    lab[op & (lab == 0) & (r > g + 15) & (g > b + 10)] = 4
    lab[op & (lab == 0) & (mx > 95) & (mx - mn < 35)] = 2
    lab[op & (lab == 0)] = 3
    return lab


def masks(canvas):
    lab = classify(canvas)
    return {"box": lab == 1, "toilet": lab == 2, "tyres": lab == 3, "bottle": lab == 4}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the mailbox-and-toilet pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 200
    p = P
    prefix = "salvage_mailbox_toilet_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    x0, x1, y0, y1, h = p["mx0"], p["mx1"], p["my0"], p["my1"], p["mz"]
    blue = median(image, values, (lab == 1) & opaque)
    box_x = plane("box_x", [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)],
                  lab == 1, (40, 96), 0.3, flat_fill(blue))
    images[prefix + "box_plain"] = weathered(images[box_x], 48, 96, 51)
    # The toilet and tyres hide most of the long face; the rest is the same paint.
    box_y = plane("box_y", [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)],
                  lab == 1, (56, 96), 0.08, weathered(images[box_x], 56, 96, 52))
    white = median(image, values, (lab == 2) & opaque)
    rubber = median(image, values, (lab == 3) & opaque)
    tx, ty, tr, th = p["tx"], p["ty"], p["tr"], p["th"]
    kw, kd, kh = p["kw"], p["kd"], p["kh"]
    back = tx - tr * 0.9
    tank_y = plane("tank_y", [(back - kw, ty + kd / 2, th * 0.55), (back, ty + kd / 2, th * 0.55),
                              (back, ty + kd / 2, kh - 0.04), (back - kw, ty + kd / 2, kh - 0.04)],
                   lab == 2, (24, 40), 0.2, flat_fill(white))
    images[prefix + "porcelain"] = swatch(canvas, lab == 2, 32, 32, 53)
    shade = swatch(canvas, lab == 2, 32, 32, 54)
    images[prefix + "porcelain_shade"] = shade.point(lambda c: int(c * 0.82))
    images[prefix + "rubber"] = swatch(canvas, lab == 3, 32, 32, 55)
    roles = {
        "box_y": box_y, "box_x": box_x, "box_x_top": box_x,
        "box_plain": prefix + "box_plain",
        "box_top": flat(images, prefix + "box_top",
                        tuple(min(255, int(c * 1.35)) for c in blue)),
        "box_dark": flat(images, prefix + "box_dark", tuple(int(c * 0.6) for c in blue)),
        "tank_y": tank_y,
        "porcelain": prefix + "porcelain",
        "porcelain_shade": prefix + "porcelain_shade",
        "seat": flat(images, prefix + "seat", tuple(min(255, int(c * 1.05)) for c in white)),
        "rubber": prefix + "rubber",
        "glass": flat(images, prefix + "glass", median(image, values, (lab == 4) & opaque)),
        "cap": flat(images, prefix + "cap", (60, 40, 30)),
    }
    return (
        assemble(build(), roles, planes, prefix),
        "Blue mail drop-box with a rounded top, a toilet with three tyres stacked "
        "on its seat and a bottle on the cistern",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
