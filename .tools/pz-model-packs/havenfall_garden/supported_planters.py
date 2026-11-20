"""Supported replacement foliage for the source planters and hanging basket."""

from math import cos, hypot, pi, sin
from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from mesh_clip import partition
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_ref_greenery_"
K = 78.383666
BLOOMS = {
    104: (
        (21, 25),
        (34, 29),
        (47, 27),
        (61, 24),
        (75, 19),
        (87, 28),
        (99, 31),
        (108, 20),
    ),
    105: (
        (9, 27),
        (23, 39),
        (35, 27),
        (48, 31),
        (61, 29),
        (75, 22),
        (91, 29),
        (105, 23),
    ),
    106: (
        (12, 29),
        (26, 40),
        (39, 27),
        (52, 31),
        (66, 29),
        (80, 22),
        (94, 29),
        (107, 23),
    ),
    107: (
        (12, 31),
        (27, 25),
        (42, 25),
        (56, 30),
        (71, 24),
        (85, 30),
        (98, 35),
        (107, 19),
    ),
}
COLORS = {
    "frame": (133, 100, 65),
    "wood": (159, 123, 81),
    "soil": (83, 67, 48),
    "vine": (89, 99, 42),
    "leaf": (73, 119, 54),
    "light": (100, 138, 55),
    "lilac": (153, 94, 157),
    "rose": (176, 101, 99),
    "gold": (188, 137, 43),
    "pollen": (203, 167, 89),
    "metal": (57, 58, 43),
    "wicker": (140, 109, 71),
}


def project(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + K * z) / 32
    return (s + d) / 2, (s - d) / 2, z


def leaf(m, root, end, width, material):
    dx, dy = end[0] - root[0], end[1] - root[1]
    size = hypot(dx, dy)
    ux, uy = -dy / size * width, dx / size * width
    x, y, z = (0.48 * a + 0.52 * b for a, b in zip(root, end))
    left = (x + ux, y + uy, z)
    right = (x - ux, y - uy, z)
    upper = (x, y, z + 0.017)
    lower = (x, y, z - 0.011)
    ring = (root, right, end, left)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        m.face([a, b, upper], PREFIX + material)
        m.face([b, a, lower], PREFIX + material)


def container(m, x0, x1, y0, y1, h):
    m.box(x0, x1, y0, y1, 0, 0.093, PREFIX + "frame")
    t = 0.052
    for y in (y0, y1 - t):
        m.box(x0 - 0.011, x1 + 0.011, y, y + t, 0.072, h, PREFIX + "wood")
    for x in (x0, x1 - t):
        m.box(x, x + t, y0 + 0.041, y1 - 0.041, 0.068, h - 0.003, PREFIX + "wood")
    m.box(
        x0 + 0.032,
        x1 - 0.032,
        y0 + 0.032,
        y1 - 0.032,
        0.076,
        h - 0.069,
        PREFIX + "soil",
    )
    for y in (y0 - 0.012, y1 - 0.027):
        m.box(
            x0 - 0.009, x1 + 0.009, y, y + 0.037, h - 0.036, h + 0.012, PREFIX + "frame"
        )


def plant(m, x, y, z, tip, seed, flower):
    phase = seed * 2.39996323
    stem = (x, y, z)
    goal = (tip[0], tip[1], tip[2] + 0.013)
    m.segment(stem, goal, 0.009, PREFIX + "vine", 6)
    for k, weight in enumerate((0.19, 0.35, 0.52, 0.68, 0.83)):
        angle = phase + k * 1.75
        node = tuple((1 - weight) * a + weight * b for a, b in zip(stem, goal))
        offset = 0.115 + 0.034 * ((k + seed) % 3)
        end = (
            node[0] + cos(angle) * offset,
            node[1] + sin(angle) * offset,
            node[2] + 0.044 - 0.007 * k,
        )
        leaf(
            m, node, end, 0.021 + 0.008 * ((k + seed) % 2), "leaf" if k % 2 else "light"
        )
    t = min(0.054, max(0.037, 0.09 * (tip[2] - z)))
    for j in range(5):
        a = phase + j * 2 * pi / 5
        center = (
            tip[0] + 0.58 * t * cos(a),
            tip[1] + 0.58 * t * sin(a),
            tip[2] + 0.005 * sin(a),
        )
        m.ellipsoid(*center, t * 0.81, t * 0.79, 0.028, PREFIX + flower, 6, 2)
    m.ellipsoid(
        tip[0],
        tip[1],
        tip[2] + 0.012,
        t * 0.62,
        t * 0.61,
        0.027,
        PREFIX + "pollen",
        7,
        3,
    )


def trough(props):
    m = Mesh()
    container(m, -0.492, 1.492, -0.482, 0.482, 0.389)
    for i in range(18):
        row = i % 2
        x = -0.351 + (i // 2) * 0.217 + 0.039 * (row - 0.5)
        y = 0.245 * (2 * row - 1)
        h = (0.55, 0.68, 0.58, 0.71, 0.62, 0.74)[i % 6] + 0.306
        plant(
            m,
            x,
            y,
            0.310,
            (x + 0.052 * cos(i * 1.8), y + 0.054 * sin(i * 1.62), h),
            i,
            "lilac",
        )
    facing = props["Facing"]
    x, y = map(int, props["SpriteGridPos"].split(","))
    if facing == "E":
        m.faces = [
            ([(b, a, c) for a, b, c in reversed(ps)], k, uv[::-1])
            for ps, k, uv in m.faces
        ]
    grid = ((0, 0), (1, 0)) if facing == "S" else ((0, 0), (0, 1))
    return partition(m.transformed(dx=-x, dy=-y), {**props, "_GridCells": grid})


def roses(number, props, values):
    m = Mesh()
    is_s = props["Facing"] == "S"
    hx, hy = (0.443, 0.362) if is_s else (0.362, 0.443)
    container(m, -hx, hx, -hy, hy, 0.304)
    for index, (u, v) in enumerate(BLOOMS[number]):
        z = 0.445 + 0.033 * sin(index * 1.73 + number)
        a, b, _ = project(u + values[4], v + values[5], z)
        a = max(-hx - 0.011, min(hx + 0.011, a))
        b = max(-hy - 0.011, min(hy + 0.011, b))
        x, y = (
            max(-hx + 0.066, min(hx - 0.066, a)),
            max(-hy + 0.063, min(hy - 0.063, b)),
        )
        plant(m, x, y, 0.220, (a, b, z), index, "rose")
    return m


def basket(facing):
    m = Mesh()
    y = -0.072
    m.box(-0.500, -0.463, y - 0.020, y + 0.020, 2.244, 2.392, PREFIX + "metal")
    m.segment((-0.482, y, 2.357), (-0.143, y, 2.331), 0.018, PREFIX + "metal", 8)
    m.segment((-0.470, y, 2.28), (-0.201, y, 2.327), 0.009, PREFIX + "metal", 6)
    x, y = -0.145, -0.072
    m.segment((x, y, 2.343), (x, y, 1.943), 0.010, PREFIX + "wicker", 7)
    m.frustum(x, y, 1.486, 0.095, 0.209, 0.448, PREFIX + "wicker", 14)
    m.frustum(x, y, 1.915, 0.208, 0.214, 0.044, PREFIX + "wicker", 14)
    m.frustum(x, y, 1.925, 0.178, 0.176, 0.039, PREFIX + "soil", 14)
    for a in (0, 2 * pi / 3, 4 * pi / 3):
        m.segment(
            (x, y, 2.201),
            (x + 0.132 * cos(a), y + 0.134 * sin(a), 1.94),
            0.007,
            PREFIX + "wicker",
            6,
        )
    for j in range(13):
        a = 2.39996 * j
        cx, cy = x + 0.106 * cos(a), y + 0.119 * sin(a)
        if j < 8:
            p = (x + 0.036 * cos(a), y + 0.035 * sin(a), 1.961)
            q = (x + 0.23 * cos(a), y + 0.24 * sin(a), 2.015 + 0.09 * sin(j * 1.2))
            t = (x + 0.29 * cos(a), y + 0.30 * sin(a), 1.88 + 0.045 * (j % 3))
            m.segment(p, q, 0.009, PREFIX + "vine", 6)
            leaf(m, p, q, 0.031, "leaf")
            leaf(m, q, t, 0.023, "light")
        for k in (0, 1, 2):
            z = 1.898 - k * 0.119 + 0.022 * cos(j * 1.5)
            leaf_tip = (
                x + (0.176 + 0.023 * k) * cos(a),
                y + (0.179 + 0.025 * k) * sin(a),
                z - 0.066,
            )
            m.segment(
                (cx, cy, 1.938 + 0.002 * k),
                (leaf_tip[0], leaf_tip[1], z),
                0.009,
                PREFIX + "vine",
                6,
            )
            leaf(m, (cx, cy, z + 0.008), leaf_tip, 0.047, "leaf")
            if (j + k) % 2 == 0:
                tip = (leaf_tip[0], leaf_tip[1], z - 0.011)
                plant(
                    m,
                    cx,
                    cy,
                    1.930 + 0.002 * k,
                    tip,
                    j + k,
                    "lilac" if (j + k) % 7 else "gold",
                )
    if facing == "E":
        m.faces = [
            ([(b, a, c) for a, b, c in reversed(ps)], k, uv[::-1])
            for ps, k, uv in m.faces
        ]
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("HavenFall-f_wallvines-02_"):
        return None
    number = int(name.rsplit("_", 1)[1])
    if number not in (*range(24, 28), 94, 95, *BLOOMS):
        return None
    for label, paint in COLORS.items():
        images[PREFIX + label] = Image.new("RGBA", (1, 1), (*paint, 255))
    if number in (94, 95):
        m = basket(props["Facing"])
        desc = "Wall-supported hanging wicker basket with a real mounting bracket, hanging cords, pruned leaves and flowering vines"
    elif number in BLOOMS:
        m = roses(number, props, values)
        desc = "Low timber box with a recessed soil bed, individual supported roses and layered pale leaves"
    else:
        m = trough(props)
        desc = "Continuous two-cell timber box with recessed soil, supported stems and flower heads"
    paint_observed_faces(m, name, values, image, images)
    return m, desc
