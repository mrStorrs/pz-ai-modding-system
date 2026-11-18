"""Ornate three-cell director's desk with its original mechanical and animal display."""

import math
import hashlib
from collections import deque
from PIL import Image
from model_geometry import Mesh

P = "directors_office_desk_"
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
GROUPS = {
    "S": tuple(f"shisan_rpd4_{i}" for i in range(3)),
    "E": tuple(f"shisan_rpd4_{i}" for i in range(3, 6)),
}
NAMES = set(sum((list(v) for v in GROUPS.values()), []))
HASHES = (
    "393de0c6bf3f6f7094bdb35c734791dc94776e0b83b595a7de226008e5f3b65e",
    "663a7fe280db90de720499e998161eaa35edaf7e45457340c16a2e5656187ab5",
    "43752cc13638d08210493080f93ff5a5f8f38c5eb5488e5929f7718b994ce188",
    "c77caed878c30fa93f252bb445d4fdb68748da55d2933ccbdfe4412c0ff43c3f",
    "bd3305e20a8b51ebf9f8215810ed74672ea3b48241c9bfb09f3123ec4e11563a",
    "389db7f943d8db25f8a4f22e39407bc3dd492de8110fdaaeca3c0557bf630d8d",
)
COMPENSATE = True


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return tuple(
        a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
        for j in range(3)
    )


def normal(ps):
    n = cross(
        [ps[1][j] - ps[0][j] for j in range(3)], [ps[2][j] - ps[0][j] for j in range(3)]
    )
    length = math.sqrt(dot(n, n))
    assert length > 1e-12
    return tuple(v / length for v in n)


def world(p, f):
    x, y, z = p
    return p if f == "S" else (y, 2 - x, z)


def world_normal(p, f):
    x, y, z = p
    return p if f == "S" else (y, -x, z)


def project(p, f):
    x, y, z = world(p, f)
    return (64 if f == "S" else 192) + 64 * (x - y), 224 + 32 * (x + y) - K * z


def source_canvas(art, f):
    canvas = Image.new("RGBA", (256, 336))
    base = 0 if f == "S" else 128
    for n in GROUPS[f]:
        v, im = art[n]
        i = int(n.rsplit("_", 1)[1])
        gx, gy = (i, 0) if f == "S" else (0, 5 - i)
        canvas.alpha_composite(
            im, (base + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy))
        )
    return canvas


def rounded(x0, x1, y0, y1, r, n=3, rear=None):
    out = []
    rr = rear or r
    for cx, cy, a, rad in (
        (x1 - r, y1 - r, 0, r),
        (x0 + r, y1 - r, 90, r),
        (x0 + rr, y0 + rr, 180, rr),
        (x1 - rr, y0 + rr, 270, rr),
    ):
        for j in range(n + 1):
            t = math.radians(a + j * 90 / n)
            out.append((cx + rad * math.cos(t), cy + rad * math.sin(t)))
    return out


def loft(m, rings, key):
    m.face(rings[0][::-1], key)
    m.face(rings[-1], key)
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j], b[i]], key)


def oval(m, x, y, z, rx, ry, rz, key, sides=12, rings=6):
    m.ellipsoid(x, y, z, rx, ry, rz, key, sides, rings)


def cabinet(m, x0, x1):
    center = (x0 + x1) / 2
    # The foot and cap share the original curved corners and carved waist.
    levels = [
        (0, 0.022),
        (0.025, 0.030),
        (0.065, 0.030),
        (0.09, 0),
        (0.14, -0.016),
        (0.46, -0.045),
        (0.79, -0.012),
        (0.86, 0.004),
        (0.885, 0.022),
    ]
    rows = []
    for z, expand in levels:
        rows.append(
            [
                (x, y, z)
                for x, y in rounded(
                    x0 - expand, x1 + expand, -0.525 - expand, 0.43 + expand, 0.075, 3
                )
            ]
        )
    loft(m, rows, "wood")
    # Four shallow bowed drawer fronts, each positively seated in the pedestal.
    for za, zb in ((0.135, 0.305), (0.323, 0.493), (0.511, 0.681), (0.699, 0.857)):
        rings = []
        for z in (za, zb):
            y = 0.43 - 0.04 * math.sin(math.pi * z / 0.89)
            rings.append(
                [
                    (x0 + 0.053, y - 0.065, z),
                    (x1 - 0.053, y - 0.065, z),
                    (x1 - 0.053, y + 0.012, z),
                    (x0 + 0.053, y + 0.012, z),
                ]
            )
        loft(m, rings, "drawer")
        z = (za + zb) / 2
        y = 0.43 - 0.04 * math.sin(math.pi * z / 0.89) + 0.018
        # Small centered bail and two seated bosses preserve real metal relief.
        for xx in (center - 0.043, center + 0.043):
            m.segment(
                (xx, y - 0.015, z + 0.012),
                (xx, y + 0.012, z + 0.012),
                0.009,
                "bronze",
                6,
            )
        m.segment(
            (center - 0.043, y + 0.008, z + 0.006),
            (center + 0.043, y + 0.008, z + 0.006),
            0.007,
            "bronze",
            6,
        )
    # A recessed field and three nested moldings on each outside end.
    outside = x0 if x0 < 1 else x1
    direction = -1 if x0 < 1 else 1
    m.box(
        min(outside - direction * 0.07, outside + direction * 0.012),
        max(outside - direction * 0.07, outside + direction * 0.012),
        -0.443,
        0.337,
        0.145,
        0.795,
        "panel",
    )
    for inset, width, depth in ((0, 0.026, 0.023), (0.035, 0.014, 0.027)):
        xx = outside + direction * depth
        for y in (-0.48 + inset, 0.372 - inset):
            m.box(
                min(xx - 0.009, outside - direction * 0.007),
                max(xx + 0.009, outside - direction * 0.007),
                y - width / 2,
                y + width / 2,
                0.11 + inset,
                0.832 - inset,
                "molding",
            )
        for z in (0.11 + inset, 0.832 - inset):
            m.box(
                min(xx - 0.009, outside - direction * 0.007),
                max(xx + 0.009, outside - direction * 0.007),
                -0.48 + inset,
                0.372 - inset,
                z - width / 2,
                z + width / 2,
                "molding",
            )
    # Four carved corner pilasters have actual tapered, bowed cross-sections.
    for x in (x0 + 0.018, x1 - 0.018):
        rows = []
        for z, r in (
            (0.075, 0.027),
            (0.13, 0.024),
            (0.46, 0.016),
            (0.81, 0.025),
            (0.88, 0.030),
        ):
            rows.append(
                [
                    (
                        x + r * math.cos(i * math.tau / 8),
                        0.425
                        - 0.04 * math.sin(math.pi * z / 0.89)
                        + r * math.sin(i * math.tau / 8),
                        z,
                    )
                    for i in range(8)
                ]
            )
        loft(m, rows, "molding")
    # The original bottom plinth is a separate finite rounded molding seated into the core.
    rows = [
        [(x, y, z) for x, y in rounded(x0 - e, x1 + e, -0.535 - e, 0.44 + e, 0.08, 3)]
        for z, e in ((0.015, 0.015), (0.04, 0.02), (0.075, 0.02), (0.105, 0.012))
    ]
    loft(m, rows, "molding")


def desk(m):
    cabinet(m, -0.23, 0.43)
    cabinet(m, 1.68, 2.34)
    # Central modesty panel, low interior rail and thin upper frame leave the knee opening clear.
    m.box(0.40, 1.71, -0.510, -0.453, 0.14, 0.89, "wood")
    m.box(0.405, 1.705, -0.475, -0.435, 0.135, 0.20, "molding")
    m.box(0.405, 1.705, 0.335, 0.405, 0.795, 0.888, "wood")
    # Rounded overhanging slab and its rolled edge are finite volumes, not artwork on a box.
    rows = []
    for z, e in ((0.875, 0), (0.888, 0.016), (0.915, 0.025), (0.94, 0.017), (0.948, 0)):
        rows.append(
            [
                (x, y, z)
                for x, y in rounded(
                    -0.23 - e, 2.365 + e, -0.555 - e, 0.47 + e, 0.085, 4, rear=0.30
                )
            ]
        )
    slab_start = len(m.faces)
    loft(m, rows, "top")
    for i in range(slab_start, len(m.faces)):
        if i != slab_start + 1:
            ps, k, uv = m.faces[i]
            m.faces[i] = (ps, "top_edge", uv)
    # Source raised back ledge has small scrolling ends and a shallow central crest.
    m.box(0.055, 2.055, -0.555, -0.520, 0.936, 0.983, "molding")
    for x in (0.07, 2.04):
        oval(m, x, -0.538, 0.980, 0.07, 0.025, 0.035, "molding", 10, 4)
    oval(m, 0.72, -0.54, 1.007, 0.16, 0.021, 0.026, "molding", 12, 4)
    # The ends draw inward above the side panels; front scrolls retain their flare.
    for i, (ps, key, uv) in enumerate(m.faces):
        points = []
        for x, y, z in ps:
            height = max(0, min(1, (z - 0.78) / 0.168)) ** 2
            back = max(0, min(1, (0.47 - y) / 0.07))
            left = max(0, min(1, (0.25 - x) / 0.505))
            right = max(0, min(1, (x - 1.8) / 0.59))
            points.append((x + height * back * (0.135 * left - 0.25 * right), y, z))
        m.faces[i] = (points, key, uv)


def lamp(m, facing):
    lamp_start = len(m.faces)
    x, y = (1.64, -0.1875) if facing == "S" else (1.58, -0.134)
    rows = [
        [
            (
                x + r * math.cos(i * math.tau / 16),
                y + r * math.sin(i * math.tau / 16),
                z,
            )
            for i in range(16)
        ]
        for z, r in (
            (0.947, 0.095),
            (0.965, 0.105),
            (0.981, 0.092),
            (0.991, 0.066),
            (1.013, 0.049),
        )
    ]
    loft(m, rows, "lamp_base")
    m.segment((x, y, 1.002), (x, y, 1.16), 0.012, "lamp_metal", 10)
    oval(m, x, y, 1.042, 0.025, 0.025, 0.025, "lamp_metal", 10, 4)
    # Bent brass swan neck carries the shade from its far side.
    path = [
        (x, y, 1.145),
        (x + 0.005, y - 0.005, 1.20),
        (x + 0.03, y - 0.05, 1.28),
        (x + 0.025, y - 0.12, 1.335),
        (x + 0.025, y - 0.14, 1.354),
    ]
    for a, b in zip(path, path[1:]):
        delta = [b[j] - a[j] for j in range(3)]
        ln = math.sqrt(dot(delta, delta))
        aa = tuple(a[j] - 0.003 * delta[j] / ln for j in range(3))
        bb = tuple(b[j] + 0.003 * delta[j] / ln for j in range(3))
        m.segment(aa, bb, 0.009, "lamp_metal", 8)
    # A hollow curved cover with closed D-shaped ends and a genuine underside opening.
    shade_start = len(m.faces)
    center = (x - 0.005, y - 0.025, 1.315)
    width = 0.25
    radius = 0.085
    thickness = 0.006
    angles = [math.radians(12 + i * 156 / 12) for i in range(13)]
    outer = [
        [
            (xx, center[1] + radius * math.cos(t), center[2] + radius * math.sin(t))
            for t in angles
        ]
        for xx in (center[0] - width / 2, center[0] + width / 2)
    ]
    inner = [
        [
            (
                xx,
                center[1] + (radius - thickness) * math.cos(t),
                center[2] + (radius - thickness) * math.sin(t),
            )
            for t in angles
        ]
        for xx in (center[0] - width / 2 + thickness, center[0] + width / 2 - thickness)
    ]
    for i in range(12):
        m.face(
            [outer[0][i], outer[0][i + 1], outer[1][i + 1], outer[1][i]], "lamp_glass"
        )
        m.face(
            [inner[0][i], inner[1][i], inner[1][i + 1], inner[0][i + 1]], "lamp_inner"
        )
    m.face(outer[0][::-1], "lamp_glass")
    m.face(outer[1], "lamp_glass")
    m.face(inner[0], "lamp_inner")
    m.face(inner[1][::-1], "lamp_inner")
    boundary = [outer[0][0], outer[0][-1], outer[1][-1], outer[1][0]]
    opening = [inner[0][0], inner[0][-1], inner[1][-1], inner[1][0]]
    for i in range(4):
        j = (i + 1) % 4
        m.face([boundary[i], opening[i], opening[j], boundary[j]], "lamp_glass")
    for i in range(shade_start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = ([(x - (py - y), y + (px - x), pz) for px, py, pz in ps], k, uv)
    m.segment(
        (x + 0.025, y - 0.15, 1.354),
        (x + 0.025, y - 0.12, 1.354),
        0.009,
        "lamp_metal",
        10,
    )
    # Source pull chain and its finite tear-shaped end hang from the shade.
    m.segment(
        (x - 0.055, y + 0.065, 1.341),
        (x - 0.055, y + 0.065, 1.09),
        0.0024,
        "lamp_metal",
        4,
    )
    oval(m, x - 0.055, y + 0.065, 1.077, 0.008, 0.008, 0.014, "lamp_metal", 6, 4)
    for i in range(lamp_start, len(m.faces)):
        ps, k, uv = m.faces[i]
        points = []
        for px, py, pz in ps:
            t = max(0, min(1, (pz - 1.145) / 0.18))
            points.append(
                (
                    px - 0.023 * t,
                    py + 0.039 * t,
                    0.947 + (pz - 0.947) * (0.90 if facing == "S" else 1.0),
                )
            )
        m.faces[i] = (points, k, uv)


def animal(m, facing):
    animal_start = len(m.faces)
    # Crouched raccoon: arched haunch, lowered masked head and four planted paws.
    f = (-0.6585, 0.7526, 0)
    side = (-0.7526, -0.6585, 0)
    body = (2.06, -0.29, 1.105)

    def p(a, b, z):
        return (body[0] + f[0] * a + side[0] * b, body[1] + f[1] * a + side[1] * b, z)

    board = [
        tuple(v + 0.05 if j < 2 else v for j, v in enumerate(p(a, b, 0.946)))
        for a, b in ((-0.22, -0.14), (0.30, -0.14), (0.30, 0.19), (-0.22, 0.19))
    ]
    top = [(x, y, 0.969) for x, y, z in board]
    loft(m, [board, top], "animal_board")
    oval(m, *body, 0.13, 0.145, 0.135, "fur_body", 16, 8)
    for s in (-1, 1):
        hip = p(-0.06, 0.09 * s, 1.055)
        oval(m, *hip, 0.085, 0.083, 0.085, "fur_haunch", 12, 6)
        a = p(0.075, 0.065 * s, 1.07)
        b = p(0.14, 0.075 * s, 1.015)
        c = p(0.18, 0.08 * s, 0.992)
        m.segment(a, b, 0.027, "fur_leg", 8)
        m.segment(b, c, 0.018, "fur_leg", 8)
        oval(m, *p(0.20, 0.09 * s, 0.985), 0.047, 0.024, 0.018, "fur_paw", 10, 4)
        a = p(-0.08, 0.105 * s, 1.055)
        b = p(-0.02, 0.12 * s, 0.995)
        m.segment(a, b, 0.028, "fur_leg", 8)
        oval(m, *p(-0.005, 0.10 * s, 0.985), 0.045, 0.028, 0.018, "fur_paw", 10, 4)
    head = (2.016, -0.109, 1.125)
    oval(m, *head, 0.070, 0.064, 0.065, "fur_head", 14, 6)
    snout = (head[0], head[1] + 0.045, head[2] - 0.018)
    oval(m, *snout, 0.045, 0.035, 0.03, "fur_snout", 12, 5)
    nose = (head[0], head[1] + 0.080, head[2] - 0.018)
    oval(m, *nose, 0.022, 0.021, 0.016, "animal_nose", 10, 4)
    for s in (-1, 1):
        ear = (head[0] + 0.055 * s, head[1] - 0.025, head[2] + 0.046)
        oval(m, *ear, 0.034, 0.026, 0.045, "fur_ear", 10, 5)
        eye = (head[0] + 0.048 * s, head[1] + 0.039, head[2] + 0.015)
        oval(m, *eye, 0.015, 0.012, 0.010, "animal_eye", 8, 4)
    # Curved ringed tail remains a genuine finite attached appendage.
    tail = [
        (2.15, -0.37, 1.04),
        (2.18, -0.415, 1.015),
        (2.205, -0.445, 1.01),
        (2.225, -0.465, 1.008),
    ]
    rings = []
    for a, b in zip(tail, tail[1:]):
        if not rings:
            rings.append(a)
        rings.extend(
            tuple(a[j] + (b[j] - a[j]) * t for j in range(3)) for t in (0.5, 1)
        )
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        delta = [b[j] - a[j] for j in range(3)]
        ln = math.sqrt(dot(delta, delta))
        aa = tuple(a[j] - 0.002 * delta[j] / ln for j in range(3))
        bb = tuple(b[j] + 0.002 * delta[j] / ln for j in range(3))
        m.segment(aa, bb, 0.034 - i * 0.002, "tail_dark" if i % 2 else "tail_light", 10)

    if facing == "E":
        head_parts = {"fur_head", "fur_snout", "fur_ear", "animal_eye", "animal_nose"}
        for i in range(animal_start, len(m.faces)):
            ps, k, uv = m.faces[i]
            if k not in head_parts:
                m.faces[i] = ([(x - 0.0625, y + 0.0625, z) for x, y, z in ps], k, uv)


def typewriter(m, facing):
    root = (0.185, -0.158, 0.945) if facing == "S" else (-0.15, -0.17, 0.945)
    q = math.sqrt(0.5)

    def p(x, y, z):
        return (root[0] + q * x + q * y, root[1] - q * x + q * y, root[2] + z)

    def box(x0, x1, y0, y1, z0, z1, key):
        mm = Mesh()
        mm.box(x0, x1, y0, y1, z0, z1, key)
        for ps, k, uv in mm.faces:
            m.face([p(*v) for v in ps], k, uv)

    box(-0.135, 0.135, -0.18, 0.16, 0, 0.035, "type_body")
    # Finite sloping keyboard cover and side cheeks.
    rows = [
        [
            p(x, y, z)
            for x, y, z in (
                (-0.12, -0.17, 0.03),
                (0.12, -0.17, 0.03),
                (0.12, 0.14, 0.03),
                (-0.12, 0.14, 0.03),
            )
        ],
        [
            p(x, y, z)
            for x, y, z in (
                (-0.12, -0.17, 0.115),
                (0.12, -0.17, 0.115),
                (0.12, 0.14, 0.065),
                (-0.12, 0.14, 0.065),
            )
        ],
    ]
    loft(m, rows, "type_body")
    for x in (-0.123, 0.123):
        box(x - 0.015, x + 0.015, -0.12, 0.09, 0.06, 0.16, "type_body")
    # Platen, ribbon spools and vertical paper retained from the opposite original view.
    m.segment(p(-0.17, -0.095, 0.16), p(0.17, -0.095, 0.16), 0.025, "type_roller", 12)
    for x in (-0.085, 0.085):
        m.segment(p(x, -0.07, 0.145), p(x, -0.07, 0.182), 0.036, "type_spool", 12)
    if facing == "E":
        box(0.117, 0.123, 0.025, 0.115, 0.09, 0.29, "type_paper")
    for row in range(3):
        for col in range(7):
            x = -0.093 + col * 0.030
            y = 0.035 + row * 0.032
            z = 0.08 - (y - 0.035) * 0.16
            m.segment(p(x, y, z - 0.008), p(x, y, z + 0.004), 0.0075, "type_key", 6)
    m.segment(p(-0.10, 0.14, 0.070), p(0.10, 0.14, 0.070), 0.009, "type_roller", 6)


def cap_triangles(points):
    nn = normal(points)
    drop = max(range(3), key=lambda j: abs(nn[j]))
    axes = [j for j in range(3) if j != drop]
    poly = [tuple(p[j] for j in axes) for p in points]

    def cross2(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    sign = (
        1
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) > 0
        else -1
    )
    active = list(range(len(points)))
    result = []
    while len(active) > 3:
        for k, b in enumerate(active):
            a, c = active[k - 1], active[(k + 1) % len(active)]
            if sign * cross2(poly[a], poly[b], poly[c]) <= 1e-12:
                continue
            if any(
                all(
                    sign * cross2(poly[t], poly[u], poly[v]) >= -1e-12
                    for t, u in ((a, b), (b, c), (c, a))
                )
                for v in active
                if v not in (a, b, c)
            ):
                continue
            result.append((a, b, c))
            active.pop(k)
            break
        else:
            raise ValueError("Non-simple shaped desk cap")
    result.append(tuple(active))
    return result


def geometry(facing="S"):
    m = Mesh()
    desk(m)
    desk_end = len(m.faces)
    typewriter(m, facing)
    type_end = len(m.faces)
    lamp(m, facing)
    lamp_end = len(m.faces)
    animal(m, facing)
    m.smooth(
        {
            "molding",
            "lamp_base",
            "lamp_metal",
            "fur_body",
            "fur_haunch",
            "fur_head",
            "fur_snout",
            "fur_ear",
            "fur_leg",
            "fur_paw",
            "animal_nose",
            "animal_eye",
            "tail_dark",
            "tail_light",
            "type_spool",
            "type_roller",
        }
    )
    # Explicit triangulation preserves convex cap winding through export and cell clipping.
    out = Mesh()
    ranges = []
    for i, (ps, k, uv) in enumerate(m.faces):
        ns = m.face_normals.get(i)
        for ids in (
            cap_triangles(ps)
            if len(ps) > 4
            else [(0, j, j + 1) for j in range(1, len(ps) - 1)]
        ):
            out.face(
                [ps[t] for t in ids],
                k,
                [uv[t] for t in ids],
                [ns[t] for t in ids] if ns else None,
            )
    out.ownership = {
        "desk_end": sum(len(ps) - 2 for ps, k, uv in m.faces[:desk_end]),
        "type_end": sum(len(ps) - 2 for ps, k, uv in m.faces[:type_end]),
        "lamp_end": sum(len(ps) - 2 for ps, k, uv in m.faces[:lamp_end]),
    }
    return out


COLORS = {
    "wood": (113, 39, 15),
    "drawer": (118, 40, 17),
    "top": (129, 44, 18),
    "top_edge": (143, 72, 32),
    "molding": (125, 58, 27),
    "panel": (129, 43, 17),
    "bronze": (105, 87, 49),
    "lamp_base": (75, 45, 21),
    "lamp_metal": (122, 117, 64),
    "lamp_glass": (139, 194, 56),
    "lamp_inner": (179, 198, 126),
    "animal_board": (150, 135, 84),
    "fur_body": (153, 137, 115),
    "fur_haunch": (141, 124, 98),
    "fur_head": (113, 91, 64),
    "fur_snout": (159, 147, 118),
    "fur_ear": (81, 62, 42),
    "fur_leg": (127, 112, 88),
    "fur_paw": (155, 143, 116),
    "animal_eye": (17, 15, 10),
    "animal_nose": (20, 17, 11),
    "tail_dark": (65, 45, 27),
    "tail_light": (156, 133, 99),
    "type_body": (48, 48, 39),
    "type_roller": (78, 76, 63),
    "type_spool": (30, 31, 27),
    "type_paper": (218, 215, 199),
    "type_key": (115, 115, 100),
}
ROIS = {
    "S": ((63, 118, 106, 158), (168, 158, 196, 204), (187, 181, 243, 221)),
    "E": ((24, 176, 68, 232), (143, 118, 173, 176), (166, 113, 196, 164)),
}


def raster(m, f):
    width, height = 256, 336
    depth = [-1e9] * (width * height)
    labels = [""] * (width * height)
    shades = [1.0] * (width * height)
    for i, (ps, k, uv) in enumerate(m.faces):
        nn = world_normal(normal(ps), f)
        if dot(nn, CAM) <= 1e-9:
            continue
        ns = m.face_normals.get(i, [normal(ps)] * 3)
        pp = [
            project(p, f)
            + (
                dot(world(p, f), CAM),
                0.65 + 0.35 * max(0, dot(world_normal(n, f), LIGHT)),
            )
            for p, n in zip(ps, ns)
        ]
        a, b, c = pp
        ax, ay, az, al = a
        bx, by, bz, bl = b
        cx, cy, cz, cl = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-10:
            continue
        for y in range(
            max(0, math.floor(min(ay, by, cy))),
            min(height, math.ceil(max(ay, by, cy)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(ax, bx, cx))),
                min(width, math.ceil(max(ax, bx, cx)) + 1),
            ):
                aa = ((by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)) / den
                bb = ((cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)) / den
                cc = 1 - aa - bb
                if min(aa, bb, cc) < -1e-8:
                    continue
                d = aa * az + bb * bz + cc * cz
                idx = y * width + x
                if d > depth[idx]:
                    depth[idx] = d
                    labels[idx] = k
                    shades[idx] = aa * al + bb * bl + cc * cl
    return labels, shades


def materials(images, m, art):
    if P + "S_field_top" in images:
        return
    # Hidden wooden faces continue clean original desktop grain without copying fittings.
    src = source_canvas(art, "S")
    labels, shades = raster(geometry("S"), "S")
    seeds = {}
    queue = deque()
    for y in range(24):
        for x in range(32):
            sx, sy = x + 108, y + 164
            idx = sy * 256 + sx
            c = src.getpixel((sx, sy))
            if labels[idx] == "top" and c[3] > 220:
                seeds[x, y] = tuple(
                    min(255, round(v / (shades[idx] if COMPENSATE else 1)))
                    for v in c[:3]
                ) + (255,)
                queue.append((x, y))
    original = [(x + 108, y + 164) for x, y in seeds]
    assert original
    while queue:
        x, y = queue.popleft()
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= q[0] < 32 and 0 <= q[1] < 24 and q not in seeds:
                seeds[q] = seeds[x, y]
                queue.append(q)
    patch = Image.new("RGBA", (64, 48))
    patch.putdata([seeds[x % 32, y % 24] for y in range(48) for x in range(64)])
    patch.info.update(
        source_seeds=original,
        source_seed_count=len(original),
        kind="top",
        facing="S",
        inferred_hidden_grain=True,
    )
    images[P + "hidden_woodgrain"] = patch

    for f in ("S", "E"):
        src = source_canvas(art, f)
        local = geometry(f)
        labels, shades = raster(local, f)
        for kind, base in COLORS.items():
            key = P + f + "_plain_" + kind
            images[key] = Image.new("RGBA", (2, 2), base + (255,))
            seeds = {}
            queue = deque()
            for idx, label in enumerate(labels):
                if label != kind:
                    continue
                x, y = idx % 256, idx // 256
                c = src.getpixel((x, y))
                if c[3] < 220:
                    continue
                if kind in (
                    "wood",
                    "top",
                    "top_edge",
                    "drawer",
                    "panel",
                    "molding",
                ) and any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in ROIS[f]):
                    continue
                if kind.startswith("fur_") or kind.startswith("tail_"):
                    if c[1] > c[0] * 1.05 and c[1] > c[2] * 1.2:
                        continue
                    if max(c[:3]) > 45 and not (
                        c[1] > c[0] * 0.62 and c[2] > c[1] * 0.45
                    ):
                        continue
                if kind == "top" and (
                    not (c[0] > c[1] * 1.8 and c[0] > c[2] * 2)
                    or any(
                        labels[(y + dy) * 256 + x + dx] != "top"
                        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
                        if 0 <= x + dx < 256 and 0 <= y + dy < 336
                    )
                ):
                    continue
                if kind in ("animal_eye", "animal_nose") and max(c[:3]) > 80:
                    continue
                if kind == "type_paper" and min(c[:3]) < 130:
                    continue
                if kind in ("tail_dark", "tail_light"):
                    if kind == "tail_dark" and max(c[:3]) > 125:
                        continue
                    if kind == "tail_light" and max(c[:3]) < 90:
                        continue
                seeds[x, y] = tuple(
                    min(255, round(v / (shades[idx] if COMPENSATE else 1)))
                    for v in c[:3]
                ) + (255,)
                queue.append((x, y))
            if not seeds:
                continue
            original = list(seeds)
            bounds = [
                project(p, f) for ps, k, uv in local.faces if k == kind for p in ps
            ]
            rect = (
                math.floor(min(p[0] for p in bounds)) - 2,
                math.floor(min(p[1] for p in bounds)) - 2,
                math.ceil(max(p[0] for p in bounds)) + 3,
                math.ceil(max(p[1] for p in bounds)) + 3,
            )
            while queue:
                x, y = queue.popleft()
                for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if (
                        rect[0] <= q[0] < rect[2]
                        and rect[1] <= q[1] < rect[3]
                        and q not in seeds
                    ):
                        seeds[q] = seeds[x, y]
                        queue.append(q)
            observed = set(original)
            use_grain = kind in ("top", "top_edge")
            # Occluded cap regions continue clean original cap grain without stretched fitting pixels.
            tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
            tex.putdata(
                [
                    (
                        seeds[x, y]
                        if (x, y) in observed or not use_grain
                        else patch.getpixel((x % 64, y % 48))
                    )
                    for y in range(rect[1], rect[3])
                    for x in range(rect[0], rect[2])
                ]
            )
            tex.info.update(
                rect=rect,
                source_seeds=original,
                source_seed_count=len(original),
                kind=kind,
                facing=f,
                inferred_grain_source="S/desktop cap patch" if use_grain else None,
            )
            images[P + f + "_field_" + kind] = tex


def sample_points(ps, kind, current, source):
    if current == source:
        return ps
    if kind.startswith("lamp_"):
        centers = {"S": (1.64, -0.1875), "E": (1.58, -0.134)}
    elif kind in (
        "fur_body",
        "fur_haunch",
        "fur_leg",
        "fur_paw",
        "animal_board",
        "tail_dark",
        "tail_light",
    ):
        centers = {"S": (0, 0), "E": (-0.0625, 0.0625)}
    elif kind.startswith("type_"):
        centers = {"S": (0.185, -0.158), "E": (-0.15, -0.17)}
    else:
        return ps
    dx, dy = [centers[source][j] - centers[current][j] for j in range(2)]
    return [
        (
            x + dx,
            y + dy,
            (
                0.947
                + (z - 0.947)
                * ((0.90 if source == "S" else 1.0) / (0.90 if current == "S" else 1.0))
                if kind.startswith("lamp_")
                else z
            ),
        )
        for x, y, z in ps
    ]


def paint(m, images, f):
    out = Mesh()
    for i, (ps, kind, uv) in enumerate(m.faces):
        chosen = None
        for use in (f, "E" if f == "S" else "S"):
            key = P + use + "_field_" + kind
            if key not in images or dot(world_normal(normal(ps), use), CAM) <= 1e-8:
                continue
            points = sample_points(ps, kind, f, use)
            x0, y0, x1, y1 = images[key].info["rect"]
            pp = [project(p, use) for p in points]
            if all(
                x0 + 0.5 <= x <= x1 - 1 + 0.5 and y0 + 0.5 <= y <= y1 - 1 + 0.5
                for x, y in pp
            ):
                chosen = use
                break
        if chosen:
            key = P + chosen + "_field_" + kind
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                ((x - x0 - 0.5) / (x1 - x0 - 1), (y - y0 - 0.5) / (y1 - y0 - 1))
                for x, y in pp
            ]
        else:
            key = (
                P + "hidden_woodgrain"
                if kind in ("top", "top_edge", "wood", "drawer", "panel", "molding")
                else P + f + "_plain_" + kind
            )
            uv = [(0.5, 0.5)] * 3
        if (
            kind == "molding"
            and all(p[1] < -0.50 for p in ps)
            and max(p[2] for p in ps) > 0.975
        ):
            key = P + "hidden_woodgrain"
        if key == P + "hidden_woodgrain":
            nn = normal(ps)
            if abs(nn[2]) > 0.7:
                uv = [((x + 0.3) / 2.75, (y + 0.65) / 1.2) for x, y, z in ps]
            elif abs(nn[0]) > abs(nn[1]):
                uv = [((y + 0.65) / 1.2, 1 - z / 1.1) for x, y, z in ps]
            else:
                uv = [((x + 0.3) / 2.75, 1 - z / 1.1) for x, y, z in ps]
        out.face(ps, key, uv, m.face_normals.get(i))
    return out


def clip(poly, evaluate):
    out = []
    previous = poly[-1]
    before = evaluate(previous[0])
    for current in poly:
        after = evaluate(current[0])
        if (before <= 0) != (after <= 0):
            t = before / (before - after)
            out.append(
                tuple(
                    tuple(
                        previous[k][j] + t * (current[k][j] - previous[k][j])
                        for j in range(len(previous[k]))
                    )
                    for k in range(3)
                )
            )
        if after <= 1e-12:
            out.append(current)
        previous, before = current, after
    return out


def emit(out, poly, key, f, gx, gy):
    clean = []
    for p, uv, ns in poly:
        p = tuple(math.floor(v * 1e6 + 0.5000001) / 1e6 for v in p)
        if not clean or math.dist(p, clean[-1][0]) > 1e-7:
            clean.append((p, uv, ns))
    if len(clean) > 1 and math.dist(clean[0][0], clean[-1][0]) < 1e-7:
        clean.pop()
    if len(clean) < 3:
        return
    for j in range(1, len(clean) - 1):
        rows = [clean[t] for t in (0, j, j + 1)]
        ps = [world(t[0], f) for t in rows]
        if (
            math.sqrt(
                dot(
                    cross(
                        [ps[1][k] - ps[0][k] for k in range(3)],
                        [ps[2][k] - ps[0][k] for k in range(3)],
                    ),
                    cross(
                        [ps[1][k] - ps[0][k] for k in range(3)],
                        [ps[2][k] - ps[0][k] for k in range(3)],
                    ),
                )
            )
            < 1e-11
        ):
            continue
        normals = []
        for t in rows:
            nn = world_normal(t[2], f)
            ln = math.sqrt(dot(nn, nn))
            normals.append(tuple(v / ln for v in nn))
        out.face(
            [(x - gx, y - gy, z) for x, y, z in ps], key, [t[1] for t in rows], normals
        )


def partition(m, canonical, f, index, gx, gy):
    out = Mesh()
    end = canonical.ownership["desk_end"]
    # Original desk seams clamp at the trimmed section edges; content is not duplicated.
    seams = (
        ((65.5, 115.5, -2, 432), (129.5, 171.5, -2, 560))
        if f == "S"
        else ((73.5, 125.5, 1.875, -278.5), (137.5, 189.5, 1.875, -154.5))
    )
    levels = sorted(
        {-1000.0, 1000.0}
        | {(limit - b) / slope for lo, hi, slope, b in seams for limit in (lo, hi)}
    )
    for i, (ps, key, uv) in enumerate(m.faces):
        ns = m.face_normals.get(i, [normal(ps)] * 3)
        if i >= end:
            owner = 0 if i < canonical.ownership["type_end"] else 2
            if owner == index:
                emit(out, list(zip(ps, uv, ns)), key, f, gx, gy)
            continue
        for a, b in zip(levels, levels[1:]):
            poly = clip(list(zip(ps, uv, ns)), lambda p: a - project(p, f)[1])
            if len(poly) < 3:
                continue
            poly = clip(poly, lambda p: project(p, f)[1] - b)
            if len(poly) < 3:
                continue
            mid = (a + b) / 2
            for j, (lo, hi, slope, intercept) in enumerate(seams):
                value = max(lo, min(hi, slope * mid + intercept))
                v0, v1 = (0, value) if value in (lo, hi) else (slope, intercept)
                sign = 1 if index <= j else -1
                poly = clip(
                    poly,
                    lambda p, v0=v0, v1=v1, sign=sign: sign
                    * (project(p, f)[0] - v0 * project(p, f)[1] - v1),
                )
                if len(poly) < 3:
                    break
            if len(poly) >= 3:
                emit(out, poly, key, f, gx, gy)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert (
        hashlib.sha256(image.tobytes()).hexdigest()
        == HASHES[int(name.rsplit("_", 1)[1])]
    ), "Original source drift"
    art = dict(source_art or {})
    art[name] = (values, image)
    assert NAMES <= art.keys(), "Both complete original facing assemblies are required"
    for n in NAMES:
        assert (
            hashlib.sha256(art[n][1].tobytes()).hexdigest()
            == HASHES[int(n.rsplit("_", 1)[1])]
        )
    f = "S" if name in GROUPS["S"] else "E"
    index = GROUPS[f].index(name)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    m = geometry(f)
    materials(images, m, art)
    painted = paint(m, images, f)
    out = partition(painted, m, f, index, gx, gy)
    assert out.triangles() <= 5000, (name, out.triangles())
    return (
        out,
        "Ornate bowed-pedestal wooden director desk with central knee opening, original vintage typewriter, curved green banker lamp and crouching ring-tailed raccoon display",
    )
