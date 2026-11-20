"""Build the source-observed Constown roof-mounted TV antenna."""

import math
import statistics
from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAME = "pineville_roofs_02_6"


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(v):
    n = math.sqrt(_dot(v, v))
    if n < 1e-10:
        raise ValueError("zero-length antenna part")
    return tuple(x / n for x in v)


def _emit(mesh, points, expected, material):
    points = list(points)
    normal = _unit(
        _cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
    )
    if _dot(normal, expected) < 0:
        points.reverse()
    normal = _unit(
        _cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
    )
    mesh.face(points, material, [(0.5, 0.5)] * len(points), [normal] * len(points))


def _box(mesh, center, size, material):
    cx, cy, cz = center
    w, d, h = size
    x0, x1 = cx - w / 2, cx + w / 2
    y0, y1 = cy - d / 2, cy + d / 2
    z0, z1 = cz - h / 2, cz + h / 2
    v = [
        (x0, y0, z0),
        (x1, y0, z0),
        (x1, y1, z0),
        (x0, y1, z0),
        (x0, y0, z1),
        (x1, y0, z1),
        (x1, y1, z1),
        (x0, y1, z1),
    ]
    for ids, n in [
        ((3, 2, 1, 0), (0, 0, -1)),
        ((4, 5, 6, 7), (0, 0, 1)),
        ((0, 1, 5, 4), (0, -1, 0)),
        ((1, 2, 6, 5), (1, 0, 0)),
        ((2, 3, 7, 6), (0, 1, 0)),
        ((3, 0, 4, 7), (-1, 0, 0)),
    ]:
        _emit(mesh, [v[i] for i in ids], n, material)


def _rod(mesh, a, b, radius, material, sides=10, inner_radius=0.0):
    sides = min(sides, 6 if radius < 0.016 else 10)
    axis = _unit(tuple(b[i] - a[i] for i in range(3)))
    ref = (0, 0, 1) if abs(axis[2]) < 0.93 else (1, 0, 0)
    u = _unit(_cross(axis, ref))
    v = _cross(axis, u)

    def ring(c, r):
        return [
            tuple(
                c[k]
                + r
                * (
                    u[k] * math.cos(i * math.tau / sides)
                    + v[k] * math.sin(i * math.tau / sides)
                )
                for k in range(3)
            )
            for i in range(sides)
        ]

    low, high = ring(a, radius), ring(b, radius)
    for i in range(sides):
        j = (i + 1) % sides
        p = [low[i], low[j], high[j], high[i]]
        c = tuple(sum(q[k] for q in p) / 4 for k in range(3))
        _emit(mesh, p, tuple(c[k] - (a[k] + b[k]) / 2 for k in range(3)), material)
    if inner_radius:
        il, ih = ring(a, inner_radius), ring(b, inner_radius)
        for i in range(sides):
            j = (i + 1) % sides
            mid = (i + 0.5) * math.tau / sides
            inward = tuple(
                -u[k] * math.cos(mid) - v[k] * math.sin(mid) for k in range(3)
            )
            _emit(mesh, [il[j], il[i], ih[i], ih[j]], inward, material)
            _emit(
                mesh, [low[i], low[j], il[j], il[i]], tuple(-x for x in axis), material
            )
            _emit(mesh, [high[j], high[i], ih[i], ih[j]], axis, material)
    else:
        _emit(mesh, list(reversed(low)), tuple(-x for x in axis), material)
        _emit(mesh, high, axis, material)


def _sphere(mesh, center, radius, material, segments=8, rings=4):
    cx, cy, cz = center
    rows = []
    for j in range(1, rings):
        p = math.pi * j / rings
        rows.append(
            [
                (
                    cx + radius * math.sin(p) * math.cos(i * math.tau / segments),
                    cy + radius * math.sin(p) * math.sin(i * math.tau / segments),
                    cz + radius * math.cos(p),
                )
                for i in range(segments)
            ]
        )
    north, south = (cx, cy, cz + radius), (cx, cy, cz - radius)
    for i in range(segments):
        k = (i + 1) % segments
        _emit(
            mesh,
            [north, rows[0][i], rows[0][k]],
            (
                math.cos((i + 0.5) * math.tau / segments),
                math.sin((i + 0.5) * math.tau / segments),
                1,
            ),
            material,
        )
        _emit(
            mesh,
            [south, rows[-1][k], rows[-1][i]],
            (
                math.cos((i + 0.5) * math.tau / segments),
                math.sin((i + 0.5) * math.tau / segments),
                -1,
            ),
            material,
        )
    for j in range(len(rows) - 1):
        for i in range(segments):
            k = (i + 1) % segments
            p = [rows[j][i], rows[j][k], rows[j + 1][k], rows[j + 1][i]]
            _emit(
                mesh,
                p,
                tuple(sum(q[t] for q in p) / 4 - (cx, cy, cz)[t] for t in range(3)),
                material,
            )


def _source_colors(image):
    pixels = [(r, g, b) for r, g, b, a in image.convert("RGBA").getdata() if a >= 180]
    lum = lambda c: sum(c) / 3
    return {
        "metal": tuple(
            round(statistics.median(c[i] for c in pixels)) for i in range(3)
        ),
        "shadow": tuple(
            round(statistics.median(c[i] for c in pixels if lum(c) <= 95))
            for i in range(3)
        ),
        "bright": tuple(
            round(statistics.median(c[i] for c in pixels if lum(c) >= 145))
            for i in range(3)
        ),
    }


def _material(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("unexpected source canvas scale")
    colors = _source_colors(image)
    metal = _material(images, "constown_tv_antenna_metal", colors["metal"])
    dark = _material(images, "constown_tv_antenna_shadow", colors["shadow"])
    bright = _material(images, "constown_tv_antenna_bright", colors["bright"])
    mesh = Mesh()

    mast_x, mast_y = 0.04, -0.04
    array_x, array_y, array_z = 0.07, -0.07, 1.15

    # The mast reaches the roof plane; this object has no surface-height offset.
    _rod(mesh, (mast_x, mast_y, 0), (mast_x, mast_y, 1.185), 0.018, metal, 14)
    _rod(
        mesh,
        (mast_x, mast_y, 0.10),
        (mast_x, mast_y, 0.32),
        0.034,
        metal,
        14,
        inner_radius=0.014,
    )
    _rod(
        mesh,
        (mast_x, mast_y, 1.07),
        (mast_x, mast_y, 1.215),
        0.030,
        metal,
        14,
        inner_radius=0.014,
    )

    # Three roof feet and their braces make a stable triangular mast mount.
    feet = [
        (0.0625 + 0.0419 + 0.65 * (x - 0.0419), -0.0625 + 0.0518 + 0.65 * (y - 0.0518))
        for x, y in [(-0.0962, 0.1036), (0.1258, -0.0666), (0.0962, 0.1184)]
    ]
    for i, (x, y) in enumerate(feet):
        _box(mesh, (x, y, 0.0175), (0.105, 0.065, 0.035), metal)
        _box(mesh, (x, y, 0.036), (0.060, 0.035, 0.012), dark)
        upper = (mast_x, mast_y, 0.335)
        foot = (x, y, 0.048)
        _rod(mesh, upper, foot, 0.010, metal, 10)
        _box(mesh, (x, y, 0.050), (0.052, 0.042, 0.022), metal)
    for i in range(3):
        a, b = feet[i], feet[(i + 1) % 3]
        _rod(mesh, (a[0], a[1], 0.038), (b[0], b[1], 0.038), 0.0075, metal, 8)
    for z in (0.20, 0.29):
        _rod(
            mesh,
            (mast_x, mast_y, z - 0.016),
            (mast_x, mast_y, z + 0.016),
            0.039,
            metal,
            12,
            inner_radius=0.022,
        )

    # A single dark feed lead follows the mast in the source's visible loose bends.
    cable = [
        (mast_x + 0.018, mast_y - 0.006, 1.145),
        (mast_x + 0.020, mast_y - 0.012, 0.86),
        (mast_x - 0.012, mast_y - 0.014, 0.76),
        (mast_x - 0.016, mast_y - 0.012, 0.64),
        (mast_x + 0.019, mast_y - 0.009, 0.53),
        (mast_x + 0.020, mast_y - 0.008, 0.42),
        (mast_x - 0.014, mast_y - 0.006, 0.31),
        (mast_x - 0.014, mast_y - 0.004, 0.20),
        (mast_x + 0.014, mast_y, 0.13),
    ]
    for a, b in zip(cable, cable[1:]):
        _rod(mesh, a, b, 0.0065, dark, 8)
    for p in cable[1:-1]:
        _sphere(mesh, p, 0.007, dark, 6, 2)
    for z in (0.68, 0.40, 0.21):
        _rod(
            mesh,
            (mast_x - 0.026, mast_y - 0.004, z),
            (mast_x + 0.027, mast_y - 0.004, z),
            0.0045,
            metal,
            8,
        )

    # The source has one crossed pair with shorter directors arranged on one side of each boom.
    x_boom_y = array_y
    y_boom_x = array_x
    _rod(
        mesh,
        (array_x - 0.5945, array_y, array_z),
        (array_x + 0.5945, array_y, array_z),
        0.014,
        metal,
        10,
    )
    _rod(
        mesh,
        (array_x, array_y - 0.493, array_z + 0.014),
        (array_x, array_y + 0.493, array_z + 0.014),
        0.014,
        metal,
        10,
    )
    _rod(
        mesh,
        (array_x, array_y + 0.0508, array_z - 0.008),
        (array_x, array_y + 0.5583, array_z - 0.008),
        0.012,
        metal,
        10,
    )
    _rod(
        mesh,
        (array_x + 0.0508, array_y, array_z + 0.020),
        (array_x + 0.5583, array_y, array_z + 0.020),
        0.012,
        metal,
        10,
    )
    _box(mesh, (array_x, array_y, array_z + 0.010), (0.113, 0.113, 0.073), bright)
    for yoff, half in [(0.1523, 0.522), (0.3118, 0.4205), (0.4713, 0.319)]:
        y = array_y + yoff
        z = array_z - 0.008
        _rod(mesh, (array_x - half, y, z), (array_x + half, y, z), 0.0115, metal, 10)
    for xoff, half in [(0.1523, 0.4205), (0.3118, 0.348), (0.4713, 0.2755)]:
        x = y_boom_x + xoff
        z = array_z + 0.020
        _rod(mesh, (x, array_y - half, z), (x, array_y + half, z), 0.0115, metal, 10)
    for yoff in (-0.22, -0.345):
        y = array_y + yoff
        z = array_z - 0.004
        _rod(mesh, (array_x - 0.30, y, z), (array_x + 0.41, y, z), 0.0115, metal, 10)
    x = array_x - 0.426
    _rod(
        mesh,
        (x, array_y - 0.10, array_z + 0.020),
        (x, array_y + 0.344, array_z + 0.020),
        0.0115,
        metal,
        10,
    )
    # Short insulated feed loops and clamps join both arrays to the mast head.
    for z in (1.115, 1.160, 1.200):
        _rod(
            mesh,
            (mast_x - 0.030, mast_y, z),
            (mast_x + 0.030, mast_y, z),
            0.007,
            bright,
            8,
        )
    for p in (
        (array_x, x_boom_y + 0.348, array_z - 0.008),
        (y_boom_x + 0.348, array_y, array_z + 0.020),
    ):
        _rod(mesh, (mast_x, mast_y, 1.02), p, 0.0085, metal, 8)
    mesh = mesh.transformed(dx=0.17944, dy=0.16381)
    return (
        mesh,
        "Exterior roof TV aerial: round center mast on a three-foot roof tripod, crossed finite-element antenna arrays, central clamps, and a supported dark coax lead",
    )
