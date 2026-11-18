"""Source-measured finite forked fence, real chain-link openings and hazard footing."""

import hashlib
import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

P = "wire_mesh_restricted1_"
K = 78.383666
AX = AY = 0
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
COMPENSATE = True
GROUPS = {"S": ["shisan_metalfence_0"], "E": ["shisan_metalfence_3"]}
NAMES = {
    "shisan_metalfence_0": "a028b9fc9b4a132784364c3db024cf67f13cbfa43a12c4129ee80289da01f50b",
    "shisan_metalfence_3": "9f94aecd43fc8df483fc5b0695b85d3908aa646454538010e02005ae56aa3046",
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
            raise ValueError("Non-simple fence profile")
    return tri + [tuple(ids)]


def prism(m, xa, xb, ring, key):
    if sum(y * b - a * z for (y, z), (a, b) in zip(ring, ring[1:] + ring[:1])) < 0:
        ring = ring[::-1]
    for ids in ear(ring):
        m.face([(xa, *ring[i]) for i in ids[::-1]], key)
        m.face([(xb, *ring[i]) for i in ids], key)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        m.face([(xa, *a), (xa, *b), (xb, *b), (xb, *a)], key)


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
                    aa = ((by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)) / den
                    bb = ((cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)) / den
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


def canonical_pixel(u, v, east):
    return (128 - u, v + 2) if east else (u, v)


def source_point(u, v, east, upper=False):
    u, v = canonical_pixel(u, v, east)
    if upper:
        lo, hi = 169 / K, 2.405
        yl, yh = -0.253, (-0.421875 if east else -0.484375)
        slope = (yh - yl) / (hi - lo)
        z = (v - 0.5 * u - 192 - 64 * (yl - slope * lo)) / (64 * slope - K)
        y = yl + slope * (z - lo)
    else:
        y = -0.253
        z = (192 + 64 * y - (v - 0.5 * u)) / K
    return ((u - 64) / 64 + y, y, z)


def skeleton_paths(src, east):
    # The small upper band's actual strand junctions are recovered before meshing.
    pixels = set()
    for y in range(7, 80):
        for x in range(1, 128):
            u, v = canonical_pixel(x + 0.5, y + 0.5, east)
            p = source_point(x + 0.5, y + 0.5, east, True)
            r, g, b, a = src.getpixel((x, y))
            if (
                -0.379 < p[0]
                and 169 / K + 0.006 < p[2] < 2.397
                and u < 127.2
                and a >= 50
                and max(r, g, b) > 20
            ):
                pixels.add((x, y))
    offsets = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))
    while True:
        removed = 0
        for phase in (0, 1):
            drop = []
            for x, y in pixels:
                ns = [(x + dx, y + dy) in pixels for dx, dy in offsets]
                count = sum(ns)
                if (
                    2 <= count <= 6
                    and sum(not ns[i] and ns[(i + 1) % 8] for i in range(8)) == 1
                ):
                    if phase == 0:
                        yes = not (ns[0] and ns[2] and ns[4]) and not (
                            ns[2] and ns[4] and ns[6]
                        )
                    else:
                        yes = not (ns[0] and ns[2] and ns[6]) and not (
                            ns[0] and ns[4] and ns[6]
                        )
                    if yes:
                        drop.append((x, y))
            pixels.difference_update(drop)
            removed += len(drop)
        if not removed:
            break
    graph = {}
    for p in pixels:
        x, y = p
        adj = []
        for dx, dy in offsets:
            q = x + dx, y + dy
            if q not in pixels:
                continue
            if dx and dy and ((x + dx, y) in pixels or (x, y + dy) in pixels):
                continue
            adj.append(q)
        graph[p] = adj
    # Contract adjacent junction pixels into one physical wire crossing.
    mapping = {}
    visited = set()
    for p in graph:
        if p in visited or len(graph[p]) < 3:
            continue
        cluster = {p}
        queue = [p]
        visited.add(p)
        for q in queue:
            for t in graph[q]:
                if t not in visited and len(graph[t]) >= 3:
                    visited.add(t)
                    cluster.add(t)
                    queue.append(t)
        center = tuple(sum(q[j] for q in cluster) / len(cluster) for j in (0, 1))
        for q in cluster:
            mapping[q] = center
    reduced = {}
    for p, adj in graph.items():
        a = mapping.get(p, p)
        reduced.setdefault(a, set())
        for q in adj:
            b = mapping.get(q, q)
            if a != b:
                reduced[a].add(b)
    graph = {p: sorted(adj) for p, adj in reduced.items()}
    pixels = set(graph)
    used = set()
    paths = []
    for p in sorted(pixels, key=lambda p: (len(graph[p]) == 2, p)):
        for q in graph[p]:
            edge = tuple(sorted((p, q)))
            if edge in used:
                continue
            path = [p, q]
            used.add(edge)
            while len(graph[q]) == 2:
                r = next(r for r in graph[q] if r != path[-2])
                edge = tuple(sorted((q, r)))
                if edge in used:
                    break
                used.add(edge)
                path.append(r)
                q = r
            if len(path) > 1:
                paths.append(path)

    def simplify(path):
        if len(path) <= 2:
            return path
        if path[0] == path[-1]:
            mid = len(path) // 2
            return simplify(path[: mid + 1])[:-1] + simplify(path[mid:])
        a, b = path[0], path[-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy)
        dist = [abs(dx * (a[1] - p[1]) - dy * (a[0] - p[0])) / (l or 1) for p in path]
        imax = max(range(len(path)), key=dist.__getitem__)
        if dist[imax] > 0.75:
            return simplify(path[: imax + 1])[:-1] + simplify(path[imax:])
        return [a, b]

    return [simplify(p) for p in paths]


def geometry(src, east):
    m = Mesh()
    parts = []

    def segment(a, b, r, kind, sides=4, label=None):
        if label in ("main_rail", "main_edge"):
            delta = [b[j] - a[j] for j in range(3)]
            length = math.sqrt(dot(delta, delta))
            a = tuple(a[j] - 0.004 * delta[j] / length for j in range(3))
            b = tuple(b[j] + 0.004 * delta[j] / length for j in range(3))
        start = len(m.faces)
        m.segment(a, b, r, kind, sides)
        parts.append((label or kind, start, len(m.faces), a, b, r))

    start = len(m.faces)
    prism(
        m,
        -0.484375,
        0.515625,
        [(-0.140625, 0), (-0.203125, 0.47), (-0.359375, 0.47), (-0.453125, 0)],
        "concrete",
    )
    parts.append(("footing", start, len(m.faces)))
    # Both ends have a real pin holding the independent weathered hazard plate.
    yf = -0.24375
    start = len(m.faces)
    m.box(
        -0.36875,
        0.6046875 if east else 0.6203125,
        yf - 0.018,
        yf,
        (192 + 64 * yf - 130.5 - (2 if east else 0)) / K,
        (192 + 64 * yf - 108.5 - (2 if east else 0)) / K,
        "hazard",
    )
    parts.append(("hazard", start, len(m.faces)))
    segment(
        (0.06875, -0.24375, 0.4576),
        (0.06875, -0.24375, 0.8956),
        0.009,
        "rust",
        6,
        "hazard_pin",
    )
    xp, yp = -0.40625, -0.25
    zj = 169 / K
    segment((xp, yp, 0.33), (xp, yp, zj + 0.015), 0.028, "post", 12, "upright")

    def hollow(a, b):
        start = len(m.faces)
        axis = [b[j] - a[j] for j in range(3)]
        length = math.sqrt(dot(axis, axis))
        axis = [x / length for x in axis]
        u = (1, 0, 0)
        v = (0, axis[2], -axis[1])
        rings = []
        for r, t in ((0.028, 0), (0.028, length), (0.0185, length), (0.0185, 0.045)):
            rings.append(
                [
                    tuple(
                        a[j]
                        + axis[j] * t
                        + r
                        * (
                            u[j] * math.cos(i * math.tau / 12)
                            + v[j] * math.sin(i * math.tau / 12)
                        )
                        for j in range(3)
                    )
                    for i in range(12)
                ]
            )
        m.face(rings[0][::-1], "post")
        m.face(rings[-1], "bore")
        for k in range(3):
            for i in range(12):
                j = (i + 1) % 12
                m.face(
                    [rings[k][i], rings[k][j], rings[k + 1][j], rings[k + 1][i]],
                    "bore" if k == 2 else "post",
                )
        parts.append(
            (
                "rear_fork" if b[1] < yp else "front_fork",
                start,
                len(m.faces),
                a,
                b,
                0.028,
            )
        )

    hollow((xp, yp, zj - 0.025), (xp, -0.03125, 2.38846))
    hollow((xp, yp, zj - 0.028), (xp, -0.421875 if east else -0.484375, 2.393))
    # Clip each measured line to the actual projected rectangular mesh boundary.
    u0 = 55.696
    u1 = 127.2
    q0 = 11.9
    q1 = 106.0
    lines = (
        ((-2.06, 9.15, 6.30581935911, 0.0047), (1.05, 9.10, 1.20524593212, 0.0025))
        if east
        else ((2.05, 9.15, 7.05797465798, 0.0047), (-1.06, 9.15, 6.56872005294, 0.0025))
    )
    for slope, pitch, phase, radius in lines:
        for j in range(-65, 65):
            c = phase + j * pitch
            points = []
            # Work in source coordinates, but use canonical q and U clipping.
            for uu in (u0, u1):
                u = 128 - uu if east else uu
                v = slope * u + c
                uc, vc = canonical_pixel(u, v, east)
                q = vc - 0.5 * uc
                if q0 - 1e-8 <= q <= q1 + 1e-8:
                    points.append((u, v))
            for q in (q0, q1):
                # q = (m+.5)*u+c-62 for E; (m-.5)*u+c for S.
                u = (q - c + (62 if east else 0)) / (slope + (0.5 if east else -0.5))
                v = slope * u + c
                uc, vc = canonical_pixel(u, v, east)
                if u0 + 1e-7 < uc < u1 - 1e-7:
                    points.append((u, v))
            if len(points) == 2:
                segment(*(source_point(*p, east) for p in points), radius, "wire")
    for q in (q0, q1):
        segment(
            source_point(
                *((128 - u0, 0.5 * u0 + q - 2) if east else (u0, 0.5 * u0 + q)), east
            ),
            source_point(
                *((128 - u1, 0.5 * u1 + q - 2) if east else (u1, 0.5 * u1 + q)), east
            ),
            0.003,
            "wire",
            label="main_rail",
        )
    for u in (u0, u1):
        segment(
            source_point(
                *((128 - u, 0.5 * u + q0 - 2) if east else (u, 0.5 * u + q0)), east
            ),
            source_point(
                *((128 - u, 0.5 * u + q1 - 2) if east else (u, 0.5 * u + q1)), east
            ),
            0.003,
            "wire",
            label="main_edge",
        )
    upper = skeleton_paths(src, east)
    for path in upper:
        for a, b in zip(path, path[1:]):
            pa = source_point(a[0] + 0.5, a[1] + 0.5, east, True)
            pb = source_point(b[0] + 0.5, b[1] + 0.5, east, True)
            delta = [pb[i] - pa[i] for i in range(3)]
            ln = math.sqrt(dot(delta, delta))
            pad = 0.0028
            aa = tuple(pa[i] - delta[i] * pad / ln for i in range(3))
            bb = tuple(pb[i] + delta[i] * pad / ln for i in range(3))
            segment(aa, bb, 0.0080, "barbed")
    # Thin perimeter ties follow the leaning fork without introducing a far post.
    zlo, zhi = zj, 2.405
    yl = -0.253
    yh = -0.421875 if east else -0.484375
    # Actual upper boundary follows the first and last source strand rows.
    raw_corners = (
        [(70.8, 12.8), (119.4, 35.0), (119.4, 66.2), (57.2, 36.0)]
        if not east
        else [(65.0, 12.0), (9.5, 35.2), (9.5, 66.2), (71.0, 37.0)]
    )
    corners = [source_point(u, v, east, True) for u, v in raw_corners]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        segment(a, b, 0.003, "barbed", label="upper_rail")
    for t in (0.5, 0.85) if east else (0.15, 0.5, 0.85):
        target = tuple(corners[0][j] * (1 - t) + corners[3][j] * t for j in range(3))
        by = yp + ((-0.421875 if east else -0.484375) - yp) * (
            target[2] - (zj - 0.028)
        ) / (2.393 - (zj - 0.028))
        segment((xp, by, target[2]), target, 0.0035, "barbed", label="fork_tie")
    m.smooth({"wire", "barbed", "post", "rust"})
    out = Mesh()
    for i, (ps, k, uv) in enumerate(m.faces):
        ns = m.face_normals.get(i)
        if east:
            ps = [(y - 0.03125, x - 0.03125, z) for x, y, z in ps][::-1]
            uv = uv[::-1]
            if ns:
                ns = [(y, x, z) for x, y, z in ns][::-1]
        out.face(ps, k, uv, ns)
    out.primitive_ranges = parts
    return out


COLORS = {
    "concrete": (166, 167, 152),
    "hazard": (24, 25, 22),
    "rust": (60, 43, 25),
    "post": (57, 43, 28),
    "bore": (25, 22, 15),
    "wire": (125, 126, 110),
    "barbed": (110, 112, 101),
}


def materials(images, src, m, name):
    prefix = P + name + "_"
    if prefix + "field_concrete" in images:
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
            if c[3] < (64 if kind in ("wire", "barbed") else 220):
                continue
            if (
                kind in ("wire", "barbed")
                and max(c[:3]) - min(c[:3]) > max(c[:3]) * 0.42
            ):
                continue
            if kind in ("rust", "post") and (
                max(c[:3]) > 120 or not (c[0] >= c[1] >= c[2])
            ):
                continue
            if kind == "bore" and max(c[:3]) > 65:
                continue
            seeds[x, y] = tuple(
                min(
                    255,
                    round(
                        v
                        / (shades[idx] if COMPENSATE else 1.0)
                        * (0.95 if kind == "wire" else 1.0)
                    ),
                )
                for v in c[:3]
            ) + (255,)
            queue.append((x, y))
        original = list(seeds)
        count = len(seeds)
        if not count:
            assert kind == "bore", f"No physical finish seeds: {name}/{kind}"
            continue
        bounds = [project(p) for ps, k, uv in m.faces if k == kind for p in ps]
        rect = (
            math.floor(min(p[0] for p in bounds)) - 2,
            math.floor(min(p[1] for p in bounds)) - 2,
            math.ceil(max(p[0] for p in bounds)) + 3,
            math.ceil(max(p[1] for p in bounds)) + 3,
        )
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
        tex.info.update(rect=rect, source_seeds=original, source_seed_count=count)
        images[prefix + "field_" + kind] = tex
        if kind == "concrete":
            # Continue label-free original aggregate onto unobserved concrete faces.
            bx = 30 if name.endswith("_3") else 65
            patch = Image.new("RGBA", (64, 48))
            samples = []
            for y in range(48):
                for x in range(64):
                    sx, sy = bx + x % 32, 190 + y % 16
                    idx = sy * 128 + sx
                    assert labels[idx] == "concrete" and src.getpixel((sx, sy))[3] > 220
                    c = src.getpixel((sx, sy))
                    patch.putpixel(
                        (x, y),
                        tuple(min(255, round(v / shades[idx])) for v in c[:3]) + (255,),
                    )
                    samples.append((sx, sy))
            patch.info.update(
                source_seeds=sorted(set(samples)),
                source_seed_count=len(set(samples)),
                inferred_hidden_continuation=True,
            )
            images[prefix + "plain_concrete"] = patch


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert (
        hashlib.sha256(image.tobytes()).hexdigest() == NAMES[name]
    ), "Original source drift"
    src = Image.new("RGBA", (128, 256))
    src.paste(image, (values[4], values[5]))
    m = geometry(src, name.endswith("_3"))
    materials(images, src, m, name)
    out = Mesh()
    for i, (ps, kind, uv) in enumerate(m.faces):
        key = P + name + "_field_" + kind
        pp = [project(p) for p in ps]
        if key in images and dot(normal(ps), CAM) > 1e-8:
            x0, y0, x1, y1 = images[key].info["rect"]
            if all(x0 <= x <= x1 - 1 and y0 <= y <= y1 - 1 for x, y in pp):
                uv = [
                    ((x - x0 - 0.5) / (x1 - x0 - 1), (y - y0 - 0.5) / (y1 - y0 - 1))
                    for x, y in pp
                ]
            else:
                key = P + name + "_plain_" + kind
                uv = [(0.5, 0.5)] * len(ps)
        else:
            key = P + name + "_plain_" + kind
            uv = [(0.5, 0.5)] * len(ps)
        if key.endswith("_plain_concrete"):
            axis = max(
                (0, 1), key=lambda j: max(p[j] for p in ps) - min(p[j] for p in ps)
            )
            low = min(p[axis] for p in ps)
            high = max(p[axis] for p in ps)
            uv = [
                ((p[axis] - low) / (high - low) if high > low else 0.5, 1 - p[2] / 0.47)
                for p in ps
            ]
        out.face(ps, key, uv, m.face_normals.get(i))
    triangles = Mesh()
    offsets = [0]
    for i, (ps, key, uv) in enumerate(out.faces):
        ns = out.face_normals.get(i)
        for j in range(1, len(ps) - 1):
            ids = (0, j, j + 1)
            triangles.face(
                [ps[k] for k in ids],
                key,
                [uv[k] for k in ids],
                [ns[k] for k in ids] if ns else None,
            )
        offsets.append(len(triangles.faces))
    triangles.primitive_ranges = [
        (p[0], offsets[p[1]], offsets[p[2]], *p[3:]) for p in m.primitive_ranges
    ]
    out = triangles
    assert out.triangles() <= 5000
    return (
        out,
        "Finite weathered concrete hazard barrier with pin, forked hollow-tube upright and individually meshed open chain-link/barbed wire band",
    )
