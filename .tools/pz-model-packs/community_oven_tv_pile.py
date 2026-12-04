"""Oven-and-TV junk pile (DylansJunkstacks01_9) built from real parts.

A green enamel stove facing south-west (+Y), with its control knobs, a towel
bar over the oven door and a backsplash along its back edge, carries a black
CRT television facing the same way and two bottles (brown and blue) beside
it on the cooktop. A crooked EXIT sign is propped against the oven door and a
square bottle lies on the floor beside it. Dimensions are world-space tile
units fitted with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    bottle,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
    weathered,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_9"
CANVAS = [867, 181, 111, 174, 10, 78, 128, 256]

P = {
    # stove footprint and cooktop height; backsplash height
    "sx0": -0.48, "sx1": 0.455, "sy0": -0.4, "sy1": 0.1375, "sh": 0.8475, "bh": 0.225,
    # television: X extent, depth from the stove front, height at the front
    # and at the rear, set back from the stove front
    "tx0": -0.4625, "tx1": 0.1125, "td": 0.5375, "th": 0.695, "tr": 0.6, "tf": 0.0,
    # bottles on the cooktop: brown (x, y, height) and blue (x, y, height)
    "ax": 0.3675, "ay": 0.085, "ah": 0.3275, "bx": 0.295, "by": -0.17, "bt": 0.3025,
    # EXIT sign: centre X, foot Y, height where it rests on the stove, in-plane
    # angle, width and height
    "gx": 0.17, "gy": 0.425, "gz": 0.175, "ga": -0.45, "gw": 0.57, "gh": 0.22,
    # bottle on the floor (centre x, y)
    "fx": -0.2925, "fy": 0.325,
}

SIGN_T = 0.02


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _tv(p):
    """TV box: x0, x1, front y, rear y, base z, front height, rear height."""
    y1 = p["sy1"] - p["tf"]
    return p["tx0"], p["tx1"], y1, y1 - p["td"], p["sh"], p["th"], p["tr"]


def sign_corners(p):
    """Front face of the sign: bottom-left, bottom-right, top-right, top-left."""
    rise = (0.0, p["sy1"] - p["gy"], p["gz"])
    n = math.hypot(rise[1], rise[2])
    e2 = (0.0, rise[1] / n, rise[2] / n)
    a = p["ga"]
    eu = (math.cos(a), math.sin(a) * e2[1], math.sin(a) * e2[2])
    ev = (-math.sin(a), math.cos(a) * e2[1], math.cos(a) * e2[2])
    w, h = p["gw"] / 2, p["gh"] / 2
    # Slide up the slope until the lowest corner touches the floor.
    t = (w * abs(eu[2]) + h * abs(ev[2])) / e2[2]
    c = (p["gx"], p["gy"] + t * e2[1], t * e2[2])

    def at(u, v):
        return tuple(c[i] + u * eu[i] + v * ev[i] for i in range(3))

    return [at(-w, -h), at(w, -h), at(w, h), at(-w, h)], e2


def stove_faces(p):
    x0, x1, y0, y1, h = p["sx0"], p["sx1"], p["sy0"], p["sy1"], p["sh"]
    front = [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)]
    side = [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)]
    top = [(x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h)]
    return front, side, top


def tv_faces(p):
    x0, x1, y1, y0, z, th, tr = _tv(p)
    front = [(x0, y1, z), (x1, y1, z), (x1, y1, z + th), (x0, y1, z + th)]
    side = [(x1, y1, z), (x1, y0, z), (x1, y0, z + th), (x1, y1, z + th)]
    top = [(x0, y1, z + th), (x1, y1, z + th), (x1, y0, z + tr), (x0, y0, z + tr)]
    return front, side, top


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = p["sx0"], p["sx1"], p["sy0"], p["sy1"], p["sh"]
    m.box(x0, x1, y0, y1, 0, h, "stove",
          {"*": "enamel", "+y": "stove_front", "+x": "stove_side", "+z": "cooktop"})
    m.box(x0, x1, y0, y0 + 0.05, h, h + p["bh"], "stove",
          {"*": "enamel", "+y": "splash", "+z": "enamel_light"})
    # Knobs on the control strip and the towel bar over the oven door.
    for i in range(5):
        kx = x0 + (x1 - x0) * (0.14 + 0.18 * i)
        m.cylinder((kx, y1, h - 0.07), (kx, y1 + 0.03, h - 0.07), 0.028, "stove", "knob",
                   sides=8)
    bar_z = h - 0.17
    m.cylinder((x0 + 0.06, y1 + 0.045, bar_z), (x1 - 0.06, y1 + 0.045, bar_z), 0.014,
               "stove", "bar", sides=6)
    for x in (x0 + 0.06, x1 - 0.06):
        m.box(x - 0.012, x + 0.012, y1, y1 + 0.045, bar_z - 0.012, bar_z + 0.012, "stove",
              {"*": "bar"})
    # Television: a box whose top slopes down to the rear casing.
    tx0, tx1, ty1, ty0, z, th, tr = _tv(p)
    f, s, t = tv_faces(p)
    m.quad(f, "tv", "tv_front", None, (0, 1, 0))
    m.quad([(tx1, ty1, z), (tx1, ty0, z), (tx1, ty0, z + tr), (tx1, ty1, z + th)], "tv",
           "tv_side", None, (1, 0, 0))
    m.quad([(tx0, ty0, z), (tx0, ty1, z), (tx0, ty1, z + th), (tx0, ty0, z + tr)], "tv",
           "tv_far", None, (-1, 0, 0))
    m.quad(t, "tv", "tv_top", None, (0, 0.2, 1))
    m.quad([(tx1, ty0, z), (tx0, ty0, z), (tx0, ty0, z + tr), (tx1, ty0, z + tr)], "tv",
           "tv_back", None, (0, -1, 0))
    m.quad([(tx0, ty0, z), (tx1, ty0, z), (tx1, ty1, z), (tx0, ty1, z)], "tv", "tv_back",
           None, (0, 0, -1))
    # Bottles on the cooktop.
    bottle(m, p["ax"], p["ay"], h, 0.04, p["ah"], "bottles", "brown", "cap")
    bottle(m, p["bx"], p["by"], h, 0.045, p["bt"], "bottles", "blue", "cap")
    # EXIT sign propped against the oven door.
    corners, e2 = sign_corners(p)
    back = [tuple(q[i] - SIGN_T * n for i, n in enumerate((0, e2[2], -e2[1])))
            for q in corners]
    normal = (0, e2[2], -e2[1])
    m.quad(corners, "sign", "sign_front", None, normal)
    m.quad(back, "sign", "sign_back", None, tuple(-v for v in normal))
    for i in range(4):
        j = (i + 1) % 4
        m.quad([corners[i], corners[j], back[j], back[i]], "sign", "sign_edge")
    # Square bottle lying on the floor, neck towards +X.
    fx, fy = p["fx"], p["fy"]
    m.box(fx - 0.09, fx + 0.06, fy - 0.07, fy + 0.07, 0, 0.1, "litter", {"*": "flask"})
    m.cylinder((fx + 0.06, fy, 0.05), (fx + 0.13, fy, 0.05), 0.025, "litter", "cap", sides=6)
    return m


def classify(canvas):
    """1 green enamel, 2 blue, 3 brown/orange, 4 red, 5 light, 6 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (g > r + 5) & (g >= b - 4) & (mx >= 70)] = 1
    lab[op & (lab == 0) & (b > r + 25)] = 2
    lab[op & (lab == 0) & (r > g + 45) & (g < 110)] = 4
    lab[op & (lab == 0) & (r > b + 22)] = 3
    lab[op & (lab == 0) & (mx >= 110)] = 5
    lab[op & (lab == 0)] = 6
    return lab


TV = [(26, 98), (48, 76), (97, 102), (93, 160), (57, 167), (26, 150)]
SIGN = [(44, 212), (60, 212), (78, 238), (72, 254), (54, 254), (42, 226)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    xx, yy = _grid(canvas)
    tv = _poly(canvas, TV) & (lab != 1) & (lab != 2) & ~((lab == 3) & (xx >= 74))
    bottles = ((lab == 2) | (lab == 3)) & (xx >= 74) & (yy < 178) & (yy > 120)
    sign = _poly(canvas, SIGN) & (lab != 1) & (lab > 0)
    litter = (xx < 42) & (yy > 208) & (lab > 0) & (lab != 1)
    stove = (lab > 0) & ~tv & ~bottles & ~sign & ~litter
    return {"stove": stove, "tv": tv, "bottles": bottles, "sign": sign, "litter": litter}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the oven-and-TV pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_oven_tv_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    green = median(image, values, (lab == 1) & opaque)
    front, side, top = stove_faces(p)
    stove = parts["stove"]
    roles = {
        "stove_front": plane("stove_front", front, stove, (64, 64), 0.4, flat_fill(green)),
        "stove_side": plane("stove_side", side, stove, (48, 64), 0.4, flat_fill(green)),
        "cooktop": plane("cooktop", top, stove, (64, 48), 0.05, flat_fill(green)),
    }
    # Hidden enamel from the clean lit side, below the stickers' band.
    xx, yy = _grid(canvas)
    images[prefix + "enamel"] = swatch(canvas, stove & (lab == 1) & (xx >= 80), 48, 48, 71,
                                       tolerance=12)
    x0, x1, y0, h, bh = p["sx0"], p["sx1"], p["sy0"], p["sh"], p["bh"]
    splash = [(x0, y0 + 0.05, h), (x1, y0 + 0.05, h), (x1, y0 + 0.05, h + bh),
              (x0, y0 + 0.05, h + bh)]
    roles["splash"] = plane("splash", splash, stove & (lab == 1), (64, 24), 0.05,
                            flat_fill(green))
    tv = parts["tv"]
    dark = median(image, values, tv & opaque)
    tf, ts, tt = tv_faces(p)
    roles["tv_front"] = plane("tv_front", tf, tv, (48, 48), 0.3, flat_fill(dark))
    roles["tv_side"] = plane("tv_side", ts, tv, (48, 48), 0.3, flat_fill(dark))
    roles["tv_top"] = plane("tv_top", tt, tv, (48, 48), 0.3, flat_fill(dark))
    images[prefix + "tv_back"] = swatch(canvas, tv & (lab == 6) & (yy < 135), 48, 48, 72,
                                       tolerance=12)
    images[prefix + "tv_far"] = weathered(images[roles["tv_side"]], 48, 48, 73)
    corners, _ = sign_corners(p)
    roles["sign_front"] = plane("sign_front", corners, parts["sign"], (48, 32), 0.3,
                                flat_fill(median(image, values, parts["sign"] & (lab == 5))))
    images[prefix + "flask"] = swatch(canvas, parts["litter"] & (lab != 6), 24, 24, 74)
    roles.update({
        "enamel": prefix + "enamel",
        "enamel_light": flat(images, prefix + "enamel_light",
                             tuple(min(255, int(c * 1.15)) for c in green)),
        "knob": flat(images, prefix + "knob", (176, 176, 170)),
        "bar": flat(images, prefix + "bar", (196, 200, 192)),
        "tv_back": prefix + "tv_back",
        "tv_far": prefix + "tv_far",
        "brown": flat(images, prefix + "brown",
                      median(image, values, parts["bottles"] & (lab == 3) & opaque)),
        "blue": flat(images, prefix + "blue",
                     median(image, values, parts["bottles"] & (lab == 2) & opaque)),
        "cap": flat(images, prefix + "cap", (60, 58, 56)),
        "sign_back": flat(images, prefix + "sign_back", (150, 146, 140)),
        "sign_edge": flat(images, prefix + "sign_edge", (120, 116, 110)),
        "flask": prefix + "flask",
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Green stove with a black CRT television and bottles on top, an EXIT sign "
        "propped against the oven and a bottle on the floor",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
