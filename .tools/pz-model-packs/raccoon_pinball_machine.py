"""Observed pachinko cabinet and finite open R ornament, retaining original Pinball metadata."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

P = "pinball_machine_"
K = 78.383666
AX = 0
AY = 0
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
HASHES = {
    "shisan_bar_86": "d79fe664560ada178ab541d81202556b8e359e65f0d5d6eb84131625b263c6de",
    "shisan_bar_87": "38de69246cfd50b659b77845363ab79c7171d11d3653bba72dee69a25844c5bc",
}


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


def pixel(x, y, z):
    s = (y - 224 + K * z) / 32
    d = (x - 64) / 64
    return (s / 2 + d / 2 - AX, s / 2 - d / 2 - AY)


def ear(ring):
    ids = list(range(len(ring)))
    tri = []
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (
        c[0] - a[0]
    )
    while len(ids) > 3:
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            if cross(ring[a], ring[b], ring[c]) <= 1e-12:
                continue
            if any(
                all(
                    cross(ring[t], ring[u], ring[v]) >= -1e-12
                    for t, u in ((a, b), (b, c), (c, a))
                )
                for v in ids
                if v not in (a, b, c)
            ):
                continue
            tri.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Non-simple cabinet profile")
    return tri + [tuple(ids)]


def prism(m, xa, xb, ring, key):
    if sum(y * b - a * z for (y, z), (a, b) in zip(ring, ring[1:] + ring[:1])) < 0:
        ring = ring[::-1]
    for ids in ear(ring):
        m.face([(xa, *ring[i]) for i in ids[::-1]], key)
        m.face([(xb, *ring[i]) for i in ids], key)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        m.face([(xa, *a), (xa, *b), (xb, *b), (xb, *a)], key)


def panel(m, x0, x1, yz0, yz1, depth, kind):
    y0, z0 = yz0
    y1, z1 = yz1
    prism(m, x0, x1, [(y0, z0), (y0 - depth, z0), (y1 - depth, z1), (y1, z1)], kind)


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def letter(m):
    # The bridged contour triangulates the real bowl opening rather than using alpha.
    y = -0.20
    depth = 0.065
    outer = [
        (59, 43),
        (74, 50),
        (78, 54),
        (79, 59),
        (78, 63),
        (74, 66),
        (72, 67),
        (73, 71),
        (72, 91),
        (68, 91),
        (68, 75),
        (66, 72),
        (62, 70),
        (58, 68),
        (55, 82),
        (50, 81),
    ]
    hole = [(64, 54), (72, 58), (74, 61), (73, 64), (62, 59)]

    def point(q):
        px, py = q
        x = (px - 64) / 64 + y
        return (x, (224 + 32 * (x + y) - py) / K)

    outer = [
        (
            point(q)[0] + (0.125 if q in ((72, 91), (68, 91)) else 0),
            1.5525 if q in ((72, 91), (68, 91), (55, 82), (50, 81)) else point(q)[1],
        )
        for q in outer
    ]
    hole = list(map(point, hole))
    if area(outer) < 0:
        outer.reverse()
    if area(hole) > 0:
        hole.reverse()
    oi = min(range(len(outer)), key=lambda i: math.dist(outer[i], point((59, 43))))
    hi = min(range(len(hole)), key=lambda i: math.dist(hole[i], point((64, 54))))
    ring = outer[: oi + 1] + hole[hi:] + hole[: hi + 1] + [outer[oi]] + outer[oi + 1 :]
    ids = list(range(len(ring)))
    tri = []
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (
        c[0] - a[0]
    )
    while len(ids) > 3:
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            if cross(ring[a], ring[b], ring[c]) <= 1e-12:
                continue
            if any(
                all(
                    cross(ring[t], ring[u], ring[v]) >= -1e-12
                    for t, u in ((a, b), (b, c), (c, a))
                )
                for v in ids
                if ring[v] not in (ring[a], ring[b], ring[c])
            ):
                continue
            tri.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Cannot triangulate R opening")
    tri.append(tuple(ids))

    def pos(q, back=False):
        return (q[0], y + 0.05 * (2.13 - q[1]) / 0.575 - (depth if back else 0), q[1])

    for a, b, c in tri:
        m.face([pos(ring[i]) for i in (c, b, a)], "letter")
        m.face([pos(ring[i], True) for i in (a, b, c)], "letter")
    for contour in (outer, hole):
        for a, b in zip(contour, contour[1:] + contour[:1]):
            m.face([pos(a), pos(b), pos(b, True), pos(a, True)], "letter")


def geometry():
    m = Mesh()
    x0, x1 = -0.578125, 0.46875
    back = -0.515625
    profile = [
        (-0.03125, 0),
        (0.140625, 0.574),
        (0.140625, 0.65),
        (-0.03125, 0.78),
        (-0.125, 1.28),
        (back, 1.28),
        (-0.328125, 0),
    ]

    def clipped(poly, axis, bound, above):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            aa = a[axis] >= bound if above else a[axis] <= bound
            bb = b[axis] >= bound if above else b[axis] <= bound
            if aa:
                out.append(a)
            if aa != bb:
                t = (bound - a[axis]) / (b[axis] - a[axis])
                out.append(tuple(a[j] + t * (b[j] - a[j]) for j in range(2)))
        return out

    def cut(lo, hi, front=None):
        poly = clipped(clipped(profile, 1, lo, True), 1, hi, False)
        return clipped(poly, 0, front, False) if front is not None else poly

    prism(m, x0, x1, cut(0, 0.598), "case")
    prism(m, x0, x1, cut(0.633, 0.802), "case")
    prism(m, x0, x1, cut(1.25, 1.28), "case")

    def monitor_back(poly):
        out = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            va = a[0] + 0.1875 * a[1] - 0.087
            vb = b[0] + 0.1875 * b[1] - 0.087
            if va <= 0:
                out.append(a)
            if (va <= 0) != (vb <= 0):
                t = va / (va - vb)
                out.append(tuple(a[j] + t * (b[j] - a[j]) for j in range(2)))
        return out

    prism(m, x0 + 0.001, x1 - 0.001, monitor_back(cut(0.80, 1.252)), "case")
    for xa, xb in ((x0, x0 + 0.036), (x1 - 0.036, x1)):
        prism(m, xa, xb, cut(0.80, 1.252), "case")
    prism(m, x0 + 0.001, x1 - 0.001, cut(0.596, 0.635, 0.103), "case")
    for xa, xb in ((x0, -0.47), (0.31, x1)):
        prism(m, xa, xb, cut(0.596, 0.635), "case")
    for xa, xb in ((x0 - 0.001, x0 + 0.025), (x1 - 0.025, x1 + 0.001)):
        prism(m, xa, xb, [(-0.125, 1.274), (-0.125, 1.525), (-0.515625, 1.274)], "case")
    # The upper dark housing supports the projecting marquee and the roof ornament.
    prism(
        m,
        x0 + 0.015,
        x1 - 0.015,
        [(-0.015, 1.275), (-0.06, 1.56), (-0.4375, 1.56), (-0.4375, 1.275)],
        "roof",
    )
    panel(m, x0 - 0.014, x1 + 0.014, (0.006, 1.29), (-0.043, 1.595), 0.030, "marquee")

    # Blue monitor rim and inset original display are finite inclined panels.
    def bezel_y(z):
        return -0.023 + (z - 0.785) * (-0.093 / 0.470)

    for xa, xb in ((x0 + 0.035, x0 + 0.055), (x1 - 0.055, x1 - 0.035)):
        panel(
            m, xa, xb, (bezel_y(0.785), 0.785), (bezel_y(1.255), 1.255), 0.018, "bezel"
        )
    for za, zb in ((0.785, 0.815), (1.233, 1.255)):
        panel(
            m,
            x0 + 0.054,
            x1 - 0.054,
            (bezel_y(za), za),
            (bezel_y(zb), zb),
            0.018,
            "bezel",
        )
    panel(
        m,
        x0 + 0.054,
        x1 - 0.054,
        (bezel_y(0.814) - 0.006, 0.814),
        (bezel_y(1.234) - 0.006, 1.234),
        0.010,
        "screen",
    )
    # Separate sloping controls, lower fascia and seated recessed door.
    panel(m, x0 + 0.012, x1 - 0.012, (0.146, 0.647), (-0.023, 0.779), 0.012, "controls")
    panel(m, x0 + 0.028, x1 - 0.028, (0.0032, 0.085), (0.14603, 0.562), 0.014, "door")
    for za, zb in ((0.575, 0.598), (0.633, 0.648)):
        panel(m, x0 + 0.010, x1 - 0.010, (0.146, za), (0.146, zb), 0.012, "fascia")
    for xa, xb in ((x0 + 0.010, -0.47), (0.31, x1 - 0.010)):
        panel(m, xa, xb, (0.146, 0.596), (0.146, 0.635), 0.012, "fascia")
    prism(
        m,
        0.28,
        0.468,
        [(0.085, 0.690), (0.085, 0.780), (-0.024, 0.815), (-0.024, 0.773)],
        "coinbox",
    )
    for px, py in ((27, 155.5), (31.5, 158), (36, 160.5)):
        d = (px - 64) / 64
        y = (py - 224 + K * (0.647 + 0.146 * (0.132 / 0.169)) - 32 * d) / (
            64 + K * (0.132 / 0.169)
        )
        x = y + d
        z = 0.647 + (0.146 - y) * (0.132 / 0.169)
        n = (0, 0.6156, 0.7881)
        a = (x, y - 0.001 * n[1], z - 0.001 * n[2])
        b = (x, y + 0.008 * n[1], z + 0.008 * n[2])
        m.segment(a, b, 0.020, "buttons", 12)
    m.smooth({"buttons"})
    for i, (ps, kind, uv) in enumerate(m.faces):
        if kind == "case" and normal(ps)[2] > 0.99:
            m.faces[i] = (ps, "roof", uv)
    letter(m)
    return m


def transform(m, name):
    out = Mesh()
    for i, (ps, k, uv) in enumerate(m.faces):
        pp = (
            ps
            if name.endswith("86")
            else [(y + 0.01171875, -x - 0.08984375, z) for x, y, z in ps]
        )
        ns = m.face_normals.get(i)
        if ns and name.endswith("87"):
            ns = [(y, -x, z) for x, y, z in ns]
        out.face(pp, k, uv, ns)
    return out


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
    "case": (117, 8, 50),
    "roof": (28, 27, 29),
    "marquee": (76, 10, 40),
    "bezel": (13, 67, 110),
    "screen": (22, 24, 29),
    "controls": (127, 15, 55),
    "door": (99, 8, 41),
    "fascia": (105, 12, 43),
    "letter": (163, 145, 127),
    "coinbox": (119, 13, 48),
    "buttons": (30, 66, 106),
}


def materials(images, src, m, name):
    prefix = P + name + "_"
    if prefix + "field_case" in images:
        return
    shades, labels = raster(m)
    for kind, base in COLORS.items():
        images[prefix + "plain_" + kind] = Image.new("RGBA", (2, 2), base + (255,))
        seeds = {}
        queue = deque()
        for idx, label in enumerate(labels):
            if label != kind:
                continue
            x, y = idx % 128, idx // 128
            c = src.getpixel((x, y))
            if c[3] < 220:
                continue
            if kind == "roof" and (
                max(c[:3]) > 90 or max(c[:3]) - min(c[:3]) > max(c[:3]) * 0.40
            ):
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
            images[prefix + "field_" + kind] = tex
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
        images[prefix + "field_" + kind] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in HASHES:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == HASHES[name], "Original source drift"
    canonical = geometry()
    meshes = {n: transform(canonical, n) for n in HASHES}
    for n in HASHES:
        art = (values, image) if n == name else (source_art or {}).get(n)
        if art is None:
            continue
        v, im = art
        assert art_hash(v, im) == HASHES[n], "Opposite original source drift"
        src = Image.new("RGBA", (128, 256))
        src.paste(im, (v[4], v[5]))
        materials(images, src, meshes[n], n)
    m = meshes[name]
    out = Mesh()
    other = next(n for n in HASHES if n != name)
    for i, (ps, kind, uv) in enumerate(m.faces):
        use = None
        for n in (name, other):
            key = P + n + "_field_" + kind
            if (
                key in images
                and dot(normal(meshes[n].faces[i][0]), CAM) > 1e-8
                and not images[key].info.get("fallback")
            ):
                use = n
                break
        if use:
            key = P + use + "_field_" + kind
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                (
                    max(0, min(1, (project(p)[0] - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0) / (y1 - y0 - 1))),
                )
                for p in meshes[use].faces[i][0]
            ]
        else:
            key = P + name + "_plain_" + kind
            uv = [(0.5, 0.5)] * len(ps)
        out.face(ps, key, uv, m.face_normals.get(i))
    return (
        out,
        "Pachinko upright cabinet with original display, sloped controls, marquee and finite open R ornament",
    )
