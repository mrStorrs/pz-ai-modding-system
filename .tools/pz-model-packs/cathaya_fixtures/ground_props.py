"""Cathaya's stone well and small ground decorations."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_measured_ground_"
NAMES = tuple(
    f"cathaya_furniture_01_{i}" for i in (56, 57, 114, 115, 116, 117, 118, 119)
)


def well():
    m = Mesh()
    cx, cy = -0.119, -0.079
    rings = [
        (0.0, 0.515),
        (0.047, 0.553),
        (0.204, 0.556),
        (0.219, 0.567),
        (0.409, 0.566),
        (0.426, 0.575),
        (0.588, 0.575),
        (0.608, 0.589),
        (0.714, 0.585),
        (0.731, 0.548),
        (0.731, 0.425),
        (0.708, 0.392),
        (0.620, 0.387),
        (0.205, 0.374),
        (0.116, 0.351),
    ]
    count = 24
    layers = [
        [
            (
                cx
                + (r + 0.007 * math.sin(i * 3.87 + j * 2.23))
                * math.cos(i * math.tau / count),
                cy
                + (r + 0.007 * math.sin(i * 3.87 + j * 2.23))
                * math.sin(i * math.tau / count),
                z,
            )
            for i in range(count)
        ]
        for j, (z, r) in enumerate(rings)
    ]
    m.face(layers[0][::-1], PREFIX + "stone")
    for i, (a, b) in enumerate(zip(layers, layers[1:])):
        role = "rim" if 7 <= i <= 11 else ("inner" if i > 11 else "stone")
        for j in range(count):
            k = (j + 1) % count
            m.face([a[j], a[k], b[k]], PREFIX + role)
            m.face([a[j], b[k], b[j]], PREFIX + role)
    m.face(layers[-1], PREFIX + "inner")
    for x, y, height in ((-0.536, -0.040, 1.349), (0.289, -0.162, 1.315)):
        m.box(
            x - 0.065, x + 0.062, y - 0.057, y + 0.054, 0.521, height, PREFIX + "wood"
        )
    a = (-0.529, -0.044, 1.108)
    b = (0.371, -0.169, 1.090)
    m.segment(a, b, 0.055, PREFIX + "axle", 12)
    m.segment((0.322, -0.161, 1.092), (0.455, -0.141, 1.403), 0.023, PREFIX + "axle", 8)
    m.segment((0.447, -0.143, 1.395), (0.578, -0.142, 1.385), 0.027, PREFIX + "axle", 8)
    for i in range(5):
        x = -0.210 + i * 0.025
        y = -0.044 - (x + 0.529) * 0.139
        r = 0.058
        m.segment((x - 0.015, y, 1.108), (x + 0.015, y, 1.108), r, PREFIX + "rope", 12)
    m.segment(
        (-0.119, -0.054, 1.110), (-0.127, -0.055, 0.386), 0.013, PREFIX + "rope", 7
    )
    return m


def projected_point(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + 78.383666 * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def spike(m, u, v):
    x, y, _ = projected_point(u, v + 14, 0)
    m.frustum(x, y, 0, 0.036, 0.028, 0.034, PREFIX + "steel", 5)
    hub = (x, y, 0.043)
    for du, dv in ((-10.5, 4.8), (7.1, 10.8), (3.8, -4.2)):
        tip = projected_point(u + du, v + 14 + dv, 0.009)
        pointed(m, hub, tip, 0.025, PREFIX + "steel")
    m.frustum(x, y, 0.022, 0.037, 0, 0.157, PREFIX + "steel", 5)


def pointed(m, base, tip, radius, key):
    x, y, z = base
    xx, yy, zz = tip
    theta = math.atan2(yy - y, xx - x)
    a, b = -math.sin(theta), math.cos(theta)
    rim = [
        (
            x + radius * math.cos(i * math.tau / 5) * a,
            y + radius * math.cos(i * math.tau / 5) * b,
            z + radius * math.sin(i * math.tau / 5),
        )
        for i in range(5)
    ]
    m.face(rim[::-1], key)
    for i in range(5):
        m.face([rim[i], rim[(i + 1) % 5], tip], key)


def nail_pile():
    m = Mesh()
    tips = (
        (59.7, 189),
        (50.4, 194.3),
        (42.1, 199),
        (34, 204.3),
        (24.8, 209.2),
        (72, 194.3),
        (63.8, 199.2),
        (56.3, 205),
        (48, 210),
        (39.8, 215),
        (87.2, 200.2),
        (79.2, 206.8),
        (72.3, 212.2),
        (63.8, 218.5),
        (54.2, 223),
        (102.2, 207.5),
        (93.7, 212.7),
        (85.7, 218.8),
        (77.4, 224.2),
        (68.7, 229.1),
    )
    for u, v in tips:
        spike(m, u, v)
    return m


def loop(m, x, y, z, radius):
    ring = Mesh()
    ring.torus(0, 0, 0, 1, 0.064, PREFIX + "wire", 20, 6)
    for ps, key, uv in ring.faces:
        m.face(
            [
                (x + 0.70 * radius * zz, y + radius * yy, z + radius * xx)
                for xx, yy, zz in reversed(ps)
            ],
            key,
            uv[::-1],
        )


def road():
    m = Mesh()
    m.box(-0.459, 1.434, -0.211, 0.213, 0, 0.052, PREFIX + "blue")
    for j, x in enumerate((-0.310, -0.037, 0.254, 0.591, 0.870, 1.152)):
        radius = 0.199 - (0.015 if j > 2 else 0)
        for i, shift in enumerate((-0.038, 0.035)):
            loop(m, x + shift, 0.011 * math.sin(j * 2 + i), 0.046 + radius, radius)
        for y in (-0.123, 0.124):
            m.segment(
                (x - 0.101, y, 0.035), (x + 0.043, y, 0.113), 0.018, PREFIX + "wire", 7
            )
    m.segment(
        (-0.371, -0.018, 0.049), (1.312, -0.017, 0.071), 0.014, PREFIX + "wire", 8
    )
    return m


def flip(m, dx=0, dy=0):
    m.faces = [
        ([(y + dx, x + dy, z) for x, y, z in reversed(ps)], key, uv[::-1])
        for ps, key, uv in m.faces
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    n = int(name.rsplit("_", 1)[1])
    east = props["Facing"] == "E"
    for role, rgb in (
        ("stone", (98, 92, 81)),
        ("rim", (137, 132, 117)),
        ("inner", (58, 56, 53)),
        ("wood", (118, 86, 67)),
        ("axle", (83, 63, 42)),
        ("rope", (129, 114, 73)),
        ("steel", (101, 94, 73)),
        ("wire", (104, 105, 102)),
        ("blue", (68, 86, 99)),
        ("yellow", (168, 144, 54)),
    ):
        images[PREFIX + role] = Image.new("RGBA", (1, 1), (*rgb, 255))
    if n in (56, 57):
        m = well()
        if east:
            flip(m, -0.060, 0.060)
        label = "Open stone well with recessed lining, masonry coping, crank and suspended rope"
    elif n in (118, 119):
        m = nail_pile()
        if east:
            flip(m)
        label = "Low collection of dark metal prop points with distinct supported forms"
    else:
        m = road()
        if east:
            flip(m)
        gx, gy = map(int, props["SpriteGridPos"].split(","))
        members = (115, 114) if east else (116, 117)
        cells = ((0, 0), (0, 1)) if east else ((0, 0), (1, 0))
        canvas = Image.new("RGBA", (128, 256))
        for number, (x, y) in zip(members, cells):
            v, im = source_art[f"cathaya_furniture_01_{number}"]
            x -= gx
            y -= gy
            canvas.alpha_composite(im, (v[4] + 64 * (x - y), v[5] + 32 * (x + y)))
        m = partition(m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells})
        if gx + gy:
            m.faces = [
                (ps, PREFIX + "yellow" if key == PREFIX + "blue" else key, uv)
                for ps, key, uv in m.faces
            ]
        values, image = (0, 0, 128, 256, 0, 0, 128, 256), canvas
        label = "Two matching floor plates with raised wire loops and open spaces between the supported arches"
    paint_observed_faces(m, name, values, image, images)
    return m, label
