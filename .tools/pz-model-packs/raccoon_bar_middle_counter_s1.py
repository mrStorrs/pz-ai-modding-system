"""Source-shaped two-cell south bar counter with attached cantilever stools."""

import math
from collections import deque
from PIL import Image, ImageDraw, ImageEnhance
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


def decal(m, quad, key, edge):
    n = normal(quad)
    back = [tuple(p[j] - 0.0015 * n[j] for j in range(3)) for p in quad]
    face(m, quad, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    face(m, back[::-1], edge)
    for i in range(4):
        j = (i + 1) % 4
        face(m, [back[i], back[j], quad[j], quad[i]], edge)


def lathe(m, x, y, rows, key, sides=12):
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, r in rows
    ]
    face(m, rings[0][::-1], key)
    face(m, rings[-1], key)
    z0, z1 = rows[0][0], rows[-1][0]
    for ri, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            face(
                m,
                [a[i], a[j], b[j], b[i]],
                key,
                [
                    (i / sides, (rows[ri][0] - z0) / (z1 - z0)),
                    ((i + 1) / sides, (rows[ri][0] - z0) / (z1 - z0)),
                    ((i + 1) / sides, (rows[ri + 1][0] - z0) / (z1 - z0)),
                    (i / sides, (rows[ri + 1][0] - z0) / (z1 - z0)),
                ],
            )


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


def roundrect(x0, x1, y0, y1, r, n=4):
    out = []
    for x, y, t in (
        (x1 - r, y1 - r, 0),
        (x0 + r, y1 - r, 90),
        (x0 + r, y0 + r, 180),
        (x1 - r, y0 + r, 270),
    ):
        out.extend(
            (
                x + r * math.cos(math.radians(t + j * 90 / n)),
                y + r * math.sin(math.radians(t + j * 90 / n)),
            )
            for j in range(n + 1)
        )
    return out


def shell(m, rows, key, cap=True):
    if cap:
        face(m, rows[0][::-1], key)
        face(m, rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], key)


def partition_normals(mesh, gx, gy, cells):
    out = Mesh()
    for fi, (points, key, uv) in enumerate(mesh.faces):
        ns = mesh.face_normals.get(fi)
        vertices = [
            (p, t, None if ns is None else ns[i])
            for i, (p, t) in enumerate(zip(points, uv))
        ]
        for x, y in cells:
            dx, dy = x - gx, y - gy
            if not (dx or dy) or not vertices:
                continue
            lim = (dx * dx + dy * dy) / 2
            if (x, y) < (gx, gy) and all(
                abs(dx * (p[0] - gx) + dy * (p[1] - gy) - lim) < 1e-10
                for p, t, n in vertices
            ):
                vertices = []
                break
            result = []
            prev = vertices[-1]
            before = dx * (prev[0][0] - gx) + dy * (prev[0][1] - gy) - lim
            for current in vertices:
                d = dx * (current[0][0] - gx) + dy * (current[0][1] - gy) - lim
                if (before <= 0) != (d <= 0):
                    t = before / (before - d)
                    p = tuple(
                        prev[0][j] + t * (current[0][j] - prev[0][j]) for j in range(3)
                    )
                    uv0 = tuple(
                        prev[1][j] + t * (current[1][j] - prev[1][j]) for j in range(2)
                    )
                    normal = None
                    if ns is not None:
                        normal = tuple(
                            prev[2][j] + t * (current[2][j] - prev[2][j])
                            for j in range(3)
                        )
                        length = math.sqrt(sum(q * q for q in normal))
                        normal = tuple(q / length for q in normal)
                    result.append((p, uv0, normal))
                if d <= 0:
                    result.append(current)
                prev, before = current, d
            vertices = result
        cleaned = []
        for p, u, n in vertices:
            p = tuple(round(q, 7) for q in p)
            if not cleaned or math.dist(p, cleaned[-1][0]) > 1e-7:
                cleaned.append((p, u, n))
        if len(cleaned) > 1 and math.dist(cleaned[0][0], cleaned[-1][0]) < 1e-7:
            cleaned.pop()
        if len(cleaned) < 3:
            continue
        # Convex source faces may acquire collinear cut points; remove them.
        changed = True
        while changed and len(cleaned) >= 3:
            changed = False
            for i, (p, u, n) in enumerate(cleaned):
                a = cleaned[i - 1][0]
                b = cleaned[(i + 1) % len(cleaned)][0]
                v = [p[j] - a[j] for j in range(3)]
                w = [b[j] - p[j] for j in range(3)]
                cr = [
                    v[1] * w[2] - v[2] * w[1],
                    v[2] * w[0] - v[0] * w[2],
                    v[0] * w[1] - v[1] * w[0],
                ]
                if sum(q * q for q in cr) < 1e-18:
                    cleaned.pop(i)
                    changed = True
                    break
        if len(cleaned) >= 3:
            out.face(
                [(p[0] - gx, p[1] - gy, p[2]) for p, u, n in cleaned],
                key,
                [u for p, u, n in cleaned],
                None if ns is None else [n for p, u, n in cleaned],
            )
    return out


PREFIX = "bar_middle_counter_s1_"
NAMES = {"shisan_bar_42", "shisan_bar_43"}
K = 78.383666
TOP = 87 / K
UNDER = 81 / K
STEP = 20.5 / K
FT = -0.04
FB = -0.410
REAR = -0.484375
PALETTE = {
    "purple": (66, 32, 79),
    "rear": (69, 32, 83),
    "rim": (179, 185, 174),
    "metal": (172, 169, 148),
    "metalbed": (115, 125, 124),
    "black": (28, 30, 30),
    "red": (159, 29, 32),
    "green": (25, 61, 21),
    "cap": (17, 32, 17),
    "white": (213, 205, 179),
    "glass": (218, 219, 210),
    "amber": (157, 81, 17),
    "pale": (186, 137, 83),
}


def project(p):
    x, y, z = p
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - K * z)


def invert(px, py, z):
    return ((py + px / 2 - 256 + K * z) / 64, (py - px / 2 - 192 + K * z) / 64, z)


def front_y(z):
    return FB + (FT - FB) * (z - 0.05) / (UNDER - 0.05)


def source_canvas(art):
    im = Image.new("RGBA", (320, 350))
    for i in (42, 43):
        v, a = art[f"shisan_bar_{i}"]
        g = i - 42
        im.alpha_composite(a, (64 + 64 * g + v[4], 32 * g + v[5]))
    return im


def sample(src, p):
    x, y = project(p)
    return src.getpixel(
        (
            max(0, min(src.width - 1, round(x + 64))),
            max(0, min(src.height - 1, round(y))),
        )
    )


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


OBJECT_ROIS = [
    (44, 113, 56, 126),
    (56, 108, 63, 133),
    (63, 113, 70, 128),
    (72, 113, 79, 129),
    (72, 134, 83, 142),
    (109, 125, 119, 154),
    (121, 148, 130, 161),
    (119, 158, 128, 172),
    (130, 146, 140, 175),
    (101, 147, 112, 154),
    (110, 157, 120, 165),
    (148, 164, 162, 176),
    (145, 169, 163, 181),
    (161, 168, 171, 178),
]


def finishes(images, src):
    if PREFIX + "top" in images:
        return
    im = Image.new("RGBA", (256, 64))
    valid = set()
    for yy in range(64):
        for xx in range(256):
            p = (-0.5 + 2 * xx / 255, -0.34375 + 0.46875 * yy / 63, TOP)
            px, py = project(p)
            r, g, b, a = sample(src, p)
            blocked = any(
                x0 - 1 <= px <= x1 + 1 and y0 - 1 <= py <= y1 + 1
                for x0, y0, x1, y1 in OBJECT_ROIS
            )
            if (
                a > 128
                and not blocked
                and r > g + 15
                and g > b + 10
                and g > 90
                and b > 65
                and r < g * 1.5
                and g < b * 1.8
            ):
                im.putpixel((xx, yy), (r, g, b, 255))
                valid.add((xx, yy))
    images[PREFIX + "top"] = fill_seed(im, lambda x, y: (x, y) in valid)
    im = Image.new("RGBA", (256, 128))
    valid = set()
    for yy in range(128):
        for xx in range(256):
            z = yy / 127 * UNDER
            p = (-0.5 + 2 * xx / 255, front_y(max(0.05, z)), z)
            r, g, b, a = sample(src, p)
            if a > 128 and b > g * 1.2 and r > g * 1.1 and 15 < r < 115:
                im.putpixel((xx, yy), (r, g, b, 255))
                valid.add((xx, yy))
    images[PREFIX + "body"] = ImageEnhance.Brightness(
        fill_seed(im, lambda x, y: (x, y) in valid)
    ).enhance(1.08)


def cabinet(m, k):
    profile = [
        (FT, UNDER),
        (-0.34375, UNDER),
        (REAR, 58 / K),
        (REAR, 0),
        (-0.4375, 0),
        (FB, 0.05),
    ]
    left = [(-0.497, y, z) for y, z in profile]
    right = [(1.497, y, z) for y, z in profile]
    face(m, left[::-1], k["purple"])
    face(m, right, k["purple"])
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        ps = [left[i], left[j], right[j], right[i]]
        if i == 5:
            face(m, ps, PREFIX + "body", [((x + 0.5) / 2, z / UNDER) for x, y, z in ps])
        else:
            face(m, ps, k["rear"] if i in (1, 2) else k["purple"])
    # Finite metal-edged slab, with the source tan finish isolated from its contents.
    m.box(-0.5, 1.5, -0.34375, 0.125, UNDER, TOP, k["rim"])
    ps = [
        (-0.5, -0.34375, TOP),
        (1.5, -0.34375, TOP),
        (1.5, 0.125, TOP),
        (-0.5, 0.125, TOP),
    ]
    # Replace the existing top face rather than adding a coincident skin.
    for i, (qs, key, uv) in enumerate(m.faces):
        if key == k["rim"] and all(abs(p[2] - TOP) < 1e-8 for p in qs):
            m.faces[i] = (
                qs,
                PREFIX + "top",
                [((x + 0.5) / 2, (y + 0.34375) / 0.46875) for x, y, z in qs],
            )


def ring(m, x0, x1, y0, y1, ix0, ix1, iy0, iy1, z0, z1, key):
    outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inner = [(ix0, iy0), (ix1, iy0), (ix1, iy1), (ix0, iy1)]
    for i in range(4):
        j = (i + 1) % 4
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        face(
            m,
            [(a[0], a[1], z1), (b[0], b[1], z1), (d[0], d[1], z1), (c[0], c[1], z1)],
            key,
        )
        face(
            m,
            [(b[0], b[1], z0), (a[0], a[1], z0), (c[0], c[1], z0), (d[0], d[1], z0)],
            key,
        )
        face(
            m,
            [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)],
            key,
        )
        face(
            m,
            [(d[0], d[1], z0), (c[0], c[1], z0), (c[0], c[1], z1), (d[0], d[1], z1)],
            key,
        )


def tread(m, k):
    y0, y1 = -0.359375, -0.203125
    ring(
        m,
        -0.5,
        1.5,
        y0,
        y1,
        -0.485,
        1.485,
        y0 + 0.012,
        y1 - 0.012,
        STEP - 0.014,
        STEP,
        k["metal"],
    )
    m.box(
        -0.488, 1.488, y0 + 0.008, y1 - 0.008, STEP - 0.024, STEP - 0.004, k["metalbed"]
    )
    for i in range(44):
        x = -0.477 + i * 1.954 / 43
        m.box(
            x - 0.0045,
            x + 0.0045,
            y0 + 0.012,
            y1 - 0.012,
            STEP - 0.004,
            STEP + 0.006,
            k["metal"],
        )


def source_texture(images, key, src, points, size):
    if key not in images:
        im = Image.new("RGBA", size)
        for y in range(size[1]):
            for x in range(size[0]):
                p = points(x / (size[0] - 1), y / (size[1] - 1))
                r, g, b, a = sample(src, p)
                im.putpixel((x, y), (r, g, b, 255))
        images[key] = im
    return key


def stool(m, k, images, src, index):
    x = 0.1640625 + index
    y = 0.484375
    rows = []
    for z, h, r in (
        (0.75, 0.16, 0.080),
        (0.80, 0.18, 0.09),
        (0.845, 0.175, 0.09),
        (0.85, 0.135, 0.06),
    ):
        rows.append(
            [(xx, yy, z) for xx, yy in roundrect(x - h, x + h, y - h, y + h, r, 3)]
        )
    st = Mesh()
    shell(st, rows, k["red"])
    # Only this cushion's projected footprint supplies its red/ivory upholstery.
    key = PREFIX + "seat"
    if key not in images:
        im = src.crop((64 + 21, 167, 64 + 66, 198))
        valid = set()
        mask = Image.new("L", im.size)
        dr = ImageDraw.Draw(mask)
        for ps, ke, uv in st.faces:
            if sum(normal(ps)[a] * (0.612372, 0.612372, 0.5)[a] for a in range(3)) > 0:
                dr.polygon(
                    [
                        (px - 21, py - 167)
                        for px, py in (project((xx - index, yy, z)) for xx, yy, z in ps)
                    ],
                    fill=255,
                )
        for yy in range(im.height):
            for xx in range(im.width):
                r, g, b, a = im.getpixel((xx, yy))
                px = xx + 21
                py = yy + 167
                within = bool(mask.getpixel((xx, yy)))
                if (
                    a > 128
                    and within
                    and (
                        (r > g * 1.35 and r > b * 1.2)
                        or (r > 110 and abs(r - g) < 40 and abs(g - b) < 45)
                    )
                ):
                    valid.add((xx, yy))
                    im.putpixel((xx, yy), (r, g, b, 255))
        images[key] = fill_seed(im, lambda a, b: (a, b) in valid)
    for ps, old, uv in st.faces:
        n = normal(ps)
        if n[0] + n[1] + n[2] * 0.816 > 0:
            coords = [project((xx - index, yy, z)) for xx, yy, z in ps]
            face(
                m,
                ps,
                key,
                [
                    (max(0, min(1, (px - 21) / 44)), max(0, min(1, (py - 167) / 30)))
                    for px, py in coords
                ],
            )
        else:
            face(m, ps, k["red"])
    ring(
        m,
        x - 0.14,
        x + 0.14,
        -0.36,
        0.42,
        x - 0.08,
        x + 0.08,
        -0.30,
        0.32,
        0.20,
        0.28,
        k["metal"],
    )
    # Broad bent cantilever with a true open C-shaped interior, no floor post.
    path = [
        (0.59, 0.750),
        (0.59, 0.55),
        (0.54, 0.47),
        (0.48, 0.39),
        (0.40, 0.34),
        (0.35, 0.28),
    ]
    rows = []
    for i, (yy, z) in enumerate(path):
        before = path[max(0, i - 1)]
        after = path[min(len(path) - 1, i + 1)]
        dy, dz = after[0] - before[0], after[1] - before[1]
        ll = math.hypot(dy, dz)
        ny, nz = -dz / ll, dy / ll
        section = [
            (-0.052, -0.026),
            (-0.041, -0.035),
            (0.041, -0.035),
            (0.052, -0.026),
            (0.052, 0.026),
            (0.041, 0.035),
            (-0.041, 0.035),
            (-0.052, 0.026),
        ]
        rows.append([(x + 0.02 + xx, yy + ny * t, z + nz * t) for xx, t in section])
    shell(m, rows, k["metal"])
    m.box(x - 0.11, x + 0.11, 0.40, 0.61, 0.735, 0.75, k["metalbed"])
    # Finite foot crossbar intersects the curved support at its midpoint.
    m.segment((x - 0.13, 0.43, 0.34), (x + 0.13, 0.43, 0.34), 0.018, k["metal"], 8)


def hollow(m, x, y, z, r, h, key, n=12):
    ri = r - 0.004
    outer = [
        [
            (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), zz)
            for i in range(n)
        ]
        for zz in (z, z + h)
    ]
    inner = [
        [
            (
                x + ri * math.cos(i * math.tau / n),
                y + ri * math.sin(i * math.tau / n),
                zz,
            )
            for i in range(n)
        ]
        for zz in (z + 0.006, z + h)
    ]
    face(m, outer[0][::-1], key)
    face(m, inner[0], key)
    for i in range(n):
        j = (i + 1) % n
        face(
            m,
            [outer[0][i], outer[0][j], outer[1][j], outer[1][i]],
            PREFIX + "glint" if key == PREFIX + "glass" and i in (0, 3) else key,
        )
        face(m, [inner[0][j], inner[0][i], inner[1][i], inner[1][j]], key)
        face(m, [outer[1][i], outer[1][j], inner[1][j], inner[1][i]], key)


def planar_prop(m, images, src, k, key, center, sx, sy, disc=False):
    x, y = center
    z0, z1 = TOP, TOP + 0.003
    poly = (
        [
            (x + sx * math.cos(i * math.tau / 16), y + sy * math.sin(i * math.tau / 16))
            for i in range(16)
        ]
        if disc
        else [(x - sx, y - sy), (x + sx, y - sy), (x + sx, y + sy), (x - sx, y + sy)]
    )
    a = [(xx, yy, z0) for xx, yy in poly]
    b = [(xx, yy, z1) for xx, yy in poly]
    face(m, a[::-1], k["white"])
    face(
        m,
        b,
        key,
        [((xx - x + sx) / (2 * sx), (yy - y + sy) / (2 * sy)) for xx, yy in poly],
    )
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        face(m, [a[i], a[j], b[j], b[i]], k["white"])
    source_texture(
        images,
        key,
        src,
        lambda u, v: (x - sx + u * 2 * sx, y - sy + v * 2 * sy, z1),
        (32, 24),
    )


def contents(m, k, images, src):
    m.box(-0.26, 0.026, -0.32, 0.09, TOP, TOP + 0.003, k["black"])
    for i, (x, y, h, r) in enumerate(
        [
            (-0.1203, -0.0578, 0.285, 0.031),
            (0.6171875, -0.1796875, 0.31, 0.040),
            (1.109375, -0.015625, 0.31, 0.036),
        ]
    ):
        z = TOP + (0.003 if i == 0 else 0)
        rows = [
            (z, r * 0.88),
            (z + 0.012, r),
            (z + h * 0.58, r),
            (z + h * 0.68, r * 0.85),
            (z + h * 0.78, r * 0.43),
            (z + h * 0.98, r * 0.43),
        ]
        key = PREFIX + "bottle_" + str(i)
        lathe(m, x, y, rows, key, 12)
        lathe(m, x, y, [(z + h * 0.98, r * 0.46), (z + h, r * 0.46)], k["cap"], 12)
        if key not in images:
            im = Image.new("RGBA", (72, 64), PALETTE["green"] + (255,))
            for yy in range(64):
                zz = yy / 63 * h * 0.98
                rad = (
                    r
                    if zz < h * 0.58
                    else (r * (1 - (zz / h - 0.58) * 3) if zz < h * 0.78 else r * 0.43)
                )
                for xx in range(72):
                    theta = xx / 71 * math.tau
                    nx, ny = math.cos(theta), math.sin(theta)
                    if nx + ny < 0:
                        continue
                    rr, g, b, a = sample(src, (x + rad * nx, y + rad * ny, z + zz))
                    green = g > rr * 1.1 and g > b * 0.9
                    paper = rr > 100 and g > 90 and b > 65 and 0.04 < zz < h * 0.65
                    if paper:
                        px, py = project((x + rad * nx, y + rad * ny, z + zz))
                        cx, cy = project((x, y, z + zz))
                        edges = []
                        for sx in range(round(cx) - 6, round(cx) + 7):
                            sr, sg, sb, sa = src.getpixel(
                                (sx + 64, max(0, min(src.height - 1, round(py))))
                            )
                            if sa > 128 and sg > sr * 1.1 and sg > sb * 0.9:
                                edges.append(sx)
                        paper = bool(edges) and min(edges) <= round(px) <= max(edges)
                    if a > 128 and (green or paper):
                        im.putpixel((xx, yy), (rr, g, b, 255))
            images[key] = ImageEnhance.Brightness(im).enhance(1.12)
    for x, y in ((-0.14375, -0.190625), (-0.0422, -0.2297)):
        hollow(m, x, y, TOP + 0.003, 0.040, 0.15, k["glass"])
        ringz = TOP + 0.153
        annulus(m, x, y, ringz - 0.003, ringz + 0.001, 0.041, 0.036, k["white"])
    for x, y in ((0.8203125, -0.1328125), (0.984375, 0.046875)):
        hollow(m, x, y, TOP, 0.045, 0.135, PREFIX + "filledglass")
        key = PREFIX + "filled_inner_" + str(round(x, 6))
        if key not in images:
            im = Image.new("RGBA", (60, 36), PALETTE["amber"] + (255,))
            for yy in range(36):
                h = 0.006 + yy / 35 * 0.103
                for xx in range(60):
                    theta = xx / 59 * math.tau
                    nx, ny = math.cos(theta), math.sin(theta)
                    if nx + ny < 0:
                        continue
                    r, gg, b, a = sample(src, (x + 0.040 * nx, y + 0.040 * ny, TOP + h))
                    if a > 128 and r > gg * 1.2 and gg > b * 1.35 and b < 105:
                        im.putpixel((xx, yy), (r, gg, b, 255))
            images[key] = im
        liq = Mesh()
        lathe(
            liq,
            x,
            y,
            [(TOP + 0.006, 0.040), (TOP + 0.109, 0.040), (TOP + 0.119, 0.040)],
            key,
            12,
        )
        for ps, ke, uv in liq.faces:
            face(
                m,
                ps,
                k["pale"] if min(p[2] for p in ps) >= TOP + 0.109 - 1e-9 else ke,
                uv,
            )
    x, y = -0.38, -0.15
    hollow(m, x, y, TOP, 0.055, 0.026, k["black"])
    for dx, dy in ((-0.02, 0.005), (0.012, -0.012), (0.019, 0.015)):
        m.box(
            x + dx - 0.012,
            x + dx + 0.012,
            y + dy - 0.006,
            y + dy + 0.006,
            TOP + 0.006,
            TOP + 0.014,
            k["white"],
        )
    for i, (x, y, r) in enumerate(
        (
            (0.12094, -0.0822, 0.04),
            (0.5506, -0.1056, 0.04),
            (0.7694, -0.0275, 0.04),
            (1.2147, -0.2072, 0.045),
        )
    ):
        planar_prop(m, images, src, k, PREFIX + "coaster_" + str(i), (x, y), r, r, True)
    planar_prop(m, images, src, k, PREFIX + "wrapper", (1.2928, -0.0978), 0.125, 0.018)
    planar_prop(m, images, src, k, PREFIX + "card", (1.3944, -0.1994), 0.037, 0.035)


def frontpoint(px, py):
    slope = (FT - FB) / (UNDER - 0.05)
    a = 192 + 64 * (FB - slope * 0.05)
    z = (a + 0.5 * px - py) / (K - 64 * slope)
    return (front_y(z) + (px - 64) / 64, front_y(z), z)


def prints(m, k, images, src):
    for key, quad, size in [
        ("small_sign", [(73, 154), (91, 163), (95, 168), (77, 159)], (48, 16)),
        ("green_label", [(159, 213), (169, 218), (173, 226), (163, 221)], (24, 24)),
        ("large_label", [(161, 224), (174, 231), (180, 240), (167, 233)], (32, 32)),
    ]:
        name = PREFIX + key
        tl, tr, br, bl = quad
        if name not in images:
            images[name] = src.transform(
                size,
                Image.Transform.QUAD,
                tuple(q for p in (tl, bl, br, tr) for q in (p[0] + 64, p[1])),
                Image.Resampling.BICUBIC,
            )
            images[name].putalpha(255)
        ps = [frontpoint(*p) for p in quad]
        if normal(ps)[1] < 0:
            ps.reverse()
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        else:
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        n = normal(ps)
        ps = [tuple(p[j] + n[j] * 0.0008 for j in range(3)) for p in ps]
        back = [tuple(p[j] - n[j] * 0.0015 for j in range(3)) for p in ps]
        face(m, ps, name, uv)
        face(m, back[::-1], k["purple"])
        for i in range(4):
            j = (i + 1) % 4
            face(m, [back[i], back[j], ps[j], ps[i]], k["purple"])


def build(images, art):
    k = {a: PREFIX + a for a in PALETTE}
    for a, c in PALETTE.items():
        images.setdefault(
            k[a], Image.new("RGBA", (4, 4), c + (78 if a == "glass" else 255,))
        )
    images.setdefault(PREFIX + "glint", Image.new("RGBA", (4, 4), (226, 226, 217, 175)))
    images.setdefault(
        PREFIX + "filledglass", Image.new("RGBA", (4, 4), (176, 130, 67, 35))
    )
    src = source_canvas(art)
    finishes(images, src)
    m = Mesh()
    cabinet(m, k)
    tread(m, k)
    for i in range(2):
        start = len(m.faces)
        stool(m, k, images, src, i)
        metal_finish(m, images, src, start, i)
    contents(m, k, images, src)
    prints(m, k, images, src)
    outward(m)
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
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Exact two-cell S1 source assembly required")
    global _CACHE
    if PREFIX + "body" not in images or _CACHE is None:
        _CACHE = build(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    return (
        partition_normals(_CACHE, gx, gy, [(0, 0), (1, 0)]),
        "Source-shaped two-cell S1 bar counter, original printed tan slab/purple facade, raised ribbed footrest, two attached worn-red cantilever stools, three green bottles, two empty tumblers, two amber glasses, ashtray and original printed coasters/packets",
    )


def annulus(m, x, y, z0, z1, r, ri, key, n=12):
    rows = [
        [
            (
                x + rr * math.cos(i * math.tau / n),
                y + rr * math.sin(i * math.tau / n),
                z,
            )
            for i in range(n)
        ]
        for z, rr in ((z0, r), (z1, r), (z1, ri), (z0, ri))
    ]
    for a, b in zip(rows, rows[1:] + rows[:1]):
        for i in range(n):
            j = (i + 1) % n
            face(m, [a[i], a[j], b[j], b[i]], key)


def metal_finish(m, images, src, start, index):
    ids = [
        i
        for i in range(start, len(m.faces))
        if m.faces[i][1] in (PREFIX + "metal", PREFIX + "metalbed")
        and sum(
            normal(m.faces[i][0])[a] * (0.612372, 0.612372, 0.5)[a] for a in range(3)
        )
        > 0
    ]
    key = PREFIX + "stool_metal"
    if key not in images:
        im = Image.new("RGBA", (64, 56), PALETTE["metal"] + (255,))
        mask = Image.new("L", im.size)
        dr = ImageDraw.Draw(mask)
        for i in ids:
            pts = [project((x - index, y, z)) for x, y, z in m.faces[i][0]]
            dr.polygon([(x - 20, y - 185) for x, y in pts], fill=255)
        valid = set()
        for yy in range(56):
            for xx in range(64):
                if not mask.getpixel((xx, yy)):
                    continue
                r, g, b, a = src.getpixel((xx + 20 + 64, yy + 185))
                if (
                    a > 128
                    and r > 45
                    and abs(r - g) < 42
                    and abs(g - b) < 46
                    and r < g * 1.45
                    and g < b * 1.6
                ):
                    im.putpixel((xx, yy), (r, g, b, 255))
                    valid.add((xx, yy))
        images[key] = ImageEnhance.Brightness(
            fill_seed(im, lambda x, y: (x, y) in valid)
        ).enhance(1.16)
    for i in ids:
        ps, old, uv = m.faces[i]
        coords = [project((x - index, y, z)) for x, y, z in ps]
        m.faces[i] = (
            ps,
            key,
            [
                (max(0, min(1, (x - 20) / 63)), max(0, min(1, (y - 185) / 55)))
                for x, y in coords
            ],
        )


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
