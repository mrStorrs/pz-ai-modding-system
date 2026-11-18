"""Original turned wooden coat tree with a finite hanging dark overcoat."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_rpd4_41"
P = "directors_clothes_rack_"
HASH = "30e247f9114a45775b48d71bcc9cff0a47f149da0dcdd299231cce67e04bc59d"
K = 78.383666
CX = -0.3125
CY = 0
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
Q = math.sqrt(0.5)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][j] - ps[0][j] for j in range(3)]
    b = [ps[2][j] - ps[0][j] for j in range(3)]
    n = tuple(
        a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
        for j in range(3)
    )
    d = math.sqrt(dot(n, n))
    return tuple(v / d for v in n)


def project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def ring(z, r, n=20):
    return [
        (CX + r * math.cos(i * math.tau / n), CY + r * math.sin(i * math.tau / n), z)
        for i in range(n)
    ]


def geometry():
    m = Mesh()
    parts = []
    joints = []

    def record(start, label, parent=None, contact=None):
        parts.append(
            {
                "label": label,
                "start": start,
                "end": len(m.faces),
                "parent": parent,
                "contact": contact,
            }
        )
        return len(parts) - 1

    def loft(rows, label, material, parent=None, contact=None):
        start = len(m.faces)
        m.face(rows[0][::-1], material)
        m.face(rows[-1], material)
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a)):
                j = (i + 1) % len(a)
                for t in ([a[i], a[j], b[j]], [a[i], b[j], b[i]]):
                    m.face(t, material)
        return record(start, label, parent, contact)

    base = loft(
        [
            ring(z, r, 32)
            for z, r in [
                (0, 0.222),
                (0.012, 0.235),
                (0.035, 0.235),
                (0.055, 0.215),
                (0.070, 0.13),
            ]
        ],
        "rounded weighted wood base",
        "wood",
    )
    stem = loft(
        [
            [
                (
                    x + 0.012 * min(1, max(0, (1.65 - z) / 0.1)),
                    y - 0.012 * min(1, max(0, (1.65 - z) / 0.1)),
                    zz,
                )
                for x, y, zz in ring(z, r)
            ]
            for z, r in [
                (0.065, 0.045),
                (0.095, 0.051),
                (0.115, 0.038),
                (0.14, 0.038),
                (0.16, 0.052),
                (0.20, 0.055),
                (0.25, 0.041),
                (0.31, 0.032),
                (0.39, 0.028),
                (1.15, 0.028),
                (1.25, 0.038),
                (1.31, 0.039),
                (1.35, 0.030),
                (1.55, 0.031),
                (1.58, 0.040),
                (1.61, 0.040),
                (1.65, 0.032),
                (1.665, 0.011),
            ]
        ],
        "turned central spindle",
        "wood",
        base,
        (CX, CY, 0.067),
    )

    def tube(path, r, label, parent):
        start = len(m.faces)
        rows = []
        n = 8
        old = path
        path = []
        for i in range(len(old) - 1):
            a, b, c, d = (
                old[max(0, i - 1)],
                old[i],
                old[i + 1],
                old[min(len(old) - 1, i + 2)],
            )
            for k in range(3):
                t = k / 3
                path.append(
                    tuple(
                        0.5
                        * (
                            (2 * b[j])
                            + (-a[j] + c[j]) * t
                            + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                            + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t * t * t
                        )
                        for j in range(3)
                    )
                )
        path.append(old[-1])
        for i, p in enumerate(path):
            a = path[max(0, i - 1)]
            b = path[min(len(path) - 1, i + 1)]
            axis = tuple(b[j] - a[j] for j in range(3))
            d = math.sqrt(dot(axis, axis))
            axis = tuple(v / d for v in axis)
            rad = (path[1][0] - path[0][0], path[1][1] - path[0][1])
            d = math.hypot(*rad)
            u = (-rad[1] / d, rad[0] / d, 0)
            v = (
                axis[1] * u[2] - axis[2] * u[1],
                axis[2] * u[0] - axis[0] * u[2],
                axis[0] * u[1] - axis[1] * u[0],
            )
            rr = r * (0.78 if i == len(path) - 1 else 1)
            rows.append(
                [
                    tuple(
                        p[j]
                        + rr
                        * (
                            u[j] * math.cos(k * math.tau / n)
                            + v[j] * math.sin(k * math.tau / n)
                        )
                        for j in range(3)
                    )
                    for k in range(n)
                ]
            )
        m.face(rows[0][::-1], "wood")
        m.face(rows[-1], "wood")
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                m.face([a[i], a[j], b[j]], "wood")
                m.face([a[i], b[j], b[i]], "wood")
        return record(start, label, parent, path[0])

    def observed_path(points, depth=0):
        out = []
        for i, (px, py) in enumerate(points):
            v = depth * i / (len(points) - 1)
            u = (px - 44) / 90.509668
            out.append(
                (CX + Q * (u + v), CY + Q * (-u + v), (214 + 45.254834 * v - py) / K)
            )
        return out

    upper = []
    for i, (points, depth) in enumerate(
        [
            ([(45, 107), (38, 103), (32, 99), (28, 97), (28, 94), (31, 92)], -0.025),
            (
                [
                    (45, 107),
                    (51, 105),
                    (57, 103),
                    (61, 102),
                    (61, 99),
                    (59, 96),
                    (57, 96),
                ],
                0.025,
            ),
            ([(45, 105), (47, 100), (48, 94), (48, 89), (47, 88)], -0.13),
            ([(45, 105), (45, 101), (46, 97), (46, 94)], 0.12),
        ]
    ):
        upper.append(
            tube(
                observed_path(points, depth), 0.018, "upper curled hook " + str(i), stem
            )
        )
    tube(
        observed_path([(28, 97), (26.5, 99), (26, 101)], -0.025),
        0.017,
        "left hook downturned terminal",
        upper[0],
    )
    tube(
        observed_path([(61, 102), (62, 104), (62, 105)], 0.025),
        0.017,
        "right hook downturned terminal",
        upper[1],
    )
    for i, (points, depth) in enumerate(
        [
            ([(45, 112), (40, 114), (36, 114), (34, 112), (33, 110)], -0.015),
            ([(45, 113), (49, 115), (53, 115), (55, 113)], 0.015),
            ([(45, 113), (47, 117), (48, 120)], -0.09),
            ([(44, 114), (44, 116), (44, 118)], 0.09),
        ]
    ):
        tube(observed_path(points, depth), 0.016, "lower curled hook " + str(i), stem)
    # Object-space cloth rings retain a narrow shoulder, irregular hem and real rear depth.
    rows = []
    n = 24
    for z, rx, ry, left, forward in [
        (0.375, 0.130, 0.065, -0.065, 0.074),
        (0.425, 0.133, 0.070, -0.061, 0.076),
        (0.63, 0.120, 0.074, -0.030, 0.078),
        (0.90, 0.115, 0.072, -0.022, 0.078),
        (1.08, 0.116, 0.062, -0.044, 0.075),
        (1.19, 0.075, 0.049, -0.030, 0.075),
        (1.295, 0.025, 0.026, -0.015, 0.067),
    ]:
        row = []
        for i in range(n):
            a = i * math.tau / n
            fold = 1 + 0.045 * math.sin(6 * a + 0.6) + 0.025 * math.sin(11 * a)
            u = left + rx * math.cos(a) * fold
            v = forward + ry * math.sin(a) * fold
            zz = z + (
                0.025 * math.cos(a) + 0.004 * math.sin(3 * a + 0.4) if z < 0.41 else 0
            )
            row.append((CX + Q * (u + v), CY + Q * (-u + v), zz))
        rows.append(row)
    outer = rows
    inner = []
    for row in rows:
        cc = tuple(sum(p[j] for p in row) / n for j in range(3))
        inner.append(
            [
                (
                    (p[0] - cc[0]) * 0.94 + cc[0],
                    (p[1] - cc[1]) * 0.94 + cc[1],
                    p[2] + (0.009 if row is rows[0] else 0),
                )
                for p in row
            ]
        )
    start = len(m.faces)
    for rr, reverse in [(outer, False), (inner, True)]:
        for a, b in zip(rr, rr[1:]):
            for i in range(n):
                j = (i + 1) % n
                for t in ([a[i], a[j], b[j]], [a[i], b[j], b[i]]):
                    m.face(t[::-1] if reverse else t, "cloth")
    for end in [0, -1]:
        a, b = outer[end], inner[end]
        for i in range(n):
            j = (i + 1) % n
            ps = [a[i], b[i], b[j], a[j]] if end == 0 else [a[i], a[j], b[j], b[i]]
            m.face(ps, "cloth")
    record(start, "open-hem draped coat", stem, (CX + 0.047, CY + 0.047, 1.235))
    m.smooth({"wood", "cloth"})
    for fi, (ps, key, uv) in enumerate(m.faces):
        nn = normal(ps)
        if len(ps) > 3 or any(dot(nn, n) < 0.08 for n in m.face_normals[fi]):
            m.face_normals[fi] = [nn] * len(ps)
    m.parts = parts
    return m


def prepare(images, src):
    if P + "wood_front" in images:
        return
    for label, box in [("wood", (22, 82, 68, 226)), ("cloth", (27, 114, 55, 193))]:
        x0, y0, x1, y1 = box
        colors = {}
        queue = deque()
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, b, a = src.getpixel((x, y))
                valid = (
                    (r > g * 1.12 and r > b * 1.5 and r > 65)
                    if label == "wood"
                    else (r < 103 and g < 105 and b < 96 and g >= r * 0.88)
                )
                if a >= 180 and valid:
                    colors[x, y] = (
                        min(255, round(r / 0.84)),
                        min(255, round(g / 0.84)),
                        min(255, round(b / 0.84)),
                        255,
                    )
                    queue.append((x, y))
        assert colors
        median = tuple(
            sorted(c[j] for c in colors.values())[len(colors) // 2] for j in range(3)
        ) + (255,)
        while queue:
            x, y = queue.popleft()
            for q in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                if x0 <= q[0] < x1 and y0 <= q[1] < y1 and q not in colors:
                    colors[q] = colors[x, y]
                    queue.append(q)
        tex = Image.new("RGBA", (x1 - x0, y1 - y0))
        tex.putdata([colors[x, y] for y in range(y0, y1) for x in range(x0, x1)])
        images[P + label + "_front"] = tex
        images[P + label + "_back"] = Image.new("RGBA", (1, 1), median)
        clean = (36, 143, 43, 179) if label == "cloth" else (29, 210, 36, 218)
        hidden = src.crop(clean)
        hidden.putdata(
            [
                tuple(min(255, round(c / 0.84)) for c in q[:3]) + (255,)
                for q in hidden.getdata()
            ]
        )
        images[P + label + "_back"] = hidden


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == HASH, "Original source drift"
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, (values[4], values[5]))
    prepare(images, src)
    m = geometry()
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(m.faces):
        nn = normal(ps)
        front = dot(nn, CAM) > 0
        box = (22, 82, 68, 226) if key == "wood" else (27, 114, 55, 193)
        if front:
            x0, y0, x1, y1 = box
            uv = [
                (
                    max(0, min(1, (project(p)[0] - x0) / (x1 - x0))),
                    max(0, min(1, (project(p)[1] - y0) / (y1 - y0))),
                )
                for p in ps
            ]
        else:
            uv = (
                [
                    (
                        max(0, min(1, ((p[0] - CX) - (p[1] - CY)) * Q / 0.31 + 0.5)),
                        max(0, min(1, (1.30 - p[2]) / 0.95)),
                    )
                    for p in ps
                ]
                if key == "cloth"
                else [
                    (
                        (math.atan2(p[1] - CY, p[0] - CX) / math.tau) % 1,
                        max(0, min(1, p[2] / 1.68)),
                    )
                    for p in ps
                ]
            )
        out.face(
            ps, P + key + ("_front" if front else "_back"), uv, m.face_normals.get(fi)
        )
    out.parts = m.parts
    assert out.triangles() <= 5000
    return (
        out,
        "Original freestanding turned golden-wood coat tree, rounded ground base, eight finite curled hooks with the two observed forked terminals and one finite dark draped open-hem coat",
    )
