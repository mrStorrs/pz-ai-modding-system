"""Two-cell S2 bar with attached cantilever stools, original finishes and actual countertop contents."""

import math
from PIL import Image, ImageDraw, ImageFilter
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {"shisan_bar_44", "shisan_bar_45"}
P = "bar_middle_counter_s2_"
K = 78.383666
TOP = 87 / K
UNDER = 81 / K
STEP = 20.5 / K
PROFILE = [
    (-0.484375, 0),
    (-0.41, 0),
    (-0.04, UNDER + 0.002),
    (-0.34375, UNDER + 0.002),
    (-0.484375, 60 / K),
]


def project(p):
    x, y, z = p
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - K * z)


def canvas(art):
    out = Image.new("RGBA", (256, 320))
    for n in sorted(NAMES):
        v, im = art[n]
        gx = 0 if n.endswith("44") else 1
        out.alpha_composite(im, (v[4] + 64 * gx, v[5] + 32 * gx))
    return out


def uvfield(ps, rect):
    x, y, w, h = rect
    return [((a - x) / w, (b - y) / h) for a, b in (project(p) for p in ps)]


def field(images, key, can, ps, mask=None, kind=None, footmask=None):
    q = [project(p) for p in ps]
    x = math.floor(min(p[0] for p in q))
    y = math.floor(min(p[1] for p in q))
    w = math.ceil(max(p[0] for p in q)) - x
    h = math.ceil(max(p[1] for p in q)) - y
    rect = (x, y, w, h)
    if key in images:
        return rect
    footprint = Image.new("1", (w, h))
    ImageDraw.Draw(footprint).polygon([(a - x, b - y) for a, b in q], fill=1)
    tex = can.crop((x, y, x + w, y + h))
    seeds = []
    targets = []
    for yy in range(h):
        for xx in range(w):
            r, g, b, a = tex.getpixel((xx, yy))
            covered = bool(mask and mask.getpixel((x + xx, y + yy)))
            valid = (
                not covered
                and a > 235
                and footprint.getpixel((xx, yy))
                and (not footmask or footmask.getpixel((x + xx, y + yy)))
            )
            if kind == "wood":
                valid = valid and r > 110 and r > g * 1.10 and g > b * 1.12
            if kind == "purple":
                valid = valid and b > g * 1.1 and r > g * 1.1 and max(r, g, b) < 115
            if kind in ("metal", "frame"):
                valid = (
                    valid
                    and max(r, g, b) - min(r, g, b) < 45
                    and (15 if kind == "frame" else 45) < sum((r, g, b)) / 3 < 220
                )
            if kind == "coaster":
                valid = valid and r > 130 and r > g * 0.95 and b > g * 0.95
            if kind == "red":
                valid = valid and (
                    (r > g * 1.5 and r > b * 1.3)
                    or (min(r, g, b) > 130 and max(r, g, b) - min(r, g, b) < 65)
                )
            if valid:
                seeds.append((xx, yy, (r, g, b, 255)))
            if (
                covered
                or a < 235
                or (kind in ("metal", "frame", "red", "coaster") and not valid)
            ):
                targets.append((xx, yy))
    if not seeds:
        raise ValueError("No physical-footprint finish seeds: " + key)
    for xx, yy in targets:
        nearest = sorted(seeds, key=lambda s: (s[0] - xx) ** 2 + (s[1] - yy) ** 2)[:6]
        ww = [1 / (1 + (s[0] - xx) ** 2 + (s[1] - yy) ** 2) for s in nearest]
        total = sum(ww)
        tex.putpixel(
            (xx, yy),
            tuple(
                round(sum(t * s[2][j] for t, s in zip(ww, nearest)) / total)
                for j in range(3)
            )
            + (255,),
        )
    tex.putalpha(255)
    images[key] = tex
    return rect


def mapped(m, ps, key, rect):
    m.face(ps, key, uvfield(ps, rect))


def mask_for(mesh):
    out = Image.new("1", (256, 320))
    d = ImageDraw.Draw(out)
    for ps, k, uv in mesh.faces:
        d.polygon([project(p) for p in ps], fill=1)
    return out


def palette(images):
    colors = {
        "purple": (45, 18, 55),
        "purpleback": (40, 18, 53),
        "edge": (99, 103, 96),
        "metal": (139, 145, 138),
        "lightmetal": (190, 198, 194),
        "head": (190, 198, 194),
        "trayfloor": (177, 185, 182),
        "darkmetal": (69, 74, 69),
        "seat": (135, 31, 33),
        "green": (7, 36, 12),
        "greenlight": (14, 57, 21),
        "black": (14, 17, 14),
        "glass": (151, 170, 168),
        "rim": (199, 213, 210),
        "pink": (196, 105, 174),
        "white": (215, 217, 200),
    }
    for k, rgb in colors.items():
        if P + k not in images:
            images[P + k] = Image.new(
                "RGBA",
                (8, 8),
                rgb + ((70 if k == "glass" else 230 if k == "rim" else 255),),
            )
    return {k: P + k for k in colors}


def triangles(poly):
    ids = list(range(len(poly)))
    out = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    while len(ids) > 3:
        for j, b in enumerate(ids):
            a = ids[j - 1]
            c = ids[(j + 1) % len(ids)]
            if cross(poly[a], poly[b], poly[c]) <= 1e-9:
                continue
            if any(
                all(
                    cross(poly[u], poly[v], poly[k]) >= -1e-9
                    for u, v in [(a, b), (b, c), (c, a)]
                )
                for k in ids
                if k not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Cannot triangulate arcade profile")
    return out + [tuple(ids)]


def pipe(m, pts, r, key, n=6):
    rows = []
    prior = None
    for i, c in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, len(pts) - 1)]
        w = [b[j] - a[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in w))
        w = [v / length for v in w]
        ref = prior or (1, 0, 0)
        dot = sum(ref[j] * w[j] for j in range(3))
        u = [ref[j] - dot * w[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in u))
        if length < 1e-8:
            ref = (0, 1, 0)
            dot = sum(ref[j] * w[j] for j in range(3))
            u = [ref[j] - dot * w[j] for j in range(3)]
            length = math.sqrt(sum(v * v for v in u))
        u = [v / length for v in u]
        prior = u
        v = [
            w[1] * u[2] - w[2] * u[1],
            w[2] * u[0] - w[0] * u[2],
            w[0] * u[1] - w[1] * u[0],
        ]
        rows.append(
            [
                tuple(
                    c[j]
                    + r
                    * (
                        u[j] * math.cos(k * math.tau / n)
                        + v[j] * math.sin(k * math.tau / n)
                    )
                    for j in range(3)
                )
                for k in range(n)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face([a[i], a[j], b[j]], key, [(0, 1), (1, 1), (1, 0)])
            m.face([a[i], b[j], b[i]], key, [(0, 1), (1, 0), (0, 0)])


def curve(pts, steps=2):
    out = []
    for i in range(len(pts) - 1):
        a = pts[max(0, i - 1)]
        b = pts[i]
        c = pts[i + 1]
        d = pts[min(i + 2, len(pts) - 1)]
        for j in range(steps):
            t = j / steps
            out.append(
                tuple(
                    0.5
                    * (
                        (2 * b[k])
                        + (-a[k] + c[k]) * t
                        + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                        + (-a[k] + 3 * b[k] - 3 * c[k] + d[k]) * t * t * t
                    )
                    for k in range(3)
                )
            )
    return out + [pts[-1]]


def positive(m, start):
    volume = 0
    for ps, k, uv in m.faces[start:]:
        a = ps[0]
        for b, c in zip(ps[1:-1], ps[2:]):
            volume += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    if volume < 0:
        for i in range(start, len(m.faces)):
            ps, k, uv = m.faces[i]
            m.faces[i] = (ps[::-1], k, uv[::-1])


def rect_sweep(m, pts, wx, depth, key):
    start = len(m.faces)
    rows = []
    for i, (y, z) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        dy, dz = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dy, dz)
        py, pz = -dz / l, dy / l
        rows.append(
            [
                (x, y + v * py, z + v * pz)
                for x, v in ((-wx, -depth), (wx, -depth), (wx, depth), (-wx, depth))
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            m.face([a[i], a[j], b[j]], key)
            m.face([a[i], b[j], b[i]], key)

    positive(m, start)


def rounded(cx, cy, half, r, z):
    out = []
    for x, y, start in (
        (half - r, half - r, 0),
        (-half + r, half - r, 90),
        (-half + r, -half + r, 180),
        (half - r, -half + r, 270),
    ):
        for i in range(5):
            a = math.radians(start + i * 90 / 4)
            out.append((cx + x + r * math.cos(a), cy + y + r * math.sin(a), z))
    return out


def seat(m, cx, key):
    loops = [
        rounded(cx, 0.53125, 0.17, 0.06, 0.775),
        rounded(cx, 0.53125, 0.18, 0.06, 0.815),
        rounded(cx, 0.53125, 0.155, 0.055, 0.85),
    ]
    m.face(loops[0][::-1], key)
    m.face(loops[-1], key)
    for a, b in zip(loops, loops[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j], b[i]], key)


def tube_y(m, cx, y0, y1, z, key, inside=None):
    start = len(m.faces)
    outer = [
        (cx - 0.032, z - 0.027),
        (cx + 0.032, z - 0.027),
        (cx + 0.032, z + 0.027),
        (cx - 0.032, z + 0.027),
    ]
    inner = [
        (cx - 0.017, z - 0.014),
        (cx + 0.017, z - 0.014),
        (cx + 0.017, z + 0.014),
        (cx - 0.017, z + 0.014),
    ]
    for i in range(4):
        j = (i + 1) % 4
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        m.face(
            [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])],
            key,
        )
        m.face(
            [(c[0], y1, c[1]), (d[0], y1, d[1]), (d[0], y0, d[1]), (c[0], y0, c[1])],
            inside or key,
        )
        m.face(
            [(a[0], y0, a[1]), (c[0], y0, c[1]), (d[0], y0, d[1]), (b[0], y0, b[1])],
            key,
        )
        m.face(
            [(a[0], y1, a[1]), (b[0], y1, b[1]), (d[0], y1, d[1]), (c[0], y1, c[1])],
            key,
        )

    positive(m, start)


def stool(m, cx, t):
    for x in (cx - 0.115, cx + 0.115):
        tube_y(m, x, -0.35, 0.39, 0.224, t["metal"], t["darkmetal"])
        part = Mesh()
        pts = [
            (0.35, 0.25),
            (0.40, 0.31),
            (0.48, 0.39),
            (0.54, 0.47),
            (0.59, 0.55),
            (0.59, 0.77),
        ]
        rect_sweep(part, pts, 0.021, 0.024, t["metal"])
        for ps, k, uv in part.faces:
            m.face([(a + x, y, z) for a, y, z in ps], k, uv)
    part = Mesh()
    tube_y(part, 0, -0.16, 0.16, 0.224, t["metal"], t["darkmetal"])
    for ps, k, uv in part.faces:
        m.face([(cx + y, 0.3825 - x, z) for x, y, z in ps], k, uv)
    m.segment(
        (cx - 0.115, 0.43, 0.37), (cx + 0.115, 0.43, 0.37), 0.020, t["darkmetal"], 8
    )
    m.box(cx - 0.15, cx + 0.15, 0.39, 0.66, 0.756, 0.78, t["darkmetal"])
    seat(m, cx, t["seat"])


def bottle(m, t):
    cx, cy = -0.1953125, -0.1484375
    levels = [
        (TOP, 0.024),
        (TOP + 0.012, 0.030),
        (TOP + 0.135, 0.030),
        (TOP + 0.160, 0.023),
        (TOP + 0.176, 0.014),
        (TOP + 0.242, 0.013),
        (TOP + 0.251, 0.015),
        (TOP + 0.260, 0.014),
    ]
    rows = [
        [
            (
                cx + r * math.cos(i * math.tau / 16),
                cy + r * math.sin(i * math.tau / 16),
                z,
            )
            for i in range(16)
        ]
        for z, r in levels
    ]
    m.face(rows[0][::-1], t["green"])
    m.face(rows[-1], t["greenlight"])
    for a, b in zip(rows, rows[1:]):
        for i in range(16):
            j = (i + 1) % 16
            m.face([a[i], a[j], b[j], b[i]], t["green"])
    m.frustum(-0.28125, -0.1875, TOP, 0.040, 0.040, 0.002, t["white"], 16)


def dish(m, x0, x1, y0, y1, t):
    z0, z1 = TOP + 0.001, TOP + 0.014

    def loop(x0, x1, y0, y1, z):
        return [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]

    back = loop(x0, x1, y0, y1, z0)
    outer = loop(x0, x1, y0, y1, z1)
    inner = loop(x0 + 0.014, x1 - 0.014, y0 + 0.014, y1 - 0.014, z1)
    floor = loop(x0 + 0.014, x1 - 0.014, y0 + 0.014, y1 - 0.014, TOP + 0.006)
    m.face(back[::-1], t["black"])
    for i in range(4):
        j = (i + 1) % 4
        m.face([back[i], back[j], outer[j], outer[i]], t["darkmetal"])
        m.face([outer[i], outer[j], inner[j], inner[i]], t["lightmetal"])
        m.face([inner[i], inner[j], floor[j], floor[i]], t["metal"])
    m.face(floor, t["trayfloor"])


def glass(m, cx, cy, t):
    n = 16
    z0 = TOP + 0.006
    h = 0.115
    rows = []
    for z, r in ((z0, 0.021), (z0 + h, 0.028), (z0 + h, 0.026), (z0 + 0.003, 0.019)):
        rows.append(
            [
                (
                    cx + r * math.cos(i * math.tau / n),
                    cy + r * math.sin(i * math.tau / n),
                    z,
                )
                for i in range(n)
            ]
        )
    m.face(rows[0][::-1], t["glass"])
    m.face(rows[3], t["glass"])
    for a, b, key in (
        (rows[0], rows[1], t["glass"]),
        (rows[1], rows[2], t["rim"]),
        (rows[2], rows[3], t["glass"]),
    ):
        for i in range(n):
            j = (i + 1) % n
            m.face([a[i], a[j], b[j], b[i]], key)


def tap(m, cx, t):
    cy = -0.10
    base = TOP + 0.006
    m.frustum(cx, cy, base, 0.040, 0.024, 0.018, t["metal"], 12)
    m.frustum(cx, cy, base + 0.018, 0.015, 0.015, 0.260, t["metal"], 12)

    def ring(hx, hy, r, z):
        out = []
        for x, y, a in (
            (hx - r, hy - r, 0),
            (-hx + r, hy - r, 90),
            (-hx + r, -hy + r, 180),
            (hx - r, -hy + r, 270),
        ):
            for i in range(4):
                q = math.radians(a + i * 30)
                out.append((cx + x + r * math.cos(q), cy + y + r * math.sin(q), z))
        return out

    loops = [
        ring(0.055, 0.135, 0.018, base + 0.270),
        ring(0.064, 0.150, 0.020, base + 0.296),
        ring(0.055, 0.135, 0.018, base + 0.315),
    ]
    m.face(loops[0][::-1], t["head"])
    m.face(loops[-1], t["head"])
    for a, b in zip(loops, loops[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j], b[i]], t["head"])
    m.segment(
        (cx, cy + 0.030, base + 0.280),
        (cx, cy + 0.090, base + 0.255),
        0.013,
        t["darkmetal"],
        8,
    )
    m.segment(
        (cx, cy - 0.012, base + 0.315),
        (cx, cy - 0.055, base + 0.515),
        0.009,
        t["black"],
        8,
    )
    m.segment(
        (cx, cy - 0.045, base + 0.480),
        (cx, cy - 0.058, base + 0.533),
        0.016,
        t["black"],
        8,
    )


def whole(images, art):
    t = palette(images)
    can = canvas(art)
    stools = Mesh()
    hardware = Mesh()
    for cx in (0.1875, 1.1875):
        stool(stools, cx, t)
    bottle(hardware, t)
    for x0, x1 in ((0.52, 0.94), (1.0, 1.39)):
        dish(hardware, x0, x1, -0.27, 0.08, t)
    for cx in (0.75, 1.20):
        tap(hardware, cx, t)
    for cx, cy in ((1.27, -0.035), (1.29, -0.17)):
        glass(hardware, cx, cy, t)
    woodps = [
        (-0.5, 0.125, TOP),
        (1.5, 0.125, TOP),
        (1.5, -0.34375, TOP),
        (-0.5, -0.34375, TOP),
    ]
    woodkey = P + "wood"
    woodrect = field(images, woodkey, can, woodps, mask_for(hardware), "wood")
    # Preserve original paper/sticker marks on the visible countertop outside rebuilt contents.
    frontps = [
        (-0.5, -0.41, 0),
        (1.5, -0.41, 0),
        (1.5, -0.04, UNDER),
        (-0.5, -0.04, UNDER),
    ]
    front_occluders = Mesh()
    front_occluders.add(stools)
    front_occluders.box(-0.5, 1.5, -0.28125, -0.140625, STEP - 0.025, STEP, t["metal"])
    for x in (-0.35, 0.35, 0.65, 1.35):
        front_occluders.box(
            x - 0.022,
            x + 0.022,
            -0.365,
            -0.18,
            STEP - 0.036,
            STEP - 0.012,
            t["darkmetal"],
        )
    frontmask = mask_for(front_occluders)
    for cx in (0.1875, 1.1875):
        sx, sy = project((cx, 0.53125, 0.82))
        todo = [(round(sx), round(sy))]
        seen = set()
        while todo:
            x, y = todo.pop()
            if (x, y) in seen or abs(x - sx) > 27 or abs(y - sy) > 22:
                continue
            seen.add((x, y))
            r, g, b, a = can.getpixel((x, y))
            if not (a > 220 and r > 60 and r > g * 1.5 and r > b * 1.3):
                continue
            frontmask.putpixel((x, y), 1)
            todo.extend(
                (x + dx, y + dy)
                for dx, dy in (
                    (1, 0),
                    (-1, 0),
                    (0, 1),
                    (0, -1),
                    (1, 1),
                    (-1, -1),
                    (1, -1),
                    (-1, 1),
                )
            )
    frontkey = P + "posters"
    frontrect = field(
        images,
        frontkey,
        can,
        frontps,
        frontmask.filter(ImageFilter.MaxFilter(3)),
        "purple",
    )
    m = Mesh()
    for x, reverse in ((-0.5, True), (1.5, False)):
        for tri in triangles(PROFILE):
            ps = [(x, *PROFILE[i]) for i in tri]
            m.face(ps[::-1] if reverse else ps, t["purple"])
    for i, (y, z) in enumerate(PROFILE):
        yy, zz = PROFILE[(i + 1) % len(PROFILE)]
        ps = [(-0.5, y, z), (-0.5, yy, zz), (1.5, yy, zz), (1.5, y, z)]
        if i == 1:
            mapped(m, ps, frontkey, frontrect)
        else:
            m.face(ps, t["purpleback"])
    start = len(m.faces)
    m.box(-0.5, 1.5, -0.34375, 0.125, UNDER, TOP, t["edge"])
    ps, k, uv = m.faces[start + 1]
    m.faces[start + 1] = (ps, woodkey, uvfield(ps, woodrect))
    ps, k, uv = m.faces[start + 3]
    trimkey = P + "top_trim"
    trimrect = field(images, trimkey, can, ps, None, "metal")
    m.faces[start + 3] = (ps, trimkey, uvfield(ps, trimrect))
    # A continuous ribbed metal tread is attached through real brackets, not floated forward.
    start = len(m.faces)
    m.box(-0.5, 1.5, -0.28125, -0.140625, STEP - 0.025, STEP, t["metal"])
    ps, k, uv = m.faces[start + 1]
    key = P + "tread"
    rect = field(images, key, can, ps, mask_for(stools), "metal")
    m.faces[start + 1] = (ps, key, uvfield(ps, rect))
    for x in (-0.35, 0.35, 0.65, 1.35):
        m.box(
            x - 0.022,
            x + 0.022,
            -0.365,
            -0.18,
            STEP - 0.036,
            STEP - 0.012,
            t["darkmetal"],
        )
    # Each seat wear field is recovered only inside that seat's own physical footprint.
    for i, cx in enumerate((0.1875, 1.1875)):
        probe = Mesh()
        seat(probe, cx, t["seat"])
        points = [p for ps, k, uv in probe.faces for p in ps]
        q = [project(p) for p in points]
        x0 = min(a for a, b in q)
        x1 = max(a for a, b in q)
        y0 = min(b for a, b in q)
        y1 = max(b for a, b in q)
        ps = [
            (cx - 0.18, 0.35125, 0.85),
            (cx + 0.18, 0.35125, 0.85),
            (cx + 0.18, 0.71125, 0.775),
            (cx - 0.18, 0.71125, 0.775),
        ]
        key = P + "seat_" + str(i)
        rect = field(images, key, can, ps, None, "red", mask_for(probe))
        for j, (points, k, uv) in enumerate(stools.faces):
            if k == t["seat"] and all(cx - 0.19 < p[0] < cx + 0.19 for p in points):
                stools.faces[j] = (points, key, uvfield(points, rect))

    def screen_quad(points):
        q = [project(p) for p in points]
        x0 = math.floor(min(x for x, y in q)) - 1
        x1 = math.ceil(max(x for x, y in q)) + 1
        y0 = math.floor(min(y for x, y in q)) - 1
        y1 = math.ceil(max(y for x, y in q)) + 1

        def point(x, y):
            xx = (x - 64) / 64
            return (xx, 0, (224 + 32 * xx - y) / K)

        return [point(x0, y1), point(x1, y1), point(x1, y0), point(x0, y0)]

    for i, cx in enumerate((0.1875, 1.1875)):
        part = Mesh()
        seats = Mesh()
        for ps, k, uv in stools.faces:
            if all(cx - 0.20 < p[0] < cx + 0.20 for p in ps):
                if k == t["metal"]:
                    part.face(ps, k, uv)
                if k == P + "seat_" + str(i):
                    seats.face(ps, k, uv)
        ps = screen_quad([p for points, k, uv in part.faces for p in points])
        key = P + "frame_" + str(i)
        rect = field(
            images,
            key,
            can,
            ps,
            mask_for(seats).filter(ImageFilter.MaxFilter(3)),
            "frame",
            mask_for(part),
        )
        for j, (points, k, uv) in enumerate(stools.faces):
            if k == t["metal"] and all(cx - 0.20 < p[0] < cx + 0.20 for p in points):
                stools.faces[j] = (points, key, uvfield(points, rect))
    occlusion = Mesh()
    for ps, k, uv in hardware.faces:
        if max(p[2] for p in ps) > TOP + 0.02 or k in (t["glass"], t["rim"]):
            occlusion.face(ps, k, uv)
    for kind in ("head", "trayfloor"):
        for i, cx in enumerate((0.75, 1.20)):
            part = Mesh()
            for ps, k, uv in hardware.faces:
                if k == t[kind] and all(
                    abs(p[0] - cx) < (0.25 if kind == "trayfloor" else 0.10) for p in ps
                ):
                    part.face(ps, k, uv)
            if not part.faces:
                continue
            points = [p for ps, k, uv in part.faces for p in ps]
            ps = screen_quad(points)
            key = P + kind + "_" + str(i)
            block = Mesh()
            for pp, k, uv in occlusion.faces:
                if k != t[kind]:
                    block.face(pp, k, uv)
            rect = field(images, key, can, ps, mask_for(block), "metal", mask_for(part))
            for j, (pp, k, uv) in enumerate(hardware.faces):
                if k == t[kind] and all(
                    abs(p[0] - cx) < (0.25 if kind == "trayfloor" else 0.10) for p in pp
                ):
                    hardware.faces[j] = (pp, key, uvfield(pp, rect))
    for j, (ps, k, uv) in enumerate(hardware.faces):
        if k == t["white"] and all(abs(p[2] - (TOP + 0.002)) < 1e-7 for p in ps):
            bottle_mask = Mesh()
            for pp, kk, uu in hardware.faces:
                if kk in (t["green"], t["greenlight"]):
                    bottle_mask.face(pp, kk, uu)
            key = P + "coaster"
            rect = field(images, key, can, ps, mask_for(bottle_mask), "coaster")
            hardware.faces[j] = (ps, key, uvfield(ps, rect))
    m.add(stools)
    m.add(hardware)
    return m, t


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original S2 grid sections are required")
    m, t = whole(images, source_art)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0))
    m = partition(m.transformed(dx=-gx), p)
    m.smooth(
        {P + "seat_0", P + "seat_1", t["green"], t["greenlight"], t["glass"], t["rim"]}
    )
    for i, (ps, k, uv) in enumerate(m.faces):
        if len(ps) > 4:
            m.face_normals.pop(i, None)
    return (
        m,
        "Two-cell purple sticker-faced S2 bar with tan top, attached worn red cantilever stools, bottle/coaster and two chrome dispensers with clear glasses",
    )
