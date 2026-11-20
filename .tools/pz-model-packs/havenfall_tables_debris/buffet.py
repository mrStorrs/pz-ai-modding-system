"""Finite eight-cell banquet table with gathered cloth and source-placed dishes."""

import math

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "HavenFall"
NAMES = {f"HavenFall-tables-01_{i}" for i in (64, 65, 66, 67, 72, 73, 74, 75)}
CELLS = tuple((x, y) for x in (0, 1) for y in range(4))
K = 78.383666
TOP = 0.906
LEFT, RIGHT = 0.035, 1.059
NEAR, FAR = -0.119, 3.405
WHITE = "havenfall_banquet_linen"
WOOD = "havenfall_banquet_wood"
CREAM = "havenfall_banquet_porcelain"
GOLD = "havenfall_banquet_gold"
GREEN = "havenfall_banquet_green"
AMBER = "havenfall_banquet_amber"
RED = "havenfall_banquet_red"
BREAD = "havenfall_banquet_bread"
CORD = "havenfall_banquet_cord"
PALETTE = {
    WHITE: (231, 229, 212),
    WOOD: (102, 77, 47),
    CREAM: (217, 215, 188),
    GOLD: (182, 130, 68),
    GREEN: (77, 105, 45),
    AMBER: (204, 113, 37),
    RED: (161, 57, 31),
    BREAD: (178, 129, 75),
    CORD: (152, 130, 88),
}


def screen_point(u, v, at=TOP):
    d = (u - 208 - 64) / 64
    s = (v - 16 - 224 + K * at) / 32
    return ((s + d) / 2, (s - d) / 2)


def deck_point(u, v):
    x, y = screen_point(u, v)
    trim = max(LEFT + 0.044, min(RIGHT - 0.044, x)) - x
    return x + trim, max(NEAR + 0.039, min(FAR - 0.052, y + trim))


def cloth(mesh):
    corners = ((LEFT, NEAR), (RIGHT, NEAR), (RIGHT, FAR), (LEFT, FAR))
    sampling = []
    for n, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        length = math.dist(a, b)
        count = 10 if length < 1.2 else 36
        vx, vy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        for i in range(count):
            t = i / count
            sampling.append(
                (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, vy, -vx, t, n)
            )
    levels = []
    for z, flavor in ((TOP + 0.004, 0), (0.674, 0.43), (0.348, 0.77), (0.030, 1)):
        boundary = []
        for x, y, nx, ny, t, n in sampling:
            taper = math.sin(math.pi * t) ** 0.26 if 0 < t < 1 else 0
            fold = (
                0.061 + 0.056 * math.cos(math.pi * 2 * t * (6 if n % 2 else 3))
            ) * taper
            margin = 0.020 + flavor * fold
            dz = (
                (0.041 * math.cos(math.pi * 2 * t * (6 if n % 2 else 3)) + 0.042)
                * flavor
                * taper
            )
            boundary.append((x + nx * margin, y + ny * margin, z + dz))
        levels.append(boundary)
    center = ((LEFT + RIGHT) / 2, (NEAR + FAR) / 2)
    lining = [
        [
            (x + (center[0] - x) * 0.010, y + (center[1] - y) * 0.010, z)
            for x, y, z in row
        ]
        for row in levels
    ]
    n = len(sampling)
    for ext, inside in zip(zip(levels[1:], levels), zip(lining, lining[1:])):
        a, b = ext
        c, d = inside
        for i in range(n):
            j = (i + 1) % n
            mesh.face([a[i], a[j], b[j]], WHITE)
            mesh.face([a[i], b[j], b[i]], WHITE)
            mesh.face([c[i], c[j], d[j]], WHITE)
            mesh.face([c[i], d[j], d[i]], WHITE)
    for i in range(n):
        j = (i + 1) % n
        mesh.face([levels[-1][j], levels[-1][i], lining[-1][i], lining[-1][j]], WHITE)
        mesh.face([levels[0][i], levels[0][j], lining[0][j], lining[0][i]], WHITE)


def food_platter(mesh, u, v, radius, tint, kind):
    x, y = deck_point(u, v)
    mesh.frustum(x, y, TOP - 0.004, radius * 0.83, radius, 0.020, CREAM, 14)
    if kind == "cake":
        mesh.frustum(x, y, TOP + 0.013, radius * 0.74, radius * 0.68, 0.105, tint, 14)
        mesh.frustum(x, y, TOP + 0.108, radius * 0.70, radius * 0.65, 0.020, CREAM, 14)
        for i in range(8):
            angle = i * math.tau / 8
            mesh.ellipsoid(
                x + math.cos(angle) * radius * 0.50,
                y + math.sin(angle) * radius * 0.50,
                TOP + 0.127,
                0.020,
                0.020,
                0.017,
                tint,
                6,
                3,
            )
        return
    for i in range(10):
        angle = i * 2.399963
        width = math.sqrt((i + 0.45) / 10) * radius * 0.67
        size = radius * (0.13 + 0.025 * (i % 4))
        mesh.ellipsoid(
            x + width * math.cos(angle),
            y + width * math.sin(angle),
            TOP + 0.024,
            size,
            size * 0.75,
            0.017,
            tint if i % 3 else BREAD,
            6,
            3,
        )


def serving_dish(mesh, u, v, radius, layers):
    x, y = deck_point(u, v)
    mesh.frustum(x, y, TOP - 0.005, radius * 0.78, radius * 0.94, 0.020, CREAM, 14)
    for i in range(layers):
        z = TOP + 0.012 + i * 0.012
        mesh.frustum(x, y, z, radius * 0.91, radius, 0.014, CREAM, 14)


def candle(mesh, u, v, height):
    x, y = deck_point(u, v)
    mesh.frustum(x, y, TOP - 0.004, 0.063, 0.047, 0.037, CREAM, 12)
    mesh.frustum(x, y, TOP + 0.029, 0.035, 0.024, height * 0.61, CREAM, 10)
    z = TOP + 0.026 + height * 0.61
    mesh.frustum(x, y, z, 0.025, 0.038, 0.027, GOLD, 10)
    mesh.frustum(x, y, z + 0.021, 0.013, 0.012, height * 0.37, CREAM, 8)
    mesh.ellipsoid(x, y, z + 0.020 + height * 0.37, 0.010, 0.010, 0.02, GOLD, 8, 3)


def flowers(mesh, u, v):
    x, y = deck_point(u, v)
    mesh.frustum(x, y, TOP - 0.005, 0.065, 0.087, 0.135, CREAM, 12)
    for i in range(10):
        angle = i * 2.399963
        drift = 0.064 + 0.012 * (i % 4)
        top = (
            x + math.cos(angle) * drift,
            y + math.sin(angle) * drift,
            TOP + 0.224 + 0.026 * (i % 4),
        )
        mesh.segment(
            (x + math.cos(angle) * 0.021, y + math.sin(angle) * 0.021, TOP + 0.089),
            top,
            0.007,
            GREEN,
            sides=5,
        )
        mesh.ellipsoid(
            top[0],
            top[1],
            top[2],
            0.027,
            0.026,
            0.024,
            GOLD if i % 3 == 0 else CREAM,
            7,
            3,
        )
        mesh.ellipsoid(
            top[0] * 0.65 + x * 0.35,
            top[1] * 0.65 + y * 0.35,
            top[2] - 0.041,
            0.032,
            0.023,
            0.018,
            GREEN,
            6,
            3,
        )


def flag(mesh, a, b, width):
    ends = tuple(
        tuple(p + (q - p) * fraction for p, q in zip(a, b))
        for fraction in (0.045, 0.955)
    )
    a, b = ends
    middle = tuple((p + q) / 2 for p, q in zip(a, b))
    points = [a, b, (middle[0], middle[1], middle[2] - width)]
    sheet = [(x - 0.008, y, z) for x, y, z in points]
    mesh.face(points, CREAM)
    mesh.face(list(reversed(sheet)), CREAM)
    for i in range(3):
        j = (i + 1) % 3
        mesh.face([points[i], sheet[i], sheet[j], points[j]], CREAM)


def garland(mesh):
    ends = []
    for u, v, height in ((109, 237, 0.585), (219, 177, 0.450)):
        original = screen_point(u, v)
        x, y = deck_point(u, v)
        rise = 32 * (x + y - sum(original)) / K
        ends.append((x, y, TOP + height + rise))
    ends = tuple(ends)
    for a, b, z in ends:
        mesh.frustum(a, b, TOP - 0.005, 0.019, 0.015, z - TOP + 0.021, CREAM, 8)
    for level in (0, 0.162):
        path = []
        for i in range(17):
            t = i / 16
            a, b = ends
            p = tuple(x + (y - x) * t for x, y in zip(a, b))
            path.append((p[0], p[1], p[2] - 0.097 * 4 * t * (1 - t) - level))
        for a, b in zip(path, path[1:]):
            mesh.segment(a, b, 0.008, CORD, sides=6)
        for i in range(1, 15, 2):
            a, b = path[i], path[i + 2]
            flag(mesh, a, b, 0.156)


def build():
    mesh = Mesh()
    mesh.box(
        LEFT - 0.017,
        RIGHT + 0.017,
        NEAR - 0.017,
        FAR + 0.017,
        TOP - 0.050,
        TOP + 0.007,
        WHITE,
    )
    for x in (LEFT + 0.076, RIGHT - 0.073):
        for y in (0.06, 1.14, 2.24, 3.22):
            mesh.box(x - 0.033, x + 0.033, y - 0.036, y + 0.036, 0, TOP - 0.028, WOOD)
    cloth(mesh)
    for u, v, r, t, k in (
        (148, 280, 0.135, BREAD, "food"),
        (161, 237, 0.15, AMBER, "food"),
        (181, 268, 0.125, RED, "food"),
        (215, 239, 0.165, AMBER, "food"),
        (234, 227, 0.118, GREEN, "food"),
        (254, 193, 0.132, AMBER, "cake"),
        (271, 222, 0.109, GOLD, "food"),
        (307, 203, 0.106, RED, "food"),
        (331, 198, 0.139, BREAD, "food"),
        (292, 188, 0.108, AMBER, "cake"),
    ):
        food_platter(mesh, u, v, r, t, k)
    for u, v, r, c in (
        (117, 275, 0.143, 7),
        (316, 182, 0.144, 7),
        (196, 243, 0.096, 3),
        (243, 211, 0.078, 2),
    ):
        serving_dish(mesh, u, v, r, c)
    for u, v, h in (
        (83, 278, 0.545),
        (94, 261, 0.533),
        (236, 184, 0.465),
        (290, 184, 0.371),
    ):
        candle(mesh, u, v, h)
    for u, v in ((122, 255), (324, 200), (216, 193)):
        flowers(mesh, u, v)
    garland(mesh)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh = partition(build().transformed(dx=-gx, dy=-gy), dict(props, _GridCells=CELLS))
    for material, rgb in PALETTE.items():
        images[material] = Image.new("RGBA", (1, 1), (*rgb, 255))
    paint_observed_faces(mesh, name, values, image, images)
    return (
        mesh,
        "Eight-cell buffet with a gathered finite cloth, original lace, and supported festive serving pieces",
    )
