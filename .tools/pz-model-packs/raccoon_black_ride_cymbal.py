"""Closed formed ride cymbal, tilted on a real adjustable boom tripod stand."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_bar_stool import metal_finish

NAMES = ("shisan_furniture_5_64", "shisan_furniture_5_72")
P = "black_ride_cymbal_"


def mat(images, k, rgb):
    k = P + k
    if k not in images:
        images[k] = Image.new("RGBA", (8, 8), rgb + (255,))
    return k


def source_center(values, image, rows):
    points = []
    for y in range(min(rows, image.height)):
        for x in range(image.width):
            r, g, b, a = image.getpixel((x, y))
            if a >= 240 and r > 70 and g > 70 and b < r * 0.92:
                points.append((x + values[4], y + values[5]))
    if not points:
        raise ValueError("Missing original bronze cymbal silhouette")
    return (min(x for x, y in points) + max(x for x, y in points)) / 2, (
        min(y for x, y in points) + max(y for x, y in points)
    ) / 2


def textures(images, art):
    if P + "bronze" in images:
        return
    v, im = art[NAMES[0]]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(im, (v[4], v[5]))
    size = 96
    r = 0.43
    theta = math.radians(9)
    phi = math.radians(5)
    co, si = math.cos(theta), math.sin(theta)
    cp, sp = math.cos(phi), math.sin(phi)
    ax = 64 * co * 2 * r / (size - 1)
    ay = 64 * (si * sp - cp) * 2 * r / (size - 1)
    bx = (32 * co + 78.383666 * si) * 2 * r / (size - 1)
    by = (32 * (si * sp + cp) - 78.383666 * co * sp) * 2 * r / (size - 1)
    cx, cy = source_center(v, im, 45)
    tex = c.transform(
        (size, size),
        Image.Transform.AFFINE,
        (
            ax,
            ay,
            cx - (ax + ay) * (size - 1) / 2,
            bx,
            by,
            cy - (bx + by) * (size - 1) / 2,
        ),
        Image.Resampling.BICUBIC,
    )
    for yy in range(size):
        for xx in range(size):
            rr = math.hypot(
                (xx / (size - 1) - 0.5) * 2 * r, (yy / (size - 1) - 0.5) * 2 * r
            )
            rgb = tex.getpixel((xx, yy))
            if rgb[3] < 240 or ((rr < 0.18 or rr > 0.37) and min(rgb[:3]) < 100):
                rgb = (161, 155, 103, 255)
            tex.putpixel((xx, yy), rgb[:3] + (255,))
    images[P + "bronze"] = tex


def box(m, x0, x1, y0, y1, z0, z1, k):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(start, len(m.faces)):
        ps, ma, _ = m.faces[i]
        m.faces[i] = (ps, ma, [(0, 1), (1, 1), (1, 0), (0, 0)])


def plate_mesh(images, metal, black):
    m = Mesh()
    bronze = P + "bronze"
    under = mat(images, "underside", (144, 137, 88))
    edge = mat(images, "rim", (162, 154, 98))
    profile = [
        (0.014, 0.073),
        (0.043, 0.072),
        (0.080, 0.034),
        (0.13, 0.014),
        (0.30, 0.003),
        (0.43, 0),
    ]
    n = 40
    rings = [
        [
            (r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in profile
    ]

    def uv(ps):
        return [(x / 0.86 + 0.5, y / 0.86 + 0.5) for x, y, z in ps]

    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            ps = [a[i], b[i], b[j], a[j]]
            m.face(ps, bronze, uv(ps))
            m.face([(x, y, z - 0.004) for x, y, z in ps[::-1]], under, uv(ps[::-1]))
    for ring, flip in ((rings[0], True), (rings[-1], False)):
        for i in range(n):
            j = (i + 1) % n
            ps = [
                ring[i],
                (ring[i][0], ring[i][1], ring[i][2] - 0.004),
                (ring[j][0], ring[j][1], ring[j][2] - 0.004),
                ring[j],
            ]
            if flip:
                ps = ps[::-1]
            m.face(ps, edge, [(0, 0), (0, 1), (1, 1), (1, 0)])
    m.frustum(0, 0, 0, 0.009, 0.009, 0.085, metal, 8)
    # Felt washer and threaded wingnut sit on the actual formed center bell.
    m.frustum(0, 0, 0.073, 0.021, 0.021, 0.012, black, 12)
    m.frustum(0, 0, 0.085, 0.010, 0.010, 0.026, metal, 10)
    m.segment((-0.025, 0, 0.103), (0.025, 0, 0.103), 0.006, metal, 6)
    m.segment((-0.025, 0, 0.103), (-0.036, 0, 0.116), 0.005, metal, 6)
    m.segment((0.025, 0, 0.103), (0.036, 0, 0.116), 0.005, metal, 6)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert source_art is not None, "Pass assigned source art"
    textures(images, source_art)
    chrome = mat(images, "chrome", (160, 167, 160))
    dark = mat(images, "dark_metal", (74, 80, 72))
    rubber = mat(images, "rubber", (25, 29, 24))
    m = Mesh()
    # Three double-braced legs leave the center and ground spaces genuinely open.
    for i in range(3):
        a = math.radians(-25 + i * 120)
        x, y = 0.38 * math.cos(a), 0.38 * math.sin(a)
        m.segment((0, 0, 0.30), (x, y, 0.045), 0.011, chrome, 6)
        m.segment((0, 0, 0.12), (x * 0.74, y * 0.74, 0.11), 0.006, chrome, 6)
        m.segment(
            (x * 0.93, y * 0.93, 0.053), (x * 1.05, y * 1.05, 0.023), 0.021, rubber, 8
        )
    m.frustum(0, 0, 0.04, 0.014, 0.014, 0.67, chrome, 12)
    m.frustum(0, 0, 0.71, 0.010, 0.010, 0.42, chrome, 10)
    for z, r in ((0.25, 0.023), (0.66, 0.022), (0.93, 0.018), (1.10, 0.024)):
        m.frustum(0, 0, z, r, r, 0.045, dark, 10)
        m.segment((r, 0, z + 0.02), (r + 0.033, 0, z + 0.02), 0.005, chrome, 6)
    # Diagonal boom projects long in S and foreshortens in E as in source art.
    dx, dy = 1 / math.sqrt(2), -1 / math.sqrt(2)
    m.segment(
        (-0.64 * dx, -0.64 * dy, 1.10), (0.28 * dx, 0.28 * dy, 1.16), 0.008, chrome, 8
    )
    m.segment(
        (-0.65 * dx, -0.65 * dy, 1.10), (-0.56 * dx, -0.56 * dy, 1.106), 0.015, dark, 8
    )
    cx, cy = 0.28 * dx, 0.28 * dy
    m.segment((cx, cy, 1.16), (cx, cy, 1.22), 0.009, chrome, 8)
    plate = plate_mesh(images, chrome, rubber)
    theta = math.radians(9)
    phi = math.radians(5)
    co, si = math.cos(theta), math.sin(theta)
    cp, sp = math.cos(phi), math.sin(phi)
    for ps, k, uv in plate.faces:
        m.face(
            [
                (
                    cx + co * x + si * (sp * y + cp * z),
                    cy + cp * y - sp * z,
                    1.22 - si * x + co * (sp * y + cp * z),
                )
                for x, y, z in ps
            ],
            k,
            uv,
        )
    m.smooth([P + "bronze", P + "underside", P + "rim"])
    metal_finish(m, images, chrome)
    floor = min(p[2] for ps, _, _ in m.faces for p in ps)
    m = m.transformed(dz=-floor)
    if props.get("Facing") == "E":
        m = m.transformed(270)
    points = [
        (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
        for ps, key, uv in m.faces
        if key == P + "bronze"
        for x, y, z in ps
    ]
    actual = (
        (min(x for x, y in points) + max(x for x, y in points)) / 2,
        (min(y for x, y in points) + max(y for x, y in points)) / 2,
    )
    target = source_center(values, image, 45 if props["Facing"] == "S" else 30)
    sx = (target[0] - actual[0]) / 64
    sy = (target[1] - actual[1]) / 32
    m = m.transformed(dx=(sx + sy) / 2, dy=(sy - sx) / 2)
    return (
        m,
        "Tilted formed bronze ride cymbal with original mark, bell, felt wingnut, adjustable boom stand and braced tripod",
    )
