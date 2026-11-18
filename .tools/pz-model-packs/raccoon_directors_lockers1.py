"""Source-shaped director's cabinet, stone top, brass vase and finite bouquet."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_rpd4_30", "shisan_rpd4_31"}
PREFIX = "directors_lockers1_"
K = 78.383666
TOP = 62 / K
CX = -0.1953125
CY = -0.1484375
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
FLOWERS = [
    (60, 104, 1.7, 0, "red"),
    (54, 107.5, 1.7, -0.08, "red"),
    (48.5, 123, 2, 0.0703125, "red"),
    (62.5, 122, 2.4, 0.07, "red"),
    (74, 124, 1, -0.12, "red"),
    (49, 115, 2.4, -0.08, "purple"),
    (68, 111.5, 2.3, 0.03, "purple"),
    (66.5, 123, 2.8, 0.03, "purple"),
    (63, 117, 1.4, 0.10, "purple"),
    (58, 115.5, 2.6, 0.11, "cream"),
    (55.5, 127, 1.5, -0.09, "cream"),
    (63, 130.5, 1.5, 0.05, "cream"),
]
LEAVES = [
    ((51, 126), (44, 130), 2, 0.10),
    ((55, 132), (50, 139), 2, 0.12),
    ((59, 136), (56, 142), 2, 0.08),
    ((66, 130), (75, 135), 3, -0.02),
    ((69, 127), (77, 130), 2.6, -0.04),
    ((64, 111), (66, 103), 1.5, -0.14),
    ((55, 116), (51, 110), 1.8, -0.06),
    ((60, 107), (62, 99), 1, -0.13),
    ((58, 126), (51, 120), 2, 0.16),
    ((65, 125), (69, 119), 1.7, -0.15),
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
    l = math.sqrt(dot(a, a))
    return tuple(x / l for x in a)


def normal(ps):
    return unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))


def project(p):
    return (64 + 64 * (p[0] - p[1]), 224 + 32 * (p[0] + p[1]) - K * p[2])


def unproject(x, y, d):
    return ((d + (x - 64) / 64) / 2, (d - (x - 64) / 64) / 2, (224 + 32 * d - y) / K)


def face(m, ps, key, uv=None):
    uv = uv or [(0, 0), (1, 0), (1, 1), (0, 1)][: len(ps)]
    for j in range(1, len(ps) - 1):
        tri = [ps[0], ps[j], ps[j + 1]]
        if (
            dot(
                cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])),
                cross(sub(tri[1], tri[0]), sub(tri[2], tri[0])),
            )
            > 1e-19
        ):
            m.face(tri, key, [uv[0], uv[j], uv[j + 1]])


def add(m, part):
    for ps, k, uv in part.faces:
        face(m, ps, k, uv)


def box(m, *args):
    part = Mesh()
    part.box(*args)
    add(m, part)


def segment(m, a, b, r, key, sides=4):
    start = len(m.faces)
    direction = unit(sub(b, a))
    aa = tuple(a[j] - 0.003 * direction[j] for j in range(3))
    bb = tuple(b[j] + 0.003 * direction[j] for j in range(3))
    p = Mesh()
    p.segment(aa, bb, r, key, sides)
    add(m, p)
    if hasattr(m, "segment_endpoints"):
        m.segment_endpoints[start] = (a, b)


def blob(m, center, radii, key, basis=None, sides=5):
    if hasattr(m, "blob_centers"):
        m.blob_centers[len(m.faces)] = center
    p = Mesh()
    p.ellipsoid(0, 0, 0, *radii, key, sides, 4)
    for ps, k, uv in p.faces:
        qs = [
            tuple(
                center[j]
                + (sum(q[i] * basis[i][j] for i in range(3)) if basis else q[j])
                for j in range(3)
            )
            for q in ps
        ]
        face(m, qs, k, uv)


def door(m, x0, x1):
    z0, z1 = 0.080, TOP - 0.041

    def ring(a, b, c, d, y):
        return [(a, y, c), (a, y, d), (b, y, d), (b, y, c)]

    back = ring(x0, x1, z0, z1, 0.050)
    rings = [
        ring(x0, x1, z0, z1, 0.077),
        ring(x0 + 0.014, x1 - 0.014, z0 + 0.032, z1 - 0.032, 0.077),
        ring(x0 + 0.020, x1 - 0.020, z0 + 0.046, z1 - 0.046, 0.062),
    ]
    face(m, back[::-1], "frame")
    for i in range(4):
        j = (i + 1) % 4
        face(m, [rings[0][i], back[i], back[j], rings[0][j]], "frame")
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            face(m, [a[i], a[j], b[j], b[i]], "frame")
    face(m, rings[-1], "door")


def vase(m):
    profile = [
        (0, 0),
        (0.034, 0),
        (0.036, 0.010),
        (0.029, 0.025),
        (0.016, 0.062),
        (0.017, 0.116),
        (0.029, 0.165),
        (0.039, 0.214),
        (0.040, 0.228),
        (0.032, 0.228),
        (0.030, 0.210),
        (0.020, 0.165),
        (0.010, 0.070),
        (0, 0.045),
    ]
    rings = []
    sides = 16
    for r, z in profile:
        rings.append(
            [
                (
                    CX + r * math.cos(i * math.tau / sides),
                    CY + r * math.sin(i * math.tau / sides),
                    TOP + z,
                )
                for i in range(sides)
            ]
        )
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            face(m, [a[i], a[j], b[j], b[i]], "vase")


def leaf(m, a, b, width, view=CAM):
    if hasattr(m, "leaf_roots"):
        m.leaf_roots[len(m.faces)] = a
    center = tuple((a[j] + b[j]) / 2 for j in range(3))
    axis = unit(sub(b, a))
    side = unit(cross(axis, view))
    n = unit(cross(axis, side))
    mid = tuple(center[j] + n[j] * 0.008 for j in range(3))
    edge = [
        a,
        tuple(center[j] - side[j] * width for j in range(3)),
        b,
        tuple(center[j] + side[j] * width for j in range(3)),
    ]
    rear = tuple(center[j] - n[j] * 0.003 for j in range(3))
    for i in range(4):
        j = (i + 1) % 4
        face(m, [edge[i], edge[j], mid], "leaf")
        face(m, [edge[j], edge[i], rear], "leaf")


def geometry():
    m = Mesh()
    ranges = []
    m.segment_endpoints = {}
    m.blob_centers = {}
    m.leaf_roots = {}

    def part(label, fn):
        a = len(m.faces)
        fn()
        ranges.append((label, a, len(m.faces)))

    part(
        "plinth",
        lambda: box(m, -0.4453125, 0.453125, -0.515625, 0.0625, 0.035, 0.065, "frame"),
    )
    for x0, x1 in [(-0.4453125, -0.398), (0.390, 0.445)]:
        for y0, y1 in [(-0.515625, -0.460), (0.012, 0.067)]:
            part(
                "foot",
                lambda x0=x0, x1=x1, y0=y0, y1=y1: box(
                    m, x0, x1, y0, y1, 0, 0.055, "frame"
                ),
            )
    for x0, x1 in [(-0.445, -0.415), (0.415, 0.445)]:
        part(
            "rearpost",
            lambda x0=x0, x1=x1: box(
                m, x0, x1, -0.515625, -0.488, 0.055, TOP - 0.005, "frame"
            ),
        )
    part(
        "case", lambda: box(m, -0.430, 0.430, -0.493, 0.055, 0.055, TOP - 0.010, "wood")
    )
    part(
        "stone",
        lambda: box(m, -0.4375, 0.4375, -0.5, 0.0625, TOP - 0.012, TOP, "stone"),
    )
    part("door0", lambda: door(m, -0.405, -0.006))
    part("door1", lambda: door(m, 0.006, 0.405))
    for x in (-0.036, 0.036):
        x = x + (0.003125 if x > 0 else 0)
        dy = -0.003125 if x > 0 else 0
        for z in (0.36, 0.50):
            part(
                "handlefoot",
                lambda x=x, z=z: segment(
                    m, (x, 0.055 + dy, z), (x, 0.063 + dy, z), 0.0055, "handle"
                ),
            )
        nodes = [
            (x, 0.060 + dy, 0.36),
            (x, 0.082 + dy, 0.380),
            (x, 0.086 + dy, 0.43),
            (x, 0.082 + dy, 0.480),
            (x, 0.060 + dy, 0.50),
        ]
        for a, b in zip(nodes, nodes[1:]):
            part("handle", lambda a=a, b=b: segment(m, a, b, 0.0055, "handle"))
    part("vase", lambda: vase(m))
    root = (CX, CY, TOP + 0.043)
    hub = (CX, CY, TOP + 0.36)
    part("corestem", lambda: segment(m, root, hub, 0.008, "stem"))
    n = unit((0, 0.85, 0.53))
    u = (1, 0, 0)
    v = cross(n, u)
    for index, (sx, sy, r, depth, key) in enumerate(FLOWERS):
        n = unit((0, 0.85, 0.53) if index in (0, 9) else (0.7, 0.65, 0.3))
        u = unit(cross((0, 0, 1), n))
        v = cross(n, u)
        center = unproject(sx, sy, CX + CY + depth)
        if index in (3, 7):
            center = tuple(
                center[j] + CAM[j] * (0.05 if index == 7 else 0.02) for j in range(3)
            )
        radius = r / 80
        part(
            "flowerstem" + str(index),
            lambda c=center: segment(m, hub, c, 0.004, "stem"),
        )
        for j in range(5 if key == "cream" else 3):
            angle = j * math.tau / (5 if key == "cream" else 3) + index * 0.7
            radial = tuple(
                u[q] * math.cos(angle) + v[q] * math.sin(angle) for q in range(3)
            )
            tangent = cross(n, radial)
            c = tuple(center[q] + radial[q] * radius * 0.45 for q in range(3))
            part(
                "petal",
                lambda c=c, basis=(radial, tangent, n), key=key, radius=radius: blob(
                    m, c, (radius * 0.75, radius * 0.55, radius * 0.28), key, basis
                ),
            )
        part(
            "flowercore",
            lambda c=center, key=key, radius=radius: blob(
                m,
                c,
                (
                    radius
                    * (1.0 if key == "red" else 0.9 if key == "purple" else 0.65),
                    radius
                    * (1.0 if key == "red" else 0.9 if key == "purple" else 0.65),
                    radius * 0.55,
                ),
                key,
                (u, v, n),
            ),
        )
    for index, (sx, sy, r, key, dd) in enumerate(
        [
            (33, 123, 1.4, "red", 0),
            (43, 125, 1.7, "red", 0),
            (56, 128, 1.3, "red", 0),
            (37, 135, 1.6, "purple", 0),
            (33, 139, 1.4, "red", 0),
            (47, 132, 2.8, "purple", 0.10),
        ]
    ):
        q = unproject(sx, sy, CY - CX + dd)
        center = (-q[1] - 0.01953125, q[0] - 0.01953125, q[2])
        radius = r / 80
        n = unit((-0.7, 0.65, 0.3))
        u = unit(cross((0, 0, 1), n))
        v = cross(n, u)
        part("flowerstemE", lambda c=center: segment(m, hub, c, 0.004, "stem"))
        for j in range(3):
            angle = j * math.tau / 3 + index * 0.6
            radial = tuple(
                u[q] * math.cos(angle) + v[q] * math.sin(angle) for q in range(3)
            )
            tangent = cross(n, radial)
            c = tuple(center[q] + radial[q] * radius * 0.45 for q in range(3))
            part(
                "petalE",
                lambda c=c, basis=(radial, tangent, n), key=key, radius=radius: blob(
                    m, c, (radius * 0.75, radius * 0.55, radius * 0.28), key, basis
                ),
            )
        part(
            "flowercoreE",
            lambda c=center, key=key, radius=radius: blob(
                m,
                c,
                (
                    radius
                    * (1.0 if key == "red" else 0.9 if key == "purple" else 0.65),
                    radius
                    * (1.0 if key == "red" else 0.9 if key == "purple" else 0.65),
                    radius * 0.55,
                ),
                key,
                (u, v, n),
            ),
        )
    for j in [0, 1, 3, 4, 5, 6, 7]:
        angle = j * math.tau / 8
        view = (math.cos(angle), math.sin(angle), 0.2)
        a = (
            CX + 0.035 * math.cos(angle),
            CY - 0.05 + 0.035 * math.sin(angle),
            TOP + 0.23,
        )
        b = (
            CX + 0.055 * math.cos(angle),
            CY - 0.05 + 0.055 * math.sin(angle),
            TOP + 0.61,
        )
        part("broadleafstem", lambda a=a: segment(m, hub, a, 0.003, "stem"))
        part("broadleaf", lambda a=a, b=b, view=view: leaf(m, a, b, 0.055, view))
    for index, (aa, bb, w, depth) in enumerate(LEAVES):
        a = unproject(*aa, CX + CY + depth)
        b = unproject(*bb, CX + CY + depth)
        part("leafstem", lambda a=a: segment(m, hub, a, 0.0035, "stem"))
        part("leaf", lambda a=a, b=b, w=w: leaf(m, a, b, w / 90))
    for j in range(18):
        angle = j * 2.399963
        zz = TOP + 0.29 + (j % 6) * 0.052
        rr = 0.045 + (j % 4) * 0.014
        center = (CX + math.cos(angle) * rr, CY + math.sin(angle) * rr, zz)
        tip = (
            center[0] + math.cos(angle) * 0.065,
            center[1] + math.sin(angle) * 0.065,
            zz - 0.045,
        )
        part(
            "innerleafstem",
            lambda center=center: segment(m, hub, center, 0.003, "stem"),
        )
        part("innerleaf", lambda center=center, tip=tip: leaf(m, center, tip, 0.035))
    for aa, bb, w in [
        ((34, 135), (28, 137), 2.2),
        ((36, 130), (31, 126), 2),
        ((41, 127), (39, 120), 2.2),
        ((51, 137), (58, 141), 2.5),
        ((48, 141), (50, 148), 2.2),
        ((39, 139), (35, 145), 2),
        ((52, 129), (57, 132), 2.3),
    ]:
        qa = unproject(*aa, CY - CX)
        qb = unproject(*bb, CY - CX)
        a = (-qa[1] - 0.01953125, qa[0] - 0.01953125, qa[2])
        b = (-qb[1] - 0.01953125, qb[0] - 0.01953125, qb[2])
        part("leafstemE", lambda a=a: segment(m, hub, a, 0.003, "stem"))
        part(
            "leafE",
            lambda a=a, b=b, w=w: leaf(m, a, b, w / 90, (-CAM[0], CAM[1], CAM[2])),
        )
    for start, end, depth in [
        ((49, 126), (43, 120), 0.15),
        ((48, 130), (41, 127), 0.18),
        ((70, 125), (77, 114), -0.08),
        ((61, 107), (59, 95.5), -0.14),
        ((63, 108), (62, 96), -0.17),
        ((69, 110), (65, 102), -0.20),
    ]:
        a = unproject(*start, CX + CY + depth)
        b = unproject(*end, CX + CY + depth)
        part("spraystem", lambda a=a: segment(m, hub, a, 0.002, "stem", 4))
        part("spray", lambda a=a, b=b: segment(m, a, b, 0.0018, "twig", 4))
        for j in range(1, 5):
            f = j / 5
            c = tuple(a[q] + f * (b[q] - a[q]) for q in range(3))
            length = 0.011 + (j % 2) * 0.007
            tip = tuple(
                c[q] + u[q] * length * ((-1) ** j) + v[q] * 0.014 for q in range(3)
            )
            part("sprig", lambda c=c, tip=tip: segment(m, c, tip, 0.0016, "twig", 4))
            part(
                "tinyflower",
                lambda tip=tip: blob(m, tip, (0.004, 0.004, 0.005), "twig", sides=3),
            )
    m.smooth({"vase", "stem", "twig", "handle", "red", "purple", "cream"})
    for fi, (ps, key, uv) in enumerate(m.faces):
        n = normal(ps)
        if fi not in m.face_normals or any(dot(n, p) <= 0 for p in m.face_normals[fi]):
            m.face_normals[fi] = [n] * len(ps)
    m.parts = ranges
    return m


def transform(m, name):
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(m.faces):
        ns = m.face_normals[fi]
        if name.endswith("_31"):
            ps = [(y + 0.01953125, -x - 0.01953125, z) for x, y, z in ps]
            ns = [(y, -x, z) for x, y, z in ns]
        out.face(ps, key, uv, ns)
    return out


COLORS = {
    "wood": (35, 17, 10),
    "frame": (49, 24, 13),
    "door": (32, 15, 9),
    "stone": (229, 229, 220),
    "handle": (105, 87, 32),
    "vase": (104, 85, 39),
    "stem": (37, 46, 21),
    "leaf": (72, 91, 39),
    "red": (170, 43, 23),
    "purple": (96, 34, 151),
    "cream": (206, 171, 121),
    "twig": (151, 155, 129),
}


def raster(m):
    labels = [""] * (128 * 256)
    shades = [1.0] * (128 * 256)
    depth = [-1e9] * (128 * 256)
    for fi, (ps, key, uv) in enumerate(m.faces):
        n = normal(ps)
        if dot(n, CAM) <= 0:
            continue
        pp = [
            project(p) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(nn, LIGHT)))
            for p, nn in zip(ps, m.face_normals[fi])
        ]
        a, b, c = pp
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-10:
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
                z = aa * a[2] + bb * b[2] + cc * c[2]
                idx = y * 128 + x
                if z > depth[idx]:
                    depth[idx] = z
                    labels[idx] = key
                    shades[idx] = aa * a[3] + bb * b[3] + cc * c[3]
    return labels, shades


def belongs(kind, c):
    r, g, b, a = c
    if a < 200:
        return False
    if kind == "stone":
        return min(r, g, b) > 100 and max(r, g, b) - min(r, g, b) < 45
    if kind in ("wood", "frame", "door"):
        return r < 110 and g < 55 and b < 40
    if kind == "red":
        return r > 75 and r > g * 1.5 and r > b * 1.5
    if kind == "purple":
        return b > 70 and b > g * 1.4 and b > r * 0.8
    if kind == "cream":
        return r > 110 and g > 80 and r > b * 1.1
    if kind in ("leaf", "stem"):
        return g >= r * 1.03 and g > b * 1.15
    if kind == "handle":
        return r > 40 and g > 25 and g > r * 0.65 and g > b * 1.9
    if kind == "vase":
        return r >= g and g > b * 1.2 and r < 180
    if kind == "twig":
        return (
            max(r, g, b) - min(r, g, b) < 35
            and g > 65
            and g >= r * 0.85
            and g >= b * 0.85
        )
    return True


def materials(images, art, meshes):
    if PREFIX + "shisan_rpd4_30_field_wood" in images:
        return
    for name in sorted(NAMES):
        vals, im = art[name]
        src = Image.new("RGBA", (128, 256))
        src.paste(im, (vals[4], vals[5]))
        labels, shades = raster(meshes[name])
        for kind, base in COLORS.items():
            prefix = PREFIX + name + "_"
            images[prefix + "plain_" + kind] = Image.new("RGBA", (2, 2), base + (255,))
            known = {}
            todo = deque()
            for i, label in enumerate(labels):
                if label != kind:
                    continue
                x, y = i % 128, i // 128
                c = src.getpixel((x, y))
                if not belongs(kind, c):
                    continue
                if (
                    kind in ("wood", "frame", "door")
                    and 183 < y < 203
                    and (
                        (name.endswith("_30") and 54 < x < 65)
                        or (name.endswith("_31") and 65 < x < 76)
                    )
                ):
                    continue
                if kind == "stone" and (
                    (name.endswith("_30") and (x < 80 and y < 155))
                    or (name.endswith("_31") and (x < 65 and y < 170))
                ):
                    continue
                known[x, y] = tuple(min(255, round(v / shades[i])) for v in c[:3]) + (
                    255,
                )
                todo.append((x, y))
            seeds = list(known)
            if not known:
                images[prefix + "field_" + kind] = Image.new(
                    "RGBA", (1, 1), base + (255,)
                )
                images[prefix + "field_" + kind].info.update(
                    fallback=True, source_seeds=[]
                )
                continue
            xs = [x for x, y in known]
            ys = [y for x, y in known]
            rect = (min(xs) - 1, min(ys) - 1, max(xs) + 2, max(ys) + 2)
            while todo:
                x, y = todo.popleft()
                for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if (
                        rect[0] <= p[0] < rect[2]
                        and rect[1] <= p[1] < rect[3]
                        and p not in known
                    ):
                        known[p] = known[x, y]
                        todo.append(p)
            tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
            tex.putdata(
                [
                    known[x, y]
                    for y in range(rect[1], rect[3])
                    for x in range(rect[0], rect[2])
                ]
            )
            tex.info.update(rect=rect, source_seeds=seeds, fallback=False)
            images[prefix + "field_" + kind] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original cabinet facings are required")
    canonical = geometry()
    meshes = {n: transform(canonical, n) for n in NAMES}
    materials(images, source_art, meshes)
    out = Mesh()
    m = meshes[name]
    for fi, (ps, kind, uv) in enumerate(m.faces):
        use = next(
            (
                n
                for n in [name] + sorted(NAMES - {name})
                if dot(normal(meshes[n].faces[fi][0]), CAM) > 0
                and not images[PREFIX + n + "_field_" + kind].info.get("fallback")
            ),
            None,
        )
        sample = None
        if use:
            sample = meshes[use].faces[fi][0]
        elif kind in ("wood", "frame", "vase"):
            use = "shisan_rpd4_30"
            cp = canonical.faces[fi][0]
            if kind == "wood":
                sample = [(0.430, -0.219 + x * 0.62, z) for x, y, z in cp]
            elif kind == "frame":
                sample = [(-x, -0.453125 - y, z) for x, y, z in cp]
            else:
                sample = [(2 * CX - x, 2 * CY - y, z) for x, y, z in cp]
        if use and not images[PREFIX + use + "_field_" + kind].info.get("fallback"):
            key = PREFIX + use + "_field_" + kind
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                (
                    max(0, min(1, (project(p)[0] - x0 - 0.5) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0 - 0.5) / (y1 - y0 - 1))),
                )
                for p in sample
            ]
        else:
            key = PREFIX + name + "_plain_" + kind
            uv = [(0.5, 0.5)] * len(ps)
        out.face(ps, key, uv, m.face_normals[fi])
    return (
        out,
        "Dark wooden two-door cabinet with recessed panels, real open brass handles, pale stone top and seated finite brass vase with connected stems, leaves, petals and fine floral sprays",
    )
