"""Purple service counter with original hatch decal, raised tread and three countertop vessels."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

SOURCE_HASH = "79558dd7f77c971d25131284f6447397c40a58470c8c6e9d6e424779b8faf5c0"
NAME = "shisan_bar_23"
P = "bar_middle_counter_n4_"
K = 78.383666
TOP = 85.5 / K
UNDER = 79.5 / K
AX = -0.015625
AY = -0.046875
F = 0.515625
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][i] - ps[0][i] for i in range(3)]
    b = [ps[2][i] - ps[0][i] for i in range(3)]
    n = [
        a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3]
        for i in range(3)
    ]
    length = math.sqrt(dot(n, n))
    assert length > 1e-12
    return tuple(v / length for v in n)


def project(p):
    x, y, z = p
    return 64 + 64 * (x + AX - y - AY), 224 + 32 * (x + AX + y + AY) - K * z


def pixel(x, y, z):
    s = (y - 224 + K * z) / 32
    d = (x - 64) / 64
    return (s / 2 + d / 2 - AX, s / 2 - d / 2 - AY)


def rear(z):
    return (
        0.34375 if z <= 0.1 else 0.34375 + (0.05 - 0.34375) * (z - 0.1) / (UNDER - 0.1)
    )


def fore(z):
    return F if z <= 0.715 else F + (0.390625 - F) * (z - 0.715) / (UNDER - 0.715)


def ear(ring):
    ids = list(range(len(ring)))
    tri = []
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (
        c[0] - a[0]
    )
    while len(ids) > 3:
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            if cross(ring[a], ring[b], ring[c]) <= 1e-12:
                continue
            if any(
                all(
                    cross(ring[t], ring[u], ring[v]) >= -1e-12
                    for t, u in ((a, b), (b, c), (c, a))
                )
                for v in ids
                if v not in (a, b, c)
            ):
                continue
            tri.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Non-simple cabinet profile")
    return tri + [tuple(ids)]


def prism(m, xa, xb, ring, key):
    if sum(y * b - a * z for (y, z), (a, b) in zip(ring, ring[1:] + ring[:1])) < 0:
        ring = ring[::-1]
    for ids in ear(ring):
        m.face([(xa, *ring[i]) for i in ids[::-1]], key)
        m.face([(xb, *ring[i]) for i in ids], key)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        m.face([(xa, *a), (xa, *b), (xb, *b), (xb, *a)], key)


def rectangle(x0, x1, y0, y1, r):
    return [
        (x0 + r, y0),
        (x1 - r, y0),
        (x1, y0 + r),
        (x1, y1 - r),
        (x1 - r, y1),
        (x0 + r, y1),
        (x0, y1 - r),
        (x0, y0 + r),
    ]


def slab(m, poly, z0, z1, key, top):
    m.face([(x, y, z0) for x, y in poly[::-1]], key)
    m.face([(x, y, z1) for x, y in poly], top)
    for (x, y), (a, b) in zip(poly, poly[1:] + poly[:1]):
        m.face([(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)], key)


def lathe(m, cx, cy, profile, key, n=14):
    rows = [
        [
            (
                cx + r * math.cos(i * math.tau / n),
                cy + r * math.sin(i * math.tau / n),
                z,
            )
            for i in range(n)
        ]
        for r, z in profile
    ]
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face([a[i], a[j], b[j], b[i]], key)


def geometry():
    m = Mesh()
    side = [
        (F, 0),
        (F, 0.715),
        (0.390625, UNDER + 0.002),
        (0.05, UNDER + 0.002),
        (0.34375, 0.1),
    ]
    for xa, xb in ((-0.5, -0.45), (0.45, 0.5)):
        prism(m, xa, xb, side, "case")
    prism(
        m,
        -0.455,
        0.455,
        [(F - 0.02, 0), (F - 0.02, 0.69), (rear(0.69), 0.69), (0.34375, 0.1)],
        "lower",
    )
    prism(
        m,
        -0.455,
        0.455,
        [
            (rear(0.685), 0.685),
            (rear(0.685) + 0.035, 0.685),
            (0.085, UNDER),
            (0.05, UNDER),
        ],
        "back",
    )
    m.box(-0.455, 0.455, 0.18, F, 0.685, 0.715, "shelf")
    m.box(-0.455, 0.455, 0.18, 0.21, 0.710, UNDER - 0.020, "bay")
    m.box(-0.455, 0.455, 0.19, 0.390625, UNDER - 0.025, UNDER + 0.001, "bay")

    def rail(xa, xb, z0, z1):
        prism(
            m,
            xa,
            xb,
            [
                (fore(z0), z0),
                (fore(z0) - 0.025, z0),
                (fore(z1) - 0.025, z1),
                (fore(z1), z1),
            ],
            "frame",
        )

    rail(-0.455, 0.455, 0.710, 0.755)
    rail(-0.455, 0.455, UNDER - 0.035, UNDER + 0.001)
    for xa, xb in ((-0.455, -0.43), (0.43, 0.455)):
        rail(xa, xb, 0.752, UNDER - 0.032)
    m.box(-0.455, 0.455, F - 0.021, F, 0, 0.045, "plinth")
    m.box(-0.435, 0.435, F - 0.021, F - 0.004, 0.055, 0.682, "door")
    for xa, xb in ((-0.455, -0.435), (0.435, 0.455)):
        m.box(xa, xb, F - 0.022, F, 0.044, 0.69, "frame")
    m.box(-0.435, 0.435, F - 0.021, F, 0.680, 0.710, "frame")
    for x in (-0.405, 0.405):
        for z in (0.17, 0.565):
            m.box(
                x - 0.010,
                x + 0.010,
                F - 0.006,
                F + 0.001,
                z - 0.025,
                z + 0.025,
                "hinge",
            )
    for x in (-0.16, 0.24):
        for z in (0.07, 0.66):
            m.box(
                x - 0.023,
                x + 0.023,
                F - 0.006,
                F + 0.002,
                z - 0.008,
                z + 0.008,
                "hinge",
            )
    # The tread is cantilevered into the cabinet rather than resting on the floor.
    slab(m, rectangle(-0.48, 0.48, 0.10, 0.37, 0.014), 0.20, 0.235, "foot_edge", "foot")
    for j in range(20):
        x = -0.455 + j * 0.91 / 19
        m.box(x - 0.003, x + 0.003, 0.115, 0.355, 0.234, 0.239, "tread")
    slab(m, rectangle(-0.5, 0.5, -0.09375, 0.390625, 0.018), UNDER, TOP, "rim", "top")
    bx, by = pixel(49.5, 135.5, TOP)
    lathe(
        m,
        bx,
        by,
        [
            (r, TOP + (z - TOP) * 0.88)
            for r, z in [
                (0.023, TOP - 0.0005),
                (0.031, TOP + 0.01),
                (0.032, TOP + 0.15),
                (0.018, TOP + 0.185),
                (0.012, TOP + 0.232),
                (0.015, TOP + 0.236),
                (0.015, TOP + 0.25),
            ]
        ],
        "bottle",
    )
    for i, (px, py) in enumerate(((38.5, 135), (45, 128.5))):
        x, y = pixel(px, py, TOP)
        lathe(m, x, y, [(0.045, TOP), (0.047, TOP + 0.004)], "coaster" + str(i))
        lathe(
            m,
            x,
            y,
            [
                (0.027, TOP + 0.003),
                (0.033, TOP + 0.012),
                (0.036, TOP + 0.078),
                (0.039, TOP + 0.094),
                (0.028, TOP + 0.094),
                (0.026, TOP + 0.022),
            ],
            "cup" + str(i),
        )
        lathe(m, x, y, [(0.024, TOP + 0.021), (0.0277, TOP + 0.079)], "liquid" + str(i))
    m.smooth({"bottle", "cup0", "cup1", "liquid0", "liquid1"})
    return m


def raster(m):
    depth = [-1e9] * (128 * 256)
    shades = [1.0] * (128 * 256)
    labels = [""] * (128 * 256)
    for fi, (ps, key, uv) in enumerate(m.faces):
        nn = normal(ps)
        if dot(nn, CAM) <= 0:
            continue
        normals = m.face_normals.get(fi, [nn] * len(ps))
        pp = [
            project(p) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(n, LIGHT)))
            for p, n in zip(ps, normals)
        ]
        for j in range(1, len(pp) - 1):
            a, b, c = pp[0], pp[j], pp[j + 1]
            ax, ay, az, al = a
            bx, by, bz, bl = b
            cx, cy, cz, cl = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(256, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(128, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    bb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < 0:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    idx = y * 128 + x
                    if z > depth[idx]:
                        depth[idx] = z
                        shades[idx] = aa * al + bb * bl + cc * cl
                        labels[idx] = key
    return shades, labels


COLORS = {
    "case": (75, 29, 100),
    "lower": (56, 22, 75),
    "back": (57, 23, 76),
    "shelf": (65, 25, 91),
    "bay": (35, 11, 49),
    "frame": (82, 29, 111),
    "plinth": (55, 38, 33),
    "door": (58, 23, 77),
    "hinge": (23, 20, 25),
    "foot": (180, 184, 176),
    "foot_edge": (141, 116, 89),
    "tread": (193, 196, 185),
    "rim": (146, 150, 141),
    "top": (193, 151, 104),
    "bottle": (13, 40, 6),
    "cup0": (22, 21, 25),
    "cup1": (22, 21, 25),
    "coaster0": (181, 154, 177),
    "coaster1": (181, 154, 177),
    "liquid0": (30, 19, 14),
    "liquid1": (30, 19, 14),
}


def materials(images, src, m):
    if all(P + "field_" + k in images for k in COLORS):
        return
    shades, labels = raster(m)
    for kind, base in COLORS.items():
        images[P + "plain_" + kind] = Image.new("RGBA", (4, 4), base + (255,))
        seeds = {}
        queue = deque()
        for idx, label in enumerate(labels):
            if label != kind:
                continue
            x, y = idx % 128, idx // 128
            c = src.getpixel((x, y))
            if c[3] < 220:
                continue
            if kind == "top" and 32 <= x <= 55 and 114 <= y <= 140:
                continue
            if kind in ("case", "lower", "back", "shelf", "bay", "frame") and not (
                c[2] > c[1] * 1.15 and c[2] > c[0] * 1.03
            ):
                continue
            if kind == "bottle" and not (46 <= x <= 53 and 116 <= y <= 139):
                continue
            if kind.startswith("cup") and max(c[:3]) > 115:
                continue
            if kind.startswith("liquid") and max(c[:3]) > 95:
                continue
            if kind.startswith("coaster") and max(c[:3]) < 110:
                continue
            if kind in ("foot", "tread") and (
                min(c[:3]) < 70 or max(c[:3]) - min(c[:3]) > max(c[:3]) * 0.23
            ):
                continue
            if kind == "foot_edge" and not (c[0] > c[1] * 1.12 and c[1] > c[2] * 1.05):
                continue
            rgb = tuple(min(255, round(v / shades[idx])) for v in c[:3])
            seeds[x, y] = rgb + (255,)
            queue.append((x, y))
        count = len(seeds)
        source_seeds = list(seeds)
        if not seeds:
            tex = Image.new("RGBA", (1, 1), base + (255,))
            tex.info.update(
                rect=(0, 0, 1, 1), source_seed_count=0, source_seeds=[], fallback=True
            )
            images[P + "field_" + kind] = tex
            continue
        xs = [x for x, y in seeds]
        ys = [y for x, y in seeds]
        rect = (min(xs) - 1, min(ys) - 1, max(xs) + 2, max(ys) + 2)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = x + dx, y + dy
                if (
                    rect[0] <= p[0] < rect[2]
                    and rect[1] <= p[1] < rect[3]
                    and p not in seeds
                ):
                    seeds[p] = seeds[x, y]
                    queue.append(p)
        tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
        tex.putdata(
            [
                seeds[x, y]
                for y in range(rect[1], rect[3])
                for x in range(rect[0], rect[2])
            ]
        )
        tex.info.update(
            rect=rect,
            source_seed_count=count,
            source_seeds=source_seeds,
            fallback=False,
        )
        images[P + "field_" + kind] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == SOURCE_HASH, "Original source drift"
    m = geometry()
    src = Image.new("RGBA", (128, 256))
    src.paste(image, (values[4], values[5]))
    materials(images, src, m)
    out = Mesh()
    for i, (ps, kind, uv) in enumerate(m.faces):
        visible = dot(normal(ps), CAM) > 1e-8
        key = P + ("field_" if visible else "plain_") + kind
        if visible and images[key].info.get("fallback"):
            key = P + "plain_" + kind
            visible = False
        if visible:
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                (
                    max(0, min(1, (project(p)[0] - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0) / (y1 - y0 - 1))),
                )
                for p in ps
            ]
        else:
            uv = [(0.5, 0.5)] * len(ps)
        out.face(
            [(x + AX, y + AY, z) for x, y, z in ps], key, uv, m.face_normals.get(i)
        )
    return (
        out,
        "Purple raked service cabinet with open bay, original lower hatch decal, raised attached tread, green bottle and two dark hollow cups/coasters",
    )
