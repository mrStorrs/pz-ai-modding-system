"""Stacked-ovens junk pile (DylansJunkstacks01_53) built from real parts.

On a low wooden crate stand a grey microwave, a white microwave and a glass
toaster oven, doors to +Y, with a red can on the white microwave's top; in
front, a wire crate on the floor carries a red toolbox, a blue paint tin and
a red can. Every part takes the sprite through its own plane square to the
view, masked to that part, so each face toward the viewer reads its own
pixels and anything hiding it is filled from the part's own colour.
Dimensions are world-space tile units fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    make_plane,
    swatch,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_53"
CANVAS = [758, 0, 118, 184, 6, 71, 128, 256]

P = {
    # wooden crate under the stack: footprint and height
    "bx0": -0.16, "bx1": 0.435, "by0": -0.4925, "by1": -0.03, "bh": 0.42,
    # appliance stack: centre, microwave footprint (X depth, Y width) and heights
    "sx": -0.14, "sy": -0.26, "md": 0.58, "mw": 0.5625, "h1": 0.3675, "h2": 0.4275,
    # white microwave and toaster oven: offset from the stack centre
    "o2x": 0.0, "o2y": 0.0, "o3x": 0.0, "o3y": 0.015,
    # toaster oven footprint and height
    "od": 0.385, "ow": 0.3775, "h3": 0.43,
    # wire crate on the floor: footprint and height
    "cx0": -0.3875, "cx1": 0.4375, "cy0": -0.03, "cy1": 0.485, "ch": 0.365,
    # toolbox on the wire crate: footprint and height
    "tx0": -0.065, "tx1": 0.3825, "ty0": 0.0975, "ty1": 0.415, "th": 0.155,
    # tins: blue on the crate, red on the crate, red on the white microwave
    "ux": -0.33, "uy": 0.265, "vx": -0.315, "vy": 0.0625, "wx": 0.1475, "wy": -0.335,
}

TIN_R = 0.075
PARTS = ("base", "ovens", "crate", "toolbox", "tins")


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _clamp(a0, a1, b0, b1):
    a0, a1 = max(a0, -0.5), min(a1, 0.5)
    b0, b1 = max(b0, -0.5), min(b1, 0.5)
    return a0, max(a1, a0 + 0.08), b0, max(b1, b0 + 0.08)


def _base(p):
    return _clamp(p["bx0"], p["bx1"], p["by0"], p["by1"]) + (max(p["bh"], 0.1),)


def _crate(p):
    """Wire crate on the floor in front (+Y) of the base."""
    a0, a1, b0, b1 = _clamp(p["cx0"], p["cx1"], p["cy0"], p["cy1"])
    base = _base(p)
    if a1 > base[0] and a0 < base[1]:
        b0 = max(b0, base[3] + 0.01)
        b1 = max(b1, b0 + 0.08)
    return a0, a1, b0, min(b1, 0.5), max(p["ch"], 0.1)


def _stack(p):
    """Three boxes (x0, x1, y0, y1, z0, z1) on the base, held on the level
    below."""
    a0, a1, b0, b1, z = _base(p)
    out = []
    for d, w, h, ox, oy in ((p["md"], p["mw"], p["h1"], 0, 0),
                            (p["md"], p["mw"], p["h2"], p["o2x"], p["o2y"]),
                            (p["od"], p["ow"], p["h3"], p["o3x"], p["o3y"])):
        lo = out[-1] if out else (a0, a1, b0, b1, 0, z)
        d, w = min(d, 0.95), min(w, 0.95)
        x = min(max(p["sx"] + ox, lo[0] + d / 2 - 0.05), lo[1] - d / 2 + 0.05)
        y = min(max(p["sy"] + oy, lo[2] + w / 2 - 0.05), lo[3] - w / 2 + 0.05)
        x = min(max(x, -0.5 + d / 2), 0.5 - d / 2)
        y = min(max(y, -0.5 + w / 2), 0.5 - w / 2)
        out.append((x - d / 2, x + d / 2, y - w / 2, y + w / 2, lo[5], lo[5] + max(h, 0.1)))
    return out


def _toolbox(p):
    c = _crate(p)
    a0, a1 = max(p["tx0"], c[0]), min(p["tx1"], c[1])
    b0, b1 = max(p["ty0"], c[2]), min(p["ty1"], c[3])
    return a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.08), c[4], c[4] + max(p["th"], 0.05)


def _tins(p):
    """Tins (x, y, z0, height): two on the crate, one on the white microwave."""
    c = _crate(p)
    m2 = _stack(p)[1]
    r = TIN_R
    hold = lambda x, y, box: (min(max(x, box[0] + r), box[1] - r),
                              min(max(y, box[2] + r), box[3] - r))
    ux, uy = hold(p["ux"], p["uy"], c)
    vx, vy = hold(p["vx"], p["vy"], c)
    wx, wy = hold(p["wx"], p["wy"], m2)
    return [(ux, uy, c[4], 0.22), (vx, vy, c[4], 0.2), (wx, wy, m2[5], 0.2)]


def build(p=P):
    m = Model()
    start = len(m.faces)
    a0, a1, b0, b1, bh = _base(p)
    m.box(a0, a1, b0, b1, 0, bh, "base", {"*": "base"})
    view_roles(m, start, "base", "base_plain")
    start = len(m.faces)
    for k, (x0, x1, y0, y1, z0, z1) in enumerate(_stack(p)):
        start = len(m.faces)
        m.box(x0, x1, y0, y1, z0, z1, "ovens", {"*": "ovens"})
        # The lowest microwave is grey steel, the two above white.
        view_roles(m, start, "ovens", "grey_plain" if k == 0 else "ovens_plain")
    start = len(m.faces)
    c0, c1, d0, d1, ch = _crate(p)
    m.box(c0, c1, d0, d1, 0, ch, "crate", {"*": "crate"})
    view_roles(m, start, "crate", "crate_plain")
    start = len(m.faces)
    t0, t1, s0, s1, z0, z1 = _toolbox(p)
    m.box(t0, t1, s0, s1, z0, z1, "toolbox", {"*": "toolbox"})
    hx = (t0 + t1) / 2
    m.box(hx - 0.08, hx + 0.08, (s0 + s1) / 2 - 0.01, (s0 + s1) / 2 + 0.01, z1, z1 + 0.05,
          "toolbox", {"*": "toolbox"})
    view_roles(m, start, "toolbox", "toolbox_plain")
    start = len(m.faces)
    for x, y, z, h in _tins(p):
        m.cylinder((x, y, z), (x, y, z + h), TIN_R, "tins", "tins", sides=12)
    view_roles(m, start, "tins", "tins_plain")
    return m


def classify(canvas):
    """1 tan wood, 2 red, 3 blue, 4 white, 5 grey, 6 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g + 50) & (r > b + 50)] = 2
    lab[op & (lab == 0) & (b > r + 25)] = 3
    lab[op & (lab == 0) & (r > b + 40)] = 1
    lab[op & (lab == 0) & (mx >= 200) & (mx - mn < 40)] = 4
    lab[op & (lab == 0) & (mx >= 80)] = 5
    lab[op & (lab == 0)] = 6
    return lab


CRATE = [(6, 190), (33, 181), (92, 206), (92, 238), (63, 255), (6, 234)]
TOOLBOX = [(29, 186), (52, 183), (81, 198), (81, 212), (62, 219), (29, 206)]
TINS = [
    [(17, 164), (39, 164), (39, 196), (17, 196)],
    [(38, 166), (54, 166), (54, 189), (38, 189)],
    [(87, 104), (105, 104), (105, 128), (87, 128)],
]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    tins = np.zeros(lab.shape, bool)
    for pts in TINS:
        tins |= _poly(canvas, pts)
    tins &= opaque & ((lab == 2) | (lab == 3) | (lab == 5) | (lab == 4))
    toolbox = _poly(canvas, TOOLBOX) & opaque & ~tins
    crate = _poly(canvas, CRATE) & opaque & ~tins & ~toolbox
    base = opaque & (lab == 1) & ~crate & ~toolbox & ~tins
    ovens = opaque & ~base & ~crate & ~toolbox & ~tins
    return {"base": base, "ovens": ovens, "crate": crate, "toolbox": toolbox, "tins": tins}


def _centre(boxes):
    lo = [min(b[i] for b in boxes) for i in (0, 2, 4)]
    hi = [max(b[i] for b in boxes) for i in (1, 3, 5)]
    return tuple((lo[i] + hi[i]) / 2 for i in range(3))


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the stacked-ovens pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    p = P
    prefix = "salvage_stacked_ovens_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    stack = _stack(p)
    centres = {
        "base": _centre([_base(p)[:4] + (0, _base(p)[4])]),
        "ovens": _centre(stack),
        "crate": _centre([_crate(p)[:4] + (0, _crate(p)[4])]),
        "toolbox": _centre([_toolbox(p)]),
        "tins": (0.0, 0.0, 0.8),
    }
    tones = {"base": 1, "ovens": 4, "crate": 5, "toolbox": 2, "tins": 2}
    roles = {}
    for k, part in enumerate(PARTS):
        mask = parts[part]
        plain = swatch(canvas, mask & (lab == tones[part]), 32, 32, 151 + k, tolerance=18)
        roles[part] = plane(part, view_plane(centres[part], 0.75, 0.75), mask, (128, 128),
                            0.02, plain)
        images[prefix + part + "_plain"] = plain
        roles[part + "_plain"] = prefix + part + "_plain"
    grey = swatch(canvas, parts["ovens"] & (lab == 5), 32, 32, 160, tolerance=14)
    images[prefix + "grey_plain"] = grey
    roles["grey_plain"] = prefix + "grey_plain"
    return (
        assemble(build(), roles, planes, prefix),
        "Two microwaves and a toaster oven stacked on a wooden crate, a wire crate with "
        "a toolbox and tins in front",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
