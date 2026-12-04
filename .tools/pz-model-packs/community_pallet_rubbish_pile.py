"""Pallet-rubbish junk pile (DylansJunkstacks01_24) built from real parts.

Five stacked wooden pallet collars, hinged at the corners, are heaped full
of rubbish: white and blue bags, paper, a green magazine and a red book
mounding over the rim. The heap is a mound with three bags on it; its
visible faces take the sprite through a plane square to the view, so each
lump keeps the print it shows. Dimensions are world-space tile units fitted
with source_fit.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

from fitted_parts import (
    Model,
    assemble,
    flat,
    flat_fill,
    make_plane,
    median,
)
from source_fit import source_canvas

NAME = "DylansJunkstacks01_24"
CANVAS = [384, 0, 125, 132, 1, 124, 128, 256]

P = {
    # collar footprint and height
    "x0": -0.5, "x1": 0.43, "y0": -0.5, "y1": 0.47, "h": 0.815,
    # heap: how far below the rim it starts, mound height above the rim, top inset
    "hd": -0.0025, "hm": 0.1475, "hi": 0.1075,
    # three bags on the heap: centre X, Y and top height above the rim
    "ax": -0.19, "ay": 0.2875, "az": 0.32,
    "bx": -0.17, "by": -0.06, "bz": 0.295,
    "cx": 0.21, "cy": -0.23, "cz": 0.255,
    # bag half-size
    "br": 0.1725,
}

T = 0.03          # collar board thickness
COURSES = 5       # stacked collars
GAP = 0.012       # gap between collars
VIEW = (1.0, 1.0, 64 / 78.383666)   # toward the viewer: projects to one screen point


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _collar(p):
    return (max(p["x0"], -0.5), min(p["x1"], 0.5), max(p["y0"], -0.5), min(p["y1"], 0.5),
            p["h"])


def _heap(p):
    """Mound: inner base box (x0, x1, y0, y1, z0), rim height and top (inset, z)."""
    x0, x1, y0, y1, h = _collar(p)
    base = (x0 + T, x1 - T, y0 + T, y1 - T, h - max(p["hd"], 0.02))
    i = min(max(p["hi"], 0.0), 0.3)
    return base, h, i, h + max(p["hm"], 0.0)


def _bags(p):
    """Bags (x0, x1, y0, y1, z0, z1), held inside the collar on the mound."""
    x0, x1, y0, y1, h = _collar(p)
    _, _, _, top = _heap(p)
    r = p["br"]
    out = []
    for k in "abc":
        x = min(max(p[k + "x"], x0 + T + r), x1 - T - r)
        y = min(max(p[k + "y"], y0 + T + r), y1 - T - r)
        z1 = h + max(p[k + "z"], 0.05)
        out.append((x - r, x + r, y - r, y + r, min(top, z1) - 0.05, z1))
    return out


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return [c / n for c in v]


def view_plane(p):
    """A plane square to the view through the heap, spanning it on screen.

    plane_uv projects any point orthogonally onto it, which for this
    orientation is the sprite's own projection, so every visible heap face
    reads the pixels it covers.
    """
    x0, x1, y0, y1, h = _collar(p)
    c = [(x0 + x1) / 2, (y0 + y1) / 2, h + 0.15]
    d = _unit(VIEW)
    ex = _unit((1, -1, 0))
    ey = _unit([ex[1] * d[2] - ex[2] * d[1], ex[2] * d[0] - ex[0] * d[2],
                ex[0] * d[1] - ex[1] * d[0]])
    if ey[2] < 0:
        ey = [-v for v in ey]
    a, b = 0.72, 0.62
    pt = lambda u, v: tuple(c[i] + ex[i] * u + ey[i] * v for i in range(3))
    return [pt(-a, -b), pt(a, -b), pt(a, b), pt(-a, b)]


def collar_faces(p):
    x0, x1, y0, y1, h = _collar(p)
    wy = [(x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h)]
    wx = [(x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h)]
    return wy, wx


def _facing(pts):
    a, b, c = pts[0], pts[1], pts[2]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    return sum(n[i] * VIEW[i] for i in range(3)) > 1e-9


def _heap_quad(m, pts, outward):
    """A heap face: the view print where it faces the viewer, else plain."""
    m.quad(pts, "heap", "heap", None, outward)
    pts, part, _, plane = m.faces[-1]
    if not _facing(pts):
        m.faces[-1] = (pts, part, "heap_hidden", plane)


def build(p=P):
    m = Model()
    x0, x1, y0, y1, h = _collar(p)
    # Collars: four frames of boards with a gap between, outer faces rectified.
    ch = (h - GAP * (COURSES - 1)) / COURSES
    for k in range(COURSES):
        z0 = k * (ch + GAP)
        z1 = z0 + ch
        rim = "rim" if k == COURSES - 1 else "inside"
        m.box(x0, x1, y1 - T, y1, z0, z1, "collar",
              {"*": "inside", "+y": "wall_y", "+z": rim, "+x": "wall_x", "-x": "wall_x"})
        m.box(x0, x1, y0, y0 + T, z0, z1, "collar",
              {"*": "inside", "-y": "wall_y", "+z": rim, "+x": "wall_x", "-x": "wall_x"})
        m.box(x1 - T, x1, y0 + T, y1 - T, z0, z1, "collar",
              {"*": "inside", "+x": "wall_x", "+z": rim})
        m.box(x0, x0 + T, y0 + T, y1 - T, z0, z1, "collar",
              {"*": "inside", "-x": "wall_x", "+z": rim})
    # Heap: a frustum from inside the collar up over the rim.
    (a0, a1, b0, b1, z0), _, i, top = _heap(p)
    lo = [(a0, b0, z0), (a1, b0, z0), (a1, b1, z0), (a0, b1, z0)]
    hi = [(a0 + i, b0 + i, top), (a1 - i, b0 + i, top), (a1 - i, b1 - i, top),
          (a0 + i, b1 - i, top)]
    _heap_quad(m, hi, (0, 0, 1))
    for k, n in enumerate(((0, -1, 0.5), (1, 0, 0.5), (0, 1, 0.5), (-1, 0, 0.5))):
        j = (k + 1) % 4
        _heap_quad(m, [lo[k], lo[j], hi[j], hi[k]], n)
    # Bags on the mound: eight-sided lumps rounding over to a smaller top.
    for bx0, bx1, by0, by1, bz0, bz1 in _bags(p):
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        r = (bx1 - bx0) / 2
        ang = [math.tau * (k + 0.5) / 8 for k in range(8)]
        ring = lambda s, z: [(cx + r * s * math.cos(a), cy + r * s * math.sin(a), z)
                             for a in ang]
        rings = [ring(0.9, bz0), ring(1.0, bz0 + (bz1 - bz0) * 0.55), ring(0.55, bz1)]
        for lo_r, hi_r in zip(rings, rings[1:]):
            for k in range(8):
                j = (k + 1) % 8
                out = (math.cos(ang[k]), math.sin(ang[k]), 0.4)
                _heap_quad(m, [lo_r[k], lo_r[j], hi_r[j], hi_r[k]], out)
        _heap_quad(m, rings[-1], (0, 0, 1))
    return m


def classify(canvas):
    """1 wood, 2 dark, 3 other (rubbish colours)."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (r > g) & (g > b) & (r - b > 25) & (r - b < 80) & (mx < 190)] = 1
    lab[op & (lab == 0) & (mx < 70)] = 2
    lab[op & (lab == 0)] = 3
    _ = mn
    return lab


COLLAR = [(0, 156), (51, 182), (124, 150), (124, 224), (51, 253), (0, 228)]
RUBBISH = (30, 135, 100, 158)   # a block of the sprite that is all rubbish


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    # Below the rim line everything is collar boards, gaps and hinges.
    collar = _poly(canvas, COLLAR) & opaque
    heap = opaque & ~collar
    return {"collar": collar, "heap": heap}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the pallet-rubbish pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_pallet_rubbish_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    collar, heap = parts["collar"], parts["heap"]
    wood = median(image, values, collar & (lab == 1) & opaque)
    wy, wx = collar_faces(p)
    # Faces the sprite never shows take a patch of the rubbish it does show.
    patch = Image.fromarray(
        canvas[RUBBISH[1]:RUBBISH[3], RUBBISH[0]:RUBBISH[2]].astype(np.uint8))
    patch = patch.convert("RGBA")
    images[prefix + "heap_hidden"] = patch.resize((64, 32), Image.NEAREST)
    roles = {
        "wall_y": plane("wall_y", wy, collar, (96, 64), 0.3, flat_fill(wood)),
        "wall_x": plane("wall_x", wx, collar, (96, 64), 0.3, flat_fill(wood)),
        "heap": plane("heap", view_plane(p), heap, (128, 112), 0.05,
                      patch.resize((128, 112), Image.NEAREST)),
    }
    roles.update({
        "heap_hidden": prefix + "heap_hidden",
        "inside": flat(images, prefix + "inside", tuple(int(v * 0.7) for v in wood)),
        "rim": flat(images, prefix + "rim", tuple(min(255, int(v * 1.1)) for v in wood)),
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Stacked wooden pallet collars heaped full of bags and rubbish",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
