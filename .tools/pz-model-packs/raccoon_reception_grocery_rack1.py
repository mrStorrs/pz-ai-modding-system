"""Two-view measured storage rack with finite stocked contents and exclusive cells."""

import math
import hashlib
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

P = "reception_grocery_rack1_"
NAMES = {f"shisan_rpd4_{i}" for i in range(76, 80)}
GROUPS = {
    "S": ("shisan_rpd4_76", "shisan_rpd4_77"),
    "E": ("shisan_rpd4_79", "shisan_rpd4_78"),
}
SOURCE = {
    "shisan_rpd4_76": (
        (245, 163, 110, 217, 13, 32, 128, 256),
        "b25a03d1b165a7838941b1013456260bab09176fd7d1fa4db790e3c61335bbf2",
    ),
    "shisan_rpd4_77": (
        (614, 0, 107, 222, 9, 28, 128, 256),
        "f035743ca833f92b47aae10d2afc8671309c4196930dceb68455566899cacd2e",
    ),
    "shisan_rpd4_78": (
        (504, 0, 108, 214, 9, 35, 128, 256),
        "744e66ed516df73387bddef53a0ca781fcf0dd6a45ecce7e8923960c89e9a1a2",
    ),
    "shisan_rpd4_79": (
        (680, 224, 103, 226, 11, 23, 128, 256),
        "78cfaa9c356e95f6c0eafc99b0ce181e0054fe38e0d0f54e8ef8ebfcca8eab3e",
    ),
}
K = 78.383666
CAM = {"S": (0.6123724357, 0.6123724357, 0.5), "E": (-0.6123724357, 0.6123724357, 0.5)}
LIGHT = (0.3, 0.4, 0.8660254)
COMPENSATE = True


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return tuple(
        a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
        for j in range(3)
    )


def unit(v):
    d = math.sqrt(dot(v, v))
    assert d > 1e-12
    return tuple(x / d for x in v)


def normal(ps):
    return unit(
        cross(
            [ps[1][j] - ps[0][j] for j in range(3)],
            [ps[2][j] - ps[0][j] for j in range(3)],
        )
    )


def project(p, view="S"):
    x, y, z = p
    return (
        (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)
        if view == "S"
        else (64 + 64 * (x + y), 256 + 32 * (y - x) - K * z)
    )


def lit(n, view):
    nn = n if view == "S" else (n[1], -n[0], n[2])
    return 0.65 + 0.35 * max(0, dot(nn, LIGHT))


def face(m, ps, k):
    for i in range(1, len(ps) - 1):
        m.face([ps[0], ps[i], ps[i + 1]], k)


def bridge(m, a, b, k):
    for i in range(len(a)):
        j = (i + 1) % len(a)
        face(m, [a[i], a[j], b[j], b[i]], k)


def loft(m, rows, k, topkind=None):
    face(m, rows[0][::-1], k)
    for a, b in zip(rows, rows[1:]):
        bridge(m, a, b, k)
    face(m, rows[-1], topkind or k)


def box(m, x0, x1, y0, y1, z0, z1, k):
    a = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    b = [(x, y, z1) for x, y, z in a]
    loft(m, [a, b], k)


def shelf(m, x0, x1, y0, y1, top, k):
    z0 = top - 0.045
    z1 = top - 0.006
    rim = 0.012
    outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inner = [
        (x0 + rim, y0 + rim),
        (x1 - rim, y0 + rim),
        (x1 - rim, y1 - rim),
        (x0 + rim, y1 - rim),
    ]
    ot = [(x, y, top) for x, y in outer]
    ob = [(x, y, z0) for x, y in outer]
    it = [(x, y, z1) for x, y in inner]
    ib = [(x, y, z0) for x, y in inner]
    face(m, ot, k)
    bridge(m, ob, ot, k)
    for i in range(4):
        j = (i + 1) % 4
        face(m, [ob[i], ib[i], ib[j], ob[j]], k)
    bridge(m, it, ib, k)
    face(m, it[::-1], k)


def ring(cx, cy, z, hx, hy, e=0.12):
    return [
        (cx + hx * s, cy + hy * t, z)
        for s, t in [
            (-1 + e, -1),
            (1 - e, -1),
            (1, -1 + e),
            (1, 1 - e),
            (1 - e, 1),
            (-1 + e, 1),
            (-1, 1 - e),
            (-1, -1 + e),
        ]
    ]


def rounded(m, c, d, h, k):
    x, y, z = c
    hx, hy = d
    loft(
        m,
        [
            ring(x, y, z, hx * 0.95, hy * 0.95),
            ring(x, y, z + 0.012, hx, hy),
            ring(x, y, z + h - 0.012, hx, hy),
            ring(x, y, z + h, hx * 0.95, hy * 0.95),
        ],
        k,
    )


def carton(m, c, u, v, h, k, soft=False):
    n = (0, 0, 1)
    q = 0.065
    e = 0.04
    outline = [
        (-1 + e, -1),
        (1 - e, -1),
        (1, -1 + e),
        (1, -q),
        (1, 0),
        (1, q),
        (1, 1 - e),
        (1 - e, 1),
        (0, 1),
        (-1 + e, 1),
        (-1, 1 - e),
        (-1, q),
        (-1, 0),
        (-1, -q),
        (-1, -1 + e),
    ]

    def point(s, t, z, scale=1):
        return (
            c[0] + u[0] * s * scale + v[0] * t * scale,
            c[1] + u[1] * s * scale + v[1] * t * scale,
            c[2] + z,
        )

    levels = (
        [(0, 0.96), (0.115, 1.04), (h - 0.025, 1.02), (h, 0.96)]
        if soft
        else [(0, 1), (h, 1)]
    )
    rows = []
    for j, (z, scale) in enumerate(levels):
        rows.append(
            [
                point(
                    s,
                    t,
                    (
                        z - (0.008 if soft else 0.003) * max(0, 1 - abs(t) / q)
                        if j == len(levels) - 1
                        else z
                    ),
                    scale,
                )
                for s, t in outline
            ]
        )
    for i in range(len(outline)):
        m.face(
            [point(0, 0, 0), rows[0][(i + 1) % len(outline)], rows[0][i]], k + "_body"
        )
    top = point(0, 0, h - (0.008 if soft else 0.003), levels[-1][1])
    for i in range(len(outline)):
        m.face([top, rows[-1][i], rows[-1][(i + 1) % len(outline)]], k + "_top")
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        bridge(m, a, b, k + ("_blue" if soft and i == 0 else "_body"))


def angle(m, x, y, sx, sy, k):
    w = 0.058
    t = 0.009
    xs = [0, t, 0.026, 0.036, w]
    height = 2.065
    zs = [0, height]
    holes = []
    for i in range(16):
        a = 0.135 + i * 0.115
        b = a + 0.014
        holes.append((a, b))
        zs.extend([a, b])
    zs = sorted(zs)

    def p(a, b, z):
        return (x + sx * a, y + sy * b, z)

    def f(ps):
        if sx * sy < 0:
            ps = ps[::-1]
        face(m, ps, k)

    for z0, z1 in zip(zs, zs[1:]):
        hole = any(a <= (z0 + z1) / 2 <= b for a, b in holes)
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            if i == 2 and hole:
                continue
            f([p(a, 0, z0), p(b, 0, z0), p(b, 0, z1), p(a, 0, z1)])
            if a >= t:
                f([p(b, t, z0), p(a, t, z0), p(a, t, z1), p(b, t, z1)])
        for (a, b), (c, d) in [
            ((w, 0), (w, t)),
            ((t, t), (t, w)),
            ((t, w), (0, w)),
            ((0, w), (0, t)),
            ((0, t), (0, 0)),
        ]:
            f([p(a, b, z0), p(c, d, z0), p(c, d, z1), p(a, b, z1)])
    for z, reverse in [(0, True), (height, False)]:
        for a, b in zip(xs, xs[1:]):
            ps = [p(a, 0, z), p(b, 0, z), p(b, t, z), p(a, t, z)]
            f(ps[::-1] if reverse else ps)
        ps = [p(0, t, z), p(t, t, z), p(t, w, z), p(0, w, z)]
        f(ps[::-1] if reverse else ps)
    for a, b in holes:
        for ps in [
            [p(0.026, 0, a), p(0.026, t, a), p(0.036, t, a), p(0.036, 0, a)],
            [p(0.036, 0, b), p(0.036, t, b), p(0.026, t, b), p(0.026, 0, b)],
            [p(0.026, 0, b), p(0.026, t, b), p(0.026, t, a), p(0.026, 0, a)],
            [p(0.036, 0, a), p(0.036, t, a), p(0.036, t, b), p(0.036, 0, b)],
        ]:
            f(ps[::-1])


def tube(m, path, r, k, sides=6):
    rows = []
    for i, p in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(len(path) - 1, i + 1)]
        axis = unit(tuple(b[j] - a[j] for j in range(3)))
        ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
        u = unit(cross(axis, ref))
        v = cross(axis, u)
        rows.append(
            [
                tuple(
                    p[j]
                    + r
                    * (
                        u[j] * math.cos(t * math.tau / sides)
                        + v[j] * math.sin(t * math.tau / sides)
                    )
                    for j in range(3)
                )
                for t in range(sides)
            ]
        )
    loft(m, rows, k)


def strap(m, x, y0, y1, z0, z1, k):
    t = 0.0025
    w = 0.010
    outer = [(y0 - t, z0 - t), (y1 + t, z0 - t), (y1 + t, z1 + t), (y0 - t, z1 + t)]
    inner = [
        (y0 + 0.0008, z0 + 0.0008),
        (y1 - 0.0008, z0 + 0.0008),
        (y1 - 0.0008, z1 - 0.0008),
        (y0 + 0.0008, z1 - 0.0008),
    ]
    for i in range(4):
        j = (i + 1) % 4
        for xx, rev in [(x - w / 2, True), (x + w / 2, False)]:
            ps = [(xx, *outer[i]), (xx, *outer[j]), (xx, *inner[j]), (xx, *inner[i])]
            face(m, ps[::-1] if rev else ps, k)
        face(
            m,
            [
                (x - w / 2, *outer[j]),
                (x + w / 2, *outer[j]),
                (x + w / 2, *outer[i]),
                (x - w / 2, *outer[i]),
            ],
            k,
        )
        face(
            m,
            [
                (x + w / 2, *inner[j]),
                (x - w / 2, *inner[j]),
                (x - w / 2, *inner[i]),
                (x + w / 2, *inner[i]),
            ],
            k,
        )


def cloth(m, kind, draped=False):
    nx = 7
    ny = 8 if draped else 7
    rows = []
    for j in range(ny):
        row = []
        for i in range(nx):
            s = i / (nx - 1)
            t = j / (ny - 1)
            if draped:
                route = [
                    (-0.08, 0.928),
                    (0.08, 0.937),
                    (0.25, 0.928),
                    (0.31, 0.924),
                    (0.331, 0.84),
                    (0.335, 0.72),
                    (0.337, 0.60),
                    (0.34, 0.495 + 0.22 * s),
                ]
                y, z = route[j]
                x = 0.58 + 0.35 * s + 0.008 * math.sin(t * 5 + s * 6)
                y += 0.009 * math.sin(s * math.tau * 2) * min(1, t * 3)
                z += 0.008 * math.sin(s * math.pi * 5) * math.sin(t * math.pi)
            else:
                x = 0.24 + 0.185 * (2 * s - 1) * (0.8 + 0.2 * math.sin(t * math.pi))
                y = 0.01 + 0.16 * (2 * t - 1) * (0.8 + 0.2 * math.sin(s * math.pi))
                z = (
                    0.927
                    + 0.012 * (0.5 + 0.5 * math.sin(s * 9 + t * 6))
                    + 0.006 * math.sin(t * math.pi)
                )
            row.append((x, y, z))
        rows.append(row)
    top = [[rows[j][i] for i in range(nx)] for j in range(ny)]
    bottom = []
    for j in range(ny):
        rr = []
        for i in range(nx):
            u = tuple(
                top[j][min(nx - 1, i + 1)][k] - top[j][max(0, i - 1)][k]
                for k in range(3)
            )
            v = tuple(
                top[min(ny - 1, j + 1)][i][k] - top[max(0, j - 1)][i][k]
                for k in range(3)
            )
            nn = unit(cross(u, v))
            rr.append(tuple(top[j][i][k] - 0.005 * nn[k] for k in range(3)))
        bottom.append(rr)
    for j in range(ny - 1):
        for i in range(nx - 1):
            face(m, [top[j][i], top[j][i + 1], top[j + 1][i + 1], top[j + 1][i]], kind)
            face(
                m,
                [
                    bottom[j][i],
                    bottom[j + 1][i],
                    bottom[j + 1][i + 1],
                    bottom[j][i + 1],
                ],
                kind,
            )
    border = (
        [(i, 0) for i in range(nx)]
        + [(nx - 1, j) for j in range(1, ny)]
        + [(i, ny - 1) for i in range(nx - 2, -1, -1)]
        + [(0, j) for j in range(ny - 2, 0, -1)]
    )
    for k, (i, j) in enumerate(border):
        a, b = border[(k + 1) % len(border)]
        face(m, [top[j][i], bottom[j][i], bottom[b][a], top[b][a]], kind)


def geometry(view="S"):
    m = Mesh()
    ranges = []
    links = []

    def add(name, fn, *args, parent=None):
        start = len(m.faces)
        fn(m, *args)
        ranges.append((name, start, len(m.faces)))
        links.append((name, parent))

    for i, (x, y, sx, sy) in enumerate(
        [
            (-0.49, -0.30, 1, 1),
            (-0.478, 0.288, 1, -1),
            (1.484, -0.294, -1, 1),
            (1.494, 0.296, -1, -1),
        ]
    ):
        add("post" + str(i), angle, x, y, sx, sy, "post" + str(i))
    for i, z in enumerate((0.125, 0.925, 1.67)):
        add(
            "shelf" + str(i),
            shelf,
            -0.482,
            1.482,
            -0.292,
            0.292,
            z,
            "shelf" + str(i),
            parent="post0",
        )
    for i, (x0, x1, y0, y1, h) in enumerate(
        [(-0.06, 0.70, -0.18, 0.23, 0.55), (0.78, 1.36, -0.23, 0.20, 0.49)]
    ):
        k = "crate" + str(i)
        add(
            k,
            rounded,
            ((x0 + x1) / 2, (y0 + y1) / 2, 0.1247),
            ((x1 - x0) / 2, (y1 - y0) / 2),
            h + 0.0013,
            k,
            parent="shelf0",
        )
        for j, x in enumerate((x0 + 0.12, x1 - 0.12)):
            add(
                k + "_strap" + str(j),
                strap,
                x,
                y0,
                y1,
                0.126,
                0.126 + h,
                k + "_strap",
                parent=k,
            )
    for i, (c, u, v, h, parent) in enumerate(
        [
            (
                (-0.13, -0.045, 1.668) if view == "S" else (-0.09875, -0.01375, 1.668),
                (0.275, 0),
                (0, 0.175),
                0.18,
                "shelf2",
            ),
            (
                (0.61, -0.07, 1.668) if view == "S" else (0.79, -0.125, 1.668),
                (0.275 if view == "S" else 0.25, 0),
                (0, 0.175 if view == "S" else 0.205),
                0.17,
                "shelf2",
            ),
            (
                (0.61, -0.07, 1.8345) if view == "S" else (0.79, -0.125, 1.8345),
                (0.275 if view == "S" else 0.25, 0),
                (0, 0.175 if view == "S" else 0.205),
                0.18,
                "carton1",
            ),
            (
                (1.17, -0.005, 1.668) if view == "S" else (1.235, -0.01, 1.668),
                (0.23 if view == "S" else 0.185, 0),
                (0, 0.225),
                0.17,
                "shelf2",
            ),
            (
                (1.17, -0.005, 1.8345) if view == "S" else (1.235, -0.01, 1.8345),
                (0.23 if view == "S" else 0.185, 0),
                (0, 0.225),
                0.18,
                "carton3",
            ),
            (
                (1.0753, -0.0575, 2.012) if view == "S" else (1.132, -0.0613, 2.012),
                (0.078125, -0.125) if view == "S" else (0.21484375, 0.08984375),
                (0.2265625, 0.1328125) if view == "S" else (-0.0859375, 0.1953125),
                0.295,
                "carton4",
            ),
        ]
    ):
        add(
            "carton" + str(i),
            carton,
            c,
            u,
            v,
            h,
            "carton" + str(i),
            i == 5,
            parent=parent,
        )
    for i in range(3):
        add(
            "smallfold" + str(i),
            rounded,
            (0.62 + 0.004 * i, -0.005, 0.923 + 0.026 * i),
            (0.17 - 0.005 * i, 0.135 - 0.002 * i),
            0.029,
            "smallfold" + str(i),
            parent="shelf1" if i == 0 else "smallfold" + str(i - 1),
        )
    for i in range(6):
        upper = i >= 3
        add(
            "bigfold" + str(i),
            rounded,
            (
                1.06 + 0.008 * i + (0.02 if view == "E" else 0),
                -0.12 - 0.003 * i - (0.04 if view == "E" else 0),
                0.923 + (0.038 if view == "E" else 0.032) * i,
            ),
            (0.225 if not upper else 0.17, 0.16 if not upper else 0.13),
            0.041 if view == "E" else 0.035,
            "bigfold" + str(i),
            parent="shelf1" if i == 0 else "bigfold" + str(i - 1),
        )
    add("loosecloth", cloth, "loosecloth", False, parent="shelf1")
    add("drape", cloth, "drape", True, parent="shelf1")
    cx = -0.195
    cy = -0.008
    rows = [
        ring(cx, cy, 0.924, 0.12, 0.25, 0.25),
        ring(cx, cy, 0.95, 0.15, 0.28, 0.24),
        ring(cx, cy, 1.20, 0.145, 0.285, 0.25),
        ring(cx, cy, 1.255, 0.075, 0.23, 0.30),
    ]
    add("bag", lambda mm: loft(mm, rows, "bag"), parent="shelf1")
    for i, x in enumerate((cx - 0.07, cx + 0.07)):
        path = [
            (
                x,
                cy - 0.16 * math.cos(t * math.pi / 10),
                1.24 + 0.07 * math.sin(t * math.pi / 10),
            )
            for t in range(11)
        ]
        add("handle" + str(i), tube, path, 0.009, "handle" + str(i), 6, parent="bag")
    m.primitive_ranges = ranges
    m.intended_links = links
    return m


def originals(source_art):
    out = {}
    for view, ns in GROUPS.items():
        canvas = Image.new("RGBA", (256, 320))
        for n in ns:
            values, im = source_art[n]
            expected, h = SOURCE[n]
            assert (
                tuple(values) == expected
                and hashlib.sha256(im.tobytes()).hexdigest() == h
            )
            cell = (
                (int(n.rsplit("_", 1)[1]) - 76)
                if view == "S"
                else (0 if n.endswith("79") else 1)
            )
            dx = 64 * cell if view == "S" else 64 - 64 * cell
            dy = 32 * cell
            canvas.alpha_composite(im, (dx + values[4], dy + values[5]))
        out[view] = canvas
    return out


def raster(m, view):
    labels = [""] * (256 * 320)
    shades = [1.0] * (256 * 320)
    depth = [-1e9] * (256 * 320)
    for ps, k, uv in m.faces:
        nn = normal(ps)
        if dot(nn, CAM[view]) <= 1e-9:
            continue
        a, b, c = [project(p, view) + (dot(p, CAM[view]),) for p in ps]
        ax, ay, az = a
        bx, by, bz = b
        cx, cy, cz = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-10:
            continue
        for y in range(
            max(0, int(min(ay, by, cy))), min(320, math.ceil(max(ay, by, cy)))
        ):
            for x in range(
                max(0, int(min(ax, bx, cx))), min(256, math.ceil(max(ax, bx, cx)))
            ):
                aa = ((by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)) / den
                bb = ((cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)) / den
                cc = 1 - aa - bb
                if min(aa, bb, cc) < -1e-9:
                    continue
                z = aa * az + bb * bz + cc * cz
                idx = y * 256 + x
                if z > depth[idx]:
                    depth[idx] = z
                    labels[idx] = k
                    shades[idx] = lit(nn, view)
    return labels, shades


def fill(seeds, rect):
    q = deque(seeds)
    while q:
        x, y = q.popleft()
        for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                rect[0] <= p[0] < rect[2]
                and rect[1] <= p[1] < rect[3]
                and p not in seeds
            ):
                seeds[p] = seeds[x, y]
                q.append(p)
    tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
    tex.putdata(
        [seeds[x, y] for y in range(rect[1], rect[3]) for x in range(rect[0], rect[2])]
    )
    return tex


def materials(images, source_art, prefix):
    if prefix + "field_S_shelf0" in images:
        return
    sources = originals(source_art)
    models = {view: geometry(view) for view in GROUPS}
    kinds = sorted({k for model in models.values() for ps, k, uv in model.faces})
    seeds = {}
    for view, model in models.items():
        labels, shades = raster(model, view)
        for k in kinds:
            d = {}
            for idx, label in enumerate(labels):
                if label != k:
                    continue
                x, y = idx % 256, idx // 256
                c = sources[view].getpixel((x, y))
                if c[3] < 64:
                    continue
                if k.startswith(("bag", "handle")) and not (
                    (c[0] > c[1] * 1.15 and c[0] > c[2] * 1.2) or max(c[:3]) < 35
                ):
                    continue
                if k.startswith(("post", "shelf")) and not (
                    35 < min(c[:3])
                    and max(c[:3]) < 160
                    and abs(c[0] - c[1]) < 10
                    and c[0] < c[2] * 1.4
                ):
                    continue
                d[x, y] = tuple(
                    min(255, round(v / (shades[idx] if COMPENSATE else 1)))
                    for v in c[:3]
                ) + (255,)
            seeds[view, k] = d
    for k in kinds:
        own = (
            k.rsplit("_", 1)[0]
            if k.endswith(("_body", "_top", "_blue", "_strap"))
            else k
        )
        allown = [
            (view, xy, c)
            for (view, kind), d in seeds.items()
            if kind == k or kind.startswith(own + "_")
            for xy, c in d.items()
        ]
        assert allown, ("No source on physical part", k)
        for view in GROUPS:
            d = seeds[view, k]
            bounds = [
                project(p, view)
                for model in models.values()
                for ps, kind, uv in model.faces
                if kind == k
                for p in ps
            ]
            rect = (
                math.floor(min(p[0] for p in bounds)) - 2,
                math.floor(min(p[1] for p in bounds)) - 2,
                math.ceil(max(p[0] for p in bounds)) + 3,
                math.ceil(max(p[1] for p in bounds)) + 3,
            )
            if d:
                tex = fill(dict(d), rect)
                observed = True
            else:
                vals = sorted(allown, key=lambda row: sum(row[2][:3]))
                c = vals[len(vals) // 2][2]
                tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]), c)
                observed = False
            tex.info.update(
                rect=rect, source_seeds=list(d), kind=k, view=view, observed=observed
            )
            images[prefix + "field_" + view + "_" + k] = tex
        vals = sorted(allown, key=lambda row: sum(row[2][:3]))
        selected = vals[len(vals) // 2]
        tex = Image.new("RGBA", (4, 4), selected[2])
        proof = [(selected[0], selected[1])]
        if k in ("crate0", "crate1", "bag"):
            view = max(GROUPS, key=lambda v: len(seeds[v, k]))
            available = seeds[view, k]
            if k.startswith("crate"):
                available = {
                    xy: c
                    for xy, c in available.items()
                    if c[0] > c[1] * 1.06 and c[0] > c[2] * 1.3 and c[0] < 205
                }
            if available:
                center = max(
                    available,
                    key=lambda xy: sum(
                        abs(q[0] - xy[0]) <= 3 and abs(q[1] - xy[1]) <= 3
                        for q in available
                    ),
                )
                rect = (center[0] - 3, center[1] - 3, center[0] + 4, center[1] + 4)
                patch = {
                    xy: c
                    for xy, c in available.items()
                    if rect[0] <= xy[0] < rect[2] and rect[1] <= xy[1] < rect[3]
                }
                tex = fill(dict(patch), rect)
                proof = [(view, xy) for xy in patch]
        tex.info.update(kind=k, hidden_clean=True, source_seeds=proof)
        images[prefix + "hidden_" + k] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    expected, h = SOURCE[name]
    assert (
        tuple(values) == expected and hashlib.sha256(image.tobytes()).hexdigest() == h
    )
    assert source_art is not None
    preferred = "S" if name in GROUPS["S"] else "E"
    prefix = P + preferred + "_"
    m = geometry(preferred)
    materials(images, source_art, prefix)
    painted = Mesh()
    bbox = {}
    for k in {k for ps, k, uv in m.faces}:
        bbox[k] = [
            (
                min(p[a] for ps, kind, uv in m.faces if kind == k for p in ps),
                max(p[a] for ps, kind, uv in m.faces if kind == k for p in ps),
            )
            for a in range(3)
        ]
    for ps, k, uv in m.faces:
        nn = normal(ps)
        views = [
            v
            for v in GROUPS
            if dot(nn, CAM[v]) > 1e-8
            and images[prefix + "field_" + v + "_" + k].info["observed"]
        ]
        if views and not k.startswith(("post", "shelf")):
            view = (
                preferred
                if preferred in views
                else max(views, key=lambda v: dot(nn, CAM[v]))
            )
            key = prefix + "field_" + view + "_" + k
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                (
                    (project(p, view)[0] - x0 - 0.5) / (x1 - x0 - 1),
                    (project(p, view)[1] - y0 - 0.5) / (y1 - y0 - 1),
                )
                for p in ps
            ]
        else:
            key = prefix + "hidden_" + k
            axes = (
                (0, 1) if abs(nn[2]) > 0.5 else (1, 2) if abs(nn[0]) > 0.5 else (0, 2)
            )
            uv = [
                tuple(
                    (
                        (p[a] - bbox[k][a][0]) / (bbox[k][a][1] - bbox[k][a][0])
                        if bbox[k][a][1] > bbox[k][a][0] + 1e-9
                        else 0.5
                    )
                    for a in axes
                )
                for p in ps
            ]
        painted.face(ps, key, uv, normals=[nn] * 3)
    index = int(name.rsplit("_", 1)[1])
    cell = 0 if index in (76, 78) else 1
    out = Mesh()
    # These source-derived planes retain each original photographic section exactly once.
    planes = (
        [(64, -64, 0, 13.5), (64, -64, 0, 57.5), (128, 0, -2 * K, -198.5)]
        if preferred == "S"
        else [(64, 64, 0, 47.5), (128, 0, 2 * K, 323.5)]
    )
    for fi, (ps, k, uv) in enumerate(painted.faces):
        pieces = [list(zip(ps, uv))]
        for nx, ny, nz, limit in planes:
            split = []
            for poly in pieces:
                for sign in (1, -1):
                    q = clean_polygon(
                        clip_polygon(
                            poly, nx * sign, ny * sign, limit * sign, nz * sign
                        )
                    )
                    if len(q) >= 3:
                        split.append(q)
            pieces = split
        nn = painted.face_normals[fi][0]
        for poly in pieces:
            center = tuple(sum(p[j] for p, u in poly) / len(poly) for j in range(3))
            u, v = project(center, preferred)
            left = u <= (
                max(77.5, min(121.5, 313.5 - 2 * v))
                if preferred == "S"
                else min(111.5, 2 * v - 124.5)
            )
            if left != (cell == 0):
                continue
            for j in range(1, len(poly) - 1):
                tri = [poly[0], poly[j], poly[j + 1]]
                out.face([p for p, u in tri], k, [u for p, u in tri], normals=[nn] * 3)
    out.smooth({"bag", "handle0", "handle1", "carton5_body"})
    if index in (78, 79):
        out = out.transformed(270, dy=1).transformed(dy=-(1 - cell))
    else:
        out = out.transformed(dx=-cell)
    return (
        out,
        "Source-stocked two-cell metal angle rack: three finite shelves, four punched L uprights, six worn parcels, two strapped wooden crates, nine folded textile pieces, loose and draped finite cloth, and leather bag with two attached open handles; original two-view finishes and facing-specific measured parcel poses, exclusive source sections",
    )
