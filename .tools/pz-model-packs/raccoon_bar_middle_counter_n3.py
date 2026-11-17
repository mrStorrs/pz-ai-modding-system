"""Single-cell bartender cabinet with an open serving bay and original small contents."""

import math
from collections import deque
from PIL import Image, ImageFilter
from model_geometry import Mesh

NAMES = {"shisan_bar_22"}
PREFIX = "bar_middle_counter_n3_"
K = 78.383666
TOP = 85.5 / K
UNDER = 79.5 / K
AX = -0.03125
AY = -0.046875
F = 0.515625
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][i] - ps[0][i] for i in range(3)]
    b = [ps[2][i] - ps[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    d = math.sqrt(dot(n, n))
    return tuple(v / d for v in n)


def project(p):
    x, y, z = p
    return 64 + 64 * (x + AX - y - AY), 224 + 32 * (x + AX + y + AY) - K * z


def pixel(px, py, z):
    s = (py - 224 + K * z) / 32
    d = (px - 64) / 64
    return ((s + d) / 2 - AX, (s - d) / 2 - AY)


def rear(z):
    return (
        0.34375
        if z <= 0.10
        else 0.34375 + (0.05 - 0.34375) * (z - 0.10) / (UNDER - 0.10)
    )


def fore(z):
    return F if z <= 0.715 else F + (0.390625 - F) * (z - 0.715) / (UNDER - 0.715)


def geometry():
    m = Mesh()

    def face(ps, key, ns=None):
        m.face(ps, key, [(0.5, 0.5)] * len(ps), ns)

    def box(xa, xb, ya, yb, za, zb, key):
        m.box(xa, xb, ya, yb, za, zb, key)

    def prism(xa, xb, ring, key):
        if sum(y * b - a * z for (y, z), (a, b) in zip(ring, ring[1:] + ring[:1])) < 0:
            ring = ring[::-1]
        ids = list(range(len(ring)))
        tris = []

        def cross(a, b, c):
            return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

        while len(ids) > 3:
            for j in range(len(ids)):
                a, b, c = ids[j - 1], ids[j], ids[(j + 1) % len(ids)]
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
                tris.append((a, b, c))
                ids.pop(j)
                break
            else:
                raise ValueError("Counter profile is not simple")
        tris.append(tuple(ids))
        for t in tris:
            face([(xa, *ring[i]) for i in t[::-1]], key)
            face([(xb, *ring[i]) for i in t], key)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            face([(xa, *a), (xa, *b), (xb, *b), (xb, *a)], key)

    def slab(poly, z0, z1, key, top):
        face([(x, y, z0) for x, y in poly[::-1]], key)
        face([(x, y, z1) for x, y in poly], top)
        for (x, y), (a, b) in zip(poly, poly[1:] + poly[:1]):
            face([(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)], key)

    def rect(xa, xb, ya, yb, r):
        return [
            (xa + r, ya),
            (xb - r, ya),
            (xb, ya + r),
            (xb, yb - r),
            (xb - r, yb),
            (xa + r, yb),
            (xa, yb - r),
            (xa, ya + r),
        ]

    side = [
        (F, 0),
        (F, 0.715),
        (0.390625, UNDER + 0.002),
        (0.05, UNDER + 0.002),
        (0.34375, 0.10),
    ]
    # Independent finite panels surround the upper bay instead of filling its aperture.
    for xa, xb in ((-0.50, -0.450), (0.450, 0.50)):
        prism(xa, xb, side, "case")
    prism(
        -0.455,
        0.455,
        [(F - 0.02, 0), (F - 0.02, 0.69), (rear(0.69), 0.69), (0.34375, 0.10)],
        "lower",
    )
    prism(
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
    box(-0.455, 0.455, 0.18, F, 0.685, 0.715, "shelf")
    box(-0.455, 0.455, 0.18, 0.21, 0.710, UNDER - 0.020, "bay")
    box(-0.455, 0.455, 0.19, 0.390625, UNDER - 0.002, UNDER + 0.001, "bay")

    def rail(xa, xb, z0, z1):
        prism(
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
    box(-0.455, 0.455, F - 0.021, F, 0, 0.045, "plinth")
    box(-0.435, 0.435, F - 0.021, F - 0.004, 0.055, 0.682, "door")
    for xa, xb in ((-0.455, -0.435), (0.435, 0.455)):
        box(xa, xb, F - 0.022, F, 0.044, 0.69, "frame")
    box(-0.435, 0.435, F - 0.021, F, 0.680, 0.710, "frame")
    for x in (-0.405, 0.405):
        for z in (0.17, 0.565):
            box(
                x - 0.010,
                x + 0.010,
                F - 0.006,
                F + 0.001,
                z - 0.025,
                z + 0.025,
                "hinge",
            )
    # Source-visible rear foot rail is raised and joins the cabinet; it is not a floor plate.
    slab(rect(-0.48, 0.48, 0.10, 0.37, 0.014), 0.20, 0.235, "foot", "foot")
    for j in range(20):
        x = -0.455 + j * 0.91 / 19
        box(x - 0.003, x + 0.003, 0.115, 0.355, 0.234, 0.239, "tread")
    slab(rect(-0.50, 0.50, -0.09375, 0.390625, 0.018), UNDER, TOP, "rim", "top")
    # The small colored packet/receipt pile remains separate from the recovered wood.
    for coords, z0, z1 in (
        (((22, 128), (27, 131), (26, 136), (20, 133)), TOP - 0.0005, TOP + 0.004),
        (((15, 130), (18, 130), (24, 136), (21, 137)), TOP - 0.0005, TOP + 0.002),
        (((25, 126), (28, 126), (29, 129), (25, 130)), TOP + 0.0035, TOP + 0.007),
    ):
        poly = [pixel(px, py, z1) for px, py in coords]
        if sum(x * b - a * y for (x, y), (a, b) in zip(poly, poly[1:] + poly[:1])) < 0:
            poly = poly[::-1]
        slab(poly, z0, z1, "paper", "scrap")
    # The printed booklet has real paper thickness and keeps its original illustration.
    pp = [
        pixel(px, py, TOP + 0.004)
        for px, py in ((75, 142), (88, 147), (76, 160), (63, 154))
    ]
    cx = sum(x for x, y in pp) / 4
    cy = sum(y for x, y in pp) / 4
    # Fit an actual rectangle in object space to the four raster corners.
    a = (
        (pp[1][0] - pp[0][0] + pp[2][0] - pp[3][0]) / 2,
        (pp[1][1] - pp[0][1] + pp[2][1] - pp[3][1]) / 2,
    )
    b = (-a[1], a[0])
    l = math.hypot(*a)
    a = (a[0] / l * 0.089, a[1] / l * 0.089)
    b = (b[0] / l * 0.145, b[1] / l * 0.145)
    poly = [
        (cx + sa * a[0] + sb * b[0], cy + sa * a[1] + sb * b[1])
        for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    slab(poly, TOP - 0.0005, TOP + 0.004, "paper", "print")

    def lathe(cx, cy, rows, key, sides=16):
        rings = [
            [
                (
                    cx + r * math.cos(i * math.tau / sides),
                    cy + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
            for r, z in rows
        ]
        face(rings[0][::-1], key)
        face(rings[-1], key)
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                face([a[i], a[j], b[j], b[i]], key)

    # A slight camera-axis lean places the observed neck outside the overhanging header.
    axis = (0.0568071034, 0.0568071034, 0.338)
    length = math.sqrt(dot(axis, axis))
    axis = tuple(v / length for v in axis)
    u = (2**-0.5, -(2**-0.5), 0)
    v = (axis[2] * 2**-0.5, axis[2] * 2**-0.5, -(axis[0] + axis[1]) * 2**-0.5)
    base = 0.715 + 0.033 * math.sqrt(axis[0] ** 2 + axis[1] ** 2)
    bx, by = pixel(23, 168.0, base)
    rows = [
        (0.033, 0),
        (0.040, 0.010),
        (0.040, 0.190),
        (0.034, 0.210),
        (0.015, 0.240),
        (0.015, 0.348),
        (0.018, 0.355),
    ]
    rings = []
    for r, h in rows:
        rings.append(
            [
                tuple(
                    (bx, by, base)[j]
                    + axis[j] * h
                    + r
                    * (
                        u[j] * math.cos(i * math.tau / 16)
                        + v[j] * math.sin(i * math.tau / 16)
                    )
                    for j in range(3)
                )
                for i in range(16)
            ]
        )
    face(rings[0][::-1], "bottle")
    face(rings[-1], "bottle")
    for aa, bb in zip(rings, rings[1:]):
        for i in range(16):
            j = (i + 1) % 16
            face([aa[i], aa[j], bb[j], bb[i]], "bottle")
    cx, cy = pixel(49, 180, 0.715)
    lathe(
        cx,
        cy,
        [
            (0.033, 0.715),
            (0.040, 0.720),
            (0.041, 0.735),
            (0.041, 0.880),
            (0.038, 0.889),
        ],
        "can",
    )
    lathe(cx, cy, [(0.038, 0.887), (0.040, 0.891)], "cantop")
    # Each tumbler is one closed glass-material shell, with a thick floor and an open mouth.
    for idx, (px, py, height) in enumerate(
        ((37.3, 172.5, 0.153), (42.5, 178.0, 0.152))
    ):
        cx, cy = pixel(px, py, 0.715)
        n = 16
        rows = [
            (0.031, 0.715),
            (0.036, 0.722),
            (0.043, 0.715 + height),
            (0.038, 0.715 + height),
            (0.031, 0.730),
        ]
        rings = [
            [
                (
                    cx + r * math.cos(i * math.tau / n),
                    cy + r * math.sin(i * math.tau / n),
                    z,
                )
                for i in range(n)
            ]
            for r, z in rows
        ]
        key = "glass" + str(idx)
        face(rings[0][::-1], key)
        face(rings[-1], key)
        for aa, bb in zip(rings, rings[1:]):
            for i in range(n):
                j = (i + 1) % n
                face([aa[i], aa[j], bb[j], bb[i]], key)
    m.smooth({"bottle", "can", "glass0", "glass1"})
    return m


def raster(m):
    depth = [-1e9] * (128 * 256)
    shades = [1.0] * (128 * 256)
    labels = [""] * (128 * 256)
    for fi, (ps, key, uv) in enumerate(m.faces):
        nn = normal(ps)
        if dot(nn, CAM) <= 0:
            continue
        ns = m.face_normals.get(fi, [nn] * len(ps))
        pp = [
            project(p) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(n, LIGHT)))
            for p, n in zip(ps, ns)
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
                    i = y * 128 + x
                    if z > depth[i]:
                        depth[i] = z
                        shades[i] = aa * al + bb * bl + cc * cl
                        labels[i] = key
    return shades, labels


def materials(images, src, m):
    if PREFIX + "field_top" in images:
        return
    shades, labels = raster(m)
    excluded = Image.new("L", (128, 256))
    excluded.putdata([255 if k in ("paper", "print", "scrap") else 0 for k in labels])
    excluded = excluded.filter(ImageFilter.MaxFilter(5))
    colors = {
        "case": (72, 29, 93),
        "lower": (57, 23, 74),
        "back": (61, 26, 79),
        "shelf": (68, 27, 90),
        "bay": (36, 13, 50),
        "frame": (83, 31, 110),
        "plinth": (56, 38, 33),
        "door": (58, 24, 75),
        "foot": (177, 180, 167),
        "tread": (193, 195, 181),
        "rim": (139, 144, 136),
        "top": (191, 150, 103),
        "paper": (192, 188, 157),
        "print": (160, 170, 130),
        "scrap": (170, 183, 153),
        "bottle": (17, 49, 7),
        "can": (90, 131, 20),
        "cantop": (158, 162, 148),
        "glass0": (130, 142, 138),
        "glass1": (130, 142, 138),
        "hinge": (23, 21, 27),
    }
    for kind, base in colors.items():
        images[PREFIX + "plain_" + kind] = Image.new(
            "RGBA", (4, 4), base + (150 if kind.startswith("glass") else 255,)
        )
        seeds = {}
        q = deque()
        for i, label in enumerate(labels):
            if label != kind:
                continue
            x, y = i % 128, i // 128
            c = src.getpixel((x, y))
            if c[3] < 220:
                continue
            tan = c[0] > 110 and c[1] > 75 and c[0] > c[1] * 1.05 and c[1] > c[2] * 1.08
            if kind == "top" and excluded.getpixel((x, y)):
                continue
            if kind in (
                "case",
                "lower",
                "back",
                "shelf",
                "bay",
                "frame",
                "door",
            ) and not (c[2] > c[1] * 1.15 and c[2] > c[0] * 1.08):
                continue
            rgb = tuple(min(255, round(v / shades[i])) for v in c[:3])
            alpha = 255
            if kind.startswith("glass"):
                alpha = round(95 + min(1, max(c[:3]) / 180) * 145)
            seeds[x, y] = rgb + (alpha,)
            q.append((x, y))
        if not q:
            seeds[64, 180] = base + (150 if kind.startswith("glass") else 255,)
            q.append((64, 180))
        xs = [x for x, y in seeds]
        ys = [y for x, y in seeds]
        rect = (min(xs) - 1, min(ys) - 1, max(xs) + 2, max(ys) + 2)
        while q:
            x, y = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                p = x + dx, y + dy
                if (
                    rect[0] <= p[0] < rect[2]
                    and rect[1] <= p[1] < rect[3]
                    and p not in seeds
                ):
                    seeds[p] = seeds[x, y]
                    q.append(p)
        im = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
        im.putdata(
            [
                seeds[x, y]
                for y in range(rect[1], rect[3])
                for x in range(rect[0], rect[2])
            ]
        )
        im.info["rect"] = rect
        if kind == "bay":
            im = im.filter(ImageFilter.GaussianBlur(1.1))
            im.info["rect"] = rect
        images[PREFIX + "field_" + kind] = im


def foot_finish(images, src, m):
    key = PREFIX + "foot_surface"
    if key in images:
        return
    shades, labels = raster(m)
    tex = Image.new("RGBA", (96, 32))
    valid = []
    for y in range(32):
        for x in range(96):
            p = (-0.48 + 0.96 * x / 95, 0.10 + 0.27 * y / 31, 0.235)
            px, py = project(p)
            ix, iy = round(px), round(py)
            idx = iy * 128 + ix
            c = (
                src.getpixel((ix, iy))
                if 0 <= ix < 128 and 0 <= iy < 256
                else (0, 0, 0, 0)
            )
            if (
                0 <= idx < len(labels)
                and labels[idx] in ("foot", "tread")
                and c[3] > 220
                and max(c[:3]) - min(c[:3]) < 40
            ):
                rgb = tuple(min(255, round(v / shades[idx])) for v in c[:3])
                valid.append(rgb)
                tex.putpixel((x, y), rgb + (255,))
    fallback = (
        tuple(sorted(c[k] for c in valid)[len(valid) // 2] for k in range(3))
        if valid
        else (172, 175, 164)
    )
    for y in range(32):
        for x in range(96):
            if tex.getpixel((x, y))[3] == 0:
                tex.putpixel((x, y), fallback + (255,))
    images[key] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = geometry()
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, (values[4], values[5]))
    materials(images, src, m)
    foot_finish(images, src, m)
    out = Mesh()
    for i, (ps, kind, uv) in enumerate(m.faces):
        nn = normal(ps)
        visible = dot(nn, CAM) > 1e-8
        key = PREFIX + ("field_" if visible else "plain_") + kind
        if kind == "foot" and nn[2] > 0.5:
            key = PREFIX + "foot_surface"
            uv = [((x + 0.48) / 0.96, (y - 0.10) / 0.27) for x, y, z in ps]
        elif kind == "tread":
            key = PREFIX + "plain_tread"
            uv = [(0.5, 0.5)] * len(ps)
        elif kind == "foot" and nn[0] < 0.9:
            key = PREFIX + "plain_foot"
            uv = [(0.5, 0.5)] * len(ps)
        elif visible:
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
            [(x + AX, y + AY, z) for x, y, z in ps],
            key,
            uv,
            normals=m.face_normals.get(i),
        )
    return (
        out,
        "Purple bar cabinet with an open stocked bay, bottle/two hollow tumblers/lime can, original printed booklet and attached raised foot rail",
    )
