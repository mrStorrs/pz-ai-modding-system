"""Finite folded original flag on a grounded gold-base standard."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd4_22"
NAMES = {NAME}
PREFIX = "directors_vertical_american_flag_"
K = 78.383666
CX = 0.01484375
CY = 0.29765625
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
THICK = 0.0015
ROWS = [
    (104, 45.5, 43.0, 105),
    (120, 46.2, 38.3, 124),
    (140, 47.5, 35.0, 147),
    (160, 48.5, 33.0, 168),
    (178, 49.5, 32.5, 189),
    (185, 39.5, 31.8, 192),
    (193, 42.0, 31.4, 200),
    (200, 47.0, 32.0, 205),
    (204, 45.2, 34.0, 207),
]
COLORS = {
    "base": (231, 194, 0),
    "pole": (12, 11, 8),
    "gold": (208, 164, 0),
    "cloth": (174, 164, 149),
    "flap": (174, 164, 149),
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    q = math.sqrt(dot(a, a))
    return tuple(v / q for v in a)


def normal(ps):
    return unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))


def project(p):
    return (64 + 64 * (p[0] - p[1]), 224 + 32 * (p[0] + p[1]) - K * p[2])


def screen_point(px, py, x):
    y = x - (px - 64) / 64
    z = (224 + 32 * (x + y) - py) / K
    return (x, y, z)


def face(m, ps, k):
    for j in range(1, len(ps) - 1):
        tri = [ps[0], ps[j], ps[j + 1]]
        n = cross(sub(tri[1], tri[0]), sub(tri[2], tri[0]))
        if dot(n, n) > 1e-20:
            m.face(tri, k, [(0, 0), (1, 0), (1, 1)])


def loft(m, rows, k):
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], k)


def lathe(m, x, y, profile, k, n=32):
    rows = [
        [
            (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in profile
    ]
    loft(m, rows, k)


def tube(m, nodes, r, k, n=8):
    rows = []
    u = None
    for j, p in enumerate(nodes):
        t = unit(sub(nodes[min(j + 1, len(nodes) - 1)], nodes[max(0, j - 1)]))
        if u is None:
            u = unit(cross(t, (0, 0, 1) if abs(t[2]) < 0.9 else (0, 1, 0)))
        else:
            u = unit(tuple(u[q] - t[q] * dot(u, t) for q in range(3)))
        v = cross(t, u)
        rows.append(
            [
                tuple(
                    p[q]
                    + r
                    * (
                        u[q] * math.cos(i * math.tau / n)
                        + v[q] * math.sin(i * math.tau / n)
                    )
                    for q in range(3)
                )
                for i in range(n)
            ]
        )
    face(m, rows[0][::-1], k)
    loft(m, rows, k)
    face(m, rows[-1], k)


def blob(m, c, r, k, n=16, rings=6):
    p = Mesh()
    p.ellipsoid(*c, *r, k, n, rings)
    for ps, key, uv in p.faces:
        face(m, ps, key)


def row_point(index, u):
    py, pr, pl, pyl = ROWS[index]
    px = pr + (pl - pr) * u
    y = py + (pyl - py) * u
    x = (
        CX
        + 0.018 * math.sin(math.pi * u) * math.sin(math.pi * (0.15 + index / 8))
        + 0.014 * math.sin(3 * math.pi * u) * min(1, index / 3)
        + 0.006 * index / 8
    )
    return screen_point(px, y, x)


def main_point(v, u):
    v = max(0, min(len(ROWS) - 1, v))
    i = min(len(ROWS) - 2, int(v))
    t = v - i
    a = row_point(i, u)
    b = row_point(i + 1, u)
    return tuple(a[j] * (1 - t) + b[j] * t for j in range(3))


def cloth(m, grid, k):
    front = [[(x + THICK / 2, y, z) for x, y, z in row] for row in grid]
    back = [[(x - THICK / 2, y, z) for x, y, z in row] for row in grid]
    nv = len(grid)
    nu = len(grid[0])
    for j in range(nv - 1):
        for i in range(nu - 1):
            face(
                m,
                [front[j][i], front[j + 1][i], front[j + 1][i + 1], front[j][i + 1]],
                k,
            )
            face(m, [back[j][i + 1], back[j + 1][i + 1], back[j + 1][i], back[j][i]], k)
    boundary = (
        [(0, i) for i in range(nu)]
        + [(j, nu - 1) for j in range(1, nv)]
        + [(nv - 1, i) for i in range(nu - 2, -1, -1)]
        + [(j, 0) for j in range(nv - 2, 0, -1)]
    )
    for a, b in zip(boundary, boundary[1:] + boundary[:1]):
        j, i = a
        l, h = b
        face(m, [front[j][i], front[l][h], back[l][h], back[j][i]], k)


def flap_grid():
    root = main_point(0.1875, 0.035)
    specs = [
        (44.8, 107, 46.6, 107),
        (45.5, 120, 48.4, 120),
        (47.2, 140, 51.4, 140),
        (48.5, 160, 52.8, 160),
        (49.3, 178, 54.0, 178),
        (47.5, 184, 54.7, 188),
        (47.2, 193, 49.4, 190),
        (46.8, 200, 48.0, 198),
    ]
    grid = []
    for j, (xl, yl, xr, yr) in enumerate(specs):
        row = []
        for i in range(7):
            u = i / 6
            x = (
                root[0]
                - 0.0005
                - 0.025 * min(1, j)
                + 0.007 * math.sin(math.pi * u) * min(1, j)
            )
            row.append(screen_point(xl + (xr - xl) * u, yl + (yr - yl) * u, x))
        grid.append(row)
    return [row[::-1] for row in grid]


def geometry():
    m = Mesh()
    parts = []

    def part(label, fn):
        i = len(m.faces)
        fn()
        parts.append((label, i, len(m.faces)))

    profile = [
        (0, 0),
        (0.173, 0),
        (0.189, 0.012),
        (0.189, 0.025),
        (0.177, 0.037),
        (0.165, 0.042),
        (0.165, 0.051),
        (0.145, 0.060),
        (0.125, 0.068),
        (0.080, 0.085),
        (0.043, 0.100),
        (0.032, 0.119),
        (0.020, 0.125),
        (0, 0.125),
    ]
    part(
        "base",
        lambda: lathe(m, CX, CY, [(r * 0.98, z) for r, z in profile], "base", 48),
    )
    part(
        "pole",
        lambda: lathe(
            m,
            CX,
            CY,
            [(0, 0.110), (0.0155, 0.110), (0.0155, 1.72), (0, 1.72)],
            "pole",
            20,
        ),
    )
    part(
        "ferrule",
        lambda: lathe(
            m,
            CX,
            CY,
            [
                (0, 1.67),
                (0.020, 1.67),
                (0.026, 1.685),
                (0.026, 1.715),
                (0.017, 1.725),
                (0.014, 1.75),
                (0.021, 1.755),
                (0.021, 1.765),
                (0.011, 1.775),
                (0, 1.775),
            ],
            "gold",
            24,
        ),
    )
    part(
        "finialcore",
        lambda: lathe(
            m,
            CX,
            CY,
            [
                (0, 1.758),
                (0.012, 1.758),
                (0.023, 1.78),
                (0.030, 1.80),
                (0.028, 1.82),
                (0.015, 1.84),
                (0.011, 1.875),
                (0, 1.88),
            ],
            "gold",
            24,
        ),
    )
    part(
        "finialhead",
        lambda: blob(
            m, (CX + 0.002, CY + 0.010, 1.919), (0.013, 0.015, 0.019), "gold", 16, 6
        ),
    )
    part(
        "finialneck",
        lambda: tube(
            m, [(CX, CY, 1.865), (CX + 0.002, CY + 0.01, 1.912)], 0.010, "gold", 10
        ),
    )
    part(
        "beak",
        lambda: tube(
            m,
            [(CX + 0.001, CY + 0.015, 1.922), (CX - 0.003, CY + 0.037, 1.912)],
            0.0045,
            "gold",
            8,
        ),
    )
    for side, nodes in [
        (
            "left",
            [
                (CX - 0.01, CY, 1.865),
                (CX - 0.03, CY + 0.007, 1.924),
                (CX - 0.035, CY + 0.020, 1.865),
            ],
        ),
        (
            "right",
            [
                (CX + 0.01, CY, 1.865),
                (CX + 0.035, CY - 0.01, 1.909),
                (CX + 0.055, CY - 0.012, 1.820),
            ],
        ),
    ]:
        part("wing", lambda nodes=nodes: tube(m, nodes, 0.008, "gold", 8))
    grid = [[row_point(j, i / 12) for i in range(13)] for j in range(len(ROWS))]
    part("cloth", lambda: cloth(m, grid, "cloth"))
    part("returnfold", lambda: cloth(m, flap_grid(), "flap"))
    part(
        "hoistedge",
        lambda: tube(m, [row_point(j, 0) for j in range(5)], 0.0035, "gold", 8),
    )
    part(
        "foldedge",
        lambda: tube(
            m,
            [
                (x + 0.0025, y, z)
                for x, y, z in [row_point(4, i / 10 * 0.65) for i in range(11)]
            ],
            0.008,
            "gold",
            8,
        ),
    )
    part(
        "hem",
        lambda: tube(
            m,
            [
                (x + 0.0015, y, z)
                for x, y, z in [row_point(8, i / 12) for i in range(13)]
            ],
            0.006,
            "gold",
            8,
        ),
    )
    for label, a, b in parts:
        if label in ["cloth", "returnfold"]:
            continue
        sums = {}
        for ps, k, uv in m.faces[a:b]:
            n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
            for p in ps:
                acc = sums.setdefault(p, [0, 0, 0])
                for j in range(3):
                    acc[j] += n[j]
        for i in range(a, b):
            ps, k, uv = m.faces[i]
            flat = normal(ps)
            ns = [unit(sums[p]) for p in ps]
            m.face_normals[i] = ns if all(dot(flat, n) > 0 for n in ns) else [flat] * 3
    for i, (ps, k, uv) in enumerate(m.faces):
        if i not in m.face_normals:
            m.face_normals[i] = [normal(ps)] * 3
    m.parts = parts
    return m


def raster(m):
    labels = [None] * (128 * 256)
    shades = [1.0] * (128 * 256)
    depth = [-1e20] * (128 * 256)
    for fi, (ps, k, uv) in enumerate(m.faces):
        if dot(normal(ps), CAM) <= 0:
            continue
        pp = [
            project(p) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(n, LIGHT)))
            for p, n in zip(ps, m.face_normals[fi])
        ]
        a, b, c = pp
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        for y in range(
            max(0, math.floor(min(p[1] for p in pp))),
            min(256, math.ceil(max(p[1] for p in pp)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(p[0] for p in pp))),
                min(128, math.ceil(max(p[0] for p in pp)) + 1),
            ):
                aa = (
                    (b[1] - c[1]) * (x + 0.5 - c[0]) + (c[0] - b[0]) * (y + 0.5 - c[1])
                ) / den
                bb = (
                    (c[1] - a[1]) * (x + 0.5 - c[0]) + (a[0] - c[0]) * (y + 0.5 - c[1])
                ) / den
                cc = 1 - aa - bb
                if min(aa, bb, cc) < -1e-8:
                    continue
                d = aa * a[2] + bb * b[2] + cc * c[2]
                i = y * 128 + x
                if d > depth[i]:
                    depth[i] = d
                    labels[i] = k
                    shades[i] = aa * a[3] + bb * b[3] + cc * c[3]
    return labels, shades


def materials(images, values, im, m):
    if PREFIX + "cloth" in images:
        return
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(im, (values[4], values[5]))
    labels, shade = raster(m)
    for kind, base in COLORS.items():
        known = {}
        todo = deque()
        for i, label in enumerate(labels):
            if label != kind:
                continue
            x, y = i % 128, i // 128
            r, g, b, a = src.getpixel((x, y))
            if a < 60:
                continue
            if kind in ["cloth", "flap"] and not (
                (b > r * 0.9 and b > 40)
                or (r > 70 and r > g * 1.5 and r > b * 1.5)
                or (min(r, g, b) > 80 and max(r, g, b) - min(r, g, b) < 90)
            ):
                continue
            if kind in ["gold", "base"] and not (
                r > 60 and g > 40 and b < min(r, g) * 0.8
            ):
                continue
            if kind == "pole" and not (
                max(r, g, b) < 45
                and abs(r - g) < 15
                and abs(g - b) < 15
                and r >= 0.65 * b
            ):
                continue
            known[x, y] = tuple(min(255, round(c / shade[i])) for c in [r, g, b]) + (
                255,
            )
            todo.append((x, y))
        seeds = list(known)
        if not seeds:
            images[PREFIX + kind] = Image.new("RGBA", (2, 2), base + (255,))
            images[PREFIX + kind].info.update(rect=None, source_seeds=[])
            continue
        xs = [x for x, y in seeds]
        ys = [y for x, y in seeds]
        rect = (min(xs) - 1, min(ys) - 1, max(xs) + 2, max(ys) + 2)
        while todo:
            x, y = todo.popleft()
            for q in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                if (
                    rect[0] <= q[0] < rect[2]
                    and rect[1] <= q[1] < rect[3]
                    and q not in known
                ):
                    known[q] = known[x, y]
                    todo.append(q)
        tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
        tex.putdata(
            [
                known[x, y]
                for y in range(rect[1], rect[3])
                for x in range(rect[0], rect[2])
            ]
        )
        tex.info.update(rect=rect, source_seeds=seeds)
        images[PREFIX + kind] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    m = geometry()
    materials(images, values, image, m)
    out = Mesh()
    for i, (ps, kind, uv) in enumerate(m.faces):
        key = PREFIX + kind
        rect = images[key].info["rect"]
        if rect:
            x0, y0, x1, y1 = rect
            uv = [
                (
                    max(0, min(1, (project(p)[0] - x0 - 0.5) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0 - 0.5) / (y1 - y0 - 1))),
                )
                for p in ps
            ]
        else:
            uv = [(0.5, 0.5)] * 3
        out.face(ps, key, uv, m.face_normals[i])
    return (
        out,
        "Freestanding original American flag draped in finite folded cloth and return flap with gold edging, black staff, gold ornamental finial and real grounded concentric base",
    )
