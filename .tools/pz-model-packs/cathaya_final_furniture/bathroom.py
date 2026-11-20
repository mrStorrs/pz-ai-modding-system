"""Cathaya's porcelain fixtures with usable bowl and basin recesses."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = tuple(f"cathaya_furniture_03_{i}" for i in range(8, 16))
PREFIX = "cathaya_porcelain_"


def ring(x, y, z, rx, ry, power=2, sides=24):
    points = []
    for i in range(sides):
        angle = i * math.tau / sides
        c, s = round(math.cos(angle), 12), round(math.sin(angle), 12)
        points.append(
            (
                x + rx * math.copysign(abs(c) ** (2 / power), c),
                y + ry * math.copysign(abs(s) ** (2 / power), s),
                z,
            )
        )
    return points


def connect(m, a, b, k):
    for i in range(len(a)):
        j = (i + 1) % len(a)
        m.face([a[i], a[j], b[j]], PREFIX + k)
        m.face([a[i], b[j], b[i]], PREFIX + k)


def cap(m, row, key):
    center = tuple(sum(p[a] for p in row) / len(row) for a in range(3))
    for j, a in enumerate(row):
        m.face([center, a, row[(j + 1) % len(row)]], PREFIX + key)


def shell(m, rows, keys):
    cap(m, rows[0][::-1], keys[0])
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        connect(m, a, b, keys[i])
    cap(m, rows[-1], keys[-1])


def tub():
    m = Mesh()
    sections = (
        (0, 0.437, 0.958, 7),
        (0.036, 0.482, 0.984, 8),
        (0.572, 0.490, 0.992, 8),
        (0.623, 0.479, 0.974, 8),
        (0.622, 0.395, 0.887, 4.2),
        (0.566, 0.370, 0.852, 3.9),
        (0.217, 0.288, 0.695, 3.8),
        (0.170, 0.255, 0.657, 3.75),
    )
    rows = [ring(-0.012, 0.4975, z, rx, ry, power, 32) for z, rx, ry, power in sections]
    shell(
        m, rows, ("white", "white", "white", "rim", "rim", "inside", "inside", "inside")
    )
    metal = PREFIX + "metal"
    for x in (-0.281, 0.283):
        m.segment((x, -0.432, 0.596), (x, -0.389, 0.700), 0.022, metal, 10)
        m.ellipsoid(x, -0.413, 0.694, 0.055, 0.038, 0.048, metal, 12, 4)
        m.segment(
            (x - 0.033, -0.379, 0.701), (x + 0.034, -0.378, 0.702), 0.013, metal, 8
        )
    m.segment((-0.279, -0.413, 0.697), (0.280, -0.413, 0.697), 0.020, metal, 10)
    m.segment((0, -0.414, 0.693), (0.009, -0.229, 0.676), 0.026, metal, 10)
    m.segment((0.009, -0.240, 0.677), (0.009, -0.217, 0.627), 0.021, metal, 10)
    m.segment((0.041, -0.430, 0.590), (0.063, -0.433, 2.082), 0.012, metal, 9)
    m.segment((0.063, -0.433, 2.073), (0.058, -0.288, 2.065), 0.020, metal, 9)
    m.segment((0.058, -0.289, 2.074), (0.056, -0.240, 2.028), 0.062, metal, 14)
    m.segment(
        (0.056, -0.245, 2.032), (0.056, -0.240, 2.018), 0.056, PREFIX + "inside", 12
    )

    def height(z):
        if z < 0.73:
            return z * 0.849
        return 0.73 * 0.849 + (z - 0.73) * 1.135

    m.faces = [
        ([(x, y, height(z)) for x, y, z in ps], key, uv) for ps, key, uv in m.faces
    ]
    return m


def toilet():
    m = Mesh()
    # The positive longitudinal axis points toward the open end of the bowl.
    base = [
        ring(0.020, 0.174, 0, 0.181, 0.210, 2.7),
        ring(0.020, 0.171, 0.061, 0.193, 0.235, 2.7),
        ring(0.020, 0.132, 0.287, 0.126, 0.192, 2.4),
        ring(0.020, 0.143, 0.385, 0.156, 0.212, 2.3),
    ]
    shell(m, base, ("white",) * 4)
    bowl = [
        ring(0.020, 0.150, 0.291, 0.138, 0.174),
        ring(0.020, 0.168, 0.386, 0.204, 0.244),
        ring(0.020, 0.189, 0.560, 0.298, 0.342),
        ring(0.020, 0.189, 0.646, 0.303, 0.353),
        ring(0.020, 0.189, 0.646, 0.230, 0.277),
        ring(0.020, 0.189, 0.586, 0.209, 0.252),
        ring(0.020, 0.180, 0.438, 0.144, 0.186),
    ]
    shell(m, bowl, ("white", "white", "white", "rim", "inside", "inside", "inside"))
    seat = [
        ring(0.020, 0.189, 0.625, 0.317, 0.363),
        ring(0.020, 0.189, 0.675, 0.308, 0.358),
        ring(0.020, 0.189, 0.678, 0.240, 0.282),
        ring(0.020, 0.189, 0.632, 0.236, 0.279),
    ]
    for a, b in zip(seat, seat[1:] + seat[:1]):
        connect(m, a, b, "rim")
    cistern = [
        ring(0.020, -0.232, 0.555, 0.218, 0.122, 5, 16),
        ring(0.020, -0.234, 0.612, 0.263, 0.151, 5, 16),
        ring(0.020, -0.234, 1.095, 0.272, 0.155, 6, 16),
    ]
    shell(m, cistern, ("white",) * 3)
    lid = [
        ring(0.020, -0.232, z, rx, 0.169, 5, 16)
        for z, rx in ((1.084, 0.287), (1.132, 0.289), (1.152, 0.270))
    ]
    shell(m, lid, ("rim",) * 3)
    metal = PREFIX + "metal"
    m.segment((-0.230, -0.202, 1.032), (-0.277, -0.195, 1.032), 0.017, metal, 8)
    m.segment((-0.279, -0.219, 1.031), (-0.274, -0.159, 1.023), 0.012, metal, 8)
    m.segment((0.176, -0.324, 0.573), (0.177, -0.326, 0.091), 0.022, metal, 8)
    return m


def urinal():
    m = Mesh()
    x = 0.024
    white = PREFIX + "white"
    m.box(x - 0.236, x + 0.236, -0.500, -0.430, 0.438, 1.316, white)
    m.box(x - 0.249, x - 0.196, -0.466, -0.252, 0.482, 1.289, white)
    m.box(x + 0.192, x + 0.247, -0.468, -0.256, 0.486, 1.291, white)
    m.box(x - 0.237, x + 0.233, -0.482, -0.291, 1.226, 1.325, white)
    m.box(x - 0.210, x + 0.211, -0.449, -0.391, 0.463, 1.248, PREFIX + "inside")
    bowl = [
        ring(x, -0.324, 0.363, 0.150, 0.100, 2.2),
        ring(x, -0.309, 0.419, 0.222, 0.154, 2.6),
        ring(x, -0.284, 0.523, 0.274, 0.221, 2.5),
        ring(x, -0.285, 0.554, 0.268, 0.220, 2.5),
        ring(x, -0.275, 0.554, 0.218, 0.168, 2.5),
        ring(x, -0.275, 0.511, 0.192, 0.141, 2.5),
        ring(x, -0.300, 0.447, 0.106, 0.071, 2.2),
    ]
    shell(m, bowl, ("white", "white", "white", "rim", "inside", "inside", "inside"))
    metal = PREFIX + "metal"
    m.segment((x, -0.394, 1.292), (x, -0.394, 1.613), 0.023, metal, 10)
    m.ellipsoid(x, -0.394, 1.596, 0.054, 0.040, 0.045, metal, 12, 4)
    m.segment((x - 0.148, -0.395, 1.560), (x + 0.122, -0.393, 1.555), 0.016, metal, 8)
    m.segment((x + 0.098, -0.395, 1.553), (x + 0.133, -0.375, 1.521), 0.011, metal, 8)
    m.segment((x, -0.343, 0.424), (x, -0.354, 0.264), 0.027, metal, 8)
    return m


def adjust(m, sx=1, sy=1, sz=1, dx=0, dy=0, pivot_x=0, pivot_y=0):
    m.faces = [
        (
            [
                (
                    pivot_x + (x - pivot_x) * sx + dx,
                    pivot_y + (y - pivot_y) * sy + dy,
                    z * sz,
                )
                for x, y, z in ps
            ],
            key,
            uv,
        )
        for ps, key, uv in m.faces
    ]


def mirror(m, dx=0, dy=0):
    m.faces = [
        ([(y + dx, x + dy, z) for x, y, z in ps[::-1]], key, uv[::-1])
        for ps, key, uv in m.faces
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    n = int(name.rsplit("_", 1)[1])
    east = props["Facing"] == "E"
    for role, rgb in (
        ("white", (201, 208, 208)),
        ("rim", (227, 233, 231)),
        ("inside", (168, 179, 178)),
        ("metal", (147, 151, 150)),
    ):
        images[PREFIX + role] = Image.new("RGBA", (1, 1), (*rgb, 255))
    if n < 10:
        m = urinal()
        adjust(m, 0.992, 0.914, 0.900, 0.023, pivot_y=-0.5)
        if east:
            mirror(m)
        label = (
            "Wall-set urinal with deep basin, thick rim, flush valve and joined drain"
        )
    elif n < 12:
        m = toilet()
        if east:
            mirror(m, -0.015, 0.008)
            adjust(m, 0.866, 1.10, 0.873, dy=0.023)
        else:
            adjust(m, 1.055, 0.893, 0.893, 0.041, 0.020)
        label = "Floor-set toilet with flared pedestal, open seat, recessed bowl and dedicated cistern lid"
    else:
        m = tub()
        if east:
            mirror(m)
            adjust(m, 1.011, 1.023, 1, dy=0.063, pivot_x=0.5)
        else:
            adjust(m, 0.98, 1.001, 1, 0.052, 0, pivot_y=0.5)
        gx, gy = map(int, props["SpriteGridPos"].split(","))
        members = (14, 15) if east else (13, 12)
        cells = ((0, 0), (1, 0)) if east else ((0, 0), (0, 1))
        canvas = Image.new("RGBA", (128, 256))
        for number, (x, y) in zip(members, cells):
            v, im = source_art[f"cathaya_furniture_03_{number}"]
            x -= gx
            y -= gy
            canvas.alpha_composite(im, (v[4] + 64 * (x - y), v[5] + 32 * (x + y)))
        m = partition(m.transformed(dx=-gx, dy=-gy), {**props, "_GridCells": cells})
        values, image = (0, 0, 128, 256, 0, 0, 128, 256), canvas
        label = "Continuous two-cell porcelain bath with open curved basin, mixer handles and supported shower fitting"
    paint_observed_faces(m, name, values, image, images)
    return m, label
