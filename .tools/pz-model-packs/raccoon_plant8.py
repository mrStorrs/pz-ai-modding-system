"""Source-fitted multi-stem narrow-leaf plant in a finite pedestal planter."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_plant_45"
P = "plant8_"
K = 78.383666
AX = 0
AY = 0
CX = 0.015625
CY = -0.015625
SOURCE_HASH = "4e5872bdaa581062a128b9525be70e3e08b32131f707f029090cc21083f6332a"
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][i] - ps[0][i] for i in range(3)]
    b = [ps[2][i] - ps[0][i] for i in range(3)]
    n = [
        a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3]
        for i in range(3)
    ]
    length = math.sqrt(dot(n, n))
    assert length > 1e-12
    return tuple(v / length for v in n)


def project(p):
    x, y, z = p
    return 64 + 64 * (x + AX - y - AY), 224 + 32 * (x + AX + y + AY) - K * z


def lift(px, py, depth=0):
    h = (px - 64) / 90.509668
    v = (py - 224) / 90.509668
    d = 0.5 * (224 - py) / K + depth
    return (
        0.7071067812 * h + 0.3535533906 * v + CAM[0] * d,
        -0.7071067812 * h + 0.3535533906 * v + CAM[1] * d,
        -0.8660254038 * v + 0.5 * d,
    )


def extract(src):
    green = {}
    candidates = []
    for y in range(58, 168):
        for x in range(4, 118):
            r, g, b, a = src.getpixel((x, y))
            if a >= 64 and g > r * 1.08 and g > b * 1.10 and g > 35:
                green[x, y] = g * a / 255
    for y in range(60, 165, 2):
        for x in range(5, 116, 2):
            if (x, y) in green and sum(
                (x + i, y + j) in green
                for i, j in (
                    (0, 1),
                    (0, -1),
                    (1, 0),
                    (-1, 0),
                    (1, 1),
                    (-1, -1),
                    (1, -1),
                    (-1, 1),
                )
            ) >= 5:
                candidates.append((x, y))
    distances = {q: 1e5 for q in candidates}
    centers = []
    for i in range(min(172, len(candidates))):
        q = max(candidates, key=lambda q: distances[q] * (0.7 + green[q] / 180))
        centers.append(q)
        candidates.remove(q)
        for a in candidates:
            distances[a] = min(distances[a], (a[0] - q[0]) ** 2 + (a[1] - q[1]) ** 2)
    sprays = []
    total = 0
    for index, (x, y) in enumerate(centers):
        rays = []
        for j in range(20):
            angle = j * math.tau / 20
            dx, dy = math.cos(angle), math.sin(angle)
            last = 0
            score = 0
            gaps = 0
            for d in range(1, 10):
                q = (round(x + dx * d), round(y + dy * d))
                if q in green:
                    score += green[q]
                    last = d
                    gaps = 0
                else:
                    gaps += 1
                if gaps >= 2:
                    break
            if last >= 3:
                rays.append((score / (last**0.4), j, last))
        rays.sort(reverse=True)
        chosen = []
        for score, j, length in rays:
            if all(min((j - k) % 20, (k - j) % 20) >= 3 for k, l in chosen):
                chosen.append((j, length))
            if len(chosen) == 4:
                break
        if len(chosen) < 2:
            continue
        sprays.append((x, y, chosen))
        total += len(chosen)
    return sprays


def geometry(sprays):
    m = Mesh()
    ranges = []
    parents = []
    joints = []
    kinds = []

    def record(start, kind, parent, point):
        ranges.append((start, len(m.faces)))
        parents.append(parent)
        joints.append(point)
        kinds.append(kind)

    def lathe(profile, kind, parent, point, n=14):
        start = len(m.faces)
        rows = [
            [
                (
                    CX + r * math.cos(i * math.tau / n),
                    CY + r * math.sin(i * math.tau / n),
                    z,
                )
                for i in range(n)
            ]
            for r, z in profile
        ]
        m.face(rows[0][::-1], kind)
        m.face(rows[-1], kind)
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                m.face([a[i], a[j], b[j], b[i]], kind)
        record(start, kind, parent, point)
        return len(ranges) - 1

    profile = [
        (0.145, 0),
        (0.148, 0.025),
        (0.117, 0.115),
        (0.070, 0.18),
        (0.070, 0.193),
        (0.108, 0.215),
        (0.135, 0.28),
        (0.138, 0.45),
        (0.146, 0.50),
        (0.125, 0.50),
        (0.123, 0.45),
        (0.105, 0.35),
        (0.075, 0.33),
    ]
    profile = [
        (r, z * 0.86 if z <= 0.193 else 0.166 + (z - 0.193) * 0.964) for r, z in profile
    ]
    lathe(profile, "urn", None, None)
    soil = lathe([(0.075, 0.293), (0.120, 0.405)], "soil", 0, (CX, CY, 0.296))

    def segment(a, b, r, kind, parent, sides=4):
        length = math.dist(a, b)
        u = tuple((b[j] - a[j]) / length for j in range(3))
        aa = tuple(a[j] - u[j] * r for j in range(3))
        bb = tuple(b[j] + u[j] * r for j in range(3))
        start = len(m.faces)
        m.segment(aa, bb, r, kind, sides)
        record(start, kind, parent, a)
        return len(ranges) - 1

    root = (CX - 0.06, CY - 0.06, 0.400)
    root_pixel = project(root)
    root_depth = dot(root, CAM) - 0.5 * (224 - root_pixel[1]) / K
    nodes = [(root_pixel, root, soil, root_depth)]
    known = {root_pixel: nodes[0]}
    paths = [
        (
            0.0,
            [
                root_pixel,
                (62, 181),
                (54, 169),
                (48, 161),
                (44, 153),
                (32, 145),
                (22, 148),
                (12, 150),
            ],
        ),
        (
            0.10,
            [
                root_pixel,
                (67, 179),
                (68, 165),
                (69, 153),
                (64, 140),
                (62, 125),
                (65, 109),
                (67, 92),
                (65, 77),
                (63, 66),
            ],
        ),
        (-0.10, [root_pixel, (70.5, 180), (75.5, 166), (77, 153), (88, 142)]),
        (-0.12, [(65, 109), (55, 104), (50, 92), (49, 77)]),
        (0.18, [(67, 92), (78, 91), (89, 88), (96, 83)]),
        (0.10, [(44, 153), (32, 158), (21, 159)]),
        (0.04, [(77, 153), (96, 152)]),
        (-0.04, [(62, 125), (47, 126), (35, 131), (26, 139)]),
        (0.06, [(54, 169), (56, 161), (59, 153), (60, 145)]),
    ]
    for path_index, (depth, path) in enumerate(paths):
        q, a, parent, d0 = known[path[0]]
        for j, p in enumerate(path[1:], 1):
            d = d0 + (depth - d0) * j / (len(path) - 1)
            b = lift(*p, d)
            kind = (
                "bark" if (path_index < 3 or path_index == 8) and p[1] > 145 else "twig"
            )
            r = (
                0.008
                if kind == "bark" and p[1] > 175
                else 0.005 if kind == "bark" else 0.0025
            )
            parent = segment(a, b, r, kind, parent)
            node = (p, b, parent, d)
            nodes.append(node)
            known[p] = node
            a = b

    def blade(base, tip, width, phase, parent):
        dx, dy = tip[0] - base[0], tip[1] - base[1]
        length = math.hypot(dx, dy)
        perp = (-dy / length, dx / length)
        x, y, d = base
        tx, ty, td = tip
        b = lift(x, y, d)
        t = lift(tx, ty, td)
        f = 0.45
        mid = (x + dx * f, y + dy * f)
        md = d + (td - d) * f
        l = lift(
            mid[0] + perp[0] * width,
            mid[1] + perp[1] * width,
            md + 0.009 * math.sin(phase),
        )
        r = lift(
            mid[0] - perp[0] * width,
            mid[1] - perp[1] * width,
            md - 0.009 * math.sin(phase),
        )
        nn = normal([b, l, t])
        l = tuple(l[j] + nn[j] * 0.0018 for j in range(3))
        r = tuple(r[j] + nn[j] * 0.0018 for j in range(3))
        vertices = [b, l, t, r]
        center = tuple(sum(q[j] for q in vertices) / 4 for j in range(3))
        start = len(m.faces)
        for ids in ((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)):
            ps = [vertices[i] for i in ids]
            if dot(normal(ps), tuple(center[j] - ps[0][j] for j in range(3))) > 0:
                ps.reverse()
            m.face(ps, "leaf")
        point = tuple(0.985 * b[j] + 0.015 * center[j] for j in range(3))
        record(start, "leaf", parent, point)

    for index, (x, y, rays) in enumerate(sprays):
        nearest = min(nodes[1:], key=lambda q: (q[0][0] - x) ** 2 + (q[0][1] - y) ** 2)
        p, a, parent, d0 = nearest
        depth = d0 + 0.38 * math.sin(index * 2.39996323)
        base = lift(x, y, depth)
        parent = segment(a, base, 0.0025, "twig", parent, 3)
        for j, (angle, length) in enumerate(rays):
            theta = angle * math.tau / 20
            tip = (
                x + math.cos(theta) * length * 1.20,
                y + math.sin(theta) * length * 1.20,
                depth + 0.025 * math.sin(index + j * 1.7),
            )
            blade(
                (x, y, depth),
                tip,
                1.30 + 0.22 * math.sin(index + j * 2.3),
                index + j,
                parent,
            )
    m.smooth({"urn", "bark", "twig"})
    m.primitive_ranges = ranges
    m.parents = parents
    m.joints = joints
    m.kinds = kinds
    assert m.triangles() <= 5000, m.triangles()
    return m


def raster(m):
    depth = [-1e9] * (128 * 256)
    shades = [1.0] * (128 * 256)
    labels = [""] * (128 * 256)
    for fi, (ps, key, uv) in enumerate(m.faces):
        nn = normal(ps)
        if dot(nn, CAM) <= 0:
            continue
        normals = m.face_normals.get(fi, [nn] * len(ps))
        pp = [
            project(p) + (dot(p, CAM), 0.65 + 0.35 * max(0, dot(n, LIGHT)))
            for p, n in zip(ps, normals)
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
                    idx = y * 128 + x
                    if z > depth[idx]:
                        depth[idx] = z
                        shades[idx] = aa * al + bb * bl + cc * cl
                        labels[idx] = key
    return shades, labels


COLORS = {
    "urn": (160, 174, 151),
    "soil": (80, 52, 32),
    "bark": (49, 38, 24),
    "twig": (61, 88, 38),
    "leaf": (71, 97, 47),
}


def materials(images, src, m):
    if P + "field_urn" in images:
        return
    shades, labels = raster(m)
    for kind, base in COLORS.items():
        if P + "plain_" + kind not in images:
            images[P + "plain_" + kind] = Image.new("RGBA", (4, 4), base + (255,))
        seeds = {}
        queue = deque()
        for idx, label in enumerate(labels):
            if label != kind:
                continue
            x, y = idx % 128, idx // 128
            c = src.getpixel((x, y))
            r, g, b, a = c
            if a < (64 if kind in ("leaf", "twig", "bark") else 220):
                continue
            if kind == "urn" and not (g >= r * 1.01 and g >= b * 1.04):
                continue
            if kind == "leaf" and not (g >= r * 0.98 and g >= b * 1.02 and g > 30):
                continue
            if kind == "twig" and not (g > r * 1.05 and g > b * 1.08 and g > 30):
                continue
            if kind in ("soil", "bark") and not (r >= g >= b):
                continue
            rgb = tuple(min(255, round(v / shades[idx])) for v in c[:3])
            seeds[x, y] = rgb + (255,)
            queue.append((x, y))
        count = len(seeds)
        source_seeds = list(seeds)
        if not seeds:
            tex = Image.new("RGBA", (1, 1), base + (255,))
            tex.info.update(
                rect=(0, 0, 1, 1), source_seed_count=0, source_seeds=[], fallback=True
            )
            images[P + "field_" + kind] = tex
            continue
        xs = [x for x, y in seeds]
        ys = [y for x, y in seeds]
        rect = (min(xs) - 1, min(ys) - 1, max(xs) + 2, max(ys) + 2)
        while queue:
            x, y = queue.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + dx, y + dy
                if (
                    rect[0] <= q[0] < rect[2]
                    and rect[1] <= q[1] < rect[3]
                    and q not in seeds
                ):
                    seeds[q] = seeds[x, y]
                    queue.append(q)
        tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
        tex.putdata(
            [
                seeds[x, y]
                for y in range(rect[1], rect[3])
                for x in range(rect[0], rect[2])
            ]
        )
        tex.info.update(
            rect=rect,
            source_seed_count=count,
            source_seeds=source_seeds,
            fallback=False,
        )
        images[P + "field_" + kind] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == SOURCE_HASH, "Original source drift"
    src = Image.new("RGBA", (128, 256))
    src.paste(image, (values[4], values[5]))
    marker = P + "plain_leaf"
    if marker not in images:
        sprays = extract(src)
        green = [src.getpixel((x, y)) for x, y, rays in sprays]
        rgb = tuple(
            min(255, round(sorted(c[j] for c in green)[len(green) // 2] / 0.85))
            for j in range(3)
        )
        images[marker] = Image.new("RGBA", (4, 4), rgb + (255,))
        images[marker].info["sprays"] = sprays
    m = geometry(images[marker].info["sprays"])
    materials(images, src, m)
    out = Mesh()
    for i, (ps, kind, uv) in enumerate(m.faces):
        visible = dot(normal(ps), CAM) > 1e-8
        key = P + ("field_" if visible else "plain_") + kind
        if visible and images[key].info.get("fallback"):
            key = P + "plain_" + kind
            visible = False
        if visible:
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
        out.face(ps, key, uv, m.face_normals.get(i))
    return (
        out,
        "Multi-stem narrow-leaf plant with source-shaped finite leaf sprays and a hollow pale-green pedestal planter containing soil",
    )
