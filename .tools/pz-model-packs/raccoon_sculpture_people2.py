"""Pale carved woman with folded gown, decorated tilted hat and stemmed goblet."""

import math
from PIL import Image, ImageDraw, ImageFilter
from model_geometry import Mesh

PREFIX = "sculpture_people2_"
NAMES = {"shisan_furniture_5_60", "shisan_furniture_5_61"}


def stone(images, art):
    key = PREFIX + "stone"
    if key not in images:
        patch = art["shisan_furniture_5_60"][1].crop((50, 110, 58, 119))
        if min(p[3] for p in patch.getdata()) < 245:
            raise ValueError("Sculpture stone sample crosses alpha margin")
        rgb = tuple(
            sorted(p[j] for p in patch.getdata())[patch.width * patch.height // 2]
            for j in range(3)
        )
        finish = Image.new("RGBA", (32, 32))
        for y in range(32):
            for x in range(32):
                p = patch.getpixel((x % patch.width, y % patch.height))
                finish.putpixel(
                    (x, y),
                    tuple(
                        min(255, round((rgb[j] * 0.85 + p[j] * 0.15) * 1.13))
                        for j in range(3)
                    )
                    + (255,),
                )
        images[key] = finish
    return key


def connect(mesh, rows, key):
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            mesh.face([a[i], a[j], b[j], b[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for row, reverse in ((rows[0], True), (rows[-1], False)):
        center = tuple(sum(p[j] for p in row) / len(row) for j in range(3))
        for i in range(len(row)):
            points = [center, row[i], row[(i + 1) % len(row)]]
            if reverse:
                points = points[::-1]
            mesh.face(points, key, [(0.5, 0.5), (0, 1), (1, 1)])


def body(mesh, key):
    sections = [
        (0, 0.43, 0.36, -0.01),
        (0.05, 0.46, 0.385, -0.01),
        (0.25, 0.465, 0.39, -0.015),
        (0.35, 0.41, 0.33, -0.02),
        (0.75, 0.35, 0.29, -0.01),
        (1.08, 0.265, 0.225, 0),
        (1.34, 0.19, 0.15, 0),
        (1.47, 0.19, 0.16, 0),
        (1.67, 0.245, 0.18, 0.02),
        (1.84, 0.235, 0.14, 0.01),
        (1.93, 0.12, 0.10, 0.015),
        (2.00, 0.062, 0.065, 0.025),
        (2.065, 0.075, 0.08, 0.035),
        (2.12, 0.090, 0.09, 0.035),
        (2.16, 0.095, 0.095, 0.030),
        (2.205, 0.098, 0.10, 0.020),
        (2.26, 0.08, 0.08, 0.005),
        (2.29, 0.055, 0.06, 0),
    ]
    rows = []
    sides = 32
    for z, rx, ry, cy in sections:
        row = []
        for i in range(sides):
            a = i * math.tau / sides
            fold = (
                0.040 * math.cos(10 * a + 0.4) + 0.015 * math.cos(17 * a - 1)
            ) * max(0, 1 - z / 1.55)
            train = max(0, math.cos(a - 3 * math.pi / 4)) ** 6
            fold -= 0.035 * max(0, 1 - z / 0.20) * train
            if abs(z - 0.25) < 1e-8:
                fold += 0.015 * train
            r = 1 + fold / max(rx, 0.1)
            x = rx * math.cos(a) * r
            y = cy + ry * math.sin(a) * r
            if 2.10 < z < 2.19:
                y += 0.038 * max(0, math.sin(a)) ** 16
            head = max(0, min(1, (z - 1.93) / 0.36))
            row.append(
                (
                    x - 0.06 * head,
                    y - 0.09 * head,
                    z - 0.06 * head + 0.055 * max(0, 1 - z / 0.3) * train,
                )
            )
        rows.append(row)
    connect(mesh, rows, key)


def sweep(mesh, sections, key, sides=10, fold=0):
    rows = []
    last_u = None
    for k, (center, rx, ry) in enumerate(sections):
        previous = sections[max(0, k - 1)][0]
        following = sections[min(len(sections) - 1, k + 1)][0]
        axis = [following[j] - previous[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in axis))
        axis = [v / length for v in axis]
        if last_u is None:
            ref = (1, 0, 0) if abs(axis[0]) < 0.85 else (0, 1, 0)
            u = [
                axis[1] * ref[2] - axis[2] * ref[1],
                axis[2] * ref[0] - axis[0] * ref[2],
                axis[0] * ref[1] - axis[1] * ref[0],
            ]
        else:
            dot = sum(last_u[j] * axis[j] for j in range(3))
            u = [last_u[j] - dot * axis[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in u))
        u = [v / length for v in u]
        last_u = u
        v = [
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        ]
        row = []
        for i in range(sides):
            a = i * math.tau / sides
            f = 1 + fold * math.cos(6 * a + k * 0.5)
            row.append(
                tuple(
                    center[j] + f * (rx * math.cos(a) * u[j] + ry * math.sin(a) * v[j])
                    for j in range(3)
                )
            )
        rows.append(row)
    connect(mesh, rows, key)


def drapery(mesh, key):
    rows = []
    for z, x, y, w in (
        (0.67, -0.12, 0.30, 0.22),
        (0.85, 0.05, 0.32, 0.30),
        (1.05, 0.24, 0.29, 0.23),
        (1.25, 0.22, 0.23, 0.18),
        (1.45, 0.14, 0.15, 0.10),
    ):
        row = []
        for i in range(12):
            a = i * math.tau / 12
            row.append(
                (
                    x + w / 2 * math.cos(a),
                    y + 0.027 * math.sin(a) * (1 + 0.25 * math.cos(4 * a)),
                    z,
                )
            )
        rows.append(row)
    connect(mesh, rows, key)
    over = []
    under = []
    sides = 32
    for t in (0, 0.24, 0.52, 0.78, 1):
        front = []
        back = []
        for i in range(sides):
            a = i * math.tau / sides
            hem = 0.68 + 0.16 * math.cos(a - 0.4) + 0.10 * math.sin(2 * a)
            z = 1.40 * (1 - t) + hem * t
            rx = 0.212 * (1 - t) + 0.36 * t
            ry = 0.176 * (1 - t) + 0.29 * t
            ripple = 0.012 * math.cos(12 * a + 2 * t) * t
            x = (rx + ripple) * math.cos(a)
            y = (ry + ripple) * math.sin(a)
            front.append((x, y, z))
            back.append((x - 0.018 * math.cos(a), y - 0.018 * math.sin(a), z + 0.007))
        over.append(front)
        under.append(back)
    for rows, reverse in ((over, False), (under, True)):
        for a, b in zip(rows, rows[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                ps = [a[i], b[i], b[j], a[j]]
                if reverse:
                    ps = ps[::-1]
                mesh.face(ps, key, [(0, 0), (0, 1), (1, 1), (1, 0)])
    for a, b, reverse in ((over[0], under[0], False), (over[-1], under[-1], True)):
        for i in range(sides):
            j = (i + 1) % sides
            ps = [a[i], a[j], b[j], b[i]]
            if reverse:
                ps = ps[::-1]
            mesh.face(ps, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    bustle = []
    for z, cx, cy, rx, ry in (
        (0.90, 0, -0.22, 0.15, 0.04),
        (0.99, 0.02, -0.27, 0.18, 0.07),
        (1.15, 0, -0.265, 0.19, 0.08),
        (1.35, -0.02, -0.21, 0.18, 0.10),
        (1.49, -0.05, -0.10, 0.12, 0.06),
    ):
        bustle.append(
            [
                (
                    cx + (rx + 0.012 * math.cos(7 * a)) * math.cos(a),
                    cy + (ry + 0.009 * math.cos(7 * a)) * math.sin(a),
                    z,
                )
                for a in [i * math.tau / 16 for i in range(16)]
            ]
        )
    connect(mesh, bustle, key)
    # Raised neckline follows the bodice, remaining embedded in its carved surface.
    path = []
    for i in range(17):
        a = -0.15 + math.pi * 1.10 * i / 16
        path.append(
            (
                (
                    0.218 * math.cos(a),
                    0.135 * math.sin(a) + 0.012,
                    1.84 - 0.025 * math.sin(a),
                ),
                0.010,
                0.010,
            )
        )
    sweep(mesh, path, key, 6)


def hat_turn(p):
    x, y, z = p
    c = math.cos(math.radians(-15))
    s = math.sin(math.radians(-15))
    yy = y * c - z * s
    zz = y * s + z * c
    xx = x * c + zz * s
    zz = -x * s + zz * c
    return (1.065 * xx - 0.065 * yy - 0.08, -0.065 * xx + 1.065 * yy - 0.105, zz + 2.21)


def hat(mesh, key, ornament):
    part = Mesh()
    sides = 40
    upper = []
    lower = []
    for fraction, z in ((0.30, 0.012), (0.68, -0.008), (1, -0.009)):
        upper.append(
            [
                (
                    0.405 * fraction * math.cos(i * math.tau / sides),
                    0.30 * fraction * math.sin(i * math.tau / sides),
                    z
                    + 0.008 * math.cos(i * math.tau / sides * 2)
                    + 0.07 * fraction**3 * max(0, math.sin(i * math.tau / sides)) ** 4,
                )
                for i in range(sides)
            ]
        )
        lower.append([(x, y, zz - 0.014) for x, y, zz in upper[-1]])
    for rows, reverse in ((upper, False), (lower, True)):
        for a, b in zip(rows, rows[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                ps = [a[i], b[i], b[j], a[j]]
                if reverse:
                    ps = ps[::-1]
                part.face(ps, key, [(0, 0), (0, 1), (1, 1), (1, 0)])
        center = (0, 0, 0.012 if not reverse else -0.002)
        for i in range(sides):
            ps = [center, rows[0][i], rows[0][(i + 1) % sides]]
            if reverse:
                ps = ps[::-1]
            part.face(ps, key, [(0.5, 0.5), (0, 0), (1, 0)])
    for i in range(sides):
        j = (i + 1) % sides
        part.face(
            [upper[-1][i], lower[-1][i], lower[-1][j], upper[-1][j]],
            key,
            [(0, 0), (0, 1), (1, 1), (1, 0)],
        )
    crown = []
    for z, rx, ry in (
        (0.004, 0.15, 0.135),
        (0.045, 0.145, 0.125),
        (0.075, 0.115, 0.105),
        (0.085, 0.085, 0.085),
    ):
        crown.append(
            [
                (rx * math.cos(i * math.tau / 24), ry * math.sin(i * math.tau / 24), z)
                for i in range(24)
            ]
        )
    connect(part, crown, key)
    # Scalloped carved rosettes, attached to the front crown/ribbon.
    for cx, cy, cz, radius in (
        (-0.105, 0.13, 0.065, 0.09),
        (0.065, 0.13, 0.055, 0.075),
    ):
        rows = []
        for f, depth in (
            (0.1, 0.030),
            (0.45, 0.042),
            (1, 0.008),
            (0.95, -0.008),
            (0.1, 0.005),
        ):
            row = []
            for i in range(24):
                a = i * math.tau / 24
                r = radius * f * (1 + 0.17 * math.cos(6 * a))
                row.append((cx + r * math.cos(a), cy + depth, cz + r * math.sin(a)))
            rows.append(row)
        # Rosette profiles are perpendicular to Y; explicit rings keep their relief finite.
        for a, b in zip(rows, rows[1:] + rows[:1]):
            for i in range(24):
                j = (i + 1) % 24
                part.face(
                    [a[i], a[j], b[j], b[i]], ornament, [(0, 0), (1, 0), (1, 1), (0, 1)]
                )
    for sign in (-1, 1):
        sweep(
            part,
            [
                ((-0.05 + sign * 0.012, 0.12, 0.10), 0.025, 0.010),
                ((-0.05 + sign * 0.10, 0.07, 0.14), 0.055, 0.013),
                ((-0.05 + sign * 0.17, 0.03, 0.10), 0.035, 0.009),
                ((-0.05 + sign * 0.13, 0.08, 0.065), 0.025, 0.008),
            ],
            ornament,
            10,
        )
    for ps, mat, uv in part.faces:
        mesh.face([hat_turn(p) for p in ps], mat, uv)


def goblet(mesh, key):
    cx, cy = 0.13, 0.49
    profile = [
        (0, 1.760),
        (0.045, 1.760),
        (0.075, 1.895),
        (0.075, 1.909),
        (0.058, 1.909),
        (0.025, 1.785),
        (0, 1.785),
    ]
    for k, (r, z) in enumerate(profile):
        rr, zz = profile[(k + 1) % len(profile)]
        for i in range(24):
            a = i * math.tau / 24
            b = (i + 1) * math.tau / 24
            ps = [
                (cx + r * math.cos(a), cy + r * math.sin(a), z),
                (cx + rr * math.cos(a), cy + rr * math.sin(a), zz),
                (cx + rr * math.cos(b), cy + rr * math.sin(b), zz),
                (cx + r * math.cos(b), cy + r * math.sin(b), z),
            ]
            clean = []
            for p in ps:
                if p not in clean:
                    clean.append(p)
            if len(clean) >= 3:
                mesh.face(
                    clean[::-1], key, [(0, 0), (0, 1), (1, 1), (1, 0)][: len(clean)]
                )
    mesh.frustum(cx, cy, 1.630, 0.047, 0.047, 0.016, key, 16)
    mesh.frustum(cx, cy, 1.646, 0.012, 0.012, 0.114, key, 12)


def carved_normals(mesh):
    # Tight carved hems and ribbon folds retain their crease instead of inverting smooth normals.
    neighbors = {}
    normals = []
    for points, material, uv in mesh.faces:
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        length = math.sqrt(sum(q * q for q in n))
        if length < 1e-12:
            raise ValueError("Degenerate carved surface")
        n = tuple(q / length for q in n)
        normals.append(n)
        for point in points:
            neighbors.setdefault((material, point), []).append(n)
    threshold = math.cos(math.radians(70))
    for i, (points, material, uv) in enumerate(mesh.faces):
        result = []
        face = normals[i]
        for point in points:
            aligned = [
                n
                for n in neighbors[(material, point)]
                if sum(n[j] * face[j] for j in range(3)) >= threshold
            ]
            n = [sum(item[j] for item in aligned) for j in range(3)]
            length = math.sqrt(sum(q * q for q in n))
            result.append(tuple(q / length for q in n))
        mesh.face_normals[i] = result


def model(images, art):
    key = stone(images, art)
    body_key = PREFIX + "body"
    cloth_key = PREFIX + "cloth"
    ornament_key = PREFIX + "ornament"
    images[body_key] = images[key]
    images[cloth_key] = images[key]
    images[ornament_key] = images[key]
    m = Mesh()
    body(m, body_key)
    drapery(m, body_key)
    sweep(
        m,
        [
            ((0.18, 0.005, 1.79), 0.065, 0.065),
            ((0.26, 0.06, 1.76), 0.110, 0.110),
            ((0.30, 0.13, 1.61), 0.095, 0.100),
            ((0.27, 0.24, 1.55), 0.065, 0.070),
        ],
        cloth_key,
        12,
        0.16,
    )
    sweep(
        m,
        [
            ((0.27, 0.23, 1.55), 0.064, 0.060),
            ((0.23, 0.33, 1.58), 0.055, 0.050),
            ((0.15, 0.43, 1.665), 0.043, 0.032),
            ((0.13, 0.475, 1.685), 0.033, 0.027),
        ],
        key,
        10,
    )
    sweep(
        m,
        [
            ((-0.18, 0.005, 1.79), 0.065, 0.065),
            ((-0.29, -0.01, 1.73), 0.110, 0.110),
            ((-0.35, -0.02, 1.55), 0.092, 0.100),
            ((-0.32, -0.03, 1.43), 0.065, 0.070),
        ],
        cloth_key,
        12,
        0.18,
    )
    sweep(
        m,
        [
            ((-0.32, -0.03, 1.43), 0.060, 0.055),
            ((-0.28, 0.03, 1.34), 0.048, 0.040),
            ((-0.225, 0.105, 1.26), 0.04, 0.025),
            ((-0.145, 0.12, 1.16), 0.025, 0.016),
        ],
        key,
        10,
    )
    sweep(
        m,
        [
            ((0.31, 0.19, 1.61), 0.040, 0.025),
            ((0.35, 0.29, 1.49), 0.055, 0.026),
            ((0.33, 0.33, 1.43), 0.050, 0.026),
            ((0.28, 0.34, 1.40), 0.045, 0.025),
            ((0.18, 0.30, 1.45), 0.035, 0.023),
            ((0.22, 0.23, 1.57), 0.040, 0.025),
        ],
        cloth_key,
        8,
    )
    sweep(
        m,
        [
            ((-0.34, -0.02, 1.50), 0.078, 0.070),
            ((-0.32, -0.01, 1.45), 0.085, 0.070),
            ((-0.30, 0.01, 1.42), 0.060, 0.055),
        ],
        cloth_key,
        10,
        0.16,
    )
    # Fingers remain attached to their tapered palm and the goblet stem.
    palm = []
    for z, x, y, rx, ry in (
        (1.10, -0.145, 0.15, 0.040, 0.017),
        (1.18, -0.18, 0.125, 0.045, 0.020),
        (1.26, -0.225, 0.105, 0.035, 0.025),
    ):
        palm.append(
            [
                (
                    x + rx * math.cos(i * math.tau / 8),
                    y + ry * math.sin(i * math.tau / 8),
                    z,
                )
                for i in range(8)
            ]
        )
    connect(m, palm, key)
    for i in range(4):
        sweep(
            m,
            [
                ((-0.19 + i * 0.018, 0.134, 1.15), 0.010, 0.011),
                ((-0.155 + i * 0.015, 0.145, 1.10), 0.009, 0.010),
                ((-0.13 + i * 0.012, 0.15, 1.045), 0.006, 0.007),
            ],
            key,
            6,
        )
    sweep(
        m,
        [
            ((-0.21, 0.13, 1.21), 0.012, 0.012),
            ((-0.195, 0.16, 1.16), 0.010, 0.010),
            ((-0.17, 0.18, 1.13), 0.008, 0.008),
        ],
        key,
        6,
    )
    for i in range(3):
        z = 1.670 + i * 0.017
        sweep(
            m,
            [
                ((0.115, 0.47, z), 0.011, 0.010),
                ((0.15, 0.485, z + 0.002), 0.010, 0.010),
                ((0.145, 0.505, z + 0.005), 0.008, 0.008),
                ((0.125, 0.507, z + 0.005), 0.006, 0.006),
            ],
            key,
            6,
        )
    for sign in (-1, 1):
        sweep(
            m,
            [
                ((sign * 0.18, 0.13, 1.80), 0.006, 0.006),
                ((sign * 0.15, 0.17, 1.62), 0.007, 0.006),
                ((sign * 0.105, 0.16, 1.38), 0.006, 0.006),
            ],
            key,
            6,
        )
    for z, y in (
        (1.42, 0.17),
        (1.50, 0.181),
        (1.59, 0.197),
        (1.68, 0.208),
        (1.77, 0.184),
    ):
        button = Mesh()
        button.frustum(0, 0, 0, 0.009, 0.009, 0.006, key, 6)
        for ps, mat, uv in button.faces:
            m.face([(x + 0.02, zz + y, -yy + z) for x, yy, zz in ps], mat, uv)
    hat(m, key, ornament_key)
    goblet(m, key)
    triangles = Mesh()
    for ps, mat, uv in m.faces:
        for i in range(1, len(ps) - 1):
            triangles.face([ps[0], ps[i], ps[i + 1]], mat, [uv[0], uv[i], uv[i + 1]])
    carved_normals(triangles)
    return triangles


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("People2 requires complete original source_art")
    m = model(images, source_art).transformed(0 if props["Facing"] == "S" else 270)
    pts = [
        (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
        for ps, _, _ in m.faces
        for x, y, z in ps
    ]
    bounds = [min(p[j] for p in pts) for j in (0, 1)] + [
        max(p[j] for p in pts) for j in (0, 1)
    ]
    a = (values[4] + values[2] / 2 - (bounds[0] + bounds[2]) / 2) / 64
    b = (values[5] + values[3] / 2 - (bounds[1] + bounds[3]) / 2) / 32
    m = m.transformed(dx=(a + b) / 2, dy=(b - a) / 2)
    finishes = {}
    for kind in ("body", "cloth"):
        finish_key = PREFIX + kind + "_finish_" + props["Facing"]
        finishes[PREFIX + kind] = finish_key
        if finish_key in images:
            continue
        field = images[PREFIX + "stone"].resize((128, 256))
        detail_mask = Image.new("L", (128, 256))
        draw = ImageDraw.Draw(detail_mask)
        if kind == "body":
            polygons = (
                (
                    ((23, 43), (42, 44), (54, 62), (48, 75), (27, 70)),
                    ((36, 31), (51, 31), (51, 40), (43, 45), (35, 40)),
                )
                if props["Facing"] == "S"
                else (((26, 55), (48, 54), (61, 71), (55, 92), (32, 91)),)
            )
        else:
            polygons = (
                (
                    ((49, 50), (60, 51), (65, 62), (63, 77), (53, 80), (48, 69)),
                    ((16, 47), (23, 45), (28, 59), (22, 64), (15, 56)),
                )
                if props["Facing"] == "S"
                else (
                    ((60, 56), (72, 58), (79, 70), (71, 78), (61, 75)),
                    ((14, 65), (24, 62), (28, 85), (23, 101), (14, 96)),
                )
            )
        for polygon in polygons:
            draw.polygon([(x + values[4], y + values[5]) for x, y in polygon], fill=255)
        detail_mask = detail_mask.filter(ImageFilter.GaussianBlur(1.3))
        for sy in range(image.height):
            for sx in range(image.width):
                red, green, blue, alpha = image.getpixel((sx, sy))
                px = sx + values[4]
                py = sy + values[5]
                lower = 125 if props["Facing"] == "S" else 130
                blend = max(0, min(1, (py - lower) / 25)) if kind == "body" else 0
                blend = blend * blend * (3 - 2 * blend)
                if kind == "body" and props["Facing"] == "E":
                    hand = ((px - 66) / 14) ** 2 + ((py - 149) / 15) ** 2
                    blend *= max(0.65, min(1, (hand - 1) * 2))
                blend = max(blend, detail_mask.getpixel((px, py)) / 255)
                if blend > 0 and alpha > 245:
                    base = field.getpixel((px, py))
                    sample = tuple(
                        min(255, round(channel * 1.13))
                        for channel in (red, green, blue)
                    )
                    if (
                        kind == "body"
                        and props["Facing"] == "E"
                        and 125 < py < 165
                        and ((px - 66) / 14) ** 2 + ((py - 149) / 15) ** 2 < 1.5
                    ):
                        neighbor = image.getpixel((sx, min(image.height - 1, sy + 27)))
                        if neighbor[3] > 245:
                            sample = tuple(
                                min(255, round(channel * 1.13))
                                for channel in neighbor[:3]
                            )
                    field.putpixel(
                        (px, py),
                        tuple(
                            round(base[j] * (1 - blend) + sample[j] * blend)
                            for j in range(3)
                        )
                        + (255,),
                    )
        images[finish_key] = field
    for i, (ps, mat, uv) in enumerate(m.faces):
        if mat not in finishes:
            continue
        u = [ps[1][j] - ps[0][j] for j in range(3)]
        v = [ps[2][j] - ps[0][j] for j in range(3)]
        n = [
            u[(j + 1) % 3] * v[(j + 2) % 3] - u[(j + 2) % 3] * v[(j + 1) % 3]
            for j in range(3)
        ]
        length = math.sqrt(sum(q * q for q in n))
        forward = n[1] if props["Facing"] == "S" else n[0]
        if forward < -0.35 * length:
            continue
        if n[0] + n[1] + 0.816496 * n[2] <= 0:
            continue
        m.faces[i] = (
            ps,
            finishes[mat],
            [
                ((64 * (x - y) + 64) / 128, (224 + 32 * (x + y) - 78.383666 * z) / 256)
                for x, y, z in ps
            ],
        )
    return (
        m,
        "Pale carved woman in folded long gown, puffed sleeves, tilted flower-decorated hat and stemmed goblet",
    )
