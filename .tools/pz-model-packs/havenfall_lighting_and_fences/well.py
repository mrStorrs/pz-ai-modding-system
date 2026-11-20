"""Brick well, pitched tiled roof, suspended bucket and roof edge pieces."""

from math import cos, pi, radians, sin

from PIL import Image

from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from havenfall_storage01_furniture.paint import paint_observed_faces
from havenfall_windows.geometry import store
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_well_ref_"
COLORS = {
    "stone": (131, 112, 90),
    "brick": (123, 76, 55),
    "brick2": (135, 86, 61),
    "mortar": (100, 87, 73),
    "oak": (109, 91, 56),
    "wood": (81, 66, 44),
    "slate": (85, 90, 83),
    "clay": (149, 91, 62),
    "clay2": (164, 106, 72),
    "metal": (84, 86, 75),
    "rope": (139, 119, 91),
    "water": (68, 83, 78),
}


def ring(mesh, x, y, ro, ri, z0, z1, key, sides=18):
    def at(r, z):
        return [
            (x + r * cos(2 * pi * i / sides), y + r * sin(2 * pi * i / sides), z)
            for i in range(sides)
        ]

    oa, ob = at(ro, z0), at(ro, z1)
    ia, ib = at(ri, z0), at(ri, z1)
    for i in range(sides):
        j = (i + 1) % sides
        for ps in (
            [oa[i], oa[j], ob[j], ob[i]],
            [ia[j], ia[i], ib[i], ib[j]],
            [ob[i], ob[j], ib[j], ib[i]],
            [oa[j], oa[i], ia[i], ia[j]],
        ):
            mesh.face(ps, key)
    return ob


def roof_piece(mesh, ring, thickness, key):
    bottom = [(x, y, z - thickness) for x, y, z in ring]
    mesh.face(ring, key)
    mesh.face(bottom[::-1], key)
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        mesh.face([ring[j], ring[i], bottom[i], bottom[j]], key)


def main():
    m = Mesh()
    x, y = -0.035, 0.031
    ring(m, x, y, 0.684, 0.456, 0, 0.099, PREFIX + "mortar")
    ring(m, x, y, 0.647, 0.468, 0.079, 0.746, PREFIX + "brick", 20)
    ring(m, x, y, 0.707, 0.446, 0.715, 0.861, PREFIX + "stone", 20)
    m.frustum(x, y, 0.087, 0.470, 0.468, 0.014, PREFIX + "water", 20)
    for k in range(5):
        z = 0.132 + k * 0.116
        for j in range(20):
            a = 2 * pi * (j + 0.5 * (k % 2)) / 20
            r = 0.629 + 0.007 * ((j * 7 + k * 2) % 4)
            x0, y0 = x + r * cos(a), y + r * sin(a)
            stone = Mesh()
            stone.box(
                -0.085,
                0.085,
                -0.032,
                0.032,
                z - 0.046,
                z + 0.046,
                PREFIX + ("brick2" if (k + j) % 3 == 0 else "brick"),
            )
            m.add(stone.transformed(a * 180 / pi - 90, dx=x0, dy=y0))
    for j in range(18):
        a = 2 * pi * j / 18
        x0, y0 = x + 0.582 * cos(a), y + 0.582 * sin(a)
        cap = Mesh()
        cap.box(
            -0.103,
            0.103,
            -0.137,
            0.134,
            0.803,
            0.870 + 0.003 * (j % 3),
            PREFIX + "stone",
        )
        m.add(cap.transformed(a * 180 / pi - 90, dx=x0, dy=y0))

    for xx, top, front_y, front_z, back_y, back_z in (
        (-0.446, 1.946, 0.317, 1.766, -0.587, 2.025),
        (0.424, 1.815, 0.314, 2.039, -0.536, 1.714),
    ):
        m.box(xx - 0.060, xx + 0.058, -0.300, -0.181, 0.735, top, PREFIX + "oak")
        m.segment(
            (xx, -0.241, 1.321), (xx + 0.017, 0.047, 1.401), 0.040, PREFIX + "wood", 6
        )
        m.segment(
            (xx, -0.242, top - 0.235), (xx, front_y, front_z), 0.041, PREFIX + "oak", 6
        )
        m.segment(
            (xx, -0.242, top - 0.238), (xx, back_y, back_z), 0.038, PREFIX + "wood", 6
        )
    m.segment(
        (-0.465, -0.216, 1.585), (0.445, -0.216, 1.585), 0.050, PREFIX + "wood", 12
    )
    m.segment(
        (-0.469, -0.223, 1.614), (-0.469, -0.497, 1.614), 0.035, PREFIX + "metal", 8
    )
    m.segment(
        (-0.470, -0.493, 1.618), (-0.470, -0.498, 1.754), 0.030, PREFIX + "wood", 8
    )
    m.segment(
        (-0.214, -0.217, 1.588), (-0.216, -0.214, 1.084), 0.016, PREFIX + "rope", 8
    )
    m.segment(
        (-0.216, -0.214, 1.084), (-0.216, -0.214, 1.021), 0.013, PREFIX + "rope", 7
    )
    m.frustum(-0.216, -0.214, 0.780, 0.102, 0.112, 0.061, PREFIX + "wood", 12)
    ring(m, -0.216, -0.214, 0.121, 0.091, 0.816, 1.015, PREFIX + "wood", 12)
    for zz in (0.828, 0.969, 1.002):
        ring(m, -0.216, -0.214, 0.128, 0.104, zz, zz + 0.021, PREFIX + "metal", 12)
    for a, b in zip(
        (
            (-0.33, -0.213, 0.991),
            (-0.307, -0.215, 1.074),
            (-0.249, -0.213, 1.100),
            (-0.182, -0.213, 1.100),
            (-0.123, -0.213, 1.072),
        ),
        (
            (-0.307, -0.215, 1.074),
            (-0.249, -0.213, 1.100),
            (-0.182, -0.213, 1.100),
            (-0.123, -0.213, 1.072),
            (-0.101, -0.215, 0.992),
        ),
    ):
        m.segment(a, b, 0.012, PREFIX + "metal", 6)
    roof = Mesh()
    x0, x1 = -0.719, 0.701
    ridge, near, far = -0.104, 0.557, -0.654
    height, eave = 2.485, 1.911
    roof_piece(
        roof,
        [(x0, far, eave), (x1, far, eave), (x1, ridge, height), (x0, ridge, height)],
        0.056,
        PREFIX + "slate",
    )
    roof_piece(
        roof,
        [
            (x0, ridge, height - 0.005),
            (x1, ridge, height - 0.005),
            (x1, near, eave),
            (x0, near, eave),
        ],
        0.062,
        PREFIX + "clay",
    )
    for side, width in ((-1, ridge - far), (1, near - ridge)):
        for j in range(5):
            a = 0.008 + (width - 0.010) * j / 5
            b = (width - 0.010) * (j + 1) / 5 + 0.011
            f = lambda n: (ridge + side * n, height - 0.571 * n / width)
            yy, zz = f(a)
            yy1, zz1 = f(b)
            for i in range(8):
                xx = x0 + (x1 - x0) * i / 8 + 0.003
                rr = x0 + (x1 - x0) * (i + 1) / 8 - 0.005
                r = [
                    (xx, yy, zz + 0.015),
                    (rr, yy, zz + 0.018),
                    (rr, yy1, zz1 + 0.022),
                    (xx, yy1, zz1 + 0.018),
                ]
                roof_piece(
                    roof,
                    r if side == 1 else r[::-1],
                    0.022,
                    PREFIX + ("clay2" if (i + j) % 4 == 0 else "clay"),
                )
    roof.segment(
        (x0 - 0.014, ridge, height + 0.008),
        (x1 + 0.016, ridge, height + 0.008),
        0.036,
        PREFIX + "clay2",
        10,
    )
    angle = radians(44.95)
    for points, role, uv in roof.faces:
        placed = []
        for x, y, z in points:
            x, y = x * 1.328, y * 1.154
            placed.append(
                (
                    x * cos(angle) - y * sin(angle) + 0.1044,
                    x * sin(angle) + y * cos(angle) + 0.180,
                    2 + (z - 2) * 0.622 - 0.2448,
                )
            )
        m.face(placed, role, uv)
    return m


def wing(name, number, values, image, images):
    m = Mesh()
    # The two standalone source tiles contain the overhanging roof fragments.
    facing = "E" if number == 16 else "S"
    role = store(images, "well_wing_finish", finish(image, facing))
    edge = PREFIX + ("slate" if number == 16 else "clay")
    add_panel(
        m,
        _components(image),
        name,
        values,
        facing,
        0.025,
        -0.071,
        role,
        edge,
        image.size,
    )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("HavenFall-fences-01_"):
        return None
    number = int(name.rsplit("_", 1)[1])
    if number not in (16, 17, 18):
        return None
    for key, rgb in COLORS.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    if number != 17:
        return (
            wing(name, number, values, image, images),
            "Finite clay roof overhang tile with original angled trim and exposed timber end",
        )
    m = main()
    paint_observed_faces(m, name, values, image, images)
    return (
        m,
        "Circular hollow masonry well with water, a hanging bucket, and a timber-framed shelter with individual overlapping roof tiles",
    )
