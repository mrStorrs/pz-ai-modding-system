"""Whole two-cell crossed sharpened-timber obstacle, measured separately in both source views."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {"shisan_otherfurniture_" + str(i) for i in range(18, 22)}
P = "obstacle_wooden_fence2_"
GROUPS = {
    "S": ("shisan_otherfurniture_18", "shisan_otherfurniture_19"),
    "E": ("shisan_otherfurniture_21", "shisan_otherfurniture_20"),
}


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def unproject(p, z):
    sx, sy = p
    difference = (sx - 64) / 64
    total = (sy + 78.383666 * z - 224) / 32
    return ((total + difference) / 2, (total - difference) / 2, z)


def textures(images, art):
    if P + "bark" in images:
        return
    originals = {}
    for facing, names in GROUPS.items():
        c = Image.new("RGBA", (256, 320))
        for n in names:
            v, im = art[n]
            g = (0, 0) if n == names[0] else ((1, 0) if facing == "S" else (0, 1))
            c.alpha_composite(
                im, (64 + v[4] + 64 * (g[0] - g[1]), v[5] + 32 * (g[0] + g[1]))
            )
        originals[facing] = c
    c = originals["S"]
    for key, rect, condition in [
        ("bark", (114, 156, 121, 178), lambda v: 25 < min(v[:3]) and max(v[:3]) < 155),
        (
            "cut",
            (108, 140, 116, 151),
            lambda v: v[0] > 120 and v[1] > 100 and v[0] > v[2],
        ),
        ("cut_dark", (108, 140, 116, 154), lambda v: 65 < v[0] < 135 and v[0] > v[2]),
    ]:
        vals = [v for v in c.crop(rect).getdata() if v[3] >= 220 and condition(v)]
        if not vals:
            raise ValueError("Missing original Fence2 " + key + " finish")
        images[P + key] = Image.new(
            "RGBA",
            (8, 32),
            tuple(round(sum(v[j] for v in vals) / len(vals)) for j in range(3))
            + (255,),
        )
    grain = Image.new("RGBA", (8, 64))
    for j in range(64):
        t = 0.15 + (j + 0.5) * 0.18 / 64
        sx = 49 + 20 * t
        sy = 140 + 110 * t
        for i in range(8):
            v = c.getpixel((round(64 + sx + (i - 3.5) * 0.12), round(sy)))
            if v[3] < 210 or min(v[:3]) < 25:
                v = images[P + "bark"].getpixel((0, 0))
            grain.putpixel((i, j), v[:3] + (255,))
    images[P + "bark"] = grain
    for f, c in originals.items():
        b = Image.new("RGBA", c.size, grain.getpixel((3, 32)))
        for y in range(c.height):
            for x in range(c.width):
                v = c.getpixel((x, y))
                if v[3] >= 64 and v[0] >= v[1] >= v[2] and max(v[:3]) > 25:
                    b.putpixel((x, y), v[:3] + (255,))
        b.putalpha(255)
        images[P + "source" + f] = b


def face(m, ps, f, uv=None):
    a = [ps[1][j] - ps[0][j] for j in range(3)]
    b = [ps[2][j] - ps[0][j] for j in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    if (
        n[0] * 0.612372 + n[1] * 0.612372 + n[2] * 0.5 > 0
        and n[0] * -0.519615 + n[1] * -0.692820 + n[2] * 0.5 <= 0
    ):
        coords = []
        for p in ps:
            x, y = project(p)
            coords.append((max(0, min(1, (x + 64) / 255)), max(0, min(1, y / 319))))
        m.face(ps, P + "source" + f, coords)
    else:
        m.face(ps, P + "bark", uv)


def norm(v):
    l = math.sqrt(sum(a * a for a in v))
    return tuple(a / l for a in v)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def pointed(m, base, tip, f, n=8, radius=0.039, apex=None):
    h = tip[2]
    s = ((tip[0] - base[0]) / h, (tip[1] - base[1]) / h)
    axis = norm((s[0], s[1], 1))
    u = norm(cross(axis, (1, 0, 0)))
    v = cross(axis, u)
    U = (u[0] - s[0] * u[2], u[1] - s[1] * u[2])
    V = (v[0] - s[0] * v[2], v[1] - s[1] * v[2])
    cut = 0.105 * axis[2]
    levels = [
        (0, radius * 0.85),
        (0.25 * h, radius * 1.02),
        (0.65 * h, radius * 0.98),
        (h - cut, radius),
    ]
    rings = []
    for z, r in levels:
        rings.append(
            [
                (
                    base[0]
                    + s[0] * z
                    + r
                    * (
                        U[0] * math.cos(i * math.tau / n)
                        + V[0] * math.sin(i * math.tau / n)
                    ),
                    base[1]
                    + s[1] * z
                    + r
                    * (
                        U[1] * math.cos(i * math.tau / n)
                        + V[1] * math.sin(i * math.tau / n)
                    ),
                    z,
                )
                for i in range(n)
            ]
        )
    m.face(rings[0][::-1], P + "cut_dark")
    for row, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            v0 = 1 - levels[row][0] / (h - cut)
            v1 = 1 - levels[row + 1][0] / (h - cut)
            face(
                m,
                [a[i], a[j], b[j], b[i]],
                f,
                [(i / n, v0), ((i + 1) / n, v0), ((i + 1) / n, v1), (i / n, v1)],
            )
    for i in range(n):
        m.face(
            [rings[-1][i], rings[-1][(i + 1) % n], apex or tip],
            P + ("cut" if i not in (5, 6) else "cut_dark"),
            [(0, 1), (1, 1), (0.5, 0)],
        )


def intersection(A, B, C, D):
    ax, ay = B[0] - A[0], B[1] - A[1]
    cx, cy = D[0] - C[0], D[1] - C[1]
    dx, dy = C[0] - A[0], C[1] - A[1]
    det = ay * cx - ax * cy
    t = (cx * dy - cy * dx) / det
    s = (ax * dy - ay * dx) / det
    return t, s, (A[0] + t * ax, A[1] + t * ay)


def spine(m, path, f, n=8):
    primary = 0 if f == "S" else 1
    u = (0, 1, 0) if primary == 0 else (0, 0, 1)
    v = (0, 0, 1) if primary == 0 else (1, 0, 0)
    tip = path[0]
    direction = norm(tuple(path[1][j] - tip[j] for j in range(3)))
    start = tuple(tip[j] + direction[j] * 0.095 for j in range(3))
    centers = [start] + path[1:]
    rings = []
    for p in centers:
        rings.append(
            [
                tuple(
                    p[j]
                    + 0.038
                    * (
                        u[j] * math.cos(i * math.tau / n)
                        + v[j] * math.sin(i * math.tau / n)
                    )
                    for j in range(3)
                )
                for i in range(n)
            ]
        )
    for i in range(n):
        m.face(
            [tip, rings[0][(i + 1) % n], rings[0][i]],
            P + "cut",
            [(0.5, 0), (1, 1), (0, 1)],
        )
    lengths = [0]
    for a, b in zip(centers, centers[1:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(n):
            j = (i + 1) % n
            face(
                m,
                [a[i], a[j], b[j], b[i]],
                f,
                [
                    (i / n, 1 - lengths[k] / lengths[-1]),
                    ((i + 1) / n, 1 - lengths[k] / lengths[-1]),
                    ((i + 1) / n, 1 - lengths[k + 1] / lengths[-1]),
                    (i / n, 1 - lengths[k + 1] / lengths[-1]),
                ],
            )
    m.face(rings[-1], P + "cut_dark")


def whole(f, parts=False):
    pieces = []
    if f == "S":
        A, B, C, D = (48, 140), (65, 250), (89, 164), (9, 218)
        actual_C = (87, 164)
        HU = 0.72
        delta = (22, 11)
    else:
        A, B, C, D = (90, 145), (62, 251), (41, 163), (112, 211)
        actual_C = (43, 163)
        HU = 0.68
        delta = (-22, 11)
    t, s, J = intersection(A, B, C, D)
    HD = HU * (1 - t) / (1 - s)
    core = HU * (1 - t)
    joints = []
    for i in range(4):
        shift = lambda p: (p[0] + i * delta[0], p[1] + i * delta[1])
        for endpoint, height, radius, apex in [
            (A, HU, 0.039, None),
            (C, HD, 0.025, unproject(shift(actual_C), HD)),
        ]:
            base = unproject(shift(B if endpoint == A else D), 0)
            tip = unproject(shift(endpoint), height)
            m = Mesh()
            pointed(m, base, tip, f, radius=radius, apex=apex)
            pieces.append((m, base, tip, None))
        joints.append(unproject(shift(J), core))
    offset = 0.050 if f == "S" else 0.070
    joints = [(x, y, z + offset) for x, y, z in joints]
    core += offset
    a = unproject(
        (40, 168) if f == "S" else (95, 164), core + (0.065 if f == "S" else 0.10)
    )
    b = unproject((160, 237) if f == "S" else (-26, 244), core)
    path = [a, joints[0], joints[-1], b]
    m = Mesh()
    spine(m, path, f)
    pieces.append((m, a, b, path))
    if parts:
        return pieces
    result = Mesh()
    for m, a, b, path in pieces:
        result.faces.extend(m.faces)
    return result


def source_scores(point, f, art):
    sx, sy = project(point)
    scores = []
    for index, n in enumerate(GROUPS[f]):
        v, im = art[n]
        cx = index if f == "S" else 0
        cy = index if f == "E" else 0
        x = sx - v[4] - 64 * (cx - cy)
        y = sy - v[5] - 32 * (cx + cy)
        best = 0
        for dx, dy in (
            (0, 0),
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
            (-2, 0),
            (2, 0),
            (0, -2),
            (0, 2),
        ):
            xx, yy = round(x + dx), round(y + dy)
            if not (0 <= xx < im.width and 0 <= yy < im.height):
                continue
            r, g, b, a = im.getpixel((xx, yy))
            if a >= 64 and r >= g >= b and max(r, g, b) > 25:
                best = max(best, a / (1 + dx * dx + dy * dy))
        scores.append(best)
    if max(scores) == 0:
        scores[int(point[0 if f == "S" else 1] > 0.5)] = 16
    return scores


def owned_piece(piece, a, b, path, f, art, cell):
    axis = tuple(b[i] - a[i] for i in range(3))
    length2 = sum(v * v for v in axis)
    primary = 0 if f == "S" else 1

    def point(t):
        if path:
            value = a[primary] + t * (b[primary] - a[primary])
            for p, q in zip(path, path[1:]):
                if value <= q[primary]:
                    u = max(0, min(1, (value - p[primary]) / (q[primary] - p[primary])))
                    return tuple(p[i] + u * (q[i] - p[i]) for i in range(3))
        return tuple(a[i] + t * axis[i] for i in range(3))

    samples = [source_scores(point((i + 0.5) / 64), f, art) for i in range(64)]
    candidates = []
    for first in (0, 1):
        for k in range(65):
            error = sum(
                v[1 - (first if i < k else 1 - first)] for i, v in enumerate(samples)
            )
            candidates.append((error, int(0 < k < 64), abs(k - 32), first, k))
    error, split, _, first, k = min(candidates)
    result = Mesh()
    if not split:
        owner = first if k == 64 else 1 - first
        if owner == cell:
            result.faces.extend(piece.faces)
        return result
    t = k / 64
    if path:
        normal = [0, 0, 0]
        normal[primary] = 1
        limit = a[primary] + t * (b[primary] - a[primary])
    else:
        normal = axis
        limit = sum(axis[i] * (a[i] + t * axis[i]) for i in range(3))
    keep_lower = cell == first
    if not keep_lower:
        normal = [-v for v in normal]
        limit = -limit
    for ps, material, uv in piece.faces:
        # One exclusive cut per complete timber keeps original overhang ownership without fragmenting it.
        vertices = clean_polygon(
            clip_polygon(list(zip(ps, uv)), normal[0], normal[1], limit, normal[2])
        )
        if len(vertices) >= 3:
            result.face([p for p, u in vertices], material, [u for p, u in vertices])
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("All four original grid sections required")
    textures(images, source_art)
    f = props["Facing"]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    cell = gx if f == "S" else gy
    result = Mesh()
    for piece, a, b, path in whole(f, True):
        result.faces.extend(owned_piece(piece, a, b, path, f, source_art, cell).faces)
    return (
        result.transformed(dx=-gx, dy=-gy),
        "Whole source-shaped crossed timber obstacle: four pointed X-stake stations and central roughwood spine, exclusive authored two-cell timber cuts with real lattice openings and ground-cut feet",
    )
