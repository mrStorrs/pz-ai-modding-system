"""Source-shaped mottled broadleaf rosette in a finite woven brown basket."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_plant_42"}
PREFIX = "plant5_"
GROUPS = {"source": ("shisan_plant_42",)}
LEAF_GAIN = 1.08
CX, CY = 0.05, -0.02
TS = (0, 0.10, 0.20, 0.32, 0.44, 0.56, 0.68, 0.80, 0.90, 1)
LEAVES = [
    ((67, 187), (72, 158), (69.5, 136.2), 8.2, -0.10, -8),
    ((66, 188), (58, 159), (46.2, 144.2), 8.0, -0.14, 6),
    ((64, 187), (44, 159), (26, 151), 7.5, -0.16, -5),
    ((64, 181), ((55, 166), (28, 168)), (10, 169), 5.5, -0.12, 8),
    ((64, 189), (40, 179), (14, 194), 7.5, 0.04, -6),
    ((64, 190), (43, 195), (27, 202), 7.0, 0.10, 8),
    ((65, 190), (51, 199), (47, 211), 4.5, 0.12, -10),
    ((66, 190), (57, 201), (59, 216), 6.3, 0.22, 4),
    ((69, 190), (77, 200), (78, 215), 7.5, 0.14, -5),
    ((70, 188), (94, 193), (103, 212), 7.0, 0.06, 7),
    ((70, 186), (94, 176), (109, 188), 6.0, -0.08, -8),
    ((68, 186), (84, 171), (99, 175), 6.5, -0.12, 5),
    ((66, 188), (55, 184), (49, 196), 4.5, 0.20, -6),
    ((69, 191), (88, 186), (104, 202), 6.5, 0.12, -6),
]


def point(u, v, d=0):
    return (
        (d + (u - 64) / 64) / 2,
        (d - (u - 64) / 64) / 2,
        (224 + 32 * d - v) / 78.383666,
    )


def project(p):
    return (64 + 64 * (p[0] - p[1]), 224 + 32 * (p[0] + p[1]) - 78.383666 * p[2])


def dot(a, b):
    return sum(a[j] * b[j] for j in range(3))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    l = math.sqrt(dot(a, a))
    return tuple(v / l for v in a)


def sub(a, b):
    return tuple(a[j] - b[j] for j in range(3))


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


def center(spec, t):
    a, c, b, w, depth, twist = spec[:6]
    if isinstance(c[0], tuple):
        u = (
            (1 - t) ** 3 * a[0]
            + 3 * t * (1 - t) ** 2 * c[0][0]
            + 3 * t * t * (1 - t) * c[1][0]
            + t**3 * b[0]
        )
        v = (
            (1 - t) ** 3 * a[1]
            + 3 * t * (1 - t) ** 2 * c[0][1]
            + 3 * t * t * (1 - t) * c[1][1]
            + t**3 * b[1]
        )
    else:
        u = (1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0]
        v = (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]
    return point(u, v, depth * 1.8 * t)


def leaf_point(spec, t, q):
    axis = unit(sub(center(spec, min(1, t + 0.001)), center(spec, max(0, t - 0.001))))
    cam = unit((0.6123724, 0.6123724, 0.5))
    u = unit(cross(axis, cam))
    v = unit(cross(axis, u))
    angle = math.radians(spec[5] * 3.8 * (0.5 + t * 0.5))
    u = tuple(u[j] * math.cos(angle) + v[j] * math.sin(angle) for j in range(3))
    n = unit(cross(u, axis))
    if dot(n, cam) < 0:
        n = tuple(-v for v in n)
    projected = math.hypot(64 * (u[0] - u[1]), 32 * (u[0] + u[1]) - 78.383666 * u[2])
    factor = 1
    if len(spec) > 6:
        knots = TS
        k = next(
            (i for i in range(len(knots) - 1) if t <= knots[i + 1]), len(knots) - 2
        )
        a = (t - knots[k]) / (knots[k + 1] - knots[k])
        side = 0 if q < 0 else 1
        factor = spec[6][k][side] * (1 - a) + spec[6][k + 1][side] * a
    width = spec[3] / projected * math.sin(math.pi * t) ** 0.65 * factor
    bow = 0.009 * (1 - abs(q) ** 1.3) * math.sin(math.pi * t)
    c = center(spec, t)
    return tuple(c[j] + u[j] * q * width + n[j] * bow for j in range(3)), n


def prepared_specs(canvas):
    def foreground(p):
        u, v = project(p)
        x, y = math.floor(u), math.floor(v)
        if not (0 <= x < 128 and 0 <= y < 256):
            return False
        r, g, b, a = canvas.getpixel((x, y))
        return a > 100 and not (r > g * 1.35 and r > b * 1.5 and r > 12)

    def leaf_pixel(x, y):
        if not (0 <= x < 128 and 0 <= y < 256):
            return False
        r, g, b, a = canvas.getpixel((x, y))
        return a > 100 and g > r * 1.10 and g > b * 1.2

    result = []
    for index, original in enumerate(LEAVES):
        spec = list(original)
        u, v = spec[2]
        if not leaf_pixel(math.floor(u), math.floor(v)):
            candidates = [
                ((x + 0.5 - u) ** 2 + (y + 0.5 - v) ** 2, x + 0.5, y + 0.5)
                for y in range(max(0, int(v) - 9), min(256, int(v) + 10))
                for x in range(max(0, int(u) - 9), min(128, int(u) + 10))
                if leaf_pixel(x, y)
            ]
            _, u, v = min(candidates)
            spec[2] = (u, v)
        spec = tuple(spec)
        factors = []
        for t in TS:
            if t in (0, 1):
                factors.append((1.0, 1.0))
                continue
            sides = []
            for sign in (-1, 1):

                def fits(f):
                    adjusted = spec[:3] + (spec[3] * f,) + spec[4:]
                    return all(
                        foreground(leaf_point(adjusted, t, q * sign)[0])
                        for q in (0, 0.5, 1)
                    )

                if not fits(0):
                    raise ValueError(
                        (
                            "Leaf center outside original physical plant",
                            index,
                            t,
                            project(leaf_point(spec, t, 0)[0]),
                        )
                    )
                lo, hi = 0.0, 1.15
                for _ in range(12):
                    mid = (lo + hi) / 2
                    if fits(mid):
                        lo = mid
                    else:
                        hi = mid
                sides.append(max(0.005, lo * 0.985))
            factors.append(tuple(sides))
        result.append(spec + (tuple(factors),))
    return result


def leaf_bounds(mesh):
    points = [project(p) for ps, key, uv in mesh.faces for p in ps]
    return (
        math.floor(min(p[0] for p in points)) - 2,
        math.floor(min(p[1] for p in points)) - 2,
        math.ceil(max(p[0] for p in points)) + 3,
        math.ceil(max(p[1] for p in points)) + 3,
    )


def leaf_mesh(spec, index):
    m = Mesh()
    positions = []
    back = []
    uv = []
    rows = []
    for k, t in enumerate(TS):
        qs = (0,) if k in (0, len(TS) - 1) else (-1, -0.5, 0, 0.5, 1)
        row = []
        for q in qs:
            p, n = leaf_point(spec, t, q)
            row.append(len(positions))
            positions.append(tuple(p[j] + 0.0012 * n[j] for j in range(3)))
            back.append(tuple(p[j] - 0.0012 * n[j] for j in range(3)))
            uv.append(((q + 1) / 2, 1 - t))
        rows.append(row)
    triangles = []
    for a, b in zip(rows, rows[1:]):
        if len(a) == 1:
            triangles.extend((a[0], b[i], b[i + 1]) for i in range(4))
        elif len(b) == 1:
            triangles.extend((a[i], b[0], a[i + 1]) for i in range(4))
        else:
            for i in range(4):
                triangles.extend(((a[i], b[i], b[i + 1]), (a[i], b[i + 1], a[i + 1])))
    for ids in triangles:
        p = [positions[i] for i in ids]
        n = cross(sub(p[1], p[0]), sub(p[2], p[0]))
        _, expected = leaf_point(spec, sum(1 - uv[i][1] for i in ids) / 3, 0)
        if dot(n, expected) < 0:
            ids = ids[::-1]
        m.face(
            [positions[i] for i in ids],
            PREFIX + "leaf_" + str(index),
            [uv[i] for i in ids],
        )
        m.face(
            [back[i] for i in ids[::-1]],
            PREFIX + "back_" + str(index),
            [uv[i] for i in ids[::-1]],
        )
    perimeter = (
        [rows[0][0]]
        + [r[0] for r in rows[1:-1]]
        + [rows[-1][0]]
        + [r[-1] for r in rows[-2:0:-1]]
    )
    for a, b in zip(perimeter, perimeter[1:] + perimeter[:1]):
        m.face(
            [positions[b], back[b], back[a], positions[a]],
            PREFIX + "back_" + str(index),
            [uv[b], uv[a], uv[a], uv[b]],
        )
    return m


def visibility(leaves):
    owner = [-1] * (128 * 256)
    depth = [-1e9] * (128 * 256)
    cam = (0.6123724, 0.6123724, 0.5)
    for index, m in enumerate(leaves):
        for ps, mat, uv in m.faces:
            if not mat.startswith(PREFIX + "leaf_"):
                continue
            points = [(*project(p), dot(p, cam)) for p in ps]
            for j in range(1, len(points) - 1):
                a, b, c = points[0], points[j], points[j + 1]
                den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(den) < 1e-10:
                    continue
                for y in range(
                    max(0, math.floor(min(a[1], b[1], c[1]))),
                    min(256, math.ceil(max(a[1], b[1], c[1]))),
                ):
                    for x in range(
                        max(0, math.floor(min(a[0], b[0], c[0]))),
                        min(128, math.ceil(max(a[0], b[0], c[0]))),
                    ):
                        aa = (
                            (b[1] - c[1]) * (x + 0.5 - c[0])
                            + (c[0] - b[0]) * (y + 0.5 - c[1])
                        ) / den
                        bb = (
                            (c[1] - a[1]) * (x + 0.5 - c[0])
                            + (a[0] - c[0]) * (y + 0.5 - c[1])
                        ) / den
                        cc = 1 - aa - bb
                        if min(aa, bb, cc) < -1e-8:
                            continue
                        d = aa * a[2] + bb * b[2] + cc * c[2]
                        k = y * 128 + x
                        if d > depth[k]:
                            depth[k] = d
                            owner[k] = index
    return owner


def filled(field, seeds):
    queue = deque(seeds)
    seen = set(seeds)
    if not seeds:
        raise ValueError("A physical leaf has no original visible finish seeds")
    while queue:
        x, y = queue.popleft()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < field.width and 0 <= q[1] < field.height and q not in seen:
                field.putpixel(q, field.getpixel((x, y)))
                seen.add(q)
                queue.append(q)
    field.putalpha(255)
    return field


def materials(images, canvas, leaves):
    if PREFIX + "leaf_0" in images:
        return
    owner = visibility(leaves)
    for i, mesh in enumerate(leaves):
        x0, y0, x1, y1 = leaf_bounds(mesh)
        field = Image.new("RGBA", (x1 - x0, y1 - y0))
        seeds = []
        colors = []
        for sy in range(max(0, y0), min(256, y1)):
            for sx in range(max(0, x0), min(128, x1)):
                if owner[sy * 128 + sx] != i:
                    continue
                r, g, b, a = canvas.getpixel((sx, sy))
                if a < 220 or (r > g * 1.35 and r > b * 1.5 and r > 12):
                    continue
                rgb = tuple(min(255, round(v * LEAF_GAIN)) for v in (r, g, b))
                field.putpixel((sx - x0, sy - y0), rgb + (255,))
                seeds.append((sx - x0, sy - y0))
                colors.append(rgb)
        filled(field, seeds)
        images[PREFIX + "leaf_" + str(i)] = field
        rgb = tuple(round(sum(p[j] for p in colors) / len(colors)) for j in range(3))
        rear = Image.blend(
            Image.new("RGBA", field.size, rgb + (255,)), field, 0.18
        ).point(lambda v: round(v * 0.82))
        rear.putalpha(255)
        images[PREFIX + "back_" + str(i)] = rear
    # Basket seeds exclude green foliage and the alpha83 projected shadow.
    field = Image.new("RGBA", (40, 40))
    seeds = []
    for y in range(40):
        for x in range(40):
            sx = 49 + x
            sy = 196 + y
            if sx >= 128 or sy >= 256:
                continue
            r, g, b, a = canvas.getpixel((sx, sy))
            if (
                54 <= sx <= 83
                and 207 <= sy <= 231
                and a > 150
                and r > g * 1.4
                and r > b * 1.7
                and r > 12
            ):
                field.putpixel(
                    (x, y), tuple(min(255, round(v * 1.22)) for v in (r, g, b)) + (255,)
                )
                seeds.append((x, y))
    filled(field, seeds)
    images[PREFIX + "pot"] = field
    samples = [
        canvas.getpixel((x, y))
        for y in range(188, 205)
        for x in range(63, 71)
        if canvas.getpixel((x, y))[3] > 220
        and canvas.getpixel((x, y))[1] > canvas.getpixel((x, y))[0] * 1.2
    ]
    rgb = tuple(round(sum(p[j] for p in samples) / len(samples)) for j in range(3))
    images[PREFIX + "stem"] = Image.new("RGBA", (8, 8), rgb + (255,))
    images[PREFIX + "soil"] = Image.new("RGBA", (8, 8), (20, 13, 7, 255))


def pot(mesh):
    profile = [(0, 0), (0.125, 0), (0.130, 0.008), (0.132, 0.022)]
    for i in range(8):
        z = 0.025 + i * 0.025
        r = 0.127 + 0.018 * i / 7
        profile.extend(((r, z), (r + 0.003, z + 0.007), (r, z + 0.017)))
    profile.extend(
        ((0.149, 0.231), (0.149, 0.242), (0.134, 0.242), (0.132, 0.017), (0, 0.017))
    )
    start = len(mesh.faces)
    lathe(mesh, profile, PREFIX + "pot", 20, CX, CY)
    for i in range(start, len(mesh.faces)):
        ps, key, uv = mesh.faces[i]
        uv = [
            ((project(p)[0] - 49 - 0.5) / 39, (project(p)[1] - 196 - 0.5) / 39)
            for p in ps
        ]
        mesh.faces[i] = (ps, key, uv)
    lathe(mesh, [(0.135, 0.214), (0.135, 0.223)], PREFIX + "soil", 24, CX, CY)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    specs = prepared_specs(canvas)
    leaves = [leaf_mesh(spec, i) for i, spec in enumerate(specs)]
    materials(images, canvas, leaves)
    m = Mesh()
    pot(m)
    crown = [(CX, CY, 0.219), point(67, 201, 0), point(67, 188, 0)]
    sweep(m, crown, 0.013, PREFIX + "stem", 8)
    for i, (spec, leaf) in enumerate(zip(specs, leaves)):
        phase = i * math.tau / len(leaves)
        root = (
            crown[-1][0] + 0.006 * math.cos(phase),
            crown[-1][1] + 0.006 * math.sin(phase),
            crown[-1][2] - 0.005,
        )
        a = center(spec, 0)
        end, n = leaf_point(spec, 0.18, 0)
        sweep(m, [root, a, end], 0.0045, PREFIX + "stem", 6)
        x0, y0, x1, y1 = leaf_bounds(leaf)
        for ps, key, uv in leaf.faces:
            m.face(
                ps,
                key,
                [
                    (
                        (project(p)[0] - x0 - 0.5) / (x1 - x0 - 1),
                        (project(p)[1] - y0 - 0.5) / (y1 - y0 - 1),
                    )
                    for p in ps
                ],
            )
    out = Mesh()
    for ps, key, uv in m.faces:
        for i in range(1, len(ps) - 1):
            out.face([ps[0], ps[i], ps[i + 1]], key, [uv[0], uv[i], uv[i + 1]])
    normals(out)
    return (
        out,
        "Compact variegated broadleaf rosette with fourteen individual curved finite blades, attached petioles and crown, soil and ribbed woven brown basket; original ground shadow excluded from physical geometry",
    )
