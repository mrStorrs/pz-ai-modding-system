"""TV-cabinet junk pile (DylansJunkstacks01_54) built from real parts.

A low cabinet with a white vented +Y side, a cardboard-brown +X side and a
light wooden top carries a grey CRT television at its back, screen to +X,
and an open carton of odds and ends at its front; two wooden posts stand on
end at its -X side. The carton's open top and contents take the sprite
through a plane square to the view. Dimensions are world-space tile units
fitted with source_fit.
"""

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    flat,
    flat_fill,
    make_plane,
    median,
    swatch,
    view_plane,
    view_roles,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_54"
CANVAS = [578, 509, 110, 162, 13, 83, 128, 256]

P = {
    # cabinet footprint and height
    "x0": -0.2775, "x1": 0.485, "y0": -0.44, "y1": 0.14, "h": 0.845,
    # television on the cabinet: X and Y extent, height
    "vx0": -0.2825, "vx1": 0.0975, "vy0": -0.365, "vy1": 0.25, "vh": 0.7275,
    # carton on the cabinet: X and Y extent, height
    "kx0": 0.0, "kx1": 0.49, "ky0": -0.305, "ky1": 0.13, "kh": 0.555,
    # posts: X and Y of the nearer one, height
    "px": -0.355, "py": 0.1625, "ph": 1.455,
}

WALL = 0.012
POST = 0.09


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _cabinet(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.5), max(p["y0"], -0.5), min(p["y1"], 0.5),
            p["h"])


def _on_top(p, a0, a1, b0, b1):
    """Hold an extent on the cabinet top."""
    x0, x1, y0, y1, _ = _cabinet(p)
    a0, a1 = max(a0, x0), min(a1, x1)
    b0, b1 = max(b0, y0), min(b1, y1)
    return a0, max(a1, a0 + 0.1), b0, max(b1, b0 + 0.1)


def _tv(p):
    return _on_top(p, p["vx0"], p["vx1"], p["vy0"], p["vy1"]) + (p["vh"],)


def _carton(p):
    """Carton extent on the top, in front of the television (+X of it) where
    the two share Y."""
    a0, a1, b0, b1 = _on_top(p, p["kx0"], p["kx1"], p["ky0"], p["ky1"])
    v = _tv(p)
    if b1 > v[2] and b0 < v[3]:
        a0 = max(a0, v[1] + 0.01)
        a1 = max(a1, a0 + 0.1)
    return a0, a1, b0, b1, max(p["kh"], 0.1)


def _posts(p):
    x0, _, _, _, _ = _cabinet(p)
    px = min(max(p["px"], -0.5 + POST / 2), x0 - POST / 2 - 0.01)
    py = min(max(p["py"], -0.5 + POST / 2), 0.5 - POST * 1.5 - 0.02)
    return [(px, py), (px, py + POST + 0.02)]


def faces(p):
    x0, x1, y0, y1, h = _cabinet(p)
    side = [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)]
    front = [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)]
    top = [(x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h)]
    a0, a1, b0, b1, vh = _tv(p)
    tv_y = [(a0, b1, h), (a1, b1, h), (a1, b1, h + vh), (a0, b1, h + vh)]
    tv_x = [(a1, b1, h), (a1, b0, h), (a1, b0, h + vh), (a1, b1, h + vh)]
    tv_top = [(a0, b1, h + vh), (a1, b1, h + vh), (a1, b0, h + vh), (a0, b0, h + vh)]
    k0, k1, l0, l1, kh = _carton(p)
    k_y = [(k0, l1, h), (k1, l1, h), (k1, l1, h + kh), (k0, l1, h + kh)]
    k_x = [(k1, l1, h), (k1, l0, h), (k1, l0, h + kh), (k1, l1, h + kh)]
    return {"side": side, "front": front, "top": top, "tv_y": tv_y, "tv_x": tv_x,
            "tv_top": tv_top, "carton_y": k_y, "carton_x": k_x}


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = _cabinet(p)
    m.box(x0, x1, y0, y1, 0, h, "cabinet",
          {"*": "cabinet_plain", "+y": "side", "+x": "front", "+z": "top"})
    a0, a1, b0, b1, vh = _tv(p)
    m.box(a0, a1, b0, b1, h, h + vh, "tv",
          {"*": "tv_plain", "+y": "tv_y", "+x": "tv_x", "+z": "tv_top"})
    # Open carton: four walls round its contents.
    k0, k1, l0, l1, kh = _carton(p)
    z1 = h + kh
    m.box(k0, k1, l1 - WALL, l1, h, z1, "carton", {"*": "card", "+y": "carton_y"})
    m.box(k0, k1, l0, l0 + WALL, h, z1, "carton", {"*": "card", "+x": "carton_x"})
    m.box(k1 - WALL, k1, l0 + WALL, l1 - WALL, h, z1, "carton", {"*": "card", "+x": "carton_x"})
    m.box(k0, k0 + WALL, l0 + WALL, l1 - WALL, h, z1, "carton", {"*": "card"})
    start = len(m.faces)
    m.box(k0 + WALL, k1 - WALL, l0 + WALL, l1 - WALL, h, z1 - 0.06, "carton",
          {"*": "contents"})
    # Two things standing up out of it.
    w, d = k1 - k0, l1 - l0
    m.box(k0 + w * 0.35, k0 + w * 0.6, l0 + d * 0.3, l0 + d * 0.55, z1 - 0.06, z1 + 0.06,
          "carton", {"*": "contents"})
    m.box(k0 + w * 0.2, k0 + w * 0.45, l0 + d * 0.05, l0 + d * 0.3, z1 - 0.06, z1 + 0.03,
          "carton", {"*": "contents"})
    view_roles(m, start, "contents", "card")
    for px, py in _posts(p):
        m.box(px - POST / 2, px + POST / 2, py - POST / 2, py + POST / 2, 0, p["ph"], "posts",
              {"*": "post_plain", "+y": "post", "+x": "post"})
    return m


def classify(canvas):
    """1 tan/brown, 2 white, 3 grey, 4 dark, 5 blue."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (b > r + 25)] = 5
    lab[op & (lab == 0) & (r > b + 30)] = 1
    lab[op & (lab == 0) & (mx >= 170) & (mx - mn < 40)] = 2
    lab[op & (lab == 0) & (mx >= 70)] = 3
    lab[op & (lab == 0)] = 4
    return lab


POSTS = [(11, 88), (41, 88), (38, 160), (37, 198), (11, 198)]
TV = [(29, 98), (55, 84), (96, 92), (96, 118), (64, 126), (64, 162), (38, 162), (29, 152)]
CARTON = [(63, 121), (70, 112), (98, 108), (117, 120), (117, 168), (90, 178), (64, 168)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    posts = _poly(canvas, POSTS) & opaque & (lab != 2) & (lab != 3)
    carton = _poly(canvas, CARTON) & opaque
    tv = _poly(canvas, TV) & opaque & ~carton & ((lab == 3) | (lab == 4))
    cabinet = opaque & ~posts & ~carton & ~tv
    return {"cabinet": cabinet, "tv": tv, "carton": carton, "posts": posts}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the TV-cabinet pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_tv_cabinet_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    f = faces(p)
    cab, tv, carton, posts = parts["cabinet"], parts["tv"], parts["carton"], parts["posts"]
    tan = median(image, values, cab & (lab == 1) & opaque)
    grey = median(image, values, tv & (lab == 3) & opaque)
    card = median(image, values, carton & (lab == 1) & opaque)
    roles = {
        "side": plane("side", f["side"], cab, (64, 64), 0.3, flat_fill(tan)),
        "front": plane("front", f["front"], cab, (64, 64), 0.3, flat_fill(tan)),
        "top": plane("top", f["top"], cab, (64, 64), 0.05, flat_fill(tan)),
        "tv_y": plane("tv_y", f["tv_y"], tv, (48, 48), 0.2, flat_fill(grey)),
        "tv_x": plane("tv_x", f["tv_x"], tv, (48, 48), 0.2, flat_fill(grey)),
        "tv_top": plane("tv_top", f["tv_top"], tv, (48, 48), 0.2, flat_fill(grey)),
        "carton_y": plane("carton_y", f["carton_y"], carton, (48, 48), 0.2, flat_fill(card)),
        "carton_x": plane("carton_x", f["carton_x"], carton, (48, 48), 0.2, flat_fill(card)),
    }
    k0, k1, l0, l1, kh = _carton(p)
    h = _cabinet(p)[4]
    centre = ((k0 + k1) / 2, (l0 + l1) / 2, h + kh)
    images[prefix + "card"] = swatch(canvas, carton & (lab == 1), 32, 32, 121, tolerance=18)
    roles["contents"] = plane("contents", view_plane(centre, 0.4, 0.3), carton, (64, 48),
                              0.05, images[prefix + "card"])
    images[prefix + "cabinet_plain"] = swatch(canvas, cab & (lab == 1), 48, 48, 122,
                                              tolerance=16)
    images[prefix + "tv_plain"] = swatch(canvas, tv & (lab == 3), 32, 32, 123, tolerance=14)
    images[prefix + "post"] = swatch(canvas, posts, 16, 96, 124, tolerance=24)
    roles.update({
        "card": prefix + "card",
        "cabinet_plain": prefix + "cabinet_plain",
        "tv_plain": prefix + "tv_plain",
        "post": prefix + "post",
        "post_plain": flat(images, prefix + "post_plain",
                           median(image, values, posts & opaque)),
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Low cabinet with a CRT television and an open carton on top, two posts beside it",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
