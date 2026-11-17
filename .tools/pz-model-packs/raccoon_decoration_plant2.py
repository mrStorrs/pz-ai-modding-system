"""Glossy broadleaf plant in a raised beige cylindrical planter."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_livingroom_23"}
PREFIX = "decoration_plant2_"


def materials(images, art):
    if PREFIX + "pot" in images:
        return
    im = art["shisan_livingroom_23"][1]
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(im, (32, 35))
    for key, box, gain in (
        ("pot", (47, 180, 53, 192), 1.34),
        ("soil", (70, 158, 75, 163), 1.12),
        ("stem", (63, 118, 65, 122), 1.12),
    ):
        field = (
            canvas.crop(box).resize((16, 24)).point(lambda v: min(255, round(v * gain)))
        )
        field.putalpha(255)
        images[PREFIX + key] = field
    field = Image.new("RGBA", (32, 64))
    for y in range(64):
        t = y / 63
        half = 5.5 * math.sin(math.pi * t) ** 0.72 + 0.15
        cx = 61.3 + 0.7 * t
        sy = 140 + 21 * t
        for x in range(32):
            sx = cx + (x / 31 * 2 - 1) * half * 0.82
            p = canvas.getpixel((round(sx), round(sy)))
            field.putpixel(
                (x, y), tuple(min(255, round(v * 1.12)) for v in p[:3]) + (255,)
            )
    images[PREFIX + "leaf"] = field
    ps = list(field.getdata())
    rgb = tuple(round(sum(p[j] for p in ps) / len(ps)) for j in range(3))
    images[PREFIX + "rear"] = Image.blend(
        Image.new("RGBA", (32, 64), rgb + (255,)), field, 0.22
    )
    images[PREFIX + "medium"] = field.point(
        lambda v: round(v * 0.88) if v < 255 else 255
    )
    images[PREFIX + "shade"] = field.point(
        lambda v: round(v * 0.69) if v < 255 else 255
    )
    images[PREFIX + "backtop"] = images[PREFIX + "medium"]
    images[PREFIX + "rearshade"] = images[PREFIX + "rear"].point(
        lambda v: round(v * 0.80) if v < 255 else 255
    )


def lathe(m, profile, key, sides=12, cx=0, cy=0):
    rows = []
    for r, z in profile:
        rows.append(
            [
                (
                    cx + r * math.cos(i * math.tau / sides),
                    cy + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
            if r
            else [(cx, cy, z)]
        )
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            if len(a) == 1:
                m.face([a[0], b[j], b[i]], key, [(0.5, 0.5), (1, 1), (0, 1)])
            elif len(b) == 1:
                m.face([a[i], a[j], b[0]], key, [(0, 0), (1, 0), (0.5, 1)])
            else:
                low = min(z for r, z in profile)
                high = max(z for r, z in profile)
                va = 1 - (a[i][2] - low) / (high - low)
                vb = 1 - (b[i][2] - low) / (high - low)
                m.face(
                    [a[i], a[j], b[j], b[i]],
                    key,
                    [
                        (i / sides, va),
                        (j / sides, va),
                        (j / sides, vb),
                        (i / sides, vb),
                    ],
                )
    if len(rows[0]) > 1:
        m.face(rows[0][::-1], key)
    if len(rows[-1]) > 1:
        m.face(rows[-1], key)


def sweep(m, pts, r, key, sides=6):
    rows = []
    old = None
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        axis = [b[j] - a[j] for j in range(3)]
        length = math.sqrt(sum(x * x for x in axis))
        axis = [x / length for x in axis]
        if old is None:
            old = (0, 0, 1) if abs(axis[2]) < 0.8 else (1, 0, 0)
        u = [
            old[j] - sum(old[k] * axis[k] for k in range(3)) * axis[j] for j in range(3)
        ]
        length = math.sqrt(sum(x * x for x in u))
        u = [x / length for x in u]
        old = u
        v = (
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        )
        rows.append(
            [
                tuple(
                    p[j]
                    + r
                    * (
                        math.cos(k * math.tau / sides) * u[j]
                        + math.sin(k * math.tau / sides) * v[j]
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], key, [(0, 0), (1, 0), (1, 1), (0, 1)])


def normals(m):
    adjacency = {}
    face = []
    for ps, key, uv in m.faces:
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        length = math.sqrt(sum(x * x for x in n))
        n = tuple(x / length for x in n)
        face.append(n)
        for p in ps:
            adjacency.setdefault((key, p), []).append(n)
    for i, (ps, key, uv) in enumerate(m.faces):
        ns = []
        for p in ps:
            selected = [
                n
                for n in adjacency[key, p]
                if sum(n[j] * face[i][j] for j in range(3)) > -0.087
            ]
            n = [sum(q[j] for q in selected) for j in range(3)]
            length = math.sqrt(sum(x * x for x in n))
            ns.append(tuple(x / length for x in n))
        m.face_normals[i] = ns


def point(px, py, depth):
    return (
        (depth + (px - 64) / 64) / 2,
        (depth - (px - 64) / 64) / 2,
        (224 + 32 * depth - py) / 78.383666,
    )


def blade(m, a, b, width, twist, key, rear, images, canvas, index):
    axis = [b[j] - a[j] for j in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    camera = (0.612, 0.612, 0.5)
    u = [
        axis[1] * camera[2] - axis[2] * camera[1],
        axis[2] * camera[0] - axis[0] * camera[2],
        axis[0] * camera[1] - axis[1] * camera[0],
    ]
    n = math.sqrt(sum(v * v for v in u))
    u = [v / n for v in u]
    v = [
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    ]
    u = [u[j] * math.cos(twist) + v[j] * math.sin(twist) for j in range(3)]
    normal = [
        u[1] * axis[2] - u[2] * axis[1],
        u[2] * axis[0] - u[0] * axis[2],
        u[0] * axis[1] - u[1] * axis[0],
    ]
    projected = math.hypot(64 * (u[0] - u[1]), 32 * (u[0] + u[1]) - 78.383666 * u[2])
    w = width / projected
    if index < 29:
        texture = PREFIX + "leaf_" + str(index)
        if texture not in images:
            original = images[key]
            field = Image.new("RGBA", (16, 32))
            for py in range(32):
                t = py / 31
                spread = math.sin(math.pi * t) ** 0.55 * (
                    1 + 0.10 * math.sin(math.pi * t * 3)
                )
                for px in range(16):
                    q = px / 15 * 2 - 1
                    p = [
                        a[j]
                        + (b[j] - a[j]) * t
                        + normal[j] * (0.022 - 0.010 * abs(q)) * math.sin(math.pi * t)
                        + u[j] * w * spread * q
                        for j in range(3)
                    ]
                    sx = round(64 * (p[0] - p[1]) + 64)
                    sy = round(224 + 32 * (p[0] + p[1]) - 78.383666 * p[2])
                    r, g, bv, alpha = canvas.getpixel(
                        (max(0, min(127, sx)), max(0, min(255, sy)))
                    )
                    blend = max(
                        0,
                        min(
                            0.8,
                            (alpha - 210) / 45,
                            (g - r * 0.95) / 18,
                            (g - bv * 1.1) / 18,
                        ),
                    )
                    base = original.getpixel(
                        (
                            round(px / 15 * (original.width - 1)),
                            round(t * (original.height - 1)),
                        )
                    )
                    field.putpixel(
                        (px, py),
                        tuple(
                            round(base[j] * (1 - blend) + min(255, v * 1.10) * blend)
                            for j, v in enumerate((r, g, bv))
                        )
                        + (255,),
                    )
            images[texture] = field
        key = texture

    rows = []
    for t in (0, 0.14, 0.30, 0.48, 0.67, 0.84, 1):
        spread = math.sin(math.pi * t) ** 0.55 * (1 + 0.10 * math.sin(math.pi * t * 3))
        center = [
            a[j] + (b[j] - a[j]) * t + normal[j] * 0.022 * math.sin(math.pi * t)
            for j in range(3)
        ]
        rows.append(
            [
                tuple(
                    center[j]
                    + u[j] * w * spread * q
                    - normal[j] * abs(q) * 0.010 * math.sin(math.pi * t)
                    for j in range(3)
                )
                for q in (-1, 0, 1)
            ]
        )
    top = []
    bottom = []
    uv = []
    indices = []
    for k, row in enumerate(rows):
        if k in (0, 6):
            row = [row[1]]
        indices.append(list(range(len(top), len(top) + len(row))))
        top.extend(row)
        bottom.extend([tuple(p[j] - normal[j] * 0.0025 for j in range(3)) for p in row])
        uv.extend([(q, k / 6) for q in ((0.5,) if k in (0, 6) else (0, 0.5, 1))])
    faces = []
    for arow, brow in zip(indices, indices[1:]):
        if len(arow) == 1:
            faces.extend([(arow[0], brow[0], brow[1]), (arow[0], brow[1], brow[2])])
        elif len(brow) == 1:
            faces.extend([(arow[0], brow[0], arow[1]), (arow[1], brow[0], arow[2])])
        else:
            for j in range(2):
                faces.extend(
                    [
                        (arow[j], brow[j], brow[j + 1]),
                        (arow[j], brow[j + 1], arow[j + 1]),
                    ]
                )
    for ids in faces:
        ps = [top[i] for i in ids]
        ab = [ps[1][j] - ps[0][j] for j in range(3)]
        ac = [ps[2][j] - ps[0][j] for j in range(3)]
        cross = [
            ab[(j + 1) % 3] * ac[(j + 2) % 3] - ab[(j + 2) % 3] * ac[(j + 1) % 3]
            for j in range(3)
        ]
        if sum(cross[j] * normal[j] for j in range(3)) < 0:
            ids = ids[::-1]
        m.face([top[i] for i in ids], key, [uv[i] for i in ids])
        m.face([bottom[i] for i in ids[::-1]], rear, [uv[i] for i in ids[::-1]])
    perimeter = (
        [indices[0][0]]
        + [r[0] for r in indices[1:-1]]
        + [indices[-1][0]]
        + [r[-1] for r in indices[-2:0:-1]]
    )
    for i, k in enumerate(perimeter):
        j = perimeter[(i + 1) % len(perimeter)]
        m.face(
            [top[j], bottom[j], bottom[k], top[k]],
            rear,
            [(0, 0), (0, 1), (1, 1), (1, 0)],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Plant2 requires original source_art")
    materials(images, source_art)
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    m = Mesh()
    pot = PREFIX + "pot"
    soil = PREFIX + "soil"
    stem = PREFIX + "stem"
    leaf = PREFIX + "leaf"
    rear = PREFIX + "rear"
    lathe(
        m,
        [
            (0, 0.34),
            (0.215, 0.34),
            (0.233, 0.355),
            (0.243, 0.84),
            (0.243, 0.87),
            (0.228, 0.87),
            (0.224, 0.835),
            (0.212, 0.38),
            (0, 0.365),
        ],
        pot,
        28,
        0,
        0.01,
    )
    lathe(m, [(0.222, 0.825), (0.222, 0.835)], soil, 28, 0, 0.01)
    for i in range(4):
        a = math.radians(50 + i * 90)
        x = 0.255 * math.cos(a)
        y = 0.01 + 0.255 * math.sin(a)
        lathe(
            m, [(0.011, 0), (0.013, 0.01), (0.013, 0.75), (0.011, 0.77)], pot, 8, x, y
        )
        sweep(
            m, [(x * 0.80, 0.01 + (y - 0.01) * 0.80, 0.44), (x, y, 0.44)], 0.012, pot, 6
        )
    trunk = [
        point(62, 162, 0),
        point(61, 137, 0),
        point(65, 113, -0.015),
        point(64, 88, -0.02),
        point(66, 67, -0.015),
        point(68, 48, -0.01),
    ]
    sweep(m, trunk, 0.010, stem, 7)
    leaves = [
        (62, 140, 62, 162, 5.5, 0.19),
        (61, 139, 35, 155, 5.2, 0.08),
        (62, 140, 83, 153, 5.3, 0.05),
        (64, 127, 50, 132, 5.2, -0.05),
        (64, 127, 80, 138, 5.8, 0.09),
        (65, 124, 96, 111, 6.5, -0.08),
        (61, 121, 39, 120, 4.8, -0.10),
        (65, 117, 47, 132, 5.5, 0.16),
        (64, 110, 34, 107, 4.8, -0.03),
        (64, 111, 47, 116, 4.8, 0.07),
        (66, 109, 72, 118, 5, 0.12),
        (67, 108, 86, 107, 4.5, -0.11),
        (64, 94, 42, 95, 3.5, 0.03),
        (64, 94, 80, 101, 4, -0.08),
        (65, 90, 46, 88, 3.8, 0.09),
        (66, 90, 84, 84, 3.5, -0.04),
        (66, 84, 44, 76, 4.2, -0.03),
        (66, 85, 82, 77, 4, -0.10),
        (66, 74, 43, 70, 3.4, 0.04),
        (66, 74, 58, 79, 3.8, 0.10),
        (67, 73, 88, 77, 3.2, -0.08),
        (67, 70, 82, 63, 3.2, -0.04),
        (66, 65, 52, 61, 3, 0.06),
        (67, 65, 78, 64, 3, -0.10),
        (66, 58, 51, 55, 3, 0.02),
        (68, 58, 79, 53, 3, -0.08),
        (68, 49, 55, 37, 3.5, 0.01),
        (68, 49, 73, 36, 3.3, -0.04),
        (69, 50, 84, 44, 3.1, -0.02),
    ]
    leaves.extend(
        [
            (63, 134, 44, 141, 4, -0.20),
            (66, 135, 82, 129, 4, -0.22),
            (64, 121, 44, 113, 4, -0.25),
            (65, 101, 84, 96, 3, -0.25),
            (64, 100, 48, 100, 3, -0.25),
            (66, 82, 57, 87, 3, -0.20),
            (66, 60, 60, 68, 3, -0.12),
            (66, 69, 58, 71, 3, -0.15),
        ]
    )
    for i, (bx, by, tx, ty, w, depth) in enumerate(leaves):
        depth = max(-0.35, min(0.35, depth * 2.4 + 0.12 * math.sin(i * 2.399)))
        a = point(bx, by, depth * 0.20)
        b = point(tx, ty, depth)
        root = trunk[-1]
        for j in range(len(trunk) - 1):
            ay = (162, 137, 113, 88, 67, 48)[j]
            by_next = (162, 137, 113, 88, 67, 48)[j + 1]
            if by_next <= by + 3 <= ay:
                t = (ay - by - 3) / (ay - by_next)
                root = tuple(
                    trunk[j][k] * (1 - t) + trunk[j + 1][k] * t for k in range(3)
                )
                break
        sweep(m, [root, a], 0.0045, stem, 5)
        blade(
            m,
            a,
            b,
            w,
            math.radians((i % 7 - 3) * 19 if i < 29 else 110 + (i % 5) * 19),
            (
                leaf
                if i in (0, 1, 2, 5, 7, 26, 27)
                else PREFIX + ("backtop" if i >= 29 else "medium")
            ),
            rear if i < 29 else PREFIX + "rearshade",
            images,
            canvas,
            i,
        )
    final = Mesh()
    for ps, key, uv in m.faces:
        for i in range(1, len(ps) - 1):
            final.face([ps[0], ps[i], ps[i + 1]], key, [uv[0], uv[i], uv[i + 1]])
    normals(final)
    return (
        final,
        "Glossy broadleaf plant with pale midrib blades and branching stems in a raised beige cylindrical planter with recessed soil and four slender support legs",
    )
