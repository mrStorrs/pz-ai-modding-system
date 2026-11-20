"""HavenFall rubbish containers, individual discarded objects and rock piles."""

from math import cos, pi, sin

from PIL import Image

from havenfall_fanzong_wall_art import _components
from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

OWNER = "HavenFall"
SHEET = "HavenFall-trash-01_"
PREFIX = "havenfall_ref_trash_"
K = 78.383666
COLORS = {
    "dark": (42, 47, 47),
    "metal": (68, 75, 77),
    "aluminium": (155, 160, 155),
    "green": (68, 84, 65),
    "green_edge": (96, 111, 86),
    "tire": (39, 42, 38),
    "stone": (108, 103, 93),
    "stone_light": (138, 131, 119),
    "stone_dark": (81, 79, 72),
    "wood": (118, 102, 82),
    "rod": (115, 113, 101),
    "paper": (204, 179, 117),
    "wine": (106, 64, 39),
    "amber": (156, 102, 47),
    "red": (151, 76, 44),
    "blue": (66, 98, 151),
    "olive": (79, 108, 67),
    "clear": (196, 193, 168),
    "lime": (117, 164, 66),
    "yellow": (204, 134, 46),
    "orchid": (157, 79, 117),
    "leaf": (91, 123, 70),
    "bright": (196, 125, 58),
}


def bar(m, a, b, r, k, s=8):
    m.segment(a, b, r, PREFIX + k, s)


def box(m, a, b, c, d, e, f, k):
    m.box(a, b, c, d, e, f, PREFIX + k)


def revolve(m, x, y, profiles, role, sides=14):
    rings = [
        [
            (x + r * cos(i * 2 * pi / sides), y + r * sin(i * 2 * pi / sides), z)
            for i in range(sides)
        ]
        for z, r in profiles
    ]
    m.face(rings[0][::-1], PREFIX + role)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], PREFIX + role)
    m.face(rings[-1], PREFIX + role)


def bevel_container(m, levels, key):
    rings = []
    for z, w, l, cx, cy in levels:
        r = min(0.047, w * 0.24, l * 0.24)
        ring = (
            (-w + r, -l),
            (w - r, -l),
            (w, -l + r),
            (w, l - r),
            (w - r, l),
            (-w + r, l),
            (-w, l - r),
            (-w, -l + r),
        )
        rings.append([(cx + x, cy + y, z) for x, y in ring])
    m.face(rings[0][::-1], PREFIX + key)
    for a, b in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m.face([a[i], a[j], b[j], b[i]], PREFIX + key)
    m.face(rings[-1], PREFIX + key)


def ash_stand():
    m = Mesh()
    bevel_container(
        m,
        (
            (0, 0.086, 0.098, 0, 0),
            (0.038, 0.107, 0.111, 0, 0),
            (0.101, 0.094, 0.101, 0, 0),
        ),
        "dark",
    )
    box(m, -0.088, 0.088, -0.097, 0.088, 0.072, 0.895, "dark")
    box(m, -0.096, -0.061, 0.078, 0.108, 0.086, 1.086, "metal")
    box(m, 0.061, 0.096, 0.078, 0.110, 0.084, 1.089, "metal")
    box(m, -0.087, 0.085, 0.080, 0.105, 0.095, 0.821, "dark")
    box(m, -0.091, 0.088, 0.083, 0.107, 0.968, 1.087, "dark")
    box(m, -0.092, 0.089, -0.096, -0.048, 0.857, 1.103, "dark")
    box(m, -0.098, 0.098, -0.110, 0.106, 1.024, 1.146, "metal")
    box(m, -0.080, 0.080, 0.020, 0.088, 0.821, 0.856, "aluminium")
    bar(m, (-0.061, 0.084, 0.930), (0.058, 0.101, 0.867), 0.013, "aluminium", 6)
    bar(m, (-0.053, 0.101, 0.853), (0.051, 0.101, 0.853), 0.010, "aluminium", 6)
    return m


def floral_bin():
    m = Mesh()
    body = (
        (0.061, 0.245, 0.253, 0, 0.008),
        (0.107, 0.259, 0.261, 0, 0.005),
        (0.876, 0.305, 0.326, 0, -0.006),
        (0.936, 0.314, 0.336, 0, -0.005),
        (0.960, 0.316, 0.338, 0, -0.005),
    )
    bevel_container(m, body, "green")
    bevel_container(
        m,
        (
            (0.918, 0.318, 0.344, 0, -0.010),
            (0.944, 0.329, 0.353, 0, -0.010),
            (1.012, 0.331, 0.352, 0, -0.010),
            (1.069, 0.319, 0.333, 0, -0.006),
            (1.086, 0.287, 0.302, 0, -0.003),
        ),
        "green_edge",
    )
    bevel_container(
        m, ((1.078, 0.282, 0.294, 0, -0.001), (1.105, 0.260, 0.269, 0, 0)), "green"
    )
    for x in (-0.222, 0.220):
        box(m, x - 0.031, x + 0.032, 0.162, 0.211, 0, 0.121, "green")
        box(m, x - 0.052, x + 0.051, -0.291, -0.215, 0.037, 0.179, "dark")
        bar(
            m, (x - 0.042, -0.262, 0.105), (x + 0.058, -0.262, 0.105), 0.104, "tire", 14
        )
        bar(
            m, (x + 0.053, -0.262, 0.105), (x + 0.064, -0.262, 0.105), 0.029, "metal", 9
        )
    bar(m, (-0.319, -0.250, 0.104), (0.323, -0.250, 0.104), 0.024, "dark", 8)
    for x in (-0.226, 0.221):
        box(m, x - 0.034, x + 0.030, -0.381, -0.308, 1.025, 1.150, "green")
    bar(m, (-0.263, -0.386, 1.144), (0.265, -0.386, 1.144), 0.025, "green_edge", 8)
    for x in (-0.049, 0.052):
        box(m, x - 0.017, x + 0.015, 0.109, 0.150, 1.091, 1.147, "dark")
    bar(m, (-0.062, 0.132, 1.148), (0.062, 0.132, 1.148), 0.014, "green_edge", 8)
    return m


def rock(m, x, y, rx, ry, height, phase, k, tilt=0):
    sides = 7

    def sample(i, ring):
        a = phase + 2 * pi * i / sides
        ripple = 1 + 0.12 * sin(i * 2.15 + phase) + 0.08 * cos(i * 1.72 - ring)
        spots = (0.85, 0.99, 0.65, 0.41)
        width = spots[ring]
        shear = (0, 0.03, 0.20, 0.47)[ring] * tilt
        z = height * (0, 0.18, 0.65, 0.96)[ring] + (
            height * 0.09 * cos(a * 1.1 + phase) if ring >= 2 else 0
        )
        return (
            x + rx * (cos(a) * ripple * width + shear),
            y + ry * sin(a) * ripple * width,
            z,
        )

    rings = [[sample(i, q) for i in range(sides)] for q in range(4)]
    m.face(rings[0][::-1], PREFIX + k)
    for q, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j]], PREFIX + k)
            m.face([a[i], b[j], b[i]], PREFIX + k)
    top = (x + 0.47 * tilt * rx, y, height * 0.989)
    for i in range(sides):
        j = (i + 1) % sides
        m.face([rings[-1][i], rings[-1][j], top], PREFIX + k)


# X, Y, half-width, half-depth and height measured for each pile's dominant stones.
CLUSTERS = {
    24: (
        (-0.18, -0.07, 0.32, 0.25, 0.63),
        (0.15, -0.15, 0.33, 0.28, 0.57),
        (0.18, 0.13, 0.28, 0.25, 0.34),
        (-0.24, 0.19, 0.25, 0.22, 0.35),
        (0.36, 0.14, 0.18, 0.21, 0.28),
    ),
    25: (
        (-0.29, -0.06, 0.31, 0.29, 0.75),
        (0.17, -0.19, 0.31, 0.25, 0.46),
        (0.10, 0.13, 0.34, 0.27, 0.38),
        (0.33, 0.30, 0.23, 0.23, 0.25),
    ),
    26: (
        (0.10, -0.12, 0.30, 0.28, 0.58),
        (0.27, 0.04, 0.22, 0.29, 0.63),
        (-0.14, 0.07, 0.24, 0.26, 0.47),
        (0.07, 0.34, 0.19, 0.19, 0.25),
    ),
    27: (
        (0.04, -0.18, 0.32, 0.28, 0.54),
        (-0.26, -0.05, 0.27, 0.31, 0.33),
        (0.29, 0.08, 0.24, 0.19, 0.24),
    ),
    28: (
        (-0.08, -0.12, 0.32, 0.29, 0.77),
        (0.19, -0.20, 0.22, 0.24, 0.48),
        (-0.26, 0.12, 0.25, 0.22, 0.35),
        (0.22, 0.15, 0.25, 0.24, 0.31),
    ),
    29: (
        (0.26, -0.14, 0.35, 0.32, 0.67),
        (-0.07, -0.08, 0.31, 0.24, 0.46),
        (-0.18, 0.20, 0.30, 0.26, 0.33),
        (0.16, 0.30, 0.26, 0.20, 0.21),
    ),
    30: (
        (0.06, -0.22, 0.35, 0.27, 0.89),
        (-0.27, -0.03, 0.27, 0.19, 0.62),
        (0.35, 0.06, 0.26, 0.22, 0.58),
        (0.13, 0.26, 0.33, 0.26, 0.45),
        (-0.15, 0.29, 0.26, 0.19, 0.28),
    ),
    31: (
        (0.09, -0.10, 0.40, 0.34, 1.23),
        (-0.31, 0.18, 0.24, 0.18, 0.28),
        (0.27, 0.23, 0.26, 0.22, 0.33),
        (-0.43, -0.09, 0.22, 0.16, 0.33),
    ),
    32: (
        (0.11, -0.16, 0.26, 0.26, 0.88),
        (-0.27, 0.04, 0.28, 0.22, 0.48),
        (0.31, 0.17, 0.22, 0.28, 0.41),
        (0.17, 0.37, 0.09, 0.08, 0.12),
    ),
    33: (
        (-0.13, -0.11, 0.31, 0.25, 0.78),
        (0.29, -0.10, 0.25, 0.24, 0.56),
        (-0.10, 0.22, 0.27, 0.20, 0.39),
        (0.40, 0.20, 0.17, 0.18, 0.26),
    ),
    34: (
        (0.13, -0.14, 0.23, 0.23, 0.74),
        (0.33, 0.14, 0.21, 0.19, 0.36),
        (-0.20, 0.12, 0.30, 0.21, 0.28),
        (-0.35, -0.06, 0.19, 0.16, 0.21),
    ),
    35: (
        (-0.28, -0.16, 0.33, 0.27, 0.59),
        (0.02, 0.02, 0.28, 0.24, 0.37),
        (0.32, 0.09, 0.28, 0.22, 0.38),
        (-0.14, 0.31, 0.22, 0.18, 0.21),
    ),
    36: (
        (0.17, -0.04, 0.32, 0.28, 0.47),
        (-0.21, 0.02, 0.22, 0.22, 0.34),
        (0.35, 0.25, 0.19, 0.18, 0.20),
    ),
    37: (
        (0.09, -0.04, 0.34, 0.25, 0.37),
        (0.36, 0.05, 0.22, 0.27, 0.24),
        (-0.20, 0.16, 0.21, 0.23, 0.22),
        (-0.39, -0.12, 0.10, 0.10, 0.10),
    ),
    38: (
        (0.16, 0.10, 0.29, 0.22, 0.31),
        (-0.14, -0.10, 0.29, 0.24, 0.23),
        (0.35, 0.15, 0.24, 0.20, 0.19),
        (-0.29, -0.22, 0.23, 0.15, 0.22),
    ),
    39: (
        (0.05, -0.19, 0.34, 0.25, 0.54),
        (0.27, 0.10, 0.25, 0.23, 0.40),
        (-0.23, 0.08, 0.29, 0.29, 0.43),
        (0.07, 0.31, 0.23, 0.19, 0.34),
    ),
}


def rubble(n):
    m = Mesh()
    roles = ["stone", "stone_dark", "stone_light"]
    for j, row in enumerate(CLUSTERS[n]):
        tilt = 0.32 * sin(j * 2.21 + n)
        if n == 31 and j == 0:
            tilt = -1.15
        rock(m, *row, n * 0.71 + j * 2.14, roles[(j + n) % 3], tilt)
    count = 27 if n <= 30 else 13 if n != 31 else 6
    spread = 0.52 if n <= 30 else 0.57
    for i in range(count):
        a = i * 2.399963
        r = spread * (0.31 + 0.66 * ((i * 19 + n * 3) % 21) / 20)
        x, y = r * cos(a), r * sin(a) * 0.91
        sine = 0.5 + 0.5 * sin(i * 2.91 + n)
        s = 0.042 + 0.080 * sine
        rock(
            m,
            x,
            y,
            s,
            s * 0.89,
            0.054 + s * 0.98,
            n + i * 1.21,
            roles[i % 3],
            0.21 * sin(i),
        )
    if n in (24, 25, 27, 30):
        for x, y, z, u, v, w, width in (
            (-0.35, 0.01, 0.16, 0.21, 0.19, 0.54, 0.04),
            (0.36, -0.16, 0.21, -0.13, 0.27, 0.45, 0.042),
            (-0.18, -0.24, 0.36, 0.05, 0.25, 0.24, 0.033),
            (-0.05, -0.23, 0.16, 0.26, 0.14, 0.59, 0.028),
        ):
            bar(m, (x, y, z), (u, v, w), width, "wood" if n % 2 else "rod", 5)
    return m


def bottle(m, x, y, z, h, r, kind, square=False):
    levels = (
        (z, r * 0.90),
        (z + 0.016, r),
        (z + h * 0.61, r),
        (z + h * 0.73, r * 0.80),
        (z + h * 0.79, r * 0.44),
        (z + h * 0.95, r * 0.36),
        (z + h * 0.98, r * 0.34),
    )
    revolve(m, x, y, levels, kind, 6 if square else 11)
    revolve(
        m,
        x,
        y,
        (
            (z + h * 0.930, r * 0.365),
            (z + h * 0.972, r * 0.420),
            (z + h * 1.015, r * 0.402),
        ),
        "metal" if square else "paper",
        8,
    )
    if square:
        box(
            m,
            x - r * 0.66,
            x + r * 0.66,
            y + r * 0.70,
            y + r * 0.81,
            z + h * 0.23,
            z + h * 0.51,
            "paper",
        )


# Bottle axes, shoulder widths, cap heights and floor contact from the original crops.
BOTTLES = {
    8: ((39.3, 49, 17, 11.4, "blue"), (21.8, 55, 29, 12.7, "clear")),
    16: (
        (6.9, 36, 4, 9.0, "blue"),
        (13.6, 40, 11, 13.8, "wine"),
        (38.0, 48, 23, 16.5, "olive"),
        (46.3, 53, 35, 9.8, "amber"),
    ),
    17: (
        (31.7, 36, 12, 10.9, "red"),
        (43.9, 35, 6, 10.4, "blue"),
        (48.3, 34, 1, 6.4, "clear"),
        (59.0, 30, 6, 11.8, "amber"),
    ),
    18: (
        (12.1, 34, 0, 6.2, "clear"),
        (32.8, 30, 5, 11.7, "olive"),
        (5.0, 43, 18, 10.1, "blue"),
        (14.1, 44, 26, 10.2, "amber"),
        (25.3, 38, 9, 11.4, "red"),
    ),
    19: (
        (8.4, 33, 1, 11.7, "wine"),
        (21.4, 42, 14, 12.6, "olive"),
        (20.9, 33, 8, 10.8, "amber"),
    ),
    20: (
        (23.4, 34, 1, 10.4, "wine"),
        (38.5, 43, 16, 11.9, "olive"),
        (46.3, 47, 30, 10.5, "yellow"),
        (35.3, 35, 6, 13.1, "amber"),
    ),
    23: (
        (36.0, 37, 13, 8.1, "red"),
        (47.8, 36, 4, 10.5, "blue"),
        (57.0, 32, 1, 7.5, "clear"),
        (65.9, 31, 5, 11.2, "amber"),
    ),
}


def projected(u, v, z=0):
    a = (u - 64) / 64
    b = (v - 224 + K * z) / 32
    return (a + b) / 2, (b - a) / 2, z


def traced_bottle(m, values, u, bottom, top, w, key):
    u += values[4]
    v = values[5] + bottom - w * 0.215
    x, y, _ = projected(u, v)
    z = max(0.121, (bottom - top - w * 0.25) / K)
    r = w / (128 * 2**0.5)
    bottle(m, x, y, 0, z, r, key, key in {"blue", "olive", "wine", "amber"})
    return x, y, z


def rough_can(m, values, a, b, width, key):
    r = width / (2.15 * 2**0.5 * 64)
    za = 0.994 * r
    p, q = [projected(u + values[4], v + values[5], za) for u, v in (a, b)]
    bar(m, p, q, r * 0.91, key, 14)
    for t, j in ((0, 0.075), (0.93, 1)):
        a0 = tuple((1 - t) * x + t * y for x, y in zip(p, q))
        a1 = tuple((1 - j) * x + j * y for x, y in zip(p, q))
        bar(m, a0, a1, r * 0.99, "aluminium", 12)
    center = tuple((x + y) * 0.5 for x, y in zip(p, q))
    x, y, _ = center
    box(m, x - r * 0.41, x + r * 0.41, y - r * 0.41, y + r * 0.41, 0, r * 0.63, key)


def traced_package(m, values, u, bottom, w, d, yaw, key):
    u += values[4]
    v = values[5] + bottom - w * 0.20
    x, y, _ = projected(u, v)
    size = w / 100
    board = Mesh()
    box(board, -size * 0.5, size * 0.5, -d * 0.5, d * 0.5, 0, 0.038, "paper")
    box(board, -size * 0.52, size * 0.52, -d * 0.52, d * 0.52, 0.025, 0.063, key)
    box(board, -size * 0.51, -size * 0.45, -d * 0.44, d * 0.44, 0.012, 0.057, key)
    m.add(board.transformed(yaw, x, y))


def drip(m, values, pixels):
    path = [projected(u + values[4], v + values[5], 0.009) for u, v in pixels]
    for a, b in zip(path, path[1:]):
        bar(m, a, b, 0.008, "wine", 6)
    for x, y, z in path:
        box(m, x - 0.007, x + 0.007, y - 0.007, y + 0.007, 0, 0.012, "wine")


def clutter(n, values):
    m = Mesh()
    for u, bt, tp, w, key in BOTTLES.get(n, ()):
        if n == 8 and key == "clear":
            x, y, cap = traced_bottle(m, values, u, bt, tp, w, key)
            for j, (cu, cv, level) in enumerate(
                (
                    (16, 9, 0.554),
                    (12, 16, 0.443),
                    (22, 12, 0.469),
                    (26, 16, 0.465),
                    (23, 20, 0.391),
                    (18, 19, 0.438),
                    (20, 24, 0.397),
                )
            ):
                b = projected(cu + values[4], cv + values[5], level)
                bar(m, (x, y, cap - 0.033), b, 0.012, "leaf", 6)
                m.ellipsoid(*b, 0.025, 0.024, 0.034, PREFIX + "bright", 7, 3)
        else:
            traced_bottle(m, values, u, bt, tp, w, key)
    if n == 8:
        rough_can(m, values, (6.0, 43.9), (21.0, 59.2), 9.5, "paper")
    if n == 16:
        traced_package(m, values, 24, 43, 13.4, 0.108, -17, "lime")
    if n == 17:
        x, y, _ = projected(13 + values[4], 28 + values[5], 0)
        bevel_container(
            m,
            (
                (0, 0.105, 0.107, x, y),
                (0.028, 0.127, 0.149, x, y),
                (0.119, 0.109, 0.137, x - 0.014, y - 0.009),
                (0.161, 0.066, 0.086, x - 0.010, y - 0.011),
            ),
            "olive",
        )
    if n == 20:
        traced_package(m, values, 9.1, 29, 18.6, 0.135, -23, "wood")
    if n == 21:
        rough_can(m, values, (20.3, 4.0), (32.1, 17.2), 17.0, "lime")
        rough_can(m, values, (11.7, 7.7), (17.1, 12.3), 12.7, "yellow")
        rough_can(m, values, (30.5, 26.7), (21.8, 34.3), 10.0, "lime")
        x, y, _ = projected(6.0 + values[4], 20.2 + values[5], 0)
        m.frustum(x, y, 0, 0.062, 0.061, 0.019, PREFIX + "aluminium", 12)
        drip(m, values, ((22, 34), (19, 40), (17.6, 47), (18.0, 54)))
    if n == 22:
        rough_can(m, values, (3.9, 5.4), (15.7, 10.5), 11.5, "yellow")
        rough_can(m, values, (23.0, 16.7), (12.3, 24.0), 10.6, "lime")
        drip(
            m,
            values,
            ((12.8, 23.2), (10.2, 29.2), (9.6, 33.9), (8.3, 38.2), (7.8, 44.3)),
        )
    if n == 23:
        traced_package(m, values, 21, 52.0, 37.0, 0.276, 8, "orchid")
    return m


def source_fit(mesh, values, image):
    groups = _components(image)
    xx = [p[0] for group in groups for p in group]
    yy = [p[1] for group in groups for p in group]
    bounds = (
        min(xx) + values[4],
        min(yy) + values[5],
        max(xx) + values[4] + 1,
        max(yy) + values[5] + 1,
    )
    u0, v0, u1, v1 = bounds
    v = [v for ps, key, uv in mesh.faces for v in ps]
    old_u = [64 * (x - y) for x, y, z in v]
    gain = min(1.46, max(0.56, (u1 - u0) / max(1, max(old_u) - min(old_u))))
    vertical = [32 * (x + y) - K * z for x, y, z in v]
    height = min(1.55, max(0.61, (v1 - v0) / max(1, max(vertical) - min(vertical))))
    new_u = [64 + 64 * (x - y) * gain for x, y, z in v]
    new_v = [224 + 32 * (x + y) * gain - K * z * height for x, y, z in v]
    dx = ((u0 + u1) - min(new_u) - max(new_u)) / 2
    dy = ((v0 + v1) - min(new_v) - max(new_v)) / 2
    a, b = (dy / 32 + dx / 64) / 2, (dy / 32 - dx / 64) / 2
    mesh.faces = [
        ([(x * gain + a, y * gain + b, z * height) for x, y, z in ps], key, uv)
        for ps, key, uv in mesh.faces
    ]


RUBBLE_FIT = {
    24: (0.968, 1.066, 0.869, 0.033, 0.066, 0.02205, -0.05175),
    25: (1.123, 0.876, 1.197, 0.0, 0.0, 0.0846, -0.0036),
    26: (0.705, 1.18, 1.024, 0.0, 0.0, -0.05175, 0.0),
    27: (0.885, 0.861, 0.992, 0.0, 0.0, -0.0081, 0.0999),
    28: (0.885, 0.885, 1.016, 0.0, 0.0, -0.1035, 0.0),
    29: (0.852, 1.074, 1.0, 0.0, -0.05, 0.1215, -0.11025),
    30: (1.107, 0.885, 0.968, -0.115, 0.0, -0.1035, 0.05895),
    31: (0.975, 1.353, 0.918, 0.0, 0.0, 0.03285, -0.0225),
    32: (0.869, 1.0, 0.984, 0.0, 0.0, 0.0036, 0.0),
    33: (1.0, 0.95, 0.836, -0.115, 0.0, -0.13275, 0.15525),
    34: (0.852, 0.836, 0.835, -0.099, -0.033, -0.06975, 0.08145),
    35: (1.065, 1.015, 0.747, -0.18, -0.05, 0.13275, 0.0846),
    36: (0.622, 0.918, 0.77, -0.148, 0.016, 0.01485, -0.0072),
    37: (0.614, 1.393, 0.705, 0.0, -0.23, 0.1071, 0.01125),
    38: (1.213, 0.673, 1.033, -0.016, 0.065, 0.0585, -0.0882),
    39: (0.852, 0.893, 0.738, 0.033, 0.0, -0.0513, 0.1692),
}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith(SHEET):
        return None
    n = int(name.rsplit("_", 1)[1])
    for role, c in COLORS.items():
        images[PREFIX + role] = Image.new("RGBA", (1, 1), (*c, 255))
    if n in (14, 15):
        m = ash_stand()
        desc = "Grounded metal cigarette-disposal pedestal with a real open inset, metal baffle and cap"
    elif 40 <= n <= 43:
        m = floral_bin()
        desc = "Floral wheeled rubbish bin with tapered case, rimmed lid, lifting grip and axle"
    elif n in CLUSTERS:
        m = rubble(n)
        desc = "Layered fractured stones and individual rubble pieces with source-shaped ground contours"
    elif n == 8 or 16 <= n <= 23:
        m = clutter(n, values)
        desc = "Individual bottles, cans or small loose discarded objects with their original source colors"
    else:
        return None
    facing = props.get("Facing", "S")
    m = m.transformed({"S": 0, "E": 270, "N": 180, "W": 90}[facing])
    if n not in (8, *range(16, 24)):
        source_fit(m, values, image)
    if n in RUBBLE_FIT:
        sx, sy, sz, dx, dy, xz, yz = RUBBLE_FIT[n]
        m.faces = [
            (
                [
                    (x * sx + dx + z * xz, y * sy + dy + z * yz, z * sz)
                    for x, y, z in points
                ],
                mat,
                uv,
            )
            for points, mat, uv in m.faces
        ]
    paint_observed_faces(m, name, values, image, images)
    return m, desc
