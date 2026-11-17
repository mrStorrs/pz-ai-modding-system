"""Finite leaning frame retaining each source facing's architectural photograph."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_livingroom_30", "shisan_livingroom_31"}
WIDTH = 0.953125
HEIGHT = 105 / 78.383666
LEAN = 0.125
DEPTH = 0.025
SIN = LEAN / HEIGHT
COS = math.sqrt(1 - SIN * SIN)
Z0 = DEPTH * SIN
X0 = -0.5
Y0 = -0.36


def materials(images, art):
    prefix = "art_painting_"
    keys = ("white", "black", "back", "print_30", "print_31")
    if all(prefix + k in images for k in keys):
        return {k: prefix + k for k in keys}
    dark = []
    white = []
    for n in sorted(NAMES):
        im = art[n][1]
        for r, g, b, a in im.getdata():
            if a > 245 and max(r, g, b) < 35:
                dark.append((r, g, b))
            if a > 245 and min(r, g, b) > 195 and max(r, g, b) - min(r, g, b) < 12:
                white.append((r, g, b))
    for key, pixels in [("black", dark), ("white", white), ("back", dark)]:
        if not pixels:
            raise ValueError("Missing original frame finish " + key)
        rgb = tuple(
            min(255, round(sum(p[j] for p in pixels) / len(pixels) / 0.85))
            for j in range(3)
        )
        images[prefix + key] = Image.new("RGBA", (8, 8), rgb + (255,))
    quads = {
        "30": [(11, 8), (5, 107), (60, 135), (66, 35)],
        "31": [(5, 35), (12, 134), (67, 107), (61, 7)],
    }
    for suffix, quad in quads.items():
        im = art["shisan_livingroom_" + suffix][1]
        tex = im.transform(
            (64, 128),
            Image.Transform.QUAD,
            tuple(c for p in quad for c in p),
            Image.Resampling.BICUBIC,
        )
        if min(tex.getchannel("A").getdata()) < 240:
            raise ValueError("Artwork crop reaches source alpha edge")
        normal_light = 0.65 + 0.35 * (
            (0.4 if suffix == "30" else 0.3) * COS + 0.8660254 * SIN
        )
        tex.putdata(
            [
                tuple(min(255, round(c / normal_light)) for c in p[:3]) + (255,)
                for p in tex.getdata()
            ]
        )
        images[prefix + "print_" + suffix] = tex
    return {k: prefix + k for k in keys}


def point(u, v, d):
    return (X0 + u, Y0 - SIN * v + COS * d, Z0 + COS * v + SIN * d)


def rectangle(inset, d):
    return [
        point(inset, inset, d),
        point(WIDTH - inset, inset, d),
        point(WIDTH - inset, HEIGHT - inset, d),
        point(inset, HEIGHT - inset, d),
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Painting requires both original artwork facings")
    t = materials(images, source_art)
    m = Mesh()
    rear = rectangle(0, -DEPTH)
    outer = rectangle(0, 0)
    # Front loops run clockwise around the positive-Y face.
    m.face(rear, t["back"], [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [outer[i], outer[j], rear[j], rear[i]],
            t["black"],
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    loops = [
        outer,
        rectangle(0.012, 0.003),
        rectangle(0.045, 0.003),
        rectangle(0.045, -0.003),
    ]
    for a, b, key in zip(loops, loops[1:], ("black", "white", "white")):
        for i in range(4):
            j = (i + 1) % 4
            m.face([a[j], a[i], b[i], b[j]], t[key], [(0, 0), (1, 0), (1, 1), (0, 1)])
    front = loops[-1]
    suffix = name.rsplit("_", 1)[1]
    uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
    # Each original is rectified in its own reading direction before the physical reflection.
    if props["Facing"] == "E":
        uv = [(1, 1), (0, 1), (0, 0), (1, 0)]
    m.face(front[::-1], t["print_" + suffix], uv[::-1])
    if props["Facing"] == "E":
        out = Mesh()
        for ps, k, uv in m.faces:
            out.face([(y, x, z) for x, y, z in ps[::-1]], k, uv[::-1])
        m = out
    return (
        m,
        "Floor-leaning black-edged white frame with recessed original monochrome architectural photograph and finite backboard",
    )
