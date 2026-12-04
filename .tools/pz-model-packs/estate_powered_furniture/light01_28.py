"""Two-cell sand garden with a flowering tree and a mounted lantern."""

from itertools import pairwise
from math import cos, sin, tau

import numpy as np
from estate_tabletop.light_arsenal_counter_s import _reflect_diagonal
from model_geometry import Mesh
from PIL import Image

NAMES = {f"robin_furniture_light01_{i}" for i in range(28, 32)}
SURFACE = 0.43376


def lantern(mesh, x, y, m):
    mesh.box(
        x - 0.095, x + 0.095, y - 0.095, y + 0.095, SURFACE - 0.007, 0.461, m["beam"]
    )
    for dx in (-0.076, 0.076):
        for dy in (-0.076, 0.076):
            mesh.box(
                x + dx - 0.012,
                x + dx + 0.012,
                y + dy - 0.012,
                y + dy + 0.012,
                0.451,
                0.701,
                m["beam"],
            )
    mesh.box(x - 0.073, x + 0.073, y - 0.074, y + 0.075, 0.454, 0.696, m["paper"])
    for z in (0.474, 0.665):
        mesh.box(x - 0.083, x + 0.083, y - 0.085, y + 0.085, z, z + 0.010, m["beam"])
    mesh.box(x - 0.105, x + 0.105, y - 0.104, y + 0.104, 0.684, 0.717, m["beam"])
    roof = [
        (x - 0.106, y - 0.106, 0.711),
        (x + 0.106, y - 0.106, 0.711),
        (x + 0.106, y + 0.106, 0.711),
        (x - 0.106, y + 0.106, 0.711),
    ]
    cap = [
        (x - 0.037, y - 0.037, 0.77),
        (x + 0.037, y - 0.037, 0.77),
        (x + 0.037, y + 0.037, 0.77),
        (x - 0.037, y + 0.037, 0.77),
    ]
    mesh.face(roof[::-1], m["beam"])
    mesh.face(cap, m["beam"])
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([roof[i], roof[j], cap[j], cap[i]], m["beam"])


def tree_point(sx, sy, depth):
    across = (sx - 64) / 64
    return (
        (depth + across) * 0.5,
        (depth - across) * 0.5,
        (224 + 32 * depth - sy) / 78.383666,
    )


def blossom(mesh, tip, mats, heading, size):
    # Each petal has two folded sides, so a flower keeps its shape in reverse.
    x, y, z = tip
    turn = heading * 2.39996
    tilt = 0.30 + (0.5 + 0.5 * sin(heading * 1.47)) * 0.93

    def point(a, b, h):
        v = b * cos(tilt) - h * sin(tilt)
        return (
            x + a * cos(turn) - v * sin(turn),
            y + a * sin(turn) + v * cos(turn),
            z + b * sin(tilt) + h * cos(tilt),
        )

    for petal in range(5):
        a = petal * tau / 5 + heading * 0.25

        def local(s, t, h, a=a):
            return point(
                size * (s * cos(a) - t * sin(a)),
                size * (s * sin(a) + t * cos(a)),
                size * h,
            )

        outline = [
            local(0.08, 0, 0),
            local(0.69, -0.34, 0.15),
            local(1.06, 0, 0.32),
            local(0.69, 0.34, 0.15),
        ]
        top = local(0.62, 0, 0.29)
        for i, p in enumerate(outline):
            q = outline[(i + 1) % 4]
            mesh.face(
                (p, q, top), mats["petal" if (i + petal + heading) % 4 else "pink"]
            )
        mesh.face(outline[::-1], mats["pink"])
    mesh.ellipsoid(
        x, y, z + 0.002, size * 0.20, size * 0.20, size * 0.16, mats["pollen"], 4, 2
    )


def flowering_tree(mesh, m):
    root = (78, 195, 0.19)
    spine = [
        root,
        (78, 185, 0.19),
        (77, 172, 0.18),
        (80, 159, 0.19),
        (85, 147, 0.21),
        (84, 134, 0.24),
        (78, 122, 0.19),
        (80, 112, 0.21),
        (82, 105, 0.15),
        (79, 97, 0.12),
        (76, 89, 0.10),
        (79, 82, 0.05),
        (75, 73, 0.01),
        (69, 61, -0.08),
    ]
    limbs = [
        [
            spine[2],
            (68, 160, 0.05),
            (60, 153, -0.06),
            (48, 149, -0.18),
            (35, 144, -0.29),
            (23, 140, -0.38),
            (11, 133, -0.48),
        ],
        [spine[3], (74, 150, 0.36), (71, 144, 0.44), (68, 139, 0.50)],
        [
            spine[3],
            (89, 148, 0.04),
            (99, 143, -0.10),
            (110, 141, -0.21),
            (122, 138, -0.30),
            (138, 126, -0.40),
        ],
        [spine[4], (100, 145, 0.38), (112, 147, 0.47), (127, 152, 0.62)],
        [spine[5], (90, 128, 0.31), (89, 122, 0.43)],
        [
            spine[6],
            (66, 114, 0.06),
            (59, 109, -0.09),
            (51, 101, -0.20),
            (38, 95, -0.34),
        ],
        [spine[8], (93, 104, 0.31), (103, 100, 0.45), (115, 96, 0.56), (122, 94, 0.60)],
        [spine[10], (69, 87, 0.25), (61, 82, 0.38), (53, 80, 0.45)],
        [spine[11], (82, 80, -0.11), (88, 73, -0.26)],
    ]

    def branch(path, r0, r1):
        for i, (a, b) in enumerate(pairwise(path)):
            f = i / max(1, len(path) - 2)
            mesh.segment(
                tree_point(*a),
                tree_point(*b),
                r0 * (1 - f) + r1 * f,
                m["bark" if r0 > 0.010 else "twig"],
                7 if r0 > 0.014 else 5,
            )

    branch(spine, 0.050, 0.008)
    for i, path in enumerate(limbs):
        branch(path, 0.025 if i < 7 else 0.014, 0.005)
    sprays = [
        (0, 1, 63, 145),
        (0, 2, 48, 141),
        (0, 3, 50, 130),
        (0, 4, 31, 150),
        (0, 5, 26, 137),
        (1, 1, 70, 137),
        (2, 2, 97, 134),
        (2, 3, 107, 125),
        (2, 4, 126, 131),
        (3, 2, 117, 156),
        (3, 3, 125, 145),
        (4, 1, 92, 128),
        (5, 2, 43, 105),
        (5, 3, 53, 99),
        (5, 1, 64, 107),
        (6, 1, 99, 96),
        (6, 2, 102, 109),
        (6, 3, 113, 91),
        (7, 1, 61, 89),
        (7, 2, 69, 85),
        (8, 1, 83, 87),
    ]
    tips = []
    for i, (limb, j, x, y) in enumerate(sprays):
        a = limbs[limb][j]
        b = (x, y, a[2] + 0.17 * sin(i * 2.4))
        branch([a, b], 0.006, 0.004)
        tips.append(b)
    tips.extend(path[-1] for path in limbs)
    tips.extend(
        [
            spine[-1],
            spine[-2],
            spine[-3],
            limbs[0][2],
            limbs[2][2],
            limbs[5][2],
            limbs[6][2],
        ]
    )
    for i, t in enumerate(tips):
        blossom(mesh, tree_point(*t), m, i, 0.054 if i % 4 else 0.063)
        if i % 3:
            a = (t[0] + 2.5 * cos(i), t[1] - 2.3, t[2] + 0.065 * sin(i + 1))
            branch([t, a], 0.004, 0.004)
            blossom(mesh, tree_point(*a), m, i + 17, 0.043)
    base = tree_point(*root)
    for i, (sx, sy, rad) in enumerate(
        [(70, 202, 0.112), (86, 192, 0.105), (96, 195, 0.086), (68, 194, 0.077)]
    ):
        delta = (sx - 64) / 64
        depth = (sy - 224 + 78.383666 * (SURFACE + 0.038)) / 32
        pos = ((depth + delta) / 2, (depth - delta) / 2, SURFACE + 0.026)
        mesh.segment(base, pos, 0.024, m["bark"], 7)
        mesh.ellipsoid(*pos, rad, rad * 0.82, rad * 0.56, m["moss"], 9, 4)
        for j in range(4):
            a = i + j * 1.7
            mesh.ellipsoid(
                pos[0] + rad * 0.53 * cos(a),
                pos[1] + rad * 0.49 * sin(a),
                pos[2] + rad * 0.37,
                rad * 0.29,
                rad * 0.26,
                rad * 0.16,
                m["lichen"],
                6,
                2,
            )


def build(m, half):
    mesh = Mesh()
    lo, hi = (-0.44, 0.4999) if half == 0 else (0.5001, 1.454)
    mesh.box(lo, hi, -0.384, 0.373, 0.289, 0.409, m["board"])
    x0, x1 = ((-0.418, -0.091), (1.121, 1.431))[half]
    mesh.box(x0, x1, -0.366, 0.355, 0, 0.319, m["pedestal"])
    mesh.box(
        lo - (0.008 if not half else 0),
        hi + (0.006 if half else 0),
        -0.390,
        0.381,
        0.402,
        0.430,
        m["trim"],
    )
    mesh.box(
        lo + (0.018 if not half else 0),
        hi - (0.019 if half else 0),
        -0.365,
        0.357,
        0.423,
        SURFACE,
        m["sand"],
    )
    if half == 0:
        flowering_tree(mesh, m)
    else:
        lantern(mesh, 1.14, 0.037, m)
        mesh.ellipsoid(1.14, 0.037, 0.773, 0.017, 0.017, 0.012, m["pink"], 6, 2)
    for x, y, radius in (
        (-0.26, 0.13, 0.054),
        (-0.171, 0.08, 0.044),
        (0.042, -0.22, 0.049),
        (0.68, 0.241, 0.059),
        (0.80, 0.094, 0.049),
        (1.303, -0.14, 0.056),
        (1.28, 0.187, 0.045),
    ):
        if (x > 0.5) != bool(half):
            continue
        mesh.ellipsoid(
            x, y, SURFACE + 0.013, radius, radius * 0.87, 0.037, m["stone"], 7, 3
        )
    for x, y in (
        (-0.03, 0.25),
        (0.19, -0.213),
        (0.49, 0.244),
        (0.63, -0.108),
        (1.22, 0.228),
    ):
        if (x > 0.5) != bool(half):
            continue
        mesh.ellipsoid(x, y, SURFACE + 0.002, 0.026, 0.016, 0.007, m["petal"], 5, 2)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    palette = {
        "board": (83, 77, 64),
        "trim": (171, 139, 92),
        "sand": (231, 226, 212),
        "beam": (76, 48, 27),
        "paper": (223, 201, 177),
        "stone": (231, 226, 207),
        "moss": (81, 82, 38),
        "lichen": (143, 145, 80),
        "pollen": (169, 93, 87),
        "bark": (118, 105, 88),
        "twig": (139, 118, 105),
        "root_stone": (143, 136, 112),
        "petal": (253, 203, 214),
        "pink": (216, 146, 163),
    }
    mats = {label: f"estate_sand_garden_{label}" for label in palette}
    if not source_art or not NAMES.issubset(source_art):
        raise ValueError("All four sand garden source tiles are required")
    ref = Image.new("RGBA", (192, 288))
    for index, n in enumerate(
        ("robin_furniture_light01_30", "robin_furniture_light01_31")
    ):
        v, p = source_art[n]
        ref.alpha_composite(p, (v[4] + index * 64, v[5] + index * 32))
    regions = {
        "board": (18, 202, 37, 216),
        "trim": (13, 184, 53, 209),
        "sand": (37, 177, 73, 204),
        "beam": (119, 188, 149, 220),
        "paper": (122, 196, 144, 217),
        "stone": (40, 175, 65, 187),
        "moss": (64, 185, 103, 206),
        "lichen": (64, 185, 103, 206),
        "bark": (74, 166, 83, 189),
        "twig": (40, 141, 68, 157),
        "petal": (10, 60, 150, 175),
        "pink": (10, 60, 150, 175),
        "pollen": (10, 60, 150, 175),
    }
    for label, region in regions.items():
        key = mats[label]
        if key in images:
            continue
        pixels = np.array(ref.crop(region), dtype=int)
        error = ((pixels[:, :, :3] - palette[label]) ** 2).sum(axis=2)
        error[pixels[:, :, 3] < 220] = 1000000
        y, x = np.unravel_index(error.argmin(), error.shape)
        yy = np.clip(np.arange(-4, 4) + y, 0, pixels.shape[0] - 1)
        xx = np.clip(np.arange(-5, 5) + x, 0, pixels.shape[1] - 1)
        patch = pixels[yy[:, None], xx].copy()
        patch[error[yy[:, None], xx] > error[y, x] + 1300] = pixels[y, x]
        images[key] = Image.fromarray(patch.astype("uint8"))
    mats["pedestal"] = "estate_sand_garden_pedestal"
    images[mats["pedestal"]] = ref.crop((19, 205, 35, 222))
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    mesh = build(mats, gx + gy)
    if props["Facing"] == "E":
        mesh = _reflect_diagonal(mesh)
    owned = mesh.transformed(dx=-gx, dy=-gy)
    return (
        owned,
        "Two-cell sand garden with an open pedestal base, rooted flowering tree, white stones and a framed lantern.",
    )
