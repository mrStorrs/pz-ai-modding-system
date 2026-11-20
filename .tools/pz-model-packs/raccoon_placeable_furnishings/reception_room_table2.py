"""Source-shaped two-cell wood worktable and observed tabletop contents."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_rpd4_104", "shisan_rpd4_105"}
PREFIX = "reception_room_table2_"
K = 78.383666
TOP = 45 / K
UNDER = 42 / K
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
CANS = [
    (51.5, 154.0, 0.083, 0.064, 0.032),
    (59.0, 155.415, 0.084, 0.090, 0.031),
    (50.5, 160.5, 0.0, 0.083, 0.044),
    (59.5, 162.0, 0.0, 0.084, 0.038),
    (66.0, 162.8, 0.0, 0.087, 0.0335),
]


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


def unproject(px, py, z):
    a = (px - 64) / 64
    b = (py - 224 + K * z) / 32
    return ((a + b) / 2, (b - a) / 2, z)


def face(m, ps, key):
    for j in range(1, len(ps) - 1):
        tri = [ps[0], ps[j], ps[j + 1]]
        n = cross(sub(tri[1], tri[0]), sub(tri[2], tri[0]))
        if dot(n, n) > 1e-20:
            m.face(tri, key, [(0, 0), (1, 0), (1, 1)])


def loft(m, rows, key):
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], key)


def lathe(m, x, y, profile, key, n=20):
    rows = [
        [
            (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in profile
    ]
    loft(m, rows, key)


def box(m, x0, x1, y0, y1, z0, z1, key):
    rows = [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in [z0, z1]]
    face(m, rows[0][::-1], key)
    loft(m, rows, key)
    face(m, rows[-1], key)


def beam(m, a, b, r, key, n=8):
    d = unit(sub(b, a))
    u = unit(cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (0, 1, 0)))
    v = cross(d, u)
    a = tuple(a[j] - 0.002 * d[j] for j in range(3))
    b = tuple(b[j] + 0.002 * d[j] for j in range(3))
    rows = [
        [
            tuple(
                p[j]
                + r
                * (
                    u[j] * math.cos(i * math.tau / n)
                    + v[j] * math.sin(i * math.tau / n)
                )
                for j in range(3)
            )
            for i in range(n)
        ]
        for p in [a, b]
    ]
    face(m, rows[0][::-1], key)
    loft(m, rows, key)
    face(m, rows[1], key)


def quadprop(m, pixels, z, t, key):
    ps = [unproject(x, y, z) for x, y in pixels]
    if normal(ps)[2] < 0:
        ps.reverse()
    bottom = [(x, y, h - t) for x, y, h in ps]
    face(m, bottom[::-1], key)
    loft(m, [bottom, ps], key)
    face(m, ps, key)


def geometry():
    m = Mesh()
    parts = []

    def part(label, fn):
        i = len(m.faces)
        fn()
        parts.append((label, i, len(m.faces)))

    def slab():
        rows = []
        for x0, x1, y0, y1, z, r in [
            (-0.453125, 1.265625, -0.390625, 0.234375, UNDER, 0.025),
            (-0.453125, 1.265625, -0.390625, 0.234375, UNDER + 0.008, 0.025),
            (-0.453125, 1.265625, -0.390625, 0.234375, TOP, 0.025),
        ]:
            row = []
            for x, y, start in [
                (x1 - r, y1 - r, 0),
                (x0 + r, y1 - r, 90),
                (x0 + r, y0 + r, 180),
                (x1 - r, y0 + r, 270),
            ]:
                for i in range(5):
                    a = math.radians(start + i * 22.5)
                    row.append((x + r * math.cos(a), y + r * math.sin(a), z))
            rows.append(row)
        face(m, rows[0][::-1], "woodedge")
        loft(m, rows, "woodedge")
        face(m, rows[-1], "wood")

    part("top", slab)
    for x in [-0.2109375, 1.203125]:
        for y in [-0.2109375, 0.2265625]:
            part(
                "leg",
                lambda x=x, y=y: box(
                    m,
                    x - 0.014,
                    x + 0.014,
                    y - 0.014,
                    y + 0.014,
                    0,
                    UNDER + 0.006,
                    "frame",
                ),
            )
        part(
            "endbar",
            lambda x=x: beam(
                m, (x, -0.2109375, 0.372), (x, 0.2265625, 0.372), 0.012, "frame"
            ),
        )
        for y, dy in [(-0.2109375, 0.11), (0.2265625, -0.11)]:
            part(
                "endbrace",
                lambda x=x, y=y, dy=dy: beam(
                    m, (x, y, UNDER - 0.008), (x, y + dy, 0.372), 0.008, "frame"
                ),
            )
    for y in [-0.2109375, 0.2265625]:
        part(
            "apron",
            lambda y=y: box(
                m,
                -0.223,
                1.215,
                y - 0.012,
                y + 0.012,
                UNDER - 0.07,
                UNDER + 0.004,
                "darkframe",
            ),
        )
    part(
        "hardwarestem",
        lambda: beam(
            m, (1.203125, 0.01, 0.374), (1.203125, 0.01, 0.306), 0.004, "hardware"
        ),
    )
    for a, b in [
        ((1.203125, -0.03, 0.307), (1.203125, 0.05, 0.307)),
        ((1.203125, -0.03, 0.265), (1.203125, 0.05, 0.265)),
        ((1.203125, -0.03, 0.307), (1.203125, -0.03, 0.265)),
        ((1.203125, 0.05, 0.307), (1.203125, 0.05, 0.265)),
    ]:
        part("hardware", lambda a=a, b=b: beam(m, a, b, 0.0035, "hardware"))

    # Printed sheets retain their actual observed outlines and content.
    part(
        "backpaper",
        lambda: quadprop(
            m,
            [(71, 177), (102, 171), (113, 183), (82, 189)],
            TOP + 0.002,
            0.002,
            "backpaper",
        ),
    )
    part(
        "map",
        lambda: quadprop(
            m,
            [(76, 196), (109, 181.5), (148, 202.5), (119, 216)],
            TOP + 0.004,
            0.004,
            "map",
        ),
    )
    part(
        "booklet",
        lambda: quadprop(
            m,
            [(75, 182), (91, 177.8), (100, 183.5), (84, 189)],
            TOP + 0.005,
            0.003,
            "booklet",
        ),
    )

    # The observed elongated dark mechanical prop is modeled without inventing its identity.
    def darkprop():
        pixels = [
            (64, 192),
            (67, 189.5),
            (73, 189),
            (74, 188),
            (82, 186),
            (95, 183.8),
            (104, 182.7),
            (104, 183.5),
            (97, 186),
            (88, 188),
            (85, 188.8),
            (80, 192),
            (76, 192.8),
            (75, 191.5),
            (69, 193.5),
            (66, 194),
        ]
        ps = [unproject(x, y, TOP + 0.012) for x, y in pixels]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ps, ps[1:] + ps[:1]))
        if area < 0:
            ps.reverse()
        ids = list(range(len(ps)))
        triangles = []
        while len(ids) > 3:
            found = False
            for j, b in enumerate(ids):
                a, c = ids[j - 1], ids[(j + 1) % len(ids)]
                if cross(sub(ps[b], ps[a]), sub(ps[c], ps[b]))[2] <= 1e-12:
                    continue

                def within(q):
                    return all(
                        cross(sub(ps[v], ps[u]), sub(ps[q], ps[u]))[2] >= -1e-12
                        for u, v in [(a, b), (b, c), (c, a)]
                    )

                if any(within(q) for q in ids if q not in [a, b, c]):
                    continue
                triangles.append((a, b, c))
                ids.pop(j)
                found = True
                break
            if not found:
                raise ValueError("Observed prop outline cannot be triangulated")
        triangles.append(tuple(ids))
        bottom = [(x, y, TOP) for x, y, z in ps]
        for a, b, c in triangles:
            face(m, [ps[a], ps[b], ps[c]], "darkprop")
            face(m, [bottom[c], bottom[b], bottom[a]], "darkprop")
        loft(m, [bottom, ps], "darkprop")

    part("darkprop", darkprop)
    for label, pts in [
        ("card0", [(56, 175), (63, 174.5), (63, 177), (56, 177.5)]),
        ("card1", [(96, 173), (101, 172.5), (101, 175), (96, 175.5)]),
        ("card2", [(133, 211), (138, 209), (141, 211), (135, 214)]),
        ("note0", [(45, 178), (49, 175), (51, 180), (46, 181)]),
        ("note1", [(51, 169), (55, 168), (57, 172), (53, 173)]),
    ]:
        part(
            label,
            lambda label=label, pts=pts: quadprop(
                m, pts, TOP + (0.005 if label == "card1" else 0.003), 0.003, label
            ),
        )
    for j, (px, py, base, h, r) in enumerate(CANS):
        x, y, z = unproject(px, py, TOP + base)
        profile = [
            (0, z),
            (r * 0.92, z),
            (r, z + 0.006),
            (r, z + h - 0.014),
            (r * 1.015, z + h - 0.012),
            (r * 1.015, z + h),
            (0, z + h),
        ]
        part(
            "can" + str(j),
            lambda x=x, y=y, profile=profile, j=j: lathe(
                m, x, y, profile, "can" + str(j), 20
            ),
        )
    x, y, z = unproject(62.5, 172.5, TOP)
    part(
        "cup",
        lambda: lathe(
            m,
            x,
            y,
            [
                (0, z),
                (0.022, z),
                (0.025, z + 0.005),
                (0.028, z + 0.075),
                (0.023, z + 0.075),
                (0.020, z + 0.010),
                (0, z + 0.010),
            ],
            "cup",
            20,
        ),
    )
    # Tapered upright dark device, including the small observed upper metal projections.
    x, y, z = unproject(39.5, 175.5, TOP)

    def device():
        rows = []
        for h, dx in [(0, 0), (0.24, -0.04)]:
            rows.append(
                [
                    (x + dx + a, y + b, z + h)
                    for a, b in [
                        (-0.038, -0.05),
                        (0.038, -0.05),
                        (0.038, 0.05),
                        (-0.038, 0.05),
                    ]
                ]
            )
        face(m, rows[0][::-1], "device")
        loft(m, rows, "device")
        face(m, rows[-1], "device")

    part("device", device)
    part(
        "devicepin",
        lambda: beam(
            m,
            (x - 0.04, y - 0.025, z + 0.235),
            (x - 0.04, y - 0.025, z + 0.305),
            0.005,
            "devicepin",
        ),
    )

    def pinhead():
        p = Mesh()
        p.ellipsoid(
            x - 0.04, y - 0.025, z + 0.305, 0.007, 0.007, 0.007, "devicepin", 16, 4
        )
        for ps, k, uv in p.faces:
            face(m, ps, k)

    part("devicepinhead", pinhead)
    part(
        "devicebar",
        lambda: beam(
            m,
            (x - 0.065, y - 0.050, z + 0.263),
            (x - 0.015, y, z + 0.263),
            0.005,
            "devicepin",
        ),
    )
    m.smooth(
        {
            k
            for k in [
                "frame",
                "can0",
                "can1",
                "can2",
                "can3",
                "can4",
                "cup",
                "devicepin",
            ]
        }
    )
    for i, (ps, k, uv) in enumerate(m.faces):
        n = normal(ps)
        if i not in m.face_normals or any(dot(n, nn) <= 0 for nn in m.face_normals[i]):
            m.face_normals[i] = [n] * 3
    m.parts = parts
    return m


def raster(m):
    labels = [None] * (192 * 288)
    shades = [1.0] * (192 * 288)
    depth = [-1e20] * (192 * 288)
    for fi, (ps, key, uv) in enumerate(m.faces):
        if dot(normal(ps), CAM) <= 0:
            continue
        ns = m.face_normals[fi]
        pp = [
            project(p) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(n, LIGHT)))
            for p, n in zip(ps, ns)
        ]
        a, b, c = pp
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        for y in range(
            max(0, math.floor(min(p[1] for p in pp))),
            min(288, math.ceil(max(p[1] for p in pp)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(p[0] for p in pp))),
                min(192, math.ceil(max(p[0] for p in pp)) + 1),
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
                i = y * 192 + x
                if d > depth[i]:
                    depth[i] = d
                    labels[i] = key
                    shades[i] = aa * a[3] + bb * b[3] + cc * c[3]
    return labels, shades


def materials(images, art, m):
    if PREFIX + "wood" in images:
        return
    src = Image.new("RGBA", (192, 288))
    for name in sorted(NAMES):
        v, im = art[name]
        dx = 64 if name.endswith("_105") else 0
        dy = 32 if dx else 0
        src.alpha_composite(im, (v[4] + dx, v[5] + dy))
    labels, shades = raster(m)
    bases = {
        "wood": (115, 61, 32),
        "woodedge": (98, 49, 25),
        "frame": (119, 121, 108),
        "darkframe": (55, 62, 58),
        "device": (24, 25, 22),
        "devicepin": (138, 139, 121),
        "darkprop": (15, 23, 21),
        "hardware": (21, 28, 26),
        "cup": (226, 226, 211),
    }
    for kind in sorted(set(k for ps, k, uv in m.faces)):
        base = bases.get(kind, (215, 212, 199))
        known = {}
        todo = deque()
        for i, label in enumerate(labels):
            if label != kind:
                continue
            x, y = i % 192, i // 192
            r, g, b, a = src.getpixel((x, y))
            if a < 170:
                continue
            if kind == "cup" and not (
                min(r, g, b) > 100 and max(r, g, b) - min(r, g, b) < 45
            ):
                continue
            if kind == "wood" and any(
                not (0 <= x + dx < 192 and 0 <= y + dy < 288)
                or labels[(y + dy) * 192 + x + dx] not in ["wood", "woodedge"]
                for dx in range(-3, 4)
                for dy in range(-3, 4)
                if dx * dx + dy * dy <= 9
            ):
                continue
            if kind == "device" and not (
                abs(r - g) < 18 and abs(g - b) < 18 and r <= 1.15 * g + 3
            ):
                continue
            if kind.startswith("wood") and not (
                r > 45 and r > g * 1.25 and g > b * 1.08
            ):
                continue
            if kind in ["frame", "darkframe"] and max(r, g, b) - min(r, g, b) > 65:
                continue
            known[x, y] = tuple(min(255, round(v / shades[i])) for v in [r, g, b]) + (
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
        im = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
        im.putdata(
            [
                known[x, y]
                for y in range(rect[1], rect[3])
                for x in range(rect[0], rect[2])
            ]
        )
        im.info.update(rect=rect, source_seeds=seeds)
        images[PREFIX + kind] = im


def partition(m, cell):
    out = Mesh()
    out.originfaces = []
    gx = cell
    for fi, (ps, k, uv) in enumerate(m.faces):
        ns = m.face_normals[fi]
        vertices = list(zip(ps, uv, ns))
        if gx == 1 and all(abs(p[0] - 0.5) < 1e-10 for p in ps):
            continue
        result = []
        a = vertices[-1]
        da = (a[0][0] - 0.5) * (1 if gx == 0 else -1)
        for b in vertices:
            db = (b[0][0] - 0.5) * (1 if gx == 0 else -1)
            if (da <= 0) != (db <= 0):
                t = da / (da - db)
                q = tuple(a[0][j] + t * (b[0][j] - a[0][j]) for j in range(3))
                v = tuple(a[1][j] + t * (b[1][j] - a[1][j]) for j in range(2))
                nn = unit(tuple(a[2][j] + t * (b[2][j] - a[2][j]) for j in range(3)))
                result.append((q, v, nn))
            if db <= 0:
                result.append(b)
            a, da = b, db
        for j in range(1, len(result) - 1):
            tri = [result[0], result[j], result[j + 1]]
            p = [(a[0][0] - gx, a[0][1], a[0][2]) for a in tri]
            n = cross(sub(p[1], p[0]), sub(p[2], p[0]))
            if dot(n, n) > 1e-20:
                out.face(p, k, [a[1] for a in tri], [a[2] for a in tri])
                out.originfaces.append(fi)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original table cells are required")
    m = geometry()
    materials(images, source_art, m)
    out = Mesh()
    for fi, (ps, kind, uv) in enumerate(m.faces):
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
        out.face(ps, key, uv, m.face_normals[fi])
    return (
        partition(out, 0 if name.endswith("_104") else 1),
        "Two-cell wood worktable with four grounded metal legs, end braces and aprons, five capped cylinders, open cup, upright dark device and original printed papers/cards with finite observed elongated prop",
    )
