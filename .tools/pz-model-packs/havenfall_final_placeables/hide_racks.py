"""Finite stretched hides laced into supported branch-wood frames."""

from math import ceil, hypot

import numpy as np
from PIL import Image, ImageFilter

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import profiles_for_print
from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "HavenFall"
SHEET = "HavenFall-decorate-03_"
PREFIX = "havenfall_tanned_hide_"
K = 78.383666
CANVAS_PAD = 77
COLOURS = {
    "wood": (124, 94, 59),
    "grain": (143, 111, 71),
    "rope": (189, 172, 131),
    "suede": (110, 90, 76),
    "mottled": (119, 110, 94),
    "ochre": (149, 106, 68),
    "pale": (158, 143, 119),
    "charcoal": (64, 54, 49),
    "tan": (150, 114, 87),
    "brown": (111, 71, 47),
}
GROUPS = (
    (8, 9, 10, 11),
    (12, 13, 14, 15),
    (24, 25, 26, 27),
    (28, 29, 30, 31),
    (32, 33, 34, 35),
    (36, 37, 38, 39),
)
ROLES = ("mottled", "ochre", "pale", "charcoal", "tan", "brown")


def point(u, v, offset=0):
    d = (u - 64) / 64
    z = (224 - 64 * 0.060 + 32 * d - v) / (K + 64 * 0.22)
    y = -0.060 - 0.22 * z + offset
    return (y + d + offset, y, z + offset * 64 / K)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def original_scene(art, numbers, facing):
    c = Image.new("RGBA", (128 + CANVAS_PAD * 2, 304))
    for cell, i in enumerate(numbers):
        v, im = art[SHEET + str(i)]
        x = CANVAS_PAD + v[4] + (-64 if facing == "E" else 64) * cell
        c.alpha_composite(im, (x, v[5] + 32 * cell))
    return c


def interpolation(a, b, t):
    return tuple((1 - t) * x + t * y for x, y in zip(a, b))


def pole(m, a, b, r, material, sides=7):
    m.segment(a, b, r, PREFIX + material, sides)


RACK_TRACES = {
    "large": (((44.8, 208.2), (149.1, 260.6)), ((62.3, 95.0), (166.5, 147.3))),
    "small": (((53.6, 209.3), (138.2, 251.7)), ((83.2, 105.5), (167.8, 148.0))),
    "empty": (((52.0, 207.0), (100.1, 231.0)), ((66.2, 154.1), (115.2, 178.7))),
}


def measured(u, v, z):
    difference = (u - 64) / 64
    total = (v - 224 + K * z) / 32
    return (total + difference) / 2, (total - difference) / 2, z


def frame(m, kind):
    floor, top = RACK_TRACES[kind]
    height = {"large": 1.392, "small": 1.288, "empty": 0.647}[kind]
    thick = {"large": 0.044, "small": 0.039, "empty": 0.021}[kind]
    lower = tuple(measured(*p, 0.067 if kind != "empty" else 0.038) for p in floor)
    upper = tuple(measured(*p, height - 0.019 * i) for i, p in enumerate(top))
    base = tuple((x, y + 0.021, 0.020) for x, y, z in lower)
    crown = tuple(interpolation(a, b, 1.10) for a, b in zip(base, upper))
    for i, (a, b, c) in enumerate(zip(base, upper, crown)):
        x, y, z = a
        m.box(
            x - thick,
            x + thick,
            y - thick,
            y + thick,
            0,
            max(0.047, thick * 1.6),
            PREFIX + "wood",
        )
        middle = interpolation(a, b, 0.56)
        pole(m, a, middle, thick, "wood")
        pole(m, interpolation(a, b, 0.545), interpolation(a, b, 0.944), thick, "wood")
        pole(m, interpolation(a, b, 0.932), b, thick * 0.83, "grain", 6)
        pole(m, interpolation(a, b, 0.975), c, thick * 0.64, "wood", 6)
        end = (
            c[0] + (-0.036 if i == 1 else 0.011),
            c[1] + 0.007,
            c[2] + (0.142 if i == 0 else 0.086) * (1 if kind != "empty" else 0.48),
        )
        pole(m, c, end, 0.019, "grain", 5)
    for group, bar_width in ((upper, thick * 0.84), (lower, thick * 0.74)):
        p, q = group
        wide = (interpolation(p, q, -0.112), interpolation(p, q, 1.138))
        pole(m, wide[0], interpolation(*wide, 0.55), bar_width, "grain")
        pole(m, interpolation(*wide, 0.53), wide[1], bar_width * 0.97, "wood")
        for a in (p, q):
            for k in (1, 2, 3):
                d = (k - 2) * 0.022
                x, y, z = a
                s = ((-1) ** k) * 0.009
                pole(
                    m,
                    (x - 0.054, y - 0.044, z + d - 0.012),
                    (x + 0.052, y - 0.043, z + d + 0.007),
                    0.011,
                    "rope",
                    6,
                )
                pole(
                    m,
                    (x + 0.043, y - 0.044, z + d + 0.005),
                    (x + 0.047, y + 0.036 + s, z + d - 0.013),
                    0.010,
                    "rope",
                    6,
                )
                pole(
                    m,
                    (x + 0.045, y + 0.032 + s, z + d - 0.012),
                    (x - 0.048, y + 0.034, z + d + 0.003),
                    0.010,
                    "rope",
                    6,
                )
                pole(
                    m,
                    (x - 0.047, y + 0.032, z + d + 0.005),
                    (x - 0.053, y - 0.043, z + d - 0.012),
                    0.009,
                    "rope",
                    6,
                )
    return lower, upper


def hide_mask(scene):
    alpha = scene.getchannel("A").point(lambda a: 255 if a >= 85 else 0)
    pixels = alpha.load()
    for v in range(alpha.height):
        for sx in range(alpha.width):
            if not pixels[sx, v]:
                continue
            x, y, z = point(sx + 0.5 - CANVAS_PAD, v + 0.5)
            if x < -0.235 or x > 1.105 or z < 0.163 or z > 1.273:
                pixels[sx, v] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(5))
    mask = Image.new("RGBA", alpha.size)
    mask.putalpha(alpha)
    winner = max(_components(mask), key=len)
    return winner


def add_skin(m, groups, label):
    material = PREFIX + label
    for edges, pts, triangles in profiles_for_print(groups, "stretched leather", False):
        near = [point(u - CANVAS_PAD, v, 0.007) for u, v in pts]
        far = [point(u - CANVAS_PAD, v, -0.020) for u, v in pts]
        for tri in triangles:
            m.face([near[i] for i in tri], material)
            m.face([far[i] for i in tri[::-1]], PREFIX + "suede")
        for a, b in edges:
            m.face(
                [
                    point(b[0] - CANVAS_PAD, b[1], 0.007),
                    point(a[0] - CANVAS_PAD, a[1], 0.007),
                    point(a[0] - CANVAS_PAD, a[1], -0.020),
                    point(b[0] - CANVAS_PAD, b[1], -0.020),
                ],
                material,
            )


def bindings(m, group, lower, upper):
    anchor = set(group)
    center = (
        sum(p[0] for p in group) / len(group) - CANVAS_PAD,
        sum(p[1] for p in group) / len(group),
    )
    boundary = (
        (upper[0], upper[1]),
        (lower[0], lower[1]),
        (lower[0], upper[0]),
        (lower[1], upper[1]),
    )
    for i, (a, b) in enumerate(boundary):
        for j, t in enumerate((0.09, 0.24, 0.39, 0.54, 0.69, 0.84, 0.93)):
            root = interpolation(a, b, t)
            src = project(root)
            length = ceil(hypot(src[0] - center[0], src[1] - center[1]))
            for step in range(1, length + 1):
                q = interpolation(src, center, step / max(1, length))
                u, v = q
                if (int(u + CANVAS_PAD), int(v)) in anchor:
                    target = point(u, v, -0.003)
                    if hypot(u - src[0], v - src[1]) > 0.6:
                        pole(
                            m, root, target, 0.008 if (i + j) % 3 else 0.009, "rope", 6
                        )
                    break


def mirror(m):
    m.faces = [
        ([(y, x, z) for x, y, z in reversed(ps)], key, uv[::-1])
        for ps, key, uv in m.faces
    ]


def own_tile_canvas(scene, x, y):
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(scene, (-CANVAS_PAD - 64 * (x - y), -32 * (x + y)))
    return c


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith(SHEET):
        return None
    number = int(name.rsplit("_", 1)[1])
    group = next((g for g in GROUPS if number in g), None)
    if group is None and number not in (20, 21):
        return None
    for key, rgb in COLOURS.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    m = Mesh()
    size = "empty" if group is None else "large" if group[0] < 20 else "small"
    lower, upper = frame(m, size)
    if group is None:
        if props["Facing"] == "E":
            mirror(m)
        paint_observed_faces(m, name, values, image, images)
        return (
            m,
            "Empty lashed branch-wood rack with finite timber joints and supported ends",
        )
    facing = props["Facing"]
    subset = (group[1], group[0]) if facing == "E" else (group[2], group[3])
    pieces = original_scene(source_art, subset, facing)
    pan = pieces.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if facing == "E" else pieces
    silhouette = hide_mask(pan)
    add_skin(m, silhouette, ROLES[GROUPS.index(group)])
    bindings(m, silhouette, lower, upper)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if facing == "E":
        mirror(m)
    grid = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    m = partition(m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": grid})
    paint_observed_faces(
        m,
        name,
        (0, 0, 128, 256, 0, 0, 128, 256),
        own_tile_canvas(pieces, gx, gy),
        images,
    )
    return (
        m,
        "Two-cell branch-wood rack, individual lacing cords and formed thick hide with the original measured shape",
    )
