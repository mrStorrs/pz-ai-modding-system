"""Original worn griddle cooker with finite splash rims, controls and ventilation."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

P = "metal_stove1_"
K = 78.383666
AX = 0
AY = 0
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
HASHES = {
    "shisan_bar_60": "f71ec12c37aacc4c0a9c1a8dedb63ea4a440bcbe8dbb97443c9f4010229dfabd",
    "shisan_bar_61": "0eb4b06c814bb153a0564c97bc77431840041fa05050243671559034c3ebba0f",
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


def geometry():
    m = Mesh()
    x0, x1 = -0.421875, 0.390625
    y0, y1 = -0.484375, 0.203125
    m.box(x0, x1, y0, y1, 0, 0.625, "body")
    m.box(x0, x1, y0, y1, 0.79, 0.80, "body")
    m.box(x0, x0 + 0.025, y0, y1, 0.623, 0.792, "body")
    m.box(x1 - 0.025, x1, y0, y1, 0.623, 0.792, "body")
    m.box(x0 + 0.024, x1 - 0.024, y0, y0 + 0.025, 0.623, 0.792, "body")
    # Recessed door and front ventilation are separately constructed surfaces.
    m.box(x0 + 0.025, x1 - 0.025, y1 - 0.002, y1 + 0.012, 0.045, 0.605, "door")
    m.box(x0 + 0.018, x1 - 0.018, y1 - 0.035, y1 - 0.020, 0.625, 0.79, "vent")
    for j in range(18):
        x = x0 + 0.028 + j * (x1 - x0 - 0.056) / 17
        m.box(x - 0.006, x + 0.006, y1 - 0.012, y1 + 0.006, 0.627, 0.789, "bar")
    for z in (0.62, 0.79):
        m.box(
            x0 + 0.013, x1 - 0.013, y1 - 0.014, y1 + 0.006, z - 0.007, z + 0.007, "trim"
        )
    # Upper solid griddle deck and sloped side splash wings.
    start = len(m.faces)
    m.box(-0.36, 0.30, -0.39, 0.2153125, 0.795 - 2 / K, 0.935, "upper")
    m.box(-0.36, 0.30, -0.39, 0.2153125, 0.934, 0.954, "deck")
    for xa, xb in ((-0.36, -0.344), (0.284, 0.30)):
        side = [(-0.39, 0.952), (0.2153125, 0.952), (0.2153125, 0.975), (-0.39, 1.015)]
        for ids in ((0, 2, 1), (0, 3, 2)):
            m.face([(xa, *side[i]) for i in ids], "rim")
            m.face([(xb, *side[i]) for i in ids[::-1]], "rim")
        for a, b in zip(side, side[1:] + side[:1]):
            m.face([(xa, *a), (xa, *b), (xb, *b), (xb, *a)], "rim")
    m.box(-0.345, 0.285, -0.39, -0.374, 0.952, 1.015, "rim")
    for x in (-0.29, -0.03, 0.23):
        m.segment((x, 0.2113125, 0.87), (x, 0.2403125, 0.87), 0.021, "knob", 12)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = (
            [(x + 0.0234375, y + 0.0703125, z + 2 / K) for x, y, z in ps],
            k,
            uv,
        )
    m.smooth({"knob"})
    return m


def transform(m, name):
    out = Mesh()
    for i, (ps, k, uv) in enumerate(m.faces):
        if name.endswith("60"):
            pp = ps
        else:
            pp = [(y - 0.0153125, -x - 0.0159375, z) for x, y, z in ps]
        ns = m.face_normals.get(i)
        if ns and name.endswith("61"):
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
    "body": (128, 128, 119),
    "door": (118, 118, 105),
    "vent": (40, 43, 40),
    "bar": (169, 173, 165),
    "trim": (174, 178, 169),
    "upper": (135, 137, 128),
    "deck": (182, 187, 186),
    "rim": (174, 180, 177),
    "knob": (162, 164, 153),
}


def materials(images, src, m, name):
    prefix = P + name + "_"
    if prefix + "field_body" in images:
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
            if kind == "vent" and max(c[:3]) > 95:
                continue
            if kind in ("bar", "trim", "knob") and max(c[:3]) < 100:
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
        "Worn metal griddle cooker with empty finite cooking deck, sloped splash rims, three knobs, recessed vent slats and lower closed door",
    )
