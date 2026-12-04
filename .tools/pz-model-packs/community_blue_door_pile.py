"""Blue-door junk pile (DylansJunkstacks02_5) built from real parts.

A blue door with a wired-glass window and a grey kick plate stands on edge
along Y on the tile's +X side, its face to +X, beside a white stove with a
black cooktop and knobs; a bundle under a white cloth stands on the stove's
back half. Dimensions are world-space tile units fitted with source_fit.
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
)
from source_fit import source_canvas

NAME = "DylansJunkstacks02_5"
CANVAS = [746, 413, 107, 184, 10, 67, 128, 256]

P = {
    # door: X of its foot, Y extent, height, lean back (-X) at the top
    "dx": 0.3525, "dy0": -0.395, "dy1": 0.425, "dh": 1.945, "dl": 0.01,
    # stove footprint and height
    "sx0": -0.36, "sx1": 0.2925, "sy0": -0.13, "sy1": 0.475, "sh": 0.77,
    # cloth-covered bundle on the stove top: footprint and top height
    "qx0": -0.16, "qx1": 0.2, "qy0": -0.085, "qy1": 0.2375, "qh": 1.535,
}

DOOR_T = 0.045


def _grid(canvas):
    yy = np.arange(canvas.shape[0])[:, None].repeat(canvas.shape[1], 1)
    xx = np.arange(canvas.shape[1])[None, :].repeat(canvas.shape[0], 0)
    return xx, yy


def _stove(p):
    return (max(p["sx0"], -0.5), min(p["sx1"], p["dx"] - DOOR_T - 0.01), p["sy0"],
            min(p["sy1"], 0.5), 0.0, p["sh"])


def _board(p):
    """The cloth-covered bundle stands on the stove top, within its footprint."""
    s = _stove(p)
    x0, x1 = max(p["qx0"], s[0]), min(p["qx1"], s[1])
    y0 = max(p["qy0"], s[2])
    y1 = min(max(p["qy1"], y0 + 0.05), s[3] - 0.1)
    return x0, x1, y0, y1, s[5], max(p["qh"], s[5] + 0.1)


def door_face(p):
    """Door face (+X) corners: foot on the floor, top leaning back by dl."""
    x, y0, y1, h, lean = p["dx"], max(p["dy0"], -0.5), min(p["dy1"], 0.5), p["dh"], p["dl"]
    return [(x, y1, 0), (x, y0, 0), (x - lean, y0, h), (x - lean, y1, h)]


def faces(p):
    """Rectified faces: stove +Y and top, cloth +Y (its +X is behind the door)."""
    x0, x1, y0, y1, z0, z1 = _stove(p)
    sy = [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)]
    top = [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)]
    a0, a1, b0, b1, c0, c1 = _board(p)
    qy = [(a0, b1, c0), (a1, b1, c0), (a1, b1, c1), (a0, b1, c1)]
    return sy, top, qy


def build(p=P):
    m = Model()
    f = door_face(p)
    back = [(q[0] - DOOR_T, q[1], q[2]) for q in f]
    m.quad(f, "door", "door", None, (1, 0, 0))
    m.quad(back, "door", "door_back", None, (-1, 0, 0))
    # Edges: +Y and -Y stiles, top and bottom rails.
    for i, j, n in ((0, 3, (0, 1, 0)), (1, 2, (0, -1, 0)), (2, 3, (0, 0, 1)),
                    (0, 1, (0, 0, -1))):
        m.quad([f[i], f[j], back[j], back[i]], "door", "door_edge", None, n)
    x0, x1, y0, y1, z0, z1 = _stove(p)
    m.box(x0, x1, y0, y1, z0, z1 - 0.03, "stove",
          {"*": "enamel", "+y": "stove_y"})
    m.box(x0, x1, y0, y1, z1 - 0.03, z1, "stove", {"*": "cooktop", "+z": "stove_top"})
    # Knobs along the cooktop's back edge.
    for k in range(4):
        kx = x0 + (x1 - x0) * (0.2 + 0.2 * k)
        m.cylinder((kx, y0 + 0.06, z1), (kx, y0 + 0.06, z1 + 0.03), 0.022, "stove", "knob",
                   sides=8)
    a0, a1, b0, b1, c0, c1 = _board(p)
    m.box(a0, a1, b0, b1, c0, c1, "cloth",
          {"*": "cloth_plain", "+y": "cloth_y"})
    return m


def classify(canvas):
    """1 blue, 2 white, 3 grey, 4 dark."""
    r, g, b, a = (canvas[..., i].astype(int) for i in range(4))
    mx = np.maximum(np.maximum(r, g), b)
    op = a >= 160
    lab = np.zeros(r.shape, int)
    lab[op & (b > r + 35)] = 1
    lab[op & (lab == 0) & (mx >= 175)] = 2
    lab[op & (lab == 0) & (mx >= 70)] = 3
    lab[op & (lab == 0)] = 4
    return lab


DOOR = [(56, 96), (107, 67), (110, 68), (115, 222), (64, 251), (56, 246)]
CLOTH = [(38, 104), (42, 100), (57, 95), (58, 186), (48, 182), (38, 152)]


def _poly(canvas, pts):
    im = Image.new("L", (canvas.shape[1], canvas.shape[0]))
    ImageDraw.Draw(im).polygon(pts, fill=255)
    return np.asarray(im) > 0


def masks(canvas):
    lab = classify(canvas)
    opaque = lab > 0
    door = _poly(canvas, DOOR) & opaque
    cloth = _poly(canvas, CLOTH) & opaque & (lab == 2) & ~door
    stove = opaque & ~door & ~cloth
    return {"door": door, "stove": stove, "cloth": cloth}


def make(name, values, source, images):
    if name != NAME:
        return None
    if list(values[2:]) != CANVAS[2:]:
        raise ValueError("Unexpected source packing for the blue-door pile")
    image = source.convert("RGBA")
    canvas = source_canvas(values, image)
    parts = masks(canvas)
    lab = classify(canvas)
    opaque = canvas[..., 3] >= 160
    p = P
    prefix = "salvage_blue_door_"
    planes = {}
    plane = make_plane(images, prefix, planes, image, values)
    door = parts["door"]
    blue = median(image, values, door & (lab == 1) & opaque)
    roles = {"door": plane("door", door_face(p), door, (64, 160), 0.4, flat_fill(blue))}
    stove = parts["stove"]
    white = median(image, values, stove & (lab == 2) & opaque)
    sy, top, qy = faces(p)
    roles["stove_y"] = plane("stove_y", sy, stove, (64, 64), 0.3, flat_fill(white))
    roles["stove_top"] = plane("stove_top", top, stove, (64, 48), 0.2,
                               flat_fill((30, 30, 32)))
    cloth = parts["cloth"]
    sheet = median(image, values, cloth & opaque)
    roles["cloth_y"] = plane("cloth_y", qy, cloth, (48, 96), 0.1, flat_fill(sheet))
    images[prefix + "enamel"] = swatch(canvas, stove & (lab == 2), 48, 48, 61, tolerance=14)
    images[prefix + "cloth_plain"] = swatch(canvas, cloth, 32, 64, 62, tolerance=20)
    # The door's back is plain paint over the same kick plate.
    images[prefix + "door_back"] = swatch(canvas, door & (lab == 1), 64, 160, 63,
                                          tolerance=14)
    roles.update({
        "door_back": prefix + "door_back",
        "door_edge": flat(images, prefix + "door_edge",
                          tuple(min(255, int(v * 1.25)) for v in blue)),
        "enamel": prefix + "enamel",
        "cooktop": flat(images, prefix + "cooktop", (34, 34, 36)),
        "knob": flat(images, prefix + "knob", (70, 70, 70)),
        "cloth_plain": prefix + "cloth_plain",
    })
    return (
        assemble(build(), roles, planes, prefix),
        "Blue door with a window standing by a white stove with a cloth-covered bundle",
    )


def labelled(p=P):
    return [(pts, part) for pts, part, _, _ in build(p).faces]
