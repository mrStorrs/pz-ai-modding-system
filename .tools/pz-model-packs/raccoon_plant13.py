"""Original multi-cane Plant13 with finite lanceolate foliage and an open white pot."""

import math
from collections import deque
from PIL import Image, ImageEnhance, ImageFilter
from model_geometry import Mesh


def face(m, pts, key, uv=None):
    m.face(pts, key, uv or [(0.5, 0.5)] * len(pts))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normal(ps):
    v = [ps[1][j] - ps[0][j] for j in range(3)]
    w = [ps[2][j] - ps[0][j] for j in range(3)]
    n = cross(v, w)
    ll = math.sqrt(sum(q * q for q in n))
    return tuple(q / ll for q in n)


def outward(m):
    edges = {}
    adj = [set() for _ in m.faces]
    for i, (ps, k, u) in enumerate(m.faces):
        for a, b in zip(ps, ps[1:] + ps[:1]):
            edges.setdefault(tuple(sorted((a, b))), []).append(i)
    for ids in edges.values():
        for i in ids:
            adj[i].update(j for j in ids if j != i)
    seen = set()
    for start in range(len(m.faces)):
        if start in seen:
            continue
        todo = [start]
        seen.add(start)
        ids = []
        while todo:
            i = todo.pop()
            ids.append(i)
            for j in adj[i]:
                if j not in seen:
                    seen.add(j)
                    todo.append(j)
        vol = 0
        for i in ids:
            ps, k, u = m.faces[i]
            for j in range(1, len(ps) - 1):
                vol += sum(ps[0][a] * cross(ps[j], ps[j + 1])[a] for a in range(3)) / 6
        if vol < 0:
            for i in ids:
                ps, k, u = m.faces[i]
                m.faces[i] = (ps[::-1], k, u[::-1])


def shell(m, rows, key, cap=True):
    if cap:
        face(m, rows[0][::-1], key)
        face(m, rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], key)


def fill_seed(im, valid):
    w, h = im.size
    queue = deque()
    seen = set()
    for y in range(h):
        for x in range(w):
            if valid(x, y):
                queue.append((x, y))
                seen.add((x, y))
    if not queue:
        raise ValueError("No physical surface finish seeds")
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < w and 0 <= yy < h and (xx, yy) not in seen:
                im.putpixel((xx, yy), im.getpixel((x, y)))
                seen.add((xx, yy))
                queue.append((xx, yy))
    return im


def crease_normals(m):
    adjacency = {}
    normals = []
    for ps, k, u in m.faces:
        n = normal(ps)
        normals.append(n)
        for p in ps:
            adjacency.setdefault(p, []).append(n)
    for i, (ps, k, u) in enumerate(m.faces):
        base = normals[i]
        ns = []
        for p in ps:
            candidates = [
                n for n in adjacency[p] if sum(n[j] * base[j] for j in range(3)) > 0.7
            ]
            n = tuple(sum(q[j] for q in candidates) for j in range(3))
            ll = math.sqrt(sum(q * q for q in n))
            ns.append(tuple(q / ll for q in n))
        m.face_normals[i] = ns


PREFIX = "plant13_"
NAMES = {"shisan_rpd4_35"}
K = 78.383666
CX = 0.0390625
CY = -0.0390625
SOIL = 0.375
PALETTE = {
    "pot": (232, 231, 222),
    "soil": (64, 48, 26),
    "wood": (155, 144, 106),
    "node": (185, 174, 128),
    "leaf": (25, 82, 16),
}


def project(p):
    x, y, z = p
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - K * z)


def invert(px, py, z):
    return ((py + px / 2 - 256 + K * z) / 64, (py - px / 2 - 192 + K * z) / 64, z)


def unit(v):
    length = math.sqrt(sum(q * q for q in v))
    return tuple(q / length for q in v)


def add(a, b, scale=1):
    return tuple(a[j] + scale * b[j] for j in range(3))


def source_canvas(values, image):
    out = Image.new("RGBA", (128, 256))
    out.alpha_composite(image, (values[4], values[5]))
    return out


HUBS = [
    invert(70, 90, 1.70),
    invert(86, 85, 1.82),
    invert(78, 115, 1.38),
    invert(55, 146, 0.96),
    invert(65, 163, 0.78),
    invert(92, 156, 0.94),
]
STEMS = [
    [(0.123, -0.017, 0.315), (0.08, -0.038, 1.0), HUBS[0]],
    [(0.092, 0.014, 0.315), invert(74, 125, 1.30), HUBS[1]],
    [(-0.050, 0.028, 0.315), (-0.082, 0.028, 0.67), HUBS[3]],
    [(0.061, 0.045, 0.315), (0.037, 0.020, 0.56), HUBS[4]],
    [(0.100, -0.150, 0.315), (0.205, -0.142, 0.64), HUBS[5]],
    [
        invert(74, 125, 1.30),
        add(
            invert(74, 125, 1.30),
            tuple(HUBS[2][j] - invert(74, 125, 1.30)[j] for j in range(3)),
            0.5,
        ),
        HUBS[2],
    ],
]
RADII = [
    (0.016, 0.012),
    (0.015, 0.011),
    (0.014, 0.010),
    (0.012, 0.009),
    (0.009, 0.0065),
    (0.009, 0.007),
]
LEAF_SPECS = [
    [
        (63, 72, 3.5, 0.10, -10),
        (55, 85, 5.5, -0.08, 20),
        (48, 103, 2.4, 0.16, -35),
        (65, 109, 3.5, -0.12, 5),
        (77, 113, 4.5, 0.06, 40),
        (84, 93, 5.2, -0.14, 10),
        (80, 78, 3.8, 0.18, -20),
        (72, 82, 2.5, -0.18, 25),
    ],
    [
        (77, 71, 2.5, 0.08, 30),
        (84, 71, 2, -0.15, -20),
        (90, 73, 2.5, -0.10, 15),
        (95, 80, 3, 0.12, -15),
        (104, 86, 2.3, -0.14, 20),
        (93, 87, 2.5, 0.18, -30),
        (88, 96, 2.3, -0.10, 10),
        (78, 94, 2.8, 0.12, -25),
        (74, 86, 2.2, -0.16, 30),
        (72, 73, 1.8, 0.10, -10),
    ],
    [
        (67, 112, 2.8, 0.08, 15),
        (67, 120, 3.2, -0.14, -20),
        (69, 130, 2.7, 0.16, 30),
        (80, 133, 2.4, -0.10, 10),
        (85, 128, 2.8, 0.10, -30),
        (90, 119, 2.6, -0.16, 40),
        (93, 110, 2.3, 0.12, -10),
        (85, 113, 3.8, -0.12, 15),
        (85, 102, 2.2, 0.14, -30),
        (74, 106, 3, -0.08, 20),
    ],
    [
        (43, 141, 2.8, 0.08, 10),
        (37, 148, 2.3, -0.12, -20),
        (43, 161, 2.1, 0.10, 30),
        (46, 166, 1.5, -0.10, -15),
        (48, 131, 1.7, 0.13, 20),
        (53, 135, 2.2, -0.15, -20),
        (58, 135, 2.7, 0.10, 15),
        (63, 140, 3.5, -0.14, -30),
        (65, 149, 3, 0.14, 25),
        (62, 160, 2.7, -0.10, 15),
        (59, 174, 3, 0.12, -20),
        (55, 161, 2.5, -0.10, 30),
    ],
    [
        (60, 145, 2.5, 0.08, 20),
        (66, 148, 3, -0.12, -20),
        (73, 154, 2.9, 0.10, 10),
        (72, 160, 3.3, -0.10, 30),
        (72, 170, 2.2, 0.12, -25),
        (67, 179, 2.4, -0.13, 20),
        (60, 177, 2.5, 0.10, 15),
        (59, 169, 2, -0.10, -20),
        (60, 158, 2.5, 0.12, 10),
    ],
    [
        (79, 145, 2.5, 0.08, -10),
        (82, 152, 3, -0.12, 20),
        (79, 161, 2.4, 0.14, -30),
        (82, 167, 2.8, -0.10, 20),
        (88, 164, 3.2, 0.10, -15),
        (85, 182, 2, -0.13, 30),
        (91, 174, 2.8, 0.12, -10),
        (96, 179, 2.2, -0.12, 20),
        (99, 170, 2.6, 0.12, -30),
        (104, 162, 2.4, -0.12, 15),
        (100, 153, 2.8, 0.12, -20),
        (98, 146, 2.3, -0.10, 25),
        (90, 149, 3, 0.10, -15),
    ],
]

LEAF_FITS = [
    [1.25, 0.0, -1.0, 0.0, 0.0],
    [1.5, 0.0, 0.0, 1, 1.0],
    [1.125, 1.0, 1.5, 2.5, 2],
    [1.75, 1.5, 0.0, 1.0, 2],
    [2.375, 4, 1.0, 2, 0.0],
    [2.0, 4, 1.0, 2, 1],
    [1.875, 2.0, 1.0, 0.0, -2],
    [1.375, 0.0, 0.0, -0.5, -1.0],
    [1.375, 1.0, -2.0, 2, 1.0],
    [1.25, 0.0, -1.0, 1.0, 0.0],
    [1.75, 0.0, -1.5, -0.5, 1.5],
    [1.125, -2.0, -2.0, 1.0, -1.0],
    [2.5, 1.0, -1.0, -1, 0.0],
    [1.625, 0.0, 1.0, 0.0, 2],
    [1.5, 0.0, 0.0, -1.0, 2],
    [1.5, 0.0, 0.0, 0.0, 0.0],
    [1.5, 0.0, 0.0, 0.0, 1.0],
    [1.375, 1.0, -1.0, 1.0, -1.0],
    [1.0, -1.0, 0.0, -1.0, 0.0],
    [1.875, 0.0, 0.0, 0.0, -0.5],
    [1.25, -1.0, -1.5, 0.0, -0.5],
    [0.9750000000000001, -1.0, 1.0, 2, -2],
    [1.125, 0.0, 0.0, -2, 2],
    [1.5, 0.0, 1.0, -2, 0.0],
    [1.5, 0.0, 1.0, 0.0, 1.0],
    [1.375, 0.0, 0.0, 1.0, -2],
    [1.25, 1.0, 3.0, 1.0, -2],
    [1.75, -1.0, 1.0, -1.0, -1.0],
    [2.0, -3.0, 1.0, -2, 0.0],
    [1.5, 2.0, 1.0, 1.0, 0.0],
    [1.5, -0.5, -1.0, 0.5, -1.0],
    [0.875, 1.0, 0.0, -0.5, -0.5],
    [1.625, -3.0, 2.0, 0.0, 1.0],
    [0.75, -3.0, 0.0, -1.0, 0.0],
    [1.6, 3.0, 0.0, 2, -2],
    [2.8, 5, -0.5, 2.5, -2.5],
    [2.375, 1.5, 0.0, 1.5, 0.5],
    [1.375, 1.0, -1.0, 0.0, 2],
    [1.75, 0.0, 1.0, 2, 2],
    [1.25, -1.5, 0.0, 0.0, 1.0],
    [1.0, 2.0, -2.0, 1.0, -1.0],
    [2.0, 3.0, 0.0, 1.0, -2],
    [1.375, 1.0, 3.0, -1.0, 0.0],
    [2.25, 3.0, 1.0, 1.0, 0.0],
    [0.875, 0.0, 0.0, -1.5, -1.5],
    [0.6, 2.0, 0.0, 0.0, -0.5],
    [1.0, -4, -1.0, 0.0, -2],
    [0.6, 2.0, 1.0, 0.0, 0.0],
    [1.25, 0.0, 0.0, 0.0, 0.0],
    [1.5, 0.0, 0.5, -0.5, 0.0],
    [1.25, 1.0, 2.0, -2, 1.0],
    [1.25, -1.0, 1.0, 0.0, 0.0],
    [1.5, -1.0, 1.0, 1.0, 1.0],
    [1.0, 0.0, 0.0, 0.0, 2],
    [1.6, 0.0, -0.5, 2, 1.0],
    [1.25, 1.0, 2.0, 0.0, -1.0],
    [1.75, 0.5, 2.0, 1.0, -1],
    [1.25, 1.0, 0.5, 0.0, -2],
    [0.975, -1.5, 0.0, -1.5, 0.5],
    [2.125, -1.0, 0.0, 2, 2],
    [1.5, 1.0, 0.0, -1.5, 1],
    [2.25, 1.0, -3.0, -1.5, -1.0],
]


def pot(m, key):
    n = 32
    profile = [
        (0.0, 0.130),
        (0.04, 0.135),
        (0.29, 0.146),
        (0.35, 0.162),
        (0.355, 0.176),
        (0.38, 0.183),
        (0.402, 0.176),
        (0.410, 0.163),
        (0.402, 0.151),
        (0.382, 0.147),
        (0.35, 0.147),
        (0.05, 0.116),
    ]
    rows = []
    for row, (z, r) in enumerate(profile):
        ring = []
        for i in range(n):
            theta = i * math.tau / n
            zz = z
            if row == 0:
                a = abs((theta - math.radians(25) + math.pi) % math.tau - math.pi)
                if a < math.radians(13):
                    zz = 0.029 * math.cos(a / math.radians(13) * math.pi / 2)
            ring.append((CX + r * math.cos(theta), CY + r * math.sin(theta), zz))
        rows.append(ring)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            face(m, [a[i], a[j], b[j], b[i]], key)
    face(m, rows[-1], key)
    innerfoot = [
        (
            CX + 0.115 * math.cos(i * math.tau / n),
            CY + 0.115 * math.sin(i * math.tau / n),
            rows[0][i][2],
        )
        for i in range(n)
    ]
    for i in range(n):
        j = (i + 1) % n
        face(m, [rows[0][j], rows[0][i], innerfoot[i], innerfoot[j]], key)
        face(m, [(CX, CY, 0.015), innerfoot[j], innerfoot[i]], key)


def soil(m, key):
    n = 32
    a = [
        (
            CX + 0.113 * math.cos(i * math.tau / n),
            CY + 0.113 * math.sin(i * math.tau / n),
            0.05,
        )
        for i in range(n)
    ]
    b = [
        (
            CX + 0.145 * math.cos(i * math.tau / n),
            CY + 0.145 * math.sin(i * math.tau / n),
            SOIL,
        )
        for i in range(n)
    ]
    face(
        m,
        a[::-1],
        key,
        [(0.5 + (x - CX) / 0.29, 0.5 + (y - CY) / 0.29) for x, y, z in a],
    )
    face(m, b, key, [(0.5 + (x - CX) / 0.29, 0.5 + (y - CY) / 0.29) for x, y, z in b])
    for i in range(n):
        j = (i + 1) % n
        face(
            m,
            [a[i], a[j], b[j], b[i]],
            key,
            [
                (0.5 + (p[0] - CX) / 0.29, 0.5 + (p[1] - CY) / 0.29)
                for p in (a[i], a[j], b[j], b[i])
            ],
        )


def stem_frame(points, index):
    before = points[max(0, index - 1)]
    after = points[min(len(points) - 1, index + 1)]
    direction = unit(tuple(after[j] - before[j] for j in range(3)))
    ref = (1, 0, 0)
    u = unit(
        tuple(
            ref[j] - sum(ref[k] * direction[k] for k in range(3)) * direction[j]
            for j in range(3)
        )
    )
    v = cross(direction, u)
    return u, v


def stem(m, key, points, radii):
    rows = []
    n = 8
    for j, p in enumerate(points):
        r = radii[0] + (radii[1] - radii[0]) * j / (len(points) - 1)
        u, v = stem_frame(points, j)
        rows.append(
            [
                add(
                    add(p, u, r * math.cos(i * math.tau / n)),
                    v,
                    r * math.sin(i * math.tau / n),
                )
                for i in range(n)
            ]
        )
    face(m, rows[0][::-1], key)
    face(m, rows[-1], key)
    for ri, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(n):
            j = (i + 1) % n
            face(
                m,
                [a[i], a[j], b[j], b[i]],
                key,
                [
                    (i / n, ri / (len(rows) - 1)),
                    ((i + 1) / n, ri / (len(rows) - 1)),
                    ((i + 1) / n, (ri + 1) / (len(rows) - 1)),
                    (i / n, (ri + 1) / (len(rows) - 1)),
                ],
            )


def leaf_template(hub, spec):
    px, py, width, depth, roll = spec
    hx, hy = project(hub)
    diff = (px - hx) / 64
    end = add(
        hub, ((depth + diff) / 2, (depth - diff) / 2, (32 * depth - (py - hy)) / K)
    )
    d = unit(tuple(end[j] - hub[j] for j in range(3)))
    w = unit(cross(d, (0, 0, 1)))
    nn = cross(d, w)
    angle = math.radians(roll)
    w = unit(tuple(w[j] * math.cos(angle) + nn[j] * math.sin(angle) for j in range(3)))
    nn = unit(cross(d, w))
    if nn[2] < 0:
        w = tuple(-q for q in w)
        nn = tuple(-q for q in nn)
    screen_w = (64 * (w[0] - w[1]), 32 * (w[0] + w[1]) - K * w[2])
    screen_d = (px - hx, py - hy)
    perp = (-screen_d[1], screen_d[0])
    length = math.hypot(*perp)
    scale = abs((screen_w[0] * perp[0] + screen_w[1] * perp[1]) / length)
    if scale < 25:
        target = unit(cross(d, (0.612372, 0.612372, 0.5)))
        if sum(w[j] * target[j] for j in range(3)) < 0:
            target = tuple(-q for q in target)
        w = unit(add(w, target, 0.8))
        nn = unit(cross(d, w))
        screen_w = (64 * (w[0] - w[1]), 32 * (w[0] + w[1]) - K * w[2])
        scale = abs((screen_w[0] * perp[0] + screen_w[1] * perp[1]) / length)
    half = min(0.085, width / (2 * max(scale, 15)))
    rows = []
    fractions = [0, 0.23, 0.55, 0.82, 1]
    factors = [0.045, 0.65, 1, 0.57, 0.014]
    for t, f in zip(fractions, factors):
        c = tuple(hub[j] * (1 - t) + end[j] * t for j in range(3))
        c = add(c, (0, 0, 1), 0.008 * 4 * t * (1 - t))
        ww = half * f
        ridge = 0.0007 + ww * 0.10
        rows.append(
            [add(c, w, -ww), add(c, nn, ridge), add(c, w, ww), add(c, nn, -0.0007)]
        )
    return rows


def foliage(m, records):
    leaf_index = 0
    for crown, (hub, specs) in enumerate(zip(HUBS, LEAF_SPECS)):
        for spec in specs:
            key = PREFIX + f"leaf_{leaf_index}"
            fit = LEAF_FITS[leaf_index]
            spec = list(spec)
            spec[0] += fit[3]
            spec[1] += fit[4]
            spec[2] *= fit[0]
            rows = leaf_template(hub, spec)
            for ri, row in enumerate(rows):
                t = [0, 0.23, 0.55, 0.82, 1][ri]
                f = 4 * t * (1 - t)
                delta = (fit[1] * f / 128, -fit[1] * f / 128, -fit[2] * f / K)
                rows[ri] = [add(p, delta) for p in row]
            face(m, rows[0][::-1], key, [(0, 0), (0, 0.5), (0, 1), (0, 0.5)])
            face(m, rows[-1], key, [(1, 0), (1, 0.5), (1, 1), (1, 0.5)])
            for ri, (a, b) in enumerate(zip(rows, rows[1:])):
                for j in range(4):
                    jj = (j + 1) % 4
                    vs = [0, 0.5, 1, 0.5]
                    face(
                        m,
                        [a[j], a[jj], b[jj], b[j]],
                        key,
                        [
                            (ri / 4, vs[j]),
                            (ri / 4, vs[jj]),
                            ((ri + 1) / 4, vs[jj]),
                            ((ri + 1) / 4, vs[j]),
                        ],
                    )
            records[key] = (rows, crown)
            leaf_index += 1


def visible(m):
    width, height = 128, 256
    depth = [-1e9] * (width * height)
    ids = [None] * (width * height)
    camera = (0.6123724357, 0.6123724357, 0.5)
    for ps, key, uv in m.faces:
        nn = normal(ps)
        if sum(nn[j] * camera[j] for j in range(3)) <= 0:
            continue
        points = [project(p) + (sum(p[j] * camera[j] for j in range(3)),) for p in ps]
        for j in range(1, len(points) - 1):
            a, b, c = points[0], points[j], points[j + 1]
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-12:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(height, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(width, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    bb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < -1e-7:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    index = y * width + x
                    if z > depth[index]:
                        depth[index] = z
                        ids[index] = key
    return ids


def sample(src, p):
    x, y = project(p)
    x, y = round(x), round(y)
    if not (0 <= x < 128 and 0 <= y < 256):
        return None, None
    return src.getpixel((x, y)), y * 128 + x


def interp_rows(rows, t, v):
    ri = min(3, int(t * 4))
    f = t * 4 - ri
    a, b = rows[ri], rows[ri + 1]
    side = 0 if v <= 0.5 else 1
    s = v * 2 if side == 0 else (v - 0.5) * 2
    facing = tuple(rows[2][1][j] - rows[2][3][j] for j in range(3))
    order = (
        [0, 1, 2]
        if sum(facing[j] * (0.612372, 0.612372, 0.5)[j] for j in range(3)) >= 0
        else [0, 3, 2]
    )
    p0 = a[order[side]]
    p1 = a[order[side + 1]]
    q0 = b[order[side]]
    q1 = b[order[side + 1]]
    return tuple(
        (1 - f) * (p0[j] * (1 - s) + p1[j] * s) + f * (q0[j] * (1 - s) + q1[j] * s)
        for j in range(3)
    )


def recover(images, src, m, leaves):
    ids = visible(m)
    key = PREFIX + "pot"
    im = src.crop((50, 183, 89, 232))
    valid = set()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            at = (y + 183) * 128 + x + 50
            if (
                ids[at] == key
                and a > 128
                and min(r, g, b) > 85
                and max(r, g, b) - min(r, g, b) < 40
            ):
                im.putpixel((x, y), (r, g, b, 255))
                valid.add((x, y))
    images[PREFIX + "pot_front"] = ImageEnhance.Brightness(
        fill_seed(im, lambda x, y: (x, y) in valid)
    ).enhance(1.20)
    for fi, (ps, material, uv) in enumerate(m.faces):
        if (
            material == key
            and sum(normal(ps)[j] * (0.612372, 0.612372, 0.5)[j] for j in range(3)) > 0
        ):
            m.faces[fi] = (
                ps,
                PREFIX + "pot_front",
                [
                    (
                        max(0, min(1, (project(p)[0] - 50) / 38)),
                        max(0, min(1, (project(p)[1] - 183) / 48)),
                    )
                    for p in ps
                ],
            )
    key = PREFIX + "soil"
    im = Image.new("RGBA", (32, 32), PALETTE["soil"] + (255,))
    valid = set()
    for y in range(32):
        for x in range(32):
            p = (CX - 0.145 + 0.29 * x / 31, CY - 0.145 + 0.29 * y / 31, SOIL)
            color, at = sample(src, p)
            if color is None or ids[at] != key:
                continue
            r, g, b, a = color
            if a > 128 and r > 20 and r > g * 0.90 and g > b * 1.15 and g < 150:
                im.putpixel((x, y), (r, g, b, 255))
                valid.add((x, y))
    images[key] = ImageEnhance.Brightness(
        fill_seed(im, lambda x, y: (x, y) in valid)
    ).enhance(1.10)
    for i, (points, radii) in enumerate(zip(STEMS, RADII)):
        key = PREFIX + f"stem_{i}"
        im = Image.new("RGBA", (16, 96), PALETTE["wood"] + (255,))
        valid = set()
        for y in range(96):
            t = y / 95
            row = min(1, int(t * 2))
            f = t * 2 - row
            c = tuple(
                points[row][j] * (1 - f) + points[row + 1][j] * f for j in range(3)
            )
            r = radii[0] + t * (radii[1] - radii[0])
            u, v = stem_frame(points, row)
            for x in range(16):
                angle = x / 15 * math.tau
                p = add(add(c, u, r * math.cos(angle)), v, r * math.sin(angle))
                color, at = sample(src, p)
                if color is None or ids[at] != key:
                    continue
                rr, g, b, a = color
                if (
                    a > 128
                    and rr > g * 0.98
                    and g > b * 1.05
                    and rr > 35
                    and max(rr, g, b) < 245
                ):
                    im.putpixel((x, y), (rr, g, b, 255))
                    valid.add((x, y))
        if valid:
            im = fill_seed(im, lambda x, y: (x, y) in valid)
        images[key] = ImageEnhance.Brightness(im).enhance(1.18)
    for i, hub in enumerate(HUBS):
        key = PREFIX + f"node_{i}"
        samples = []
        pale = []
        for at, owner in enumerate(ids):
            if owner != key:
                continue
            r, g, b, a = src.getpixel((at % 128, at // 128))
            if a > 128 and max(r, g, b) > 20:
                samples.append((r, g, b))
                if r > g * 0.95 and g > b * 1.12 and max(r, g, b) > 60:
                    pale.append((r, g, b))
        samples = pale or samples
        rgb = (
            tuple(sorted(c[j] for c in samples)[len(samples) // 2] for j in range(3))
            if samples
            else PALETTE["node"]
        )
        images[key] = ImageEnhance.Brightness(
            Image.new("RGBA", (4, 4), rgb + (255,))
        ).enhance(1.15)
    for key, (rows, crown) in leaves.items():
        im = Image.new("RGBA", (32, 8), PALETTE["leaf"] + (255,))
        valid = set()
        for y in range(8):
            for x in range(32):
                p = interp_rows(rows, x / 31, y / 7)
                color, at = sample(src, p)
                if color is None or ids[at] != key:
                    continue
                r, g, b, a = color
                if a > 80 and g > 5 and g > r * 0.88 and g > b * 1.08:
                    im.putpixel((x, y), (r, g, b, 255))
                    valid.add((x, y))
        if valid:
            im = fill_seed(im, lambda x, y: (x, y) in valid)
        else:
            hx, hy = project(HUBS[crown])
            samples = []
            for yy in range(max(0, round(hy) - 12), min(256, round(hy) + 15)):
                for xx in range(max(0, round(hx) - 12), min(128, round(hx) + 13)):
                    other = ids[yy * 128 + xx]
                    if other not in leaves or leaves[other][1] != crown:
                        continue
                    r, g, b, a = src.getpixel((xx, yy))
                    if a > 80 and g > 5 and g > r * 0.88 and g > b * 1.08:
                        samples.append((r, g, b))
            rgb = (
                tuple(
                    round(sum(c[j] for c in samples) / len(samples)) for j in range(3)
                )
                if samples
                else PALETTE["leaf"]
            )
            im = Image.new("RGBA", (4, 4), rgb + (255,))
        images[key] = ImageEnhance.Brightness(
            im.filter(ImageFilter.GaussianBlur(0.65))
        ).enhance(1.50)


def build(images, values, image):
    for label, rgb in PALETTE.items():
        images.setdefault(PREFIX + label, Image.new("RGBA", (4, 4), rgb + (255,)))
    m = Mesh()
    pot(m, PREFIX + "pot")
    soil(m, PREFIX + "soil")
    for i, (points, radii) in enumerate(zip(STEMS, RADII)):
        stem(m, PREFIX + f"stem_{i}", points, radii)
    for i, hub in enumerate(HUBS):
        stem(
            m,
            PREFIX + f"node_{i}",
            [add(hub, (0, 0, 1), -0.014), add(hub, (0, 0, 1), 0.010)],
            (0.012, 0.010),
        )
    records = {}
    foliage(m, records)
    outward(m)
    recover(images, source_canvas(values, image), m, records)
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            qs = [ps[0], ps[j], ps[j + 1]]
            if (
                sum(
                    q * q
                    for q in cross(
                        [qs[1][a] - qs[0][a] for a in range(3)],
                        [qs[2][a] - qs[0][a] for a in range(3)],
                    )
                )
                > 1e-18
            ):
                out.face(qs, key, [uv[0], uv[j], uv[j + 1]])
    crease_normals(out)
    return out


_CACHE = None


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    global _CACHE
    if PREFIX + "pot_front" not in images or _CACHE is None:
        _CACHE = build(images, values, image)
    return (
        _CACHE,
        "Original multi-cane Plant13: finite white rolled-rim open pot with base notch and contained soil, five planted woody canes with a connected side branch, six attached leaf crowns with individually curved finite lanceolate leaves and original sampled finishes",
    )
