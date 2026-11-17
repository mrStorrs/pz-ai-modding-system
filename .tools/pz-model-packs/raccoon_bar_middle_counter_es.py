"""Rounded end counter with a tapered pedestal and source-specific contents."""

import math
from collections import deque, defaultdict
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from model_geometry import Mesh


def face(m, pts, key, uv=None):
    m.face(pts, key, uv or [(0.5, 0.5)] * len(pts))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normal(ps):
    v = [ps[1][j] - ps[0][j] for j in range(3)]
    w = [ps[2][j] - ps[0][j] for j in range(3)]
    n = cross(v, w)
    ll = math.sqrt(sum(q * q for q in n))
    return tuple(q / ll for q in n)


def lathe(m, x, y, rows, key, sides=12):
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, r in rows
    ]
    face(m, rings[0][::-1], key)
    face(m, rings[-1], key)
    z0, z1 = rows[0][0], rows[-1][0]
    for ri, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            face(
                m,
                [a[i], a[j], b[j], b[i]],
                key,
                [
                    (i / sides, (rows[ri][0] - z0) / (z1 - z0)),
                    ((i + 1) / sides, (rows[ri][0] - z0) / (z1 - z0)),
                    ((i + 1) / sides, (rows[ri + 1][0] - z0) / (z1 - z0)),
                    (i / sides, (rows[ri + 1][0] - z0) / (z1 - z0)),
                ],
            )


def outward(m):
    edges = {}
    adj = [set() for _ in m.faces]
    for i, (ps, k, u) in enumerate(m.faces):
        for a, b in zip(ps, ps[1:] + ps[:1]):
            edges.setdefault(tuple(sorted((a, b))), []).append(i)
    for ids in edges.values():
        for i in ids:
            adj[i].update(j for j in ids if j != i)
    seen = set()
    for start in range(len(m.faces)):
        if start in seen:
            continue
        todo = [start]
        seen.add(start)
        ids = []
        while todo:
            i = todo.pop()
            ids.append(i)
            for j in adj[i]:
                if j not in seen:
                    seen.add(j)
                    todo.append(j)
        vol = 0
        for i in ids:
            ps, k, u = m.faces[i]
            for j in range(1, len(ps) - 1):
                vol += sum(ps[0][a] * cross(ps[j], ps[j + 1])[a] for a in range(3)) / 6
        if vol < 0:
            for i in ids:
                ps, k, u = m.faces[i]
                m.faces[i] = (ps[::-1], k, u[::-1])


def shell(m, rows, key, cap=True):
    if cap:
        face(m, rows[0][::-1], key)
        face(m, rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], key)


def fill_seed(im, valid):
    w, h = im.size
    queue = deque()
    seen = set()
    for y in range(h):
        for x in range(w):
            if valid(x, y):
                queue.append((x, y))
                seen.add((x, y))
    if not queue:
        raise ValueError("No physical surface finish seeds")
    while queue:
        x, y = queue.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < w and 0 <= yy < h and (xx, yy) not in seen:
                im.putpixel((xx, yy), im.getpixel((x, y)))
                seen.add((xx, yy))
                queue.append((xx, yy))
    return im


def crease_normals(m):
    adjacency = {}
    normals = []
    for ps, k, u in m.faces:
        n = normal(ps)
        normals.append(n)
        for p in ps:
            adjacency.setdefault(p, []).append(n)
    for i, (ps, k, u) in enumerate(m.faces):
        base = normals[i]
        ns = []
        for p in ps:
            candidates = [
                n for n in adjacency[p] if sum(n[j] * base[j] for j in range(3)) > 0.7
            ]
            n = tuple(sum(q[j] for q in candidates) for j in range(3))
            ll = math.sqrt(sum(q * q for q in n))
            ns.append(tuple(q / ll for q in n))
        m.face_normals[i] = ns


PREFIX = "bar_middle_counter_es_"
NAMES = {"shisan_bar_21"}
K = 78.383666
TOP = 87 / K
UNDER = 81 / K
STEP = 20.5 / K
PALETTE = {
    "purple": (49, 24, 62),
    "metal": (169, 173, 163),
    "wood": (193, 154, 109),
    "green": (15, 48, 16),
    "cap": (17, 35, 14),
    "black": (29, 29, 29),
    "debris": (180, 183, 172),
}


def project(p):
    x, y, z = p
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - K * z)


def invert(px, py, z):
    return ((py + px / 2 - 256 + K * z) / 64, (py - px / 2 - 192 + K * z) / 64, z)


def source_canvas(art):
    v, a = art["shisan_bar_21"]
    im = Image.new("RGBA", (128, 256))
    im.alpha_composite(a, (v[4], v[5]))
    return im


def rounded(bounds, radii, n=7):
    x0, x1, y0, y1 = bounds
    out = []
    for x, y, t, r in (
        (x1 - radii[0], y1 - radii[0], 0, radii[0]),
        (x0 + radii[1], y1 - radii[1], 90, radii[1]),
        (x0 + radii[2], y0 + radii[2], 180, radii[2]),
        (x1 - radii[3], y0 + radii[3], 270, radii[3]),
    ):
        out.extend(
            (
                x + r * math.cos(math.radians(t + j * 90 / n)),
                y + r * math.sin(math.radians(t + j * 90 / n)),
            )
            for j in range(n + 1)
        )
    return out


def sample(src, p):
    x, y = project(p)
    return src.getpixel((max(0, min(127, round(x))), max(0, min(255, round(y)))))


def cabinet(m, k):
    rows = []
    for z, c, r in ((STEP, -0.43, 0.125), (0.80, -0.26, 0.255), (UNDER, -0.1875, 0.31)):
        rows.append(
            [
                (
                    c + r * math.cos(i * math.tau / 32),
                    c + r * math.sin(i * math.tau / 32),
                    z,
                )
                for i in range(32)
            ]
        )
    shell(m, rows, k["purple"])
    neck = []
    for z, c, r in ((0, -0.484375, 0.045), (STEP - 0.035, -0.43, 0.125)):
        neck.append(
            [
                (
                    c + r * math.cos(i * math.tau / 16),
                    c + r * math.sin(i * math.tau / 16),
                    z,
                )
                for i in range(16)
            ]
        )
    shell(m, neck, k["black"])


def slab(m, k):
    rows = []
    for z, b in ((UNDER, 0.003), (UNDER + 0.012, 0), (TOP - 0.007, 0), (TOP, 0.006)):
        poly = rounded(
            (-0.5 + b, 0.125 - b, -0.5 + b, 0.125 - b),
            (0.225 - b, 0.025, 0.25 - b, 0.025),
        )
        rows.append([(x, y, z) for x, y in poly])
    face(m, rows[0][::-1], k["metal"])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], k["metal"])
    face(
        m,
        rows[-1],
        PREFIX + "top",
        [((x + 0.5) / 0.625, (y + 0.5) / 0.625) for x, y, z in rows[-1]],
    )


def clip(poly, a, b):
    out = []
    prev = poly[-1]
    before = (b[0] - a[0]) * (prev[1] - a[1]) - (b[1] - a[1]) * (prev[0] - a[0])
    for p in poly:
        d = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        if (before >= -1e-10) != (d >= -1e-10):
            t = before / (before - d)
            out.append((prev[0] + t * (p[0] - prev[0]), prev[1] + t * (p[1] - prev[1])))
        if d >= -1e-10:
            out.append(p)
        prev, before = p, d
    return out


def plate(m, k):
    lo, hi = -0.5625, -0.1875
    outline = rounded((lo, hi, lo, hi), (0.080, 0.035, 0.035, 0.035), 5)
    holes = [
        invert(x, y, STEP)[:2] for x, y in ((55, 181), (55, 185), (73, 180), (73, 184))
    ]

    def height(x, y):
        return STEP - 0.012 * max(
            math.exp(-((x - a) ** 2 + (y - b) ** 2) / (0.010**2)) for a, b in holes
        )

    part = Mesh()
    count = 20
    for row in range(count):
        for col in range(count):
            x0 = lo + (hi - lo) * col / count
            x1 = lo + (hi - lo) * (col + 1) / count
            y0 = lo + (hi - lo) * row / count
            y1 = lo + (hi - lo) * (row + 1) / count
            poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            for a, b in zip(outline, outline[1:] + outline[:1]):
                if not poly:
                    break
                poly = clip(poly, a, b)
            clean = []
            for x, y in poly:
                q = (round(x, 8), round(y, 8))
                if not clean or math.dist(q, clean[-1]) > 1e-7:
                    clean.append(q)
            if len(clean) > 1 and math.dist(clean[0], clean[-1]) < 1e-7:
                clean.pop()
            if len(clean) < 3:
                continue
            for i in range(1, len(clean) - 1):
                qs = [clean[0], clean[i], clean[i + 1]]
                if (
                    abs(
                        (qs[1][0] - qs[0][0]) * (qs[2][1] - qs[0][1])
                        - (qs[1][1] - qs[0][1]) * (qs[2][0] - qs[0][0])
                    )
                    < 1e-11
                ):
                    continue
                pts = [(x, y, height(x, y)) for x, y in qs]
                face(
                    part,
                    pts,
                    PREFIX + "plate",
                    [((x - lo) / (hi - lo), (y - lo) / (hi - lo)) for x, y in qs],
                )
    edges = defaultdict(list)
    for ps, key, uv in part.faces:
        for a, b in zip(ps, ps[1:] + ps[:1]):
            edges[tuple(sorted((a, b)))].append((a, b))
    original = list(part.faces)
    for ps, key, uv in original:
        face(part, [(x, y, STEP - 0.035) for x, y, z in ps][::-1], k["metal"])
    for en in edges.values():
        if len(en) != 1:
            continue
        a, b = en[0]
        face(
            part,
            [b, a, (a[0], a[1], STEP - 0.035), (b[0], b[1], STEP - 0.035)],
            k["metal"],
        )
    m.add(part)


def finishes(images, src, m):
    if PREFIX + "top" in images:
        return
    im = Image.new("RGBA", (96, 96))
    valid = set()
    topmask = Image.new("L", (128, 256))
    ImageDraw.Draw(topmask).polygon(
        [
            project((x, y, TOP))
            for x, y in rounded(
                (-0.494, 0.119, -0.494, 0.119), (0.219, 0.025, 0.244, 0.025)
            )
        ],
        fill=255,
    )
    for yy in range(96):
        for xx in range(96):
            p = (-0.5 + 0.625 * xx / 95, -0.5 + 0.625 * yy / 95, TOP)
            px, py = project(p)
            r, g, b, a = sample(src, p)
            inside = topmask.getpixel(
                (max(0, min(127, round(px))), max(0, min(255, round(py))))
            )
            blocked = any(
                x0 <= px <= x1 and y0 <= py <= y1
                for x0, y0, x1, y1 in (
                    (63, 98, 72, 123),
                    (82, 99, 92, 124),
                    (50, 122, 65, 133),
                )
            )
            edge = (
                min(
                    abs(p[0] + 0.5),
                    abs(p[0] - 0.125),
                    abs(p[1] + 0.5),
                    abs(p[1] - 0.125),
                )
                < 0.025
            )
            chip = edge and b > g * 1.2 and r > g * 1.1 and r > 35
            if (
                inside
                and not blocked
                and a > 128
                and (
                    (r > g + 15 and g > b + 10 and g > 90 and b > 60 and r < g * 1.5)
                    or chip
                )
            ):
                im.putpixel((xx, yy), (r, g, b, 255))
                valid.add((xx, yy))
    images[PREFIX + "top"] = fill_seed(im, lambda x, y: (x, y) in valid)
    # All accepted paint pixels lie in the actual visible pedestal footprint.
    mask = Image.new("L", (128, 256))
    dr = ImageDraw.Draw(mask)
    for ps, key, uv in m.faces:
        if (
            key == PREFIX + "purple"
            and sum(normal(ps)[j] * (0.612372, 0.612372, 0.5)[j] for j in range(3)) > 0
        ):
            dr.polygon([project(p) for p in ps], fill=255)
    im = src.crop((30, 130, 99, 198))
    valid = set()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            if (
                mask.getpixel((x + 30, y + 130))
                and a > 128
                and 12 < max(r, g, b) < 120
                and g < 65
                and (b > g * 1.2 or r > g * 1.18)
            ):
                im.putpixel((x, y), (r, g, b, 255))
                valid.add((x, y))
    images[PREFIX + "paint"] = ImageEnhance.Brightness(
        fill_seed(im, lambda x, y: (x, y) in valid)
    ).enhance(1.14)
    for i, (ps, key, uv) in enumerate(m.faces):
        if (
            key == PREFIX + "purple"
            and sum(normal(ps)[j] * (0.612372, 0.612372, 0.5)[j] for j in range(3)) > 0
        ):
            m.faces[i] = (
                ps,
                PREFIX + "paint",
                [
                    (
                        max(0, min(1, (project(p)[0] - 30) / 68)),
                        max(0, min(1, (project(p)[1] - 130) / 67)),
                    )
                    for p in ps
                ],
            )
    im = Image.new("RGBA", (64, 64))
    valid = set()
    plate_outline = rounded(
        (-0.5625, -0.1875, -0.5625, -0.1875), (0.080, 0.035, 0.035, 0.035), 5
    )
    for yy in range(64):
        for xx in range(64):
            p = (-0.5625 + 0.375 * xx / 63, -0.5625 + 0.375 * yy / 63, STEP)
            r, g, b, a = sample(src, p)
            inside = all(
                (bb[0] - aa[0]) * (p[1] - aa[1]) - (bb[1] - aa[1]) * (p[0] - aa[0])
                >= -1e-9
                for aa, bb in zip(plate_outline, plate_outline[1:] + plate_outline[:1])
            )
            px, py = project(p)
            occluded = bool(
                mask.getpixel(
                    (max(0, min(127, round(px))), max(0, min(255, round(py))))
                )
            )
            if (
                inside
                and not occluded
                and a > 128
                and min(r, g, b) > 20
                and abs(r - g) < 32
                and abs(g - b) < 30
                and r < g * 1.35
            ):
                im.putpixel((xx, yy), (r, g, b, 255))
                valid.add((xx, yy))
    images[PREFIX + "plate"] = fill_seed(im, lambda x, y: (x, y) in valid)


def bottle(m, k, images, src, x, y, index):
    h = (0.242, 0.252)[index]
    scale = h / 0.265
    r = 0.031
    key = PREFIX + "bottle_" + str(index)
    lathe(
        m,
        x,
        y,
        [
            (TOP, 0.027),
            (TOP + 0.012 * scale, r),
            (TOP + 0.15 * scale, r),
            (TOP + 0.18 * scale, 0.025),
            (TOP + 0.205 * scale, 0.013),
            (TOP + 0.258 * scale, 0.013),
        ],
        key,
        12,
    )
    lathe(m, x, y, [(TOP + 0.258 * scale, 0.014), (TOP + h, 0.014)], k["cap"], 12)
    if key in images:
        return
    im = Image.new("RGBA", (72, 56), PALETTE["green"] + (255,))
    for yy in range(56):
        z = yy / 55 * 0.258 * scale
        rad = (
            r
            if z < 0.15 * scale
            else (
                r - (z / scale - 0.15) / 0.055 * 0.018 if z < 0.205 * scale else 0.013
            )
        )
        for xx in range(72):
            theta = xx / 71 * math.tau
            nx, ny = math.cos(theta), math.sin(theta)
            if nx + ny < 0:
                continue
            p = (x + rad * nx, y + rad * ny, TOP + z)
            rr, g, b, a = sample(src, p)
            green = g > rr * 1.1 and g > b * 0.85
            paper = rr > 75 and g > 65 and b > 20 and 0.035 < z < 0.17
            if paper:
                px, py = project(p)
                cx, cy = project((x, y, TOP + z))
                edges = []
                for sx in range(round(cx) - 5, round(cx) + 6):
                    sr, sg, sb, sa = src.getpixel(
                        (max(0, min(127, sx)), max(0, min(255, round(py))))
                    )
                    if sa > 128 and sg > sr * 1.1 and sg > sb * 0.85:
                        edges.append(sx)
                paper = bool(edges) and abs(round(px) - cx) <= 2.4
            if a > 128 and (green or paper):
                im.putpixel((xx, yy), (rr, g, b, 255))
    images[key] = ImageEnhance.Brightness(im).enhance(1.12)


def dish(m, k):
    x, y = -0.1796875, -0.0859375
    outer = rounded((x - 0.065, x + 0.065, y - 0.065, y + 0.065), (0.025,) * 4, 3)
    inner = rounded((x - 0.045, x + 0.045, y - 0.045, y + 0.045), (0.016,) * 4, 3)
    a = [(xx, yy, TOP) for xx, yy in outer]
    b = [(xx, yy, TOP + 0.025) for xx, yy in outer]
    c = [(xx, yy, TOP + 0.025) for xx, yy in inner]
    d = [(xx, yy, TOP + 0.006) for xx, yy in inner]
    face(m, a[::-1], k["black"])
    face(m, d, k["black"])
    for first, second in ((a, b), (b, c), (c, d)):
        for i in range(len(first)):
            j = (i + 1) % len(first)
            face(m, [first[i], first[j], second[j], second[i]], k["black"])
    for dx, dy, rx, ry in (
        (-0.015, 0.012, 0.009, 0.006),
        (0.013, 0.003, 0.012, 0.006),
        (0.018, -0.014, 0.008, 0.005),
        (-0.012, -0.012, 0.007, 0.009),
    ):
        m.ellipsoid(x + dx, y + dy, TOP + 0.012, rx, ry, 0.006, k["debris"], 8, 4)


def build(images, art):
    k = {a: PREFIX + a for a in PALETTE}
    for a, c in PALETTE.items():
        images.setdefault(k[a], Image.new("RGBA", (4, 4), c + (255,)))
    src = source_canvas(art)
    m = Mesh()
    cabinet(m, k)
    slab(m, k)
    plate(m, k)
    finishes(images, src, m)
    rim_finish(m, images, src)
    for i, (x, y) in enumerate(((-0.234375, -0.296875), (-0.046875, -0.421875))):
        bottle(m, k, images, src, x, y, i)
    start = len(m.faces)
    dish(m, k)
    dish_finish(m, images, src, start)
    outward(m)
    out = Mesh()
    for ps, key, uv in m.faces:
        for i in range(1, len(ps) - 1):
            qs = [ps[0], ps[i], ps[i + 1]]
            cr = cross(
                [qs[1][a] - qs[0][a] for a in range(3)],
                [qs[2][a] - qs[0][a] for a in range(3)],
            )
            if sum(q * q for q in cr) > 1e-18:
                out.face(qs, key, [uv[0], uv[i], uv[i + 1]])
    crease_normals(out)
    return out


_CACHE = None


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Exact Counter ES source required")
    global _CACHE
    if PREFIX + "paint" not in images or _CACHE is None:
        _CACHE = build(images, source_art)
    return (
        _CACHE,
        "Source-shaped rounded end counter, closed tapered purple pedestal, tan metal-edged slab, attached low dimpled metal footplate, two original green bottles and open dark ashtray with pale fragments",
    )


def dish_finish(m, images, src, start):
    key = PREFIX + "dish"
    if key not in images:
        im = src.crop((50, 122, 66, 134))
        valid = set()
        mask = Image.new("L", im.size)
        dr = ImageDraw.Draw(mask)
        for ps, ke, uv in m.faces[start:]:
            if (
                ke == PREFIX + "black"
                and sum(normal(ps)[j] * (0.612372, 0.612372, 0.5)[j] for j in range(3))
                > 0
            ):
                dr.polygon(
                    [(x - 50, y - 122) for x, y in (project(p) for p in ps)], fill=255
                )
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = im.getpixel((x, y))
                if (
                    mask.getpixel((x, y))
                    and a > 128
                    and abs(r - g) < 38
                    and abs(g - b) < 40
                ):
                    im.putpixel((x, y), (r, g, b, 255))
                    valid.add((x, y))
        images[key] = fill_seed(im, lambda x, y: (x, y) in valid)
    for i in range(start, len(m.faces)):
        ps, ke, uv = m.faces[i]
        if (
            ke == PREFIX + "black"
            and sum(normal(ps)[j] * (0.612372, 0.612372, 0.5)[j] for j in range(3)) > 0
        ):
            m.faces[i] = (
                ps,
                key,
                [
                    (
                        max(0, min(1, (project(p)[0] - 50) / 15)),
                        max(0, min(1, (project(p)[1] - 122) / 11)),
                    )
                    for p in ps
                ],
            )


def rim_finish(m, images, src):
    ids = [
        i
        for i, (ps, key, uv) in enumerate(m.faces)
        if key == PREFIX + "metal"
        and min(p[2] for p in ps) >= UNDER - 1e-8
        and sum(normal(ps)[j] * (0.612372, 0.612372, 0.5)[j] for j in range(3)) > 0
    ]
    key = PREFIX + "rim_finish"
    if key not in images:
        im = Image.new("RGBA", (4, 32))
        valid = set()
        for yy in range(32):
            z = UNDER + (TOP - UNDER) * yy / 31
            samples = []
            for i in ids:
                ps, ke, uv = m.faces[i]
                z0, z1 = ps[0][2], ps[3][2]
                if not z0 <= z <= z1 or z1 - z0 < 1e-9:
                    continue
                t = (z - z0) / (z1 - z0)
                a = tuple(ps[0][j] + t * (ps[3][j] - ps[0][j]) for j in range(3))
                b = tuple(ps[1][j] + t * (ps[2][j] - ps[1][j]) for j in range(3))
                for u in (0.25, 0.75):
                    p = tuple(a[j] + u * (b[j] - a[j]) for j in range(3))
                    r, g, bl, alpha = sample(src, p)
                    if (
                        alpha > 128
                        and min(r, g, bl) > 75
                        and abs(r - g) < 25
                        and abs(g - bl) < 35
                    ):
                        samples.append((r, g, bl))
            if samples:
                rgb = tuple(
                    sorted(c[j] for c in samples)[len(samples) // 2] for j in range(3)
                )
                for xx in range(4):
                    im.putpixel((xx, yy), rgb + (255,))
                    valid.add((xx, yy))
        images[key] = ImageEnhance.Brightness(
            fill_seed(im, lambda x, y: (x, y) in valid).filter(
                ImageFilter.GaussianBlur(0.6)
            )
        ).enhance(1.12)
    for i in ids:
        ps, ke, uv = m.faces[i]
        m.faces[i] = (
            ps,
            key,
            [(0.5, max(0, min(1, (p[2] - UNDER) / (TOP - UNDER)))) for p in ps],
        )
