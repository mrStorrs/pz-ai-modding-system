"""Ornate low wood table with scalloped apron, pierced pedestal and four carved feet."""

import math
from collections import deque
from PIL import Image, ImageDraw
from model_geometry import Mesh

P = "reception_table4_"
NAMES = {"shisan_rpd4_107"}
K = 78.383666
ANGLE = math.radians(-49)
R = (math.cos(ANGLE), math.sin(ANGLE))
B = (-math.sin(ANGLE), math.cos(ANGLE))
TOP = 0.68


def world(p):
    l, d, z = p
    return R[0] * l + B[0] * d, R[1] * l + B[1] * d, z


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def triangles(poly):
    ids = list(range(len(poly)))
    out = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    if (
        sum(poly[i - 1][0] * p[1] - p[0] * poly[i - 1][1] for i, p in enumerate(poly))
        < 0
    ):
        raise ValueError("Expected counterclockwise table profile")
    while len(ids) > 3:
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            if cross(poly[a], poly[b], poly[c]) <= 1e-12:
                continue
            if any(
                k not in (a, b, c)
                and min(
                    cross(poly[a], poly[b], poly[k]),
                    cross(poly[b], poly[c], poly[k]),
                    cross(poly[c], poly[a], poly[k]),
                )
                >= -1e-12
                for k in ids
            ):
                continue
            out.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Cannot triangulate table profile")
    out.append(tuple(ids))
    return out


def prism_xz(poly, d0, d1, key):
    if (
        sum(poly[i - 1][0] * p[1] - p[0] * poly[i - 1][1] for i, p in enumerate(poly))
        < 0
    ):
        poly = poly[::-1]
    a = [world((l, d0, z)) for l, z in poly]
    b = [world((l, d1, z)) for l, z in poly]
    m = Mesh()
    for tri in triangles(poly):
        m.face([a[i] for i in tri], key)
        m.face([b[i] for i in tri[::-1]], key)
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        m.face([a[i], b[i], b[j], a[j]], key)
    return m


def board():
    poly = [
        (-0.37, -0.23),
        (-0.34, -0.26),
        (-0.20, -0.25),
        (0.18, -0.26),
        (0.33, -0.28),
        (0.36, -0.25),
        (0.36, -0.13),
        (0.38, -0.08),
        (0.36, 0.08),
        (0.37, 0.22),
        (0.34, 0.25),
        (0.23, 0.24),
        (0.12, 0.27),
        (0.02, 0.25),
        (-0.10, 0.27),
        (-0.23, 0.24),
        (-0.34, 0.27),
        (-0.37, 0.23),
    ]
    poly = [
        (l * 0.95 - (0.008 if l < 0 else 0), d * 0.61 if d < 0 else d) for l, d in poly
    ]
    m = Mesh()
    rows = [
        [(l * s, d * s, z) for l, d in poly]
        for s, z in [(0.975, 0.627), (1, 0.642), (1, TOP)]
    ]
    for tri in triangles(poly):
        m.face([world(rows[0][i]) for i in tri[::-1]], "top")
        m.face([world(rows[-1][i]) for i in tri], "top")
    for a, b in zip(rows, rows[1:]):
        for i in range(len(poly)):
            j = (i + 1) % len(poly)
            m.face([world(a[i]), world(a[j]), world(b[j]), world(b[i])], "top")
    return m


def pierced():
    outer = [
        (-0.115, 0.14),
        (0.115, 0.14),
        (0.125, 0.18),
        (0.105, 0.28),
        (0.12, 0.48),
        (0.16, 0.60),
        (0.16, 0.64),
        (-0.16, 0.64),
        (-0.16, 0.60),
        (-0.12, 0.48),
        (-0.105, 0.28),
        (-0.125, 0.18),
    ]
    inner = [
        (-0.055, 0.386),
        (-0.049, 0.399),
        (-0.034, 0.405),
        (-0.016, 0.403),
        (0, 0.391),
        (0.016, 0.403),
        (0.034, 0.405),
        (0.052, 0.398),
        (0.060, 0.385),
        (0.052, 0.367),
        (0.028, 0.342),
        (0.006, 0.322),
        (-0.019, 0.340),
        (-0.046, 0.366),
    ]
    inner = [(l * 1.25 - 0.01, z) for l, z in inner]
    center = (0, 0.366)
    angles = sorted(
        set(
            [i * math.tau / 64 for i in range(64)]
            + [
                math.atan2(z - center[1], l) % math.tau
                for poly in (outer, inner)
                for l, z in poly
            ]
        )
    )

    def radius(poly, a):
        u, v = math.cos(a), math.sin(a)
        hits = []
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            y0 -= center[1]
            y1 -= center[1]
            ex, ey = x1 - x0, y1 - y0
            den = u * ey - v * ex
            if abs(den) < 1e-12:
                continue
            t = (x0 * ey - y0 * ex) / den
            s = (x0 * v - y0 * u) / den
            if t > 0 and -1e-9 <= s <= 1 + 1e-9:
                hits.append(t)
        if not hits:
            raise ValueError("Missing pedestal ray")
        return min(hits)

    outer_r = [radius(outer, a) for a in angles]
    inner_r = [radius(inner, a) for a in angles]
    rows = []
    for d, os, ins in [
        (0.065, 0.96, 1.02),
        (0.067, 1, 1),
        (0.083, 1, 1),
        (0.085, 0.96, 1.02),
    ]:
        rows.append(
            (
                [
                    (math.cos(a) * r * os, d, center[1] + math.sin(a) * r * os)
                    for a, r in zip(angles, outer_r)
                ],
                [
                    (math.cos(a) * r * ins, d, center[1] + math.sin(a) * r * ins)
                    for a, r in zip(angles, inner_r)
                ],
            )
        )
    m = Mesh()
    n = len(angles)
    for j, (outer, inner) in enumerate(rows):
        if j in (0, len(rows) - 1):
            for i in range(n):
                k = (i + 1) % n
                poly = [outer[i], outer[k], inner[k], inner[i]]
                for tri in ((0, 1, 2), (0, 2, 3)):
                    ps = [world(poly[t]) for t in tri]
                    m.face(ps[::-1] if j == len(rows) - 1 else ps, "pedestal")
    for (ao, ai), (bo, bi) in zip(rows, rows[1:]):
        for i in range(n):
            k = (i + 1) % n
            m.face([world(ao[i]), world(bo[i]), world(bo[k]), world(ao[k])], "pedestal")
            m.face([world(ai[i]), world(ai[k]), world(bi[k]), world(bi[i])], "pedestal")
    return m


def foot(sign_l, sign_d):
    toe = (
        -0.28 if sign_l < 0 else 0.286,
        (0.215 if sign_l < 0 else 0.19) if sign_d > 0 else -0.30,
    )
    if sign_d < 0:
        toe = (-0.30 if sign_l < 0 else 0.28, -0.222)
    root = (sign_l * 0.14, sign_d * 0.08)
    m = Mesh()
    rows = []
    profiles = [
        (0, 0, 0.027, 0.021),
        (0.014, 0.04, 0.029, 0.023),
        (0.042, 0.24, 0.035, 0.025),
        (0.08, 0.58, 0.042, 0.029),
        (0.12, 0.90, 0.046, 0.033),
        (0.15, 1, 0.046, 0.035),
    ]
    if sign_d < 0:
        profiles = [
            (0, 0, 0.027, 0.021),
            (0.014, 0, 0.029, 0.023),
            (0.04, 0, 0.030, 0.025),
            (0.06, 0.30, 0.033, 0.025),
            (0.08, 0.55, 0.040, 0.029),
            (0.11, 0.88, 0.044, 0.020),
            (0.13, 1, 0.044, 0.0175),
        ]
    for z, t, rl, rd in profiles:
        if sign_d < 0:
            rd = min(0.055, rd * 2)
        else:
            rl *= 1.20
            rd *= 1.18
        l = toe[0] * (1 - t) + root[0] * t
        d = toe[1] * (1 - t) + root[1] * t
        rows.append(
            [
                world(
                    (
                        l + rl * math.cos(i * math.tau / 16),
                        d + rd * math.sin(i * math.tau / 16),
                        z,
                    )
                )
                for i in range(16)
            ]
        )
    m.face(rows[0][::-1], "foot_cut")
    m.face(rows[-1], "foot_cut")
    for a, b in zip(rows, rows[1:]):
        for i in range(16):
            j = (i + 1) % 16
            m.face([a[i], a[j], b[j], b[i]], "foot")
    m.smooth({"foot"})
    return m


def parts():
    out = [("tabletop", board())]
    ls = [(-0.355 + i * 0.71 / 30) * 0.95 for i in range(31)]
    bottom = []
    for l in ls:
        t = (l + 0.355 * 0.95) / (0.71 * 0.95)
        raw = (
            0.57
            - 0.017 * math.cos((l / 0.95 + 0.34) * math.tau * 3 / 0.70)
            - 0.014 * math.exp(-((l / 0.14) ** 2))
            + 0.035 * t * t
        )
        w = math.exp(-(((abs(l) - 0.355 * 0.95) / 0.027) ** 2))
        bottom.append(raw * (1 - w) + 0.61 * w)
    poly = list(zip(ls, bottom)) + [(ls[-1], 0.645), (ls[0], 0.645)]
    out.append(("front_apron", prism_xz(poly, 0.215, 0.255, "apron")))
    out.append(("rear_apron", prism_xz(poly, -0.155, -0.12, "apron")))
    for side in (-1, 1):
        edge = Mesh()
        edge.box(
            side * 0.325 - 0.02, side * 0.325 + 0.02, -0.13, 0.22, 0.575, 0.645, "apron"
        )
        m = Mesh()
        for ps, k, u in edge.faces:
            m.face([world(p) for p in ps], k, u)
        out.append(("side_apron" + str(side), m))
    out.append(("pierced_pedestal", pierced()))
    m = Mesh()
    rows = [
        [(l, d, z) for l, d in [(-rl, -rd), (rl, -rd), (rl, rd), (-rl, rd)]]
        for rl, rd, z in [
            (0.14, 0.105, 0.055),
            (0.17, 0.12, 0.075),
            (0.18, 0.125, 0.09),
            (0.18, 0.125, 0.145),
            (0.16, 0.10, 0.17),
        ]
    ]
    m.face([world(p) for p in rows[0][::-1]], "base")
    m.face([world(p) for p in rows[-1]], "base")
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            m.face([world(a[i]), world(a[j]), world(b[j]), world(b[i])], "base")
    out.append(("base_block", m))
    for l, d in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        out.append((f"foot_{l}_{d}", foot(l, d)))
    return out


def texture(part, key, art, images):
    ps = [project(p) for f, k, u in part.faces for p in f]
    x0 = math.floor(min(x for x, y in ps)) - 1
    y0 = math.floor(min(y for x, y in ps)) - 1
    x1 = math.ceil(max(x for x, y in ps)) + 1
    y1 = math.ceil(max(y for x, y in ps)) + 1
    bounds = x0, y0, x1, y1
    if key in images:
        return bounds
    v, im = art["shisan_rpd4_107"]
    can = Image.new("RGBA", (128, 256))
    can.alpha_composite(im, (v[4], v[5]))
    mask = Image.new("L", (128, 256))
    d = ImageDraw.Draw(mask)
    for f, k, u in part.faces:
        d.polygon([project(p) for p in f], fill=255)
    tex = can.crop(bounds)
    q = deque()
    seen = set()
    for y in range(tex.height):
        for x in range(tex.width):
            sx, sy = x + x0, y + y0
            r, g, b, a = tex.getpixel((x, y))
            # Low alpha alone does not reject a real foot or pale carved edge; exclude neutral shadow by color and footprint.
            if (
                0 <= sx < 128
                and 0 <= sy < 256
                and mask.getpixel((sx, sy))
                and a > 5
                and r > g * 1.04
                and g > b * 1.04
            ):
                seen.add((x, y))
                q.append((x, y))
                tex.putpixel((x, y), (r, g, b, 255))
    if not q:
        raise ValueError("No own wood surface pixels " + key)
    while q:
        x, y = q.popleft()
        c = tex.getpixel((x, y))
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < tex.width and 0 <= ny < tex.height and (nx, ny) not in seen:
                seen.add((nx, ny))
                q.append((nx, ny))
                tex.putpixel((nx, ny), c)
    images[key] = tex
    return bounds


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    art = source_art or {name: (values, image)}
    result = Mesh()
    hidden = P + "hidden_wood"
    if hidden not in images:
        v, im = art[name]
        patch = im.crop((58 - v[4], 205 - v[5], 65 - v[4], 210 - v[5]))
        patch.putalpha(255)
        images[hidden] = patch
    for tag, m in parts():
        key = P + tag
        x0, y0, x1, y1 = texture(m, key, art, images)
        for i, (ps, k, u) in enumerate(m.faces):
            a = [ps[1][j] - ps[0][j] for j in range(3)]
            b = [ps[2][j] - ps[0][j] for j in range(3)]
            n = (
                a[1] * b[2] - a[2] * b[1],
                a[2] * b[0] - a[0] * b[2],
                a[0] * b[1] - a[1] * b[0],
            )
            visible = n[0] + n[1] + n[2] * 0.816 > 0
            material = key if visible else hidden
            uv = (
                [
                    (
                        (project(p)[0] - x0) / (x1 - x0 - 1),
                        (project(p)[1] - y0) / (y1 - y0 - 1),
                    )
                    for p in ps
                ]
                if visible
                else [
                    ((R[0] * p[0] + R[1] * p[1] + 0.43) / 0.86, (0.72 - p[2]) / 0.72)
                    for p in ps
                ]
            )
            result.face(ps, material, uv, m.face_normals.get(i))
    return (
        result,
        "Ornate low wood table: scalloped tabletop/apron, genuinely pierced heart-shaped pedestal, base block and four supported curved feet; source-oriented finish",
    )
