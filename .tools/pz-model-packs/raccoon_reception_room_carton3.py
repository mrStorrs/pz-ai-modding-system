"""Source-measured pile of scored cartons and two genuinely hollow nested trays."""

import math
import hashlib
from collections import deque
from PIL import Image
from model_geometry import Mesh

P = "reception_room_carton3_"
NAMES = {"shisan_rpd4_113"}
GROUPS = {"source": ("shisan_rpd4_113",)}
HASH = "8d49fdacab9a1170097591fb37be7917b8e80dce65e55e7c8ab8bab0734ac820"
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
COMPENSATE = True


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return tuple(
        a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
        for j in range(3)
    )


def unit(a):
    d = math.sqrt(dot(a, a))
    return tuple(x / d for x in a)


def normal(ps):
    return unit(
        cross(
            [ps[1][j] - ps[0][j] for j in range(3)],
            [ps[2][j] - ps[0][j] for j in range(3)],
        )
    )


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def inverse(u, v, z):
    x = (u - 64) / 128 + (v - 224 + K * z) / 64
    return x, x - (u - 64) / 64, z


def closed(m, c, u, v, h, kind, crease=0.002, band=False):
    n = unit(cross(u, v))
    e = 0.035
    q = 0.065
    outline = [
        (-1 + e, -1),
        (1 - e, -1),
        (1, -1 + e),
        (1, -q),
        (1, 0),
        (1, q),
        (1, 1 - e),
        (1 - e, 1),
        (0.5, 1),
        (0, 1),
        (-0.5, 1),
        (-1 + e, 1),
        (-1, 1 - e),
        (-1, q),
        (-1, 0),
        (-1, -q),
        (-1, -1 + e),
    ]

    def point(s, t, z):
        return tuple(c[j] + u[j] * s + v[j] * t + n[j] * z for j in range(3))

    heights = [0, 0.14, h] if band else [0, h]
    rows = []
    for k, z in enumerate(heights):
        rows.append(
            [
                point(
                    s,
                    t,
                    z
                    - (crease * max(0, 1 - abs(t) / q) if k == len(heights) - 1 else 0),
                )
                for s, t in outline
            ]
        )
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        m.face([point(0, 0, 0), rows[0][j], rows[0][i]], kind + "_body")
        m.face([point(0, 0, h - crease), rows[-1][i], rows[-1][j]], kind + "_top")
    for k, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            label = kind + ("_blue" if band and k == 0 else "_body")
            for ps in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                m.face(ps, label)


def opened(m, c, u, v, h, thickness, kind):
    n = unit(cross(u, v))
    lu = math.sqrt(dot(u, u))
    lv = math.sqrt(dot(v, v))
    e = 0.035
    outline = [
        (-1 + e, -1),
        (1 - e, -1),
        (1, -1 + e),
        (1, 1 - e),
        (1 - e, 1),
        (-1 + e, 1),
        (-1, 1 - e),
        (-1, -1 + e),
    ]

    def point(s, t, z):
        bend = ((s + 1) / 2) * ((1 - t) / 2) * (z / h) if kind == "brown" else 0
        return tuple(
            c[j] + u[j] * s + v[j] * t + n[j] * z + bend * (-0.0078125, 0.0390625, 0)[j]
            for j in range(3)
        )

    outerbottom = [point(s, t, 0) for s, t in outline]
    outertop = [point(s, t, h) for s, t in outline]
    innerbottom = [
        point(s * (1 - thickness / lu), t * (1 - thickness / lv), thickness)
        for s, t in outline
    ]
    innertop = [
        point(s * (1 - thickness / lu), t * (1 - thickness / lv), h) for s, t in outline
    ]
    for i in range(8):
        j = (i + 1) % 8
        for ps, label in (
            ([point(0, 0, 0), outerbottom[j], outerbottom[i]], "body"),
            ([point(0, 0, thickness), innerbottom[i], innerbottom[j]], "floor"),
        ):
            m.face(ps, kind + "_" + label)
        for a, b, label in (
            (outerbottom, outertop, "body"),
            (outertop, innertop, "rim"),
            (innertop, innerbottom, "inner"),
        ):
            for ps in ((a[i], a[j], b[j]), (a[i], b[j], b[i])):
                m.face(ps, kind + "_" + label)


def geometry():
    m = Mesh()
    ranges = []

    def add(name, fn, *args):
        start = len(m.faces)
        fn(m, *args)
        ranges.append((name, start, len(m.faces)))

    for i in range(4):
        # Small observed staggers retain broad, seated carton-to-carton contact.
        shifts = [(0, 0), (0.004, -0.004), (-0.004, 0.004), (0.019, -0.018)]
        dx, dy = shifts[i]
        c = (-0.34765625 + dx, 0.22265625 + dy, [0, 0.168, 0.348, 0.518][i])
        add(
            "left" + str(i),
            closed,
            c,
            (-0.015625, -0.265625, 0),
            (0.16015625, -0.00390625, 0),
            [0.17, 0.182, 0.172, 0.202][i],
            "left" + str(i),
            0.002,
        )
    add(
        "left4",
        closed,
        (-0.2831, 0.2247, 0.718),
        (0, -0.20, 0),
        (0.15, 0, 0),
        0.132,
        "left4",
        0.003,
    )
    near = inverse(65, 168, 0.548)
    rc = (near[0] - 0.2109375, near[1] - 0.2109375, 0)
    add(
        "tanbase",
        closed,
        (-0.265625, -0.40625, 0),
        (-0.0859375, -0.1484375, 0),
        (0.1484375, -0.0859375, 0),
        0.12,
        "tanbase",
        0.002,
    )
    add(
        "blue",
        closed,
        (rc[0], rc[1], 0.118),
        (0.2109375, 0, 0),
        (0, 0.2109375, 0),
        0.282,
        "blue",
        0.002,
        True,
    )
    add(
        "yellow",
        closed,
        (rc[0], rc[1], 0.3975),
        (0.2109375, 0, 0),
        (0, 0.2109375, 0),
        0.152,
        "yellow",
        0.002,
    )
    add(
        "brown",
        opened,
        (rc[0], rc[1], 0.548),
        (0.2109375, 0, 0),
        (0, 0.2109375, 0),
        0.25,
        0.012,
        "brown",
    )
    u = (0.1796875, 0, -0.073357)
    v = (0, 0.109375, 0)
    n = unit(cross(u, v))
    h = 0.19
    tc = inverse(72.5, 126.75, 0.8063)
    bc = tuple(tc[j] - n[j] * h for j in range(3))
    # Camera-ray freedom places the low tray edge on the lower carton's front rim.
    target = dot(n, (near[0] - 0.004, rc[1], 0.796))
    delta = (target - dot(n, bc)) / dot(n, (1, 1, 64 / K))
    bc = tuple(bc[j] + delta * (1, 1, 64 / K)[j] for j in range(3))
    add("tray", opened, bc, u, v, h, 0.018, "tray")
    add(
        "small",
        closed,
        (0.0859375, 0.2890625, 0),
        (-0.01953125, -0.15234375, 0),
        (0.15234375, -0.01171875, 0),
        0.148,
        "small",
        0.003,
    )
    u = (0.234375, 0, -0.140335)
    v = (-0.00573, 0.18958, -0.00957)
    n = unit(cross(u, v))
    h = 0.09
    tc = inverse(74.5, 220.5, 0.2270)
    bc = tuple(tc[j] - n[j] * h for j in range(3))
    lowest = min(
        bc[2] + s * u[2] + t * v[2]
        for s, t in (
            (1, 0.965),
            (0.965, 1),
            (-1, 0.965),
            (-0.965, 1),
            (1, -0.965),
            (0.965, -1),
            (-1, -0.965),
            (-0.965, -1),
        )
    )
    bc = (bc[0], bc[1], bc[2] - lowest)
    add("lean", closed, bc, u, v, h, "lean", 0.002)
    add(
        "right",
        closed,
        (0.20249361953125, -0.43031888046875, 0),
        (0.12890625, -0.09765625, 0),
        (0.1484375, 0.2109375, 0),
        0.195,
        "right",
        0.003,
    )
    m.primitive_ranges = ranges
    return m


def raster(m):
    depth = [-1e9] * (128 * 256)
    labels = [""] * (128 * 256)
    shades = [1.0] * (128 * 256)
    for ps, kind, uv in m.faces:
        nn = normal(ps)
        if dot(nn, CAM) <= 1e-10:
            continue
        light = 0.65 + 0.35 * max(0, dot(nn, LIGHT))
        pp = [project(p) + (dot(p, CAM),) for p in ps]
        a, b, c = pp
        ax, ay, az = a
        bx, by, bz = b
        cx, cy, cz = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-10:
            continue
        for y in range(
            max(0, math.floor(min(ay, by, cy))),
            min(256, math.ceil(max(ay, by, cy)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(ax, bx, cx))),
                min(128, math.ceil(max(ax, bx, cx)) + 1),
            ):
                aa = ((by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)) / den
                bb = ((cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)) / den
                cc = 1 - aa - bb
                if min(aa, bb, cc) < -1e-9:
                    continue
                z = aa * az + bb * bz + cc * cz
                idx = y * 128 + x
                if z > depth[idx]:
                    depth[idx] = z
                    labels[idx] = kind
                    shades[idx] = light
    return labels, shades


def fill(seeds, rect):
    queue = deque(seeds)
    while queue:
        x, y = queue.popleft()
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                rect[0] <= q[0] < rect[2]
                and rect[1] <= q[1] < rect[3]
                and q not in seeds
            ):
                seeds[q] = seeds[x, y]
                queue.append(q)
    tex = Image.new("RGBA", (rect[2] - rect[0], rect[3] - rect[1]))
    tex.putdata(
        [seeds[x, y] for y in range(rect[1], rect[3]) for x in range(rect[0], rect[2])]
    )
    return tex


def materials(images, src, m):
    if P + "field_left0_body" in images:
        return
    labels, shades = raster(m)
    kinds = sorted({k for ps, k, uv in m.faces})
    allseeds = {}
    for kind in kinds:
        seeds = {}
        for idx, label in enumerate(labels):
            if label != kind:
                continue
            x, y = idx % 128, idx // 128
            c = src.getpixel((x, y))
            if c[3] < 64:
                continue
            seeds[x, y] = tuple(
                min(255, round(v / (shades[idx] if COMPENSATE else 1))) for v in c[:3]
            ) + (255,)
        allseeds[kind] = seeds
    for kind in kinds:
        seeds = allseeds[kind]
        own = kind.rsplit("_", 1)[0]
        if not seeds:
            # Fully hidden facets use only this carton's observed exterior, never a neighbor.
            candidates = {
                xy: c
                for k, s in allseeds.items()
                if k.startswith(own + "_")
                for xy, c in s.items()
            }
            assert candidates, kind
            seeds = candidates
        original = list(seeds)
        bounds = [project(p) for ps, k, uv in m.faces if k == kind for p in ps]
        rect = (
            math.floor(min(p[0] for p in bounds)) - 2,
            math.floor(min(p[1] for p in bounds)) - 2,
            math.ceil(max(p[0] for p in bounds)) + 3,
            math.ceil(max(p[1] for p in bounds)) + 3,
        )
        chosen = {
            xy: c
            for xy, c in seeds.items()
            if rect[0] <= xy[0] < rect[2] and rect[1] <= xy[1] < rect[3]
        }
        if not chosen:
            xy = next(iter(seeds))
            chosen[(rect[0], rect[1])] = seeds[xy]
        tex = fill(dict(chosen), rect)
        tex.info.update(
            rect=rect,
            source_seeds=original,
            kind=kind,
            visible_seed_count=len(allseeds[kind]),
        )
        images[P + "field_" + kind] = tex
        # A low-variance own-surface patch keeps unseen reverses unprinted.
        candidates = allseeds[kind] or seeds

        def patch_score(xy):
            values = [
                c
                for q, c in candidates.items()
                if abs(q[0] - xy[0]) <= 2 and abs(q[1] - xy[1]) <= 2
            ]
            means = [sum(c[j] for c in values) / len(values) for j in range(3)]
            return sum(
                sum((c[j] - means[j]) ** 2 for j in range(3)) for c in values
            ) / len(values) + 100 / max(1, len(values))

        median = min(candidates, key=patch_score)
        patch = {
            xy: c
            for xy, c in candidates.items()
            if abs(xy[0] - median[0]) <= 2 and abs(xy[1] - median[1]) <= 2
        }
        pr = (median[0] - 2, median[1] - 2, median[0] + 3, median[1] + 3)
        tex = fill(dict(patch), pr)
        tex.info.update(source_seeds=list(patch), kind=kind, hidden_clean=True)
        images[P + "hidden_" + kind] = tex


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    assert hashlib.sha256(image.tobytes()).hexdigest() == HASH, "Original source drift"
    assert tuple(values) == (0, 0, 128, 148, 0, 108, 128, 256), "Original trim drift"
    src = Image.new("RGBA", (128, 256))
    src.paste(image, (values[4], values[5]))
    m = geometry()
    materials(images, src, m)
    out = Mesh()
    for ps, kind, uv in m.faces:
        ps = [(x, y, 0.0 if abs(z) < 1e-12 else z) for x, y, z in ps]
        nn = normal(ps)
        if dot(nn, CAM) > 1e-8:
            key = P + "field_" + kind
            x0, y0, x1, y1 = images[key].info["rect"]
            uv = [
                (
                    (project(p)[0] - x0 - 0.5) / (x1 - x0 - 1),
                    (project(p)[1] - y0 - 0.5) / (y1 - y0 - 1),
                )
                for p in ps
            ]
        else:
            key = P + "hidden_" + kind
            axis = 0 if abs(nn[0]) < abs(nn[1]) else 1
            bounds = [
                (
                    min(p[a] for ps2, k, uv2 in m.faces if k == kind for p in ps2),
                    max(p[a] for ps2, k, uv2 in m.faces if k == kind for p in ps2),
                )
                for a in (axis, 2)
            ]
            uv = [
                tuple(
                    (p[a] - lo) / (hi - lo) if hi - lo > 1e-9 else 0.5
                    for a, (lo, hi) in zip((axis, 2), bounds)
                )
                for p in ps
            ]
        out.face(ps, key, uv, normals=[nn] * 3)
    out.primitive_ranges = m.primitive_ranges
    return (
        out,
        "Thirteen individually posed worn cartons: five-case stack, rotated ochre floor case, cream/blue case and yellow case, two genuinely hollow nested trays, small floor case, supported diagonal carton and independent right floor case; finite scored lids and original prints",
    )
