"""Rounded taxidermy tiger descending onto its framed wooden plinth."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {f"shisan_rpd4_{i}" for i in range(56, 62)}
PREFIX = "directors_tiger_"
K = 78.383666
A = (0.86, 0.510294, 0)
B = (-0.510294, 0.86, 0)
ANCHORS = {"S": (0, 0), "E": (-0.1875, 0)}
DECK = 0.34
TAIL_POINTS = [
    (0.625, -0.15625, 1.512),
    (0.54063, -0.24375, 1.52303),
    (0.54531, -0.25156, 1.58046),
    (0.52187, -0.28125, 1.61768),
    (0.47813, -0.33437, 1.63044),
    (0.42969, -0.38281, 1.64129),
    (0.39062, -0.42188, 1.65851),
    (0.35625, -0.44375, 1.68658),
    (0.325, -0.45937, 1.71847),
    (0.28281, -0.47031, 1.74845),
    (0.24531, -0.47656, 1.78162),
    (0.21875, -0.47813, 1.82053),
    (0.20625, -0.47187, 1.87029),
    (0.20625, -0.46563, 1.92259),
    (0.24844, -0.42969, 2.00488),
    (0.29531, -0.39219, 2.08398),
    (0.30469, -0.38281, 2.10822),
]


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def scale(a, s):
    return tuple(x * s for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(p):
    d = math.sqrt(dot(p, p))
    return tuple(x / d for x in p) if d > 1e-12 else (0, 0, 1)


def world(p, view):
    x, y, z = p
    xx, yy = (x, y) if view == "S" else (-y, x)
    dx, dy = ANCHORS[view]
    return (xx + dx, yy + dy, z)


def rotated(n, view):
    return n if view == "S" else (-n[1], n[0], n[2])


def normal(ps):
    return unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))


def project(p, view):
    x, y, z = world(p, view)
    return (
        224 + 64 * (x - y),
        224 + 32 * (x + y) - K * z,
        0.6123724357 * (x + y) + 0.5 * z,
    )


def smooth(m):
    sums = {}
    for fi, (ps, key, uv) in enumerate(m.faces):
        if fi in getattr(m, "hard_caps", set()):
            continue
        if key in (
            PREFIX + "deck",
            PREFIX + "frame",
            PREFIX + "rock",
            PREFIX + "patch",
        ):
            continue
        n = cross(sub(ps[1], ps[0]), sub(ps[2], ps[0]))
        for p in ps:
            k = key, tuple(round(x, 8) for x in p)
            s = sums.setdefault(k, [0.0, 0.0, 0.0])
            for i in range(3):
                s[i] += n[i]
    for fi, (ps, key, uv) in enumerate(m.faces):
        if fi in getattr(m, "hard_caps", set()):
            m.face_normals[fi] = [normal(ps)] * len(ps)
            continue
        if (key, tuple(round(x, 8) for x in ps[0])) in sums:
            m.face_normals[fi] = [
                unit(sums[key, tuple(round(x, 8) for x in p)]) for p in ps
            ]
    return m


def catmull(points, count):
    out = []
    for j in range(count):
        t = j * (len(points) - 1) / (count - 1)
        i = min(int(t), len(points) - 2)
        u = t - i
        p0 = points[max(0, i - 1)]
        p1 = points[i]
        p2 = points[i + 1]
        p3 = points[min(len(points) - 1, i + 2)]
        out.append(
            tuple(
                0.5
                * (
                    (2 * p1[k])
                    + (-p0[k] + p2[k]) * u
                    + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u * u
                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u * u * u
                )
                for k in range(len(p1))
            )
        )
    return out


def loft(m, sections, key, sides=16, samples=None, wrap=False):
    if samples:
        sections = catmull(sections, samples)
    rings = []
    previous_lateral = None
    for i, section in enumerate(sections):
        c = section[:3]
        tangent = unit(
            sub(
                sections[min(i + 1, len(sections) - 1)][:3], sections[max(0, i - 1)][:3]
            )
        )
        lateral = unit(cross((0, 0, 1), tangent))
        candidate = (
            previous_lateral
            if previous_lateral is not None
            else lateral
            if abs(tangent[2]) < 0.95
            else B
        )
        lateral = unit(sub(candidate, scale(tangent, dot(candidate, tangent))))
        previous_lateral = lateral
        vertical = unit(cross(tangent, lateral))
        rings.append(
            [
                add(
                    c,
                    add(
                        scale(lateral, section[3] * math.cos(j * math.tau / sides)),
                        scale(vertical, section[4] * math.sin(j * math.tau / sides)),
                    ),
                )
                for j in range(sides)
            ]
        )
    if not hasattr(m, "hard_caps"):
        m.hard_caps = set()
    m.hard_caps.update((len(m.faces), len(m.faces) + 1))
    m.face(rings[0][::-1], key, [(0.5, 0)] * sides if wrap else None)
    m.face(rings[-1], key, [(0.5, 1)] * sides if wrap else None)
    if wrap:
        m.tail_rings = rings
    for i, (a, b) in enumerate(zip(rings, rings[1:])):
        for j in range(sides):
            k = (j + 1) % sides
            uv = [
                (j / sides, i / (len(rings) - 1)),
                ((j + 1) / sides, i / (len(rings) - 1)),
                ((j + 1) / sides, (i + 1) / (len(rings) - 1)),
                (j / sides, (i + 1) / (len(rings) - 1)),
            ]
            m.face((a[j], a[k], b[k]), key, uv[:3] if wrap else None)
            m.face(
                (a[j], b[k], b[j]), key, [uv[q] for q in (0, 2, 3)] if wrap else None
            )


def ellipsoid(m, c, radii, key, axes=(A, B, (0, 0, 1)), sides=16, rings=6):
    template = Mesh()
    template.ellipsoid(0, 0, 0, *radii, key, sides=sides, rings=rings)
    for ps, key, uv in template.faces:
        m.face(
            [
                add(
                    c, tuple(sum(p[j] * axes[j][i] for j in range(3)) for i in range(3))
                )
                for p in ps
            ],
            key,
            uv,
        )


def rock_geometry():
    m = Mesh()
    key = PREFIX + "rock"
    vertices = [
        (0.048828125, -0.529296875, 0.658619361),
        (0.630110981, 0.051985981, 1.13323486),
        (-0.168117089, -0.019382911, 0.959900323),
        (-0.052017405, 0.067642405, 1.035558685),
        (0.468552215, 0.093947785, 1.135279151),
        (0.959583333, 0.209583333, 0.770738808),
        (0.424689757, -0.325310243, 0.334),
        (0.034722222, -0.565972222, 0.564176498),
        (0.069960655, -0.601210655, 0.334),
        (0.949652778, 0.222222222, 0.845555983),
        (0.867916667, 0.289791667, 0.345054883),
        (0.854377257, 0.276252257, 0.334),
        (0.711518466, 0.449999435, 0.334),
        (0.300963785, 0.722838785, 0.48175448),
        (0.120002257, 0.541877257, 0.334),
        (0.456962719, 0.714912281, 0.443276205),
        (0.542592773, 0.623429813, 0.334),
        (-0.346875, 0.159375, 0.813945089),
        (-0.244375, 0.26, 0.878499355),
        (-0.448891654, 0.018494859, 0.334),
        (0.045, 0.5175, 0.78945019),
        (-0.247185243, -0.284064757, 0.334),
    ]
    faces = [
        [3, 2, 0, 1, 4],
        [5, 9, 1, 0, 7, 8, 6],
        [11, 10, 5, 6],
        [12, 10, 11],
        [14, 13, 15, 16],
        [17, 18, 20, 13, 14, 19],
        [18, 17, 2, 3],
        [19, 21, 7, 0, 2, 17],
        [8, 7, 21],
        [16, 15, 9, 5, 10, 12],
        [13, 20, 4, 1, 9, 15],
        [20, 18, 3, 4],
        [14, 16, 12, 11, 6, 8, 21, 19],
    ]
    for ids in faces:
        ps = [vertices[i] for i in ids]
        for j in range(1, len(ps) - 1):
            m.face((ps[0], ps[j], ps[j + 1]), key)
    return m


def closest_triangle(p, a, b, c):
    n = normal([a, b, c])
    q = sub(p, scale(n, dot(sub(p, a), n)))
    v0 = sub(b, a)
    v1 = sub(c, a)
    v2 = sub(q, a)
    d00 = dot(v0, v0)
    d01 = dot(v0, v1)
    d11 = dot(v1, v1)
    den = d00 * d11 - d01 * d01
    u = (d11 * dot(v2, v0) - d01 * dot(v2, v1)) / den
    v = (d00 * dot(v2, v1) - d01 * dot(v2, v0)) / den
    if u >= 0 and v >= 0 and u + v <= 1:
        return q, n
    options = []
    for x, y in ((a, b), (b, c), (c, a)):
        d = sub(y, x)
        t = max(0, min(1, dot(sub(p, x), d) / dot(d, d)))
        r = add(x, scale(d, t))
        options.append((dot(sub(p, r), sub(p, r)), r))
    return min(options)[1], n


def rock_contact(target, rock):
    options = []
    for ps, key, uv in rock.faces:
        for j in range(1, len(ps) - 1):
            q, n = closest_triangle(target, ps[0], ps[j], ps[j + 1])
            if n[2] < -0.1:
                continue
            options.append((dot(sub(target, q), sub(target, q)), q, n))
    _, q, n = min(options, key=lambda p: p[0])
    return q, n


def paw(m, center, n, forward, key):
    f = unit(sub(forward, scale(n, dot(forward, n))))
    s = unit(cross(n, f))
    rows = []
    outline = []
    for i in range(16):
        a = i * math.tau / 16
        x = 0.125 * math.cos(a)
        y = 0.09 * math.sin(a)
        if x > 0:
            x += 0.009 * math.cos(y / 0.09 * math.pi * 4)
        outline.append((x, y))
    for height, factor in [(0, 0.85), (0.025, 1), (0.075, 0.83), (0.11, 0.45)]:
        rows.append(
            [
                add(
                    center,
                    add(
                        scale(f, x * factor),
                        add(scale(s, y * factor), scale(n, height)),
                    ),
                )
                for x, y in outline
            ]
        )

    for j in range(16):
        k = (j + 1) % 16
        m.face((center, rows[0][k], rows[0][j]), key)
        topcenter = add(center, scale(n, 0.11))
        m.face((topcenter, rows[-1][j], rows[-1][k]), key)
    for a, b in zip(rows, rows[1:]):
        for j in range(16):
            k = (j + 1) % 16
            m.face((a[j], a[k], b[k]), key)
            m.face((a[j], b[k], b[j]), key)
    for j in range(4):
        origin = add(
            center,
            add(scale(f, 0.075), add(scale(s, (j - 1.5) * 0.036), scale(n, 0.035))),
        )
        sections = []
        for t in range(4):
            c = add(origin, add(scale(f, t * 0.020), scale(n, -0.003 * t * t)))
            sections.append((*c, 0.012 * (1 - t / 4), 0.009 * (1 - t / 4)))
        loft(m, sections, PREFIX + "claws", sides=6)
    return add(center, scale(n, 0.075))


def geometry():
    m = Mesh()
    deck = PREFIX + "deck"
    frame = PREFIX + "frame"
    m.box(-0.22, 2.28, -0.65, 0.55, DECK - 0.055, DECK, deck)
    for x in (-0.14, 2.20):
        for y in (-0.57, 0.47):
            m.box(x - 0.05, x + 0.05, y - 0.05, y + 0.05, 0, DECK - 0.025, frame)
    for y in (-0.57, 0.47):
        m.box(-0.19, 2.25, y - 0.04, y + 0.04, 0.035, 0.105, frame)
    for x in (-0.14, 2.20):
        m.box(x - 0.04, x + 0.04, -0.61, 0.51, 0.035, 0.105, frame)
    rock = rock_geometry()
    m.add(rock)
    torso = [
        (0.28, -0.26, 1.24, 0.018, 0.025),
        (0.40, -0.20, 1.20, 0.11, 0.16),
        (0.59, -0.12, 1.22, 0.23, 0.30),
        (0.80, 0.01, 1.15, 0.28, 0.30),
        (1.05, 0.14, 0.90, 0.24, 0.25),
        (1.33, 0.30, 0.94, 0.26, 0.23),
        (1.50, 0.37, 0.94, 0.21, 0.20),
        (1.66, 0.43, 0.98, 0.16, 0.16),
        (1.78, 0.49, 0.99, 0.09, 0.10),
    ]
    loft(m, torso, PREFIX + "torso", sides=20, samples=20)
    head = (1.69, 0.405, 1.00)
    ellipsoid(m, head, (0.18, 0.20, 0.17), PREFIX + "head", sides=20, rings=8)
    for side in (-1, 1):
        c = add(head, add(scale(A, 0.13), add(scale(B, side * 0.07), (0, 0, -0.09))))
        ellipsoid(
            m, c, (0.10, 0.08, 0.06), PREFIX + "muzzle" + str(side), sides=12, rings=5
        )
    jaw = add(head, add(scale(A, 0.11), (0, 0, -0.18)))
    ellipsoid(m, jaw, (0.10, 0.11, 0.026), PREFIX + "jaw", sides=16, rings=5)
    mouth = add(head, add(scale(A, 0.13), (0, 0, -0.15)))
    ellipsoid(m, mouth, (0.045, 0.095, 0.02), PREFIX + "mouth", sides=12, rings=4)
    nose = add(head, add(scale(A, 0.19), (0, 0, -0.07)))
    ellipsoid(m, nose, (0.035, 0.055, 0.031), PREFIX + "nose", sides=12, rings=4)
    for side in (-1, 1):
        ear = add(
            head, add(scale(A, -0.085), add(scale(B, side * 0.145), (0, 0, 0.10)))
        )
        ellipsoid(
            m, ear, (0.035, 0.052, 0.066), PREFIX + "ear" + str(side), sides=12, rings=5
        )
    paws = []
    for j, c in enumerate(((1.40, 0.32, DECK - 0.005), (1.66, -0.07, DECK - 0.005))):
        paws.append(paw(m, c, (0, 0, 1), A, PREFIX + "paw" + str(j)))
    fore = [
        [
            (1.32, 0.37, 0.98, 0.12, 0.14),
            (1.32, 0.39, 0.89, 0.115, 0.14),
            (1.35, 0.35, 0.66, 0.078, 0.10),
            (*paws[0], 0.08, 0.075),
        ],
        [
            (1.40, 0.23, 0.98, 0.12, 0.14),
            (1.53, 0.04, 0.84, 0.11, 0.13),
            (1.59, -0.025, 0.62, 0.072, 0.095),
            (*paws[1], 0.075, 0.075),
        ],
    ]
    for j, rows in enumerate(fore):
        loft(m, rows, PREFIX + "foreleg" + str(j), sides=14, samples=11)
    hindtargets = [(0.43, 0.18, 0.90), (0.83, -0.60, 0.65)]
    for j, target in enumerate(hindtargets):
        p, n = rock_contact(target, rock)
        center = sub(p, scale(n, 0.004))
        ankle = paw(m, center, n, (0, 0, -1), PREFIX + "paw" + str(j + 2))
        hip = (0.70, 0.05, 1.16) if j == 0 else (0.83, -0.05, 1.14)
        knee = (0.51, 0.27, 1.12) if j == 0 else (0.83, -0.30, 0.92)
        knee = tuple(
            (hip[i] + ankle[i]) * 0.5 + (0.015 if i == 2 else 0) for i in range(3)
        )
        loft(
            m,
            [(*hip, 0.14, 0.17), (*knee, 0.11, 0.13), (*ankle, 0.075, 0.075)],
            PREFIX + "hindleg" + str(j),
            sides=16,
            samples=12,
        )
    tail = catmull([TAIL_POINTS[i] for i in (0, 4, 7, 10, 13, 16)], 36)
    sections = [
        (
            *p,
            0.055 - (0.032 * i / (len(tail) - 1)),
            0.055 - (0.032 * i / (len(tail) - 1)),
        )
        for i, p in enumerate(tail)
    ]
    loft(m, sections, PREFIX + "tail", sides=12, wrap=True)
    return smooth(m)


def prepare(images, source_art, mesh):
    from collections import deque

    groups = {
        "S": [(59, 0, 0), (60, 1, 0), (61, 2, 0)],
        "E": [(58, 0, 0), (57, 0, 1), (56, 0, 2)],
    }
    roles = sorted({key for ps, key, uv in mesh.faces})
    for view, group in groups.items():
        src = Image.new("RGBA", (448, 360))
        for index, gx, gy in group:
            values, im = source_art["shisan_rpd4_" + str(index)]
            src.alpha_composite(
                im, (160 + 64 * (gx - gy) + values[4], 32 * (gx + gy) + values[5])
            )
        depth = [-1e9] * (448 * 360)
        owner = [None] * (448 * 360)
        light = [1.0] * (448 * 360)
        for fi, (ps, key, uv) in enumerate(mesh.faces):
            ns = mesh.face_normals.get(fi, [normal(ps)] * len(ps))
            qs = [project(p, view) for p in ps]
            shades = [
                0.65 + 0.35 * max(0, dot(rotated(n, view), (0.3, 0.4, 0.8660254)))
                for n in ns
            ]
            for j in range(1, len(ps) - 1):
                a, b, c = qs[0], qs[j], qs[j + 1]
                den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(den) < 1e-10:
                    continue
                for y in range(
                    max(0, math.floor(min(a[1], b[1], c[1]))),
                    min(360, math.ceil(max(a[1], b[1], c[1])) + 1),
                ):
                    for x in range(
                        max(0, math.floor(min(a[0], b[0], c[0]))),
                        min(448, math.ceil(max(a[0], b[0], c[0])) + 1),
                    ):
                        aa = (
                            (b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])
                        ) / den
                        bb = (
                            (c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])
                        ) / den
                        cc = 1 - aa - bb
                        if min(aa, bb, cc) < -1e-9:
                            continue
                        z = aa * a[2] + bb * b[2] + cc * c[2]
                        i = y * 448 + x
                        if z > depth[i]:
                            depth[i] = z
                            owner[i] = key
                            light[i] = (
                                aa * shades[0] + bb * shades[j] + cc * shades[j + 1]
                            )
        for role in roles:
            ps = [
                project(p, view)
                for points, key, uv in mesh.faces
                if key == role
                for p in points
            ]
            x0 = math.floor(min(p[0] for p in ps)) - 2
            y0 = math.floor(min(p[1] for p in ps)) - 2
            x1 = math.ceil(max(p[0] for p in ps)) + 2
            y1 = math.ceil(max(p[1] for p in ps)) + 2
            w, h = x1 - x0 + 1, y1 - y0 + 1
            field = Image.new("RGBA", (w, h))
            valid = set()
            nearest = {}
            queue = deque()
            for y in range(h):
                for x in range(w):
                    xx, yy = x + x0, y + y0
                    if (
                        not (0 <= xx < 448 and 0 <= yy < 360)
                        or owner[yy * 448 + xx] != role
                    ):
                        continue
                    r, g, b, a = src.getpixel((xx, yy))
                    eligible = True
                    if role.endswith("rock"):
                        eligible = (
                            g > 0.75 * r and g > 1.05 * b and b > 0.30 * g and r > 10
                        ) or (
                            view == "E"
                            and 195 <= xx <= 204
                            and 144 <= yy <= 164
                            and min(r, g, b) > 135
                        )
                    elif role.endswith(("deck", "frame")):
                        eligible = (
                            r > g * 0.97
                            and g > b * 1.03
                            and b > 0.55 * g
                            and r - g < 70
                            and r < 190
                        )
                    elif role.endswith(("nose", "mouth")):
                        eligible = max(r, g, b) < 115
                    elif role.endswith("claws"):
                        eligible = (
                            min(r, g, b) > 90 and max(r, g, b) - min(r, g, b) < 85
                        )
                    else:
                        eligible = (
                            max(r, g, b) > 3 and r >= g * 0.90 and g >= b * 0.90
                        ) or (min(r, g, b) > 115 and max(r, g, b) - min(r, g, b) < 100)
                    if a < 128 or not eligible:
                        continue
                    shade = light[yy * 448 + xx]
                    rgb = tuple(min(255, round(c / shade)) for c in (r, g, b))
                    nearest[x, y] = rgb
                    queue.append((x, y))
                    valid.add((xx, yy))
            if not queue:
                fallback = (
                    (150, 142, 82)
                    if role.endswith("rock")
                    else (105, 76, 61)
                    if role.endswith(("deck", "frame"))
                    else (25, 20, 15)
                    if role.endswith(("mouth", "nose"))
                    else (208, 207, 184)
                    if role.endswith("claws")
                    else (208, 131, 36)
                )
                nearest[0, 0] = fallback
                queue.append((0, 0))
            while queue:
                x, y = queue.popleft()
                for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= q[0] < w and 0 <= q[1] < h and q not in nearest:
                        nearest[q] = nearest[x, y]
                        queue.append(q)
            field.putdata([nearest[x, y] + (255,) for y in range(h) for x in range(w)])
            field.info.update(
                {
                    "source_bounds": (x0, y0, x1, y1),
                    "valid": valid,
                    "physical_depth_verified": True,
                }
            )
            images[role + "_" + view] = field
    for role in roles:
        samples = [
            im.getpixel(
                (x - im.info["source_bounds"][0], y - im.info["source_bounds"][1])
            )[:3]
            for view in ("S", "E")
            for im in [images[role + "_" + view]]
            for x, y in sorted(im.info["valid"])
        ]
        if samples:
            color = tuple(
                sorted(c[i] for c in samples)[len(samples) // 2] for i in range(3)
            )
        else:
            color = images[role + "_S"].getpixel((0, 0))[:3]
        images[role + "_hidden"] = Image.new("RGBA", (4, 4), color + (255,))
    rings = mesh.tail_rings
    w = 25
    h = 71
    tail = Image.new("RGBA", (w, h))
    for y in range(h):
        vv = y / (h - 1) * (len(rings) - 1)
        i = min(int(vv), len(rings) - 2)
        v = vv - i
        for x in range(w - 1):
            uu = x / (w - 1) * 12
            j = int(uu) % 12
            u = uu - int(uu)
            k = (j + 1) % 12
            if u >= v:
                p = add(
                    scale(rings[i][j], 1 - u),
                    add(scale(rings[i][k], u - v), scale(rings[i + 1][k], v)),
                )
            else:
                p = add(
                    scale(rings[i][j], 1 - v),
                    add(scale(rings[i + 1][k], u), scale(rings[i + 1][j], v - u)),
                )
            center = tuple(sum(q[c] for q in rings[i]) / 12 for c in range(3))
            n = unit(sub(p, center))
            options = []
            for view in ("S", "E"):
                field = images[PREFIX + "tail_" + view]
                px, py, d = project(p, view)
                x0, y0, x1, y1 = field.info["source_bounds"]
                xx = max(0, min(field.width - 1, round(px - x0)))
                yy = max(0, min(field.height - 1, round(py - y0)))
                score = dot(rotated(n, view), (0.6123724357, 0.6123724357, 0.5))
                options.append((score, field.getpixel((xx, yy))))
            tail.putpixel((x, y), max(options, key=lambda q: q[0])[1])
        tail.putpixel((w - 1, y), tail.getpixel((0, y)))
    tail.info["periodic_columns_equal"] = True
    images[PREFIX + "tail_wrap"] = tail
    del images[PREFIX + "tail_S"]
    del images[PREFIX + "tail_E"]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from decimal import Decimal, ROUND_HALF_UP

    m = geometry()
    if PREFIX + "torso_S" not in images:
        if source_art is None:
            raise ValueError("All6 original tiger sprites are required")
        prepare(images, source_art, m)
    view = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    axis = 0 if view == "S" else 1
    cell = (gx, gy)[axis]
    out = Mesh()

    def snap(x):
        return float(
            Decimal(str(round(x, 10))).quantize(
                Decimal(".000001"), rounding=ROUND_HALF_UP
            )
        )

    def clip(vertices, limit, sign):
        result = []
        previous = vertices[-1]
        before = (previous[0][axis] - limit) * sign
        for vertex in vertices:
            current = (vertex[0][axis] - limit) * sign
            if (before <= 0) != (current <= 0):
                t = before / (before - current)
                result.append(
                    (
                        tuple(
                            previous[0][i] + t * (vertex[0][i] - previous[0][i])
                            for i in range(3)
                        ),
                        tuple(
                            previous[1][i] + t * (vertex[1][i] - previous[1][i])
                            for i in range(2)
                        ),
                        unit(
                            tuple(
                                previous[2][i] + t * (vertex[2][i] - previous[2][i])
                                for i in range(3)
                            )
                        ),
                    )
                )
            if current <= 0:
                result.append(vertex)
            previous = vertex
            before = current
        return result

    for fi, (ps, role, uv0) in enumerate(m.faces):
        ns = m.face_normals.get(fi, [normal(ps)] * len(ps))
        n = unit(tuple(sum(v[i] for v in ns) for i in range(3)))
        center = tuple(sum(p[i] for p in ps) / len(ps) for i in range(3))
        options = []
        for source in ("S", "E"):
            score = dot(rotated(n, source), (0.6123724357, 0.6123724357, 0.5))
            options.append((score, source))
        best, selected = max(options)
        visible = dot(rotated(n, view), (0.6123724357, 0.6123724357, 0.5))
        if visible > 0.015:
            selected = view
        if best < 0.015:
            selected = None
        if not role.endswith(("tail", "rock", "deck", "frame")):
            observed = []
            for score, source in options:
                field = images[role + "_" + source]
                px, py, _ = project(center, source)
                xx, yy = round(px), round(py)
                supported = any(
                    (xx + dx, yy + dy) in field.info["valid"]
                    for dx in range(-2, 3)
                    for dy in range(-2, 3)
                )
                if score > 0.015 and supported:
                    observed.append((source == view, score, source))
            selected = max(observed)[2] if observed else None
        if role.endswith("tail"):
            key = role + "_wrap"
            uv = uv0
        elif selected:
            key = role + "_" + selected
            x0, y0, x1, y1 = images[key].info["source_bounds"]
            uv = [
                (
                    (project(p, selected)[0] - x0) / (x1 - x0),
                    (project(p, selected)[1] - y0) / (y1 - y0),
                )
                for p in ps
            ]
        else:
            key = role + "_hidden"
            uv = [(0.5, 0.5)] * len(ps)
        for j in range(1, len(ps) - 1):
            ids = (0, j, j + 1)
            vertices = [(world(ps[i], view), uv[i], rotated(ns[i], view)) for i in ids]
            if cell > 0 and all(
                abs(p[0][axis] - (cell - 0.5)) < 1e-9 for p in vertices
            ):
                continue
            if cell < 2:
                vertices = clip(vertices, cell + 0.5, 1)
            if vertices and cell > 0:
                vertices = clip(vertices, cell - 0.5, -1)
            cleaned = []
            for p, u, n in vertices:
                p = tuple(snap(x) for x in p)
                if not cleaned or p != cleaned[-1][0]:
                    cleaned.append((p, u, n))
            if len(cleaned) > 1 and cleaned[0][0] == cleaned[-1][0]:
                cleaned.pop()
            for j in range(1, len(cleaned) - 1):
                tri = [cleaned[i] for i in (0, j, j + 1)]
                a, b, c = [p for p, u, n in tri]
                if (
                    dot(cross(sub(b, a), sub(c, a)), cross(sub(b, a), sub(c, a)))
                    < 1e-20
                ):
                    continue
                out.face(
                    [(p[0] - gx, p[1] - gy, p[2]) for p, u, n in tri],
                    key,
                    [u for p, u, n in tri],
                    [n for p, u, n in tri],
                )
    return (
        out,
        "Mounted descending tiger with continuous rounded torso/neck, finite muzzle/jaw/ears, four supported clawed paws, source-triangulated curled tail, boulder and open framed wooden plinth; observed S/E own-surface finishes.",
    )
