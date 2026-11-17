"""Source-shaped freestanding marquee A with true openings and individual domed bulbs."""

import math
from PIL import Image, ImageDraw, ImageFilter
from model_geometry import Mesh

NAMES = {"shisan_bar_5", "shisan_bar_6"}
P = "decorative_light_"
H = 0.992
Y0 = -0.2265625
SLOPE = -0.15625 / H
OFFSETS = {"S": (0, 0), "E": (0.008, -0.092)}
OUTER = [
    (-0.53, 0),
    (-0.18, 0),
    (-0.225, 0.04),
    (-0.24, 0.18),
    (0.11, 0.18),
    (0.092, 0.04),
    (0.075, 0),
    (0.335, 0),
    (0.285, 0.04),
    (0.40, 0.94),
    (0.455, H),
    (-0.065, H),
    (0.005, 0.94),
    (-0.49, 0.05),
]
HOLE = [(-0.158, 0.3564), (0.1235, 0.3564), (0.1424, 0.8316)]


def transform(p, f):
    x, y, z = p
    dx, dy = OFFSETS[f]
    return (x + dx, y + dy, z) if f == "S" else (y + dx, -x + dy, z)


def project(p, f):
    x, y, z = transform(p, f)
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)


def front(x, z, n=0):
    co = 1 / math.sqrt(1 + SLOPE * SLOPE)
    return (x, Y0 + SLOPE * z + co * n, z - SLOPE * co * n)


def inverse(px, py, f="S"):
    if f == "E":
        dx, dy = OFFSETS[f]
        t = (px - 64) / 64 - dx + dy
        z = (224 + 32 * (2 * Y0 + dx + dy - t) - py) / (78.383666 - 64 * SLOPE)
        return (t - Y0 - SLOPE * z, z)
    return inverse_s(px, py)


def inverse_s(px, py):
    d = (px - 64) / 64
    z = (224 + 64 * Y0 + 32 * d - py) / (78.383666 - 64 * SLOPE)
    return (Y0 + SLOPE * z + d, z)


def offset(poly, d):
    out = []
    for i, p in enumerate(poly):
        a = poly[i - 1]
        b = poly[(i + 1) % len(poly)]
        u = (p[0] - a[0], p[1] - a[1])
        v = (b[0] - p[0], b[1] - p[1])
        lu = math.hypot(*u)
        lv = math.hypot(*v)
        nu = (-u[1] / lu, u[0] / lu)
        nv = (-v[1] / lv, v[0] / lv)
        q = (p[0] + d * nu[0], p[1] + d * nu[1])
        r = (p[0] + d * nv[0], p[1] + d * nv[1])
        det = u[0] * v[1] - u[1] * v[0]
        if abs(det) < 1e-10:
            out.append(q)
            continue
        t = ((r[0] - q[0]) * v[1] - (r[1] - q[1]) * v[0]) / det
        s = (q[0] + u[0] * t - p[0], q[1] + u[1] * t - p[1])
        l = math.hypot(*s)
        scale = min(1, abs(d) * 2 / max(l, 1e-10))
        out.append((p[0] + s[0] * scale, p[1] + s[1] * scale))
    return out


GOLD = offset(OUTER, 0.020)
GOLD_HOLE = offset(HOLE, -0.020)


def inside(p, poly):
    x, z = p
    value = False
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > z) != (b[1] > z) and x < (b[0] - a[0]) * (z - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            value = not value
    return value


def bands(outer, hole):
    rings = [outer, hole]
    levels = sorted(set(round(z, 10) for ring in rings for x, z in ring))
    strips = []
    xs = {z: set() for z in levels}

    def at(edge, z):
        a, b = edge
        return a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1])

    for lo, hi in zip(levels, levels[1:]):
        mid = (lo + hi) / 2
        edges = []
        for ring in rings:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                if min(a[1], b[1]) < mid < max(a[1], b[1]):
                    edges.append((at((a, b), mid), (a, b)))
        edges.sort(key=lambda p: p[0])
        assert len(edges) % 2 == 0
        for (_, left), (_, right) in zip(edges[::2], edges[1::2]):
            a, b, c, d = at(left, lo), at(right, lo), at(right, hi), at(left, hi)
            if (b + c - a - d) < 1e-10:
                continue
            strips.append((lo, hi, a, b, c, d))
            xs[lo].update((round(a, 9), round(b, 9)))
            xs[hi].update((round(c, 9), round(d, 9)))
    triangles = []
    for lo, hi, a, b, c, d in strips:
        points = [(x, lo) for x in sorted(xs[lo]) if a - 1e-8 <= x <= b + 1e-8] + [
            (x, hi) for x in sorted(xs[hi], reverse=True) if d - 1e-8 <= x <= c + 1e-8
        ]
        clean = []
        for p in points:
            if not clean or math.dist(p, clean[-1]) > 1e-7:
                clean.append(p)
        if math.dist(clean[0], clean[-1]) < 1e-7:
            clean.pop()
        center = (
            sum(x for x, z in clean) / len(clean),
            sum(z for x, z in clean) / len(clean),
        )
        for p, q in zip(clean, clean[1:] + clean[:1]):
            if (
                abs(
                    (p[0] - center[0]) * (q[1] - center[1])
                    - (p[1] - center[1]) * (q[0] - center[0])
                )
                > 1e-12
            ):
                triangles.append([center, p, q])

    def split(ring):
        result = []
        for a, b in zip(ring, ring[1:] + ring[:1]):
            if abs(a[1] - b[1]) < 1e-8:
                level = min(levels, key=lambda z: abs(z - a[1]))
                points = [
                    (x, level)
                    for x in xs[level]
                    if min(a[0], b[0]) - 1e-8 <= x <= max(a[0], b[0]) + 1e-8
                ]
                points.sort(key=lambda p: (p[0] - a[0]) / (b[0] - a[0]))
            else:
                points = [
                    (at((a, b), z), z)
                    for z in levels
                    if min(a[1], b[1]) - 1e-8 <= z <= max(a[1], b[1]) + 1e-8
                ]
                points.sort(key=lambda p: (p[1] - a[1]) / (b[1] - a[1]))
            result.extend(points[:-1])
        return result

    return triangles, [split(outer), split(hole)]


def body(m, outer, hole, frontn, rearn, key, base_depth=0.11):
    tris, rings = bands(outer, hole)

    def point(p, n):
        x, z = p
        if n is None:
            return (x, Y0 + SLOPE * z - (base_depth + (0.14 - base_depth) * z / H), z)
        return front(x, z, n)

    for tri in tris:
        m.face([point(p, frontn) for p in tri[::-1]], key)
        m.face([point(p, rearn) for p in tri], key)
    for ri, ring in enumerate(rings):
        if ri:
            ring = ring[::-1]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            m.face(
                [point(a, frontn), point(b, frontn), point(b, rearn), point(a, rearn)],
                key,
            )


def peaks(image):
    def value(x, y):
        r, g, b, a = image.getpixel((x, y))
        return min(r, g) - b * 0.25 if a > 200 and min(r, g) > 150 and b < 100 else 0

    candidates = []
    for y in range(1, image.height - 1):
        for x in range(1, image.width - 1):
            v = value(x, y)
            if v > 165 and all(
                v >= value(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            ):
                candidates.append((v, x, y))
    result = []
    for v, x, y in sorted(candidates, reverse=True):
        if all((x - a) ** 2 + (y - b) ** 2 > 5 for a, b in result):
            result.append((x, y))
    return result


def field(images, key, art, ps, f, kind, mask=None):
    q = [project(p, f) for p in ps]
    rx = math.floor(min(x for x, y in q))
    ry = math.floor(min(y for x, y in q))
    rw = math.ceil(max(x for x, y in q)) - rx
    rh = math.ceil(max(y for x, y in q)) - ry
    rect = (rx, ry, rw, rh)
    if key in images:
        return rect
    v, im = art["shisan_bar_" + ("5" if f == "S" else "6")]
    can = Image.new("RGBA", (128, 256))
    can.alpha_composite(im, (v[4], v[5]))
    tex = can.crop((rx, ry, rx + rw, ry + rh))
    seeds = []
    todo = []
    for y in range(rh):
        for x in range(rw):
            r, g, b, a = tex.getpixel((x, y))
            eligible = a > 235 and (mask is None or mask.getpixel((rx + x, ry + y)))
            if kind == "frame":
                valid = (
                    eligible and min(r, g, b) > 40 and max(r, g, b) - min(r, g, b) < 80
                )
            else:
                valid = eligible and r > 60 and g > 45 and g > b * 1.7 and r > b * 1.7
            if valid:
                seeds.append((x, y, (r, g, b, 255)))
            if not valid:
                todo.append((x, y))
    if not seeds:
        rgb = (170, 160, 142) if kind == "frame" else (112, 77, 11)
        tex = Image.new("RGBA", (rw, rh), rgb + (255,))
    else:
        for x, y in todo:
            tex.putpixel(
                (x, y), min(seeds, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)[2]
            )
    tex.putalpha(255)
    images[key] = tex
    return rect


def uv(ps, rect, f):
    x, y, w, h = rect
    return [((a - x) / w, (b - y) / h) for a, b in (project(p, f) for p in ps)]


def capmask(mesh, f):
    mask = Image.new("1", (128, 256))
    d = ImageDraw.Draw(mask)
    for ps, k, u in mesh.faces:
        d.polygon([project(p, f) for p in ps], fill=1)
    return mask


def bulb(m, c, r, key):
    co = 1 / math.sqrt(1 + SLOPE * SLOPE)
    v = (0, SLOPE * co, co)
    normal = (0, co, -SLOPE * co)
    n = 6
    rows = []
    for rr, depth in ((r, 0), (r * 0.70710678, r * 0.70710678)):
        rows.append(
            [
                tuple(
                    c[j]
                    + rr
                    * (
                        math.cos(i * math.tau / n) * (1 if j == 0 else 0)
                        + math.sin(i * math.tau / n) * v[j]
                    )
                    + depth * normal[j]
                    for j in range(3)
                )
                for i in range(n)
            ]
        )
    # The local X/V basis points away from the front; reverse the dome's outward surface.
    m.face(rows[0], key)
    for i in range(n):
        j = (i + 1) % n
        m.face([rows[0][j], rows[0][i], rows[1][i], rows[1][j]], key)
        m.face(
            [rows[1][j], rows[1][i], tuple(c[k] + r * normal[k] for k in range(3))], key
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original marquee facings are required")
    f = props["Facing"]
    keys = {"frame": P + "framebase", "gold": P + "goldbase", "yellow": P + "bulb"}
    for k, rgb in (
        ("frame", (173, 164, 147)),
        ("gold", (119, 83, 12)),
        ("yellow", (255, 252, 0)),
    ):
        if keys[k] not in images:
            images[keys[k]] = Image.new("RGBA", (8, 8), rgb + (255,))
    outer = OUTER
    hole = HOLE
    if f == "E":
        outer = [
            inverse(x, y, f)
            for x, y in [
                (23, 230),
                (41, 221),
                (38, 218),
                (40, 204),
                (57, 195),
                (56, 208),
                (55, 212),
                (74, 203),
                (70, 201),
                (67, 121),
                (70, 117),
                (32, 134),
                (36, 136),
                (26, 225),
            ]
        ]
        hole = [inverse(x, y, f) for x, y in [(42, 187), (57, 180), (56, 140)]]
    if f == "E":
        outer = [(x, 0 if i in (0, 1, 6, 7) else z) for i, (x, z) in enumerate(outer)]
    goldoutline = offset(outer, 0.020)
    goldhole = offset(hole, -0.020)
    base_depth = 0.11 if f == "S" else 0.145
    white = Mesh()
    body(white, outer, hole, 0, None, keys["frame"], base_depth)
    gold = Mesh()
    body(gold, goldoutline, goldhole, 0.006, -0.002, keys["gold"])
    # Recover paint and backing only from their own actual surface footprints.
    facewhite = Mesh()
    facegold = Mesh()
    for ps, k, u in white.faces:
        if all(abs(p[1] - (Y0 + SLOPE * p[2])) < 1e-7 for p in ps):
            facewhite.face(ps, k, u)
    for ps, k, u in gold.faces:
        if all(
            abs((p[1] - (Y0 + SLOPE * p[2])) - 0.006 * math.sqrt(1 + SLOPE * SLOPE))
            < 1e-7
            for p in ps
        ):
            facegold.face(ps, k, u)
    fm = capmask(facewhite, f)
    gm = capmask(facegold, f)
    for y in range(256):
        for x in range(128):
            if gm.getpixel((x, y)):
                fm.putpixel((x, y), 0)
    wkey = P + "paint_" + f
    gkey = P + "backing_" + f
    wr = field(
        images,
        wkey,
        source_art,
        [p for ps, k, u in white.faces for p in ps],
        f,
        "frame",
        fm,
    )
    gr = field(
        images,
        gkey,
        source_art,
        [p for ps, k, u in gold.faces for p in ps],
        f,
        "gold",
        gm,
    )
    m = Mesh()
    rear_key = P + "rear_" + f
    if rear_key not in images:
        v, im = source_art[name]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        samples = []
        for j in range(64):
            z = H * j / 63
            t = z / H
            x = (0.285 + 0.115 * t) if f == "S" else (-0.51 + 0.55 * t)
            pt = (x, Y0 + SLOPE * z - (0.055 + 0.015 * t), z)
            px, py = project(pt, f)
            rgb = can.getpixel(
                (max(0, min(127, round(px))), max(0, min(255, round(py))))
            )
            if rgb[3] > 235 and max(rgb[:3]) - min(rgb[:3]) < 80:
                samples.append((j, rgb[:3]))
        if not samples:
            raise ValueError("No actual side finish samples")
        tex = Image.new("RGBA", (8, 64))
        for j in range(64):
            rgb = min(samples, key=lambda p: abs(p[0] - j))[1]
            for x in range(8):
                tex.putpixel((x, 63 - j), rgb + (255,))
        images[rear_key] = tex.filter(ImageFilter.GaussianBlur(3))
    side = Mesh()
    for ps, k, u in white.faces:
        if not all(abs(p[1] - (Y0 + SLOPE * p[2])) < 1e-7 for p in ps):
            a, b, c = ps[:3]
            v = [b[j] - a[j] for j in range(3)]
            w = [c[j] - a[j] for j in range(3)]
            normal = (
                v[1] * w[2] - v[2] * w[1],
                v[2] * w[0] - v[0] * w[2],
                v[0] * w[1] - v[1] * w[0],
            )
            camera = (0.612, 0.612, 0.5) if f == "S" else (-0.612, 0.612, 0.5)
            if sum(a * b for a, b in zip(normal, camera)) > 1e-8:
                side.face(ps, k, u)
    skey = P + "side_" + f
    sr = field(
        images,
        skey,
        source_art,
        [p for ps, k, u in white.faces for p in ps],
        f,
        "frame",
        capmask(side, f),
    )
    for ps, k, u in white.faces:
        isfront = all(abs(p[1] - (Y0 + SLOPE * p[2])) < 1e-7 for p in ps)
        isrear = all(
            abs(
                p[1]
                - (Y0 + SLOPE * p[2] - (base_depth + (0.14 - base_depth) * p[2] / H))
            )
            < 1e-7
            for p in ps
        )
        if isrear:
            m.face(
                ps,
                rear_key,
                [((p[0] + 0.6) / 1.2, max(0, min(1, 1 - p[2] / H))) for p in ps],
            )
        else:
            m.face(ps, wkey if isfront else skey, uv(ps, wr if isfront else sr, f))
    for ps, k, u in gold.faces:
        m.face(ps, gkey, uv(ps, gr, f))
    v, im = source_art[name]
    count = 0
    for x, y in peaks(im):
        a, z = inverse(x + v[4] + (0.8 if f == "S" else -0.8), y + v[5] - 0.22, f)
        if inside((a, z), goldoutline) and not inside((a, z), goldhole):
            bulb(m, front(a, z, 0.006), 0.0125, keys["yellow"])
            count += 1
    m.smooth({keys["yellow"]})
    for i, (ps, k, u) in enumerate(m.faces):
        if len(ps) > 4:
            m.face_normals.pop(i, None)
    if f == "E":
        m = m.transformed(270, dx=OFFSETS[f][0], dy=OFFSETS[f][1])
    return (
        m,
        "Freestanding weathered marquee letter A with true triangular and foot openings and "
        + str(count)
        + " individual yellow bulb domes",
    )
