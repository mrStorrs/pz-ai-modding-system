"""Low-cost finite security mesh over the original hazard/concrete barrier."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

P = "wire_mesh_restricted2_"
K = 78.383666
AX = 0
AY = 0
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
HASHES = {
    "shisan_metalfence_1": "9f25f5769dc84c0c791a71ed58fe7f81a6c84d95fffbcf24eaede7d706eaf365",
    "shisan_metalfence_2": "0b55d1db85deb2e8bccf0e2c466979e0e5fcc371b5619eed55510b1da2377605",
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


def geometry():
    m = Mesh()
    ranges = []

    def segment(*args):
        start = len(m.faces)
        m.segment(*args)
        ranges.append((start, len(m.faces)))

    def box(*args):
        start = len(m.faces)
        m.box(*args)
        ranges.append((start, len(m.faces)))

    def shape(*args):
        start = len(m.faces)
        prism(m, *args)
        ranges.append((start, len(m.faces)))

    x0, x1 = -0.484375, 0.515625
    shape(
        x0,
        x1,
        [(-0.140625, 0), (-0.203125, 0.36), (-0.4140625, 0.36), (-0.453125, 0)],
        "concrete",
    )
    box(-0.575, 0.55, -0.455, -0.437, 0.355, 0.68, "hazard")
    segment(
        (0.0234375, -0.3046875, 0.355), (0.0234375, -0.3046875, 0.878), 0.009, "rust", 6
    )
    for x in (-0.30, 0.30):
        box(x - 0.0175, x + 0.0175, -0.441, -0.389, 0.345, 0.38, "rust")
    xf, xt = -0.575, 0.55
    z0, z1 = 0.73, 1.93
    yf = -0.45
    # Two source-measured line families form the actual open diamond mesh.
    for slope, offset in ((-96 / K, 24 / K), (96 / K, 297.4 / K)):
        for j in range(-30, 50):
            intercept = offset - j * 9 / K
            points = []
            for x in (xf, xt):
                z = slope * x + intercept
                if z0 - 1e-8 <= z <= z1 + 1e-8:
                    points.append((x, yf, z))
            for z in (z0, z1):
                x = (z - intercept) / slope
                if xf + 1e-8 < x < xt - 1e-8:
                    points.append((x, yf, z))
            if len(points) == 2:
                segment(*points, 0.0042 if slope < 0 else 0.0021, "wire", 4)
    # Fine ties support the source-visible gaps without adding heavy posts.
    for x in (xf + 0.012, (xf + xt) / 2, xt - 0.012):
        segment((x, yf, 0.675), (x, yf, 0.745), 0.0035, "wire", 4)
        segment((x, yf, 1.915), (x, yf, 2.035), 0.0035, "wire", 4)
    # The upper barbed band retains the source's small rectangular openings.
    zlo, zhi = 2.02, 2.3775
    slope = 96 / K
    for sl, offset in ((-slope, 24 / K), (slope, 297.4 / K)):
        for j in range(-30, 50):
            intercept = offset - j * 9 / K
            points = []
            for x in (xf, xt):
                z = sl * x + intercept
                if zlo - 1e-8 <= z <= zhi + 1e-8:
                    points.append((x, yf, z))
            for z in (zlo, zhi):
                x = (z - intercept) / sl
                if xf + 1e-8 < x < xt - 1e-8:
                    points.append((x, yf, z))
            if len(points) == 2:
                segment(*points, 0.008, "barbed", 4)
    for n in range(-30, 50):
        for j in range(-30, 50):
            x = (-273.4 + 9 * (j - n)) / 192
            z = (-96 * x + 24 - 9 * n) / K
            if xf + 0.02 < x < xt - 0.02 and zlo + 0.02 < z < zhi - 0.02:
                segment((x, yf, z - 0.020), (x, yf, z + 0.020), 0.005, "barbed", 4)
                segment(
                    (x - 0.014, yf - 0.003, z),
                    (x + 0.014, yf + 0.003, z),
                    0.005,
                    "barbed",
                    4,
                )
    for za, zb, kind in ((z0, z1, "wire"), (zlo, zhi, "barbed")):
        for z in (za, zb):
            segment((xf, yf, z), (xt, yf, z), 0.003, "wire", 4)
        for x in (xf, xt):
            segment((x, yf, za), (x, yf, zb), 0.003, "wire", 4)
    for i, (ps, kind, uv) in enumerate(m.faces):
        if kind in ("hazard", "wire", "barbed"):
            m.faces[i] = (
                [(x + 0.015625, y + 0.015625, z + 1 / K) for x, y, z in ps],
                kind,
                uv,
            )
    m.smooth({"wire", "barbed", "rust"})
    m.primitive_ranges = ranges
    return m


def transform(m, name):
    out = Mesh()
    for i, (ps, k, uv) in enumerate(m.faces):
        ns = m.face_normals.get(i)
        if name.endswith("_2") and k in ("wire", "barbed"):
            ps = [(0.00625 - x, -0.86875 - y, z) for x, y, z in ps]
            if ns:
                ns = [(-x, -y, z) for x, y, z in ns]
        pp = ps if name.endswith("_1") else [(y, -x, z) for x, y, z in ps]
        if ns and name.endswith("_2"):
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
    "concrete": (166, 167, 152),
    "hazard": (24, 25, 22),
    "rust": (60, 43, 25),
    "wire": (125, 126, 110),
    "barbed": (100, 105, 95),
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
            if kind == "wire" and max(c[:3]) - min(c[:3]) > max(c[:3]) * 0.26:
                continue
            if kind == "rust" and (max(c[:3]) > 100 or not (c[0] >= c[1] >= c[2])):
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
        "Chain-link security fence with finite wire/barbed-band openings, original hazard stripe plate, rusted rebar pin and concrete barrier",
    )
