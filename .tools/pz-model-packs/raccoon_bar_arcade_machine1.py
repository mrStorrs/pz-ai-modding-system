"""Source-fitted green/blue arcade with real recessed monitor, controls and open equipment bay."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_bar_" + str(i) for i in range(88, 92)}
PREFIX = "bar_arcade_machine1_"
RECTS = {
    "S": (17, 50, 103, 196),
    "E": (7, 50, 104, 196),
    "N": (8, 53, 104, 199),
    "W": (14, 53, 104, 199),
}
X0, X1 = -0.35, 0.335
REAR, FRONT = -0.5, 0.28
OFFSETS = {
    "S": (0.014, 0.014),
    "E": (-0.0083, -0.0080),
    "N": (-0.022, -0.022),
    "W": (-0.033, 0.022),
}
XY_SCALE = {"S": 1.0, "E": 1.02, "N": 1.02, "W": 1.02}
Z_SCALE = {"S": 1.013, "E": 1.013, "N": 1.0065, "W": 1.0065}
ANGLES = {"S": 0, "E": 270, "N": 180, "W": 90}
PROFILE = [
    (-0.5, 0),
    (0.28, 0),
    (0.28, 0.06),
    (-0.11, 0.30),
    (0.10, 0.81),
    (0.35, 0.95),
    (0.35, 1.01),
    (0.054, 1.18),
    (-0.18, 1.54),
    (0.08, 1.78),
    (0.08, 1.97),
    (-0.18, 1.97),
    (-0.5, 1.61),
]
CORE = [
    (-0.5, 0.07),
    (-0.438, 0.07),
    (-0.438, 0.80),
    (0.10, 0.80),
    (0.33, 0.91),
    (0.35, 0.97),
    (0.08, 1.12),
    (0.016, 1.12),
    (-0.224, 1.50),
    (-0.16, 1.56),
    (0.08, 1.78),
    (0.08, 1.97),
    (-0.18, 1.97),
    (-0.5, 1.61),
]


def transform(p, f):
    x, y, z = p
    x *= XY_SCALE[f]
    y *= XY_SCALE[f]
    z *= Z_SCALE[f]
    a = math.radians(ANGLES[f])
    dx, dy = OFFSETS[f]
    return (
        x * math.cos(a) - y * math.sin(a) + dx,
        x * math.sin(a) + y * math.cos(a) + dy,
        z,
    )


def project(p, f):
    x, y, z = transform(p, f)
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)


def fill(im):
    out = im.copy()
    q = deque()
    seen = set()
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y))[3] > 240:
                q.append((x, y))
                seen.add((x, y))
    while q:
        x, y = q.popleft()
        for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= a < im.width and 0 <= b < im.height and (a, b) not in seen:
                seen.add((a, b))
                out.putpixel((a, b), out.getpixel((x, y))[:3] + (255,))
                q.append((a, b))
    out.putalpha(255)
    return out


def materials(images, art):
    colors = {
        "green": (36, 80, 39),
        "shadow": (15, 48, 12),
        "pad": (51, 59, 62),
        "handle": (13, 16, 15),
        "edge": (22, 29, 28),
        "black": (12, 15, 16),
        "metal": (72, 78, 75),
        "gray": (78, 81, 75),
        "red": (131, 13, 12),
        "brightred": (217, 15, 12),
        "lime": (25, 225, 14),
        "silver": (142, 150, 143),
    }
    expected = [PREFIX + k for k in colors] + [PREFIX + "source_" + f for f in ANGLES]
    if all(k in images for k in expected):
        return {k: PREFIX + k for k in colors} | {
            "source_" + f: PREFIX + "source_" + f for f in ANGLES
        }
    # Rear paint is sampled without handles, vent or edge pixels.
    v, im = art["shisan_bar_90"]
    pixels = [
        im.getpixel((x - v[4], y - v[5]))
        for x in range(19, 44)
        for y in range(135, 205)
    ]
    pixels = [
        p for p in pixels if p[3] > 240 and p[1] > p[0] * 1.4 and p[1] > p[2] * 1.2
    ]
    if pixels:
        colors["shadow"] = tuple(
            round(sum(p[j] for p in pixels) / len(pixels) / 0.8) for j in range(3)
        )
    for k, c in colors.items():
        images[PREFIX + k] = Image.new("RGBA", (8, 8), c + (255,))
    for n in sorted(NAMES):
        f = {"88": "S", "89": "E", "90": "N", "91": "W"}[n.rsplit("_", 1)[1]]
        v, im = art[n]
        can = Image.new("RGBA", (128, 256))
        can.alpha_composite(im, (v[4], v[5]))
        can = fill(can)
        # The large side disc is rebuilt as a physical part; extend nearby side paint underneath it.
        for side in (-1, 1):
            center = project((X1 if side > 0 else X0, -0.025, 1.0), f)
            visible = (f in ("S", "W") and side > 0) or (f in ("E", "N") and side < 0)
            if not visible:
                continue
            cx, cy = center
            for y in range(max(0, int(cy - 8)), min(256, int(cy + 9))):
                for x in range(max(0, int(cx - 6)), min(128, int(cx + 7))):
                    if ((x - cx) / 6) ** 2 + ((y - cy) / 8) ** 2 < 1:
                        sample = max(0, min(127, int(cx + 8)))
                        can.putpixel((x, y), can.getpixel((sample, y)))
        for y in range(190, 246):
            for x in range(128):
                r, g, b, a = can.getpixel((x, y))
                if r > g * 1.5 and r > b * 1.4 and r > 35:
                    choices = [
                        (abs(xx - x) + abs(yy - y), can.getpixel((xx, yy)))
                        for yy in range(max(0, y - 4), min(256, y + 5))
                        for xx in range(max(0, x - 4), min(128, x + 5))
                        if max(can.getpixel((xx, yy))[:3])
                        - min(can.getpixel((xx, yy))[:3])
                        < 25
                        and max(can.getpixel((xx, yy))[:3]) < 120
                    ]
                    if choices:
                        can.putpixel((x, y), min(choices, key=lambda v: v[0])[1])
        if f in ("N", "W"):
            for xx in (-0.27, 0.24):
                cx, cy = project((xx, -0.52, 1.58), f)
                for y in range(max(0, int(cy - 11)), min(256, int(cy + 12))):
                    for x in range(max(0, int(cx - 6)), min(128, int(cx + 7))):
                        r, g, b, a = can.getpixel((x, y))
                        if max(r, g, b) < 48 and max(r, g, b) - min(r, g, b) < 23:
                            choices = [
                                (abs(i - x) + abs(j - y), can.getpixel((i, j)))
                                for j in range(max(0, y - 8), min(256, y + 9))
                                for i in range(max(0, x - 8), min(128, x + 9))
                                if can.getpixel((i, j))[1]
                                > can.getpixel((i, j))[0] * 1.7
                                and can.getpixel((i, j))[1]
                                > can.getpixel((i, j))[2] * 1.5
                                and can.getpixel((i, j))[1] > 35
                            ]
                            if choices:
                                can.putpixel(
                                    (x, y), min(choices, key=lambda a: a[0])[1]
                                )
        can.putdata(
            [
                tuple(min(255, round(c / 0.85)) for c in p[:3]) + (255,)
                for p in can.getdata()
            ]
        )
        rx, ry, rw, rh = RECTS[f]
        images[PREFIX + "source_" + f] = can.crop((rx, ry, rx + rw, ry + rh))
    return {k: PREFIX + k for k in colors} | {
        "source_" + f: PREFIX + "source_" + f for f in ANGLES
    }


def uvs(ps, f):
    rx, ry, rw, rh = RECTS[f]
    return [
        (min(1, max(0, (x - rx) / rw)), min(1, max(0, (y - ry) / rh)))
        for x, y in (project(p, f) for p in ps)
    ]


def mapped(m, ps, key, f):
    m.face(ps, key, uvs(ps, f))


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


def extrusion(m, x0, x1, profile, t, capkey, capf=None, edgekeys=None):
    for x, rev in ((x0, True), (x1, False)):
        for tri in triangles(profile):
            ps = [(x, *profile[i]) for i in tri]
            if rev:
                ps.reverse()
            if capf:
                mapped(m, ps, capkey, capf)
            else:
                m.face(ps, capkey)
    for i, (y, z) in enumerate(profile):
        yy, zz = profile[(i + 1) % len(profile)]
        ps = [(x0, y, z), (x0, yy, zz), (x1, yy, zz), (x1, y, z)]
        m.face(
            ps, (edgekeys or {}).get(i, t["green"]), [(0, 1), (1, 1), (1, 0), (0, 0)]
        )


def deck_z(y):
    return 1.12 + (y - 0.08) * (-0.15 / 0.27)


def on_deck(px, py):
    a = -0.15 / 0.27
    b = 1.12 - a * 0.08
    d = (px - 64) / 64
    y = (py - 224 - 32 * d + 78.383666 * b) / (64 - 78.383666 * a)
    return (y + d, y, deck_z(y))


def deck_part(m, part, c):
    a = 0.15 / 0.27
    co = 1 / math.sqrt(1 + a * a)
    si = a * co
    for ps, k, uv in part.faces:
        m.face(
            [
                (c[0] + x, c[1] + co * y + si * z, c[2] - si * y + co * z)
                for x, y, z in ps
            ],
            k,
            uv,
        )


def monitor(m, t, f):
    # A stepped closed pod gives the screen real recession behind the gilt bezel.
    origin = (-0.29, 0.054, 1.18)
    w = 0.5625
    length = math.hypot(0.234, 0.36)
    uy, uz = -0.234 / length, 0.36 / length
    ny, nz = uz, -uy

    def loop(inset, d):
        return [
            (origin[0] + u, origin[1] + uy * v + ny * d, origin[2] + uz * v + nz * d)
            for u, v in (
                (inset, inset),
                (w - inset, inset),
                (w - inset, length - inset),
                (inset, length - inset),
            )
        ]

    rear = loop(0, -0.065)
    outer = loop(0, 0.004)
    m.face(rear, t["black"])
    for i in range(4):
        j = (i + 1) % 4
        m.face([outer[i], outer[j], rear[j], rear[i]], t["edge"])
    loops = [outer, loop(0.040, 0.004), loop(0.070, 0.002), loop(0.070, -0.035)]
    for a, b in zip(loops, loops[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mapped(m, [a[j], a[i], b[i], b[j]], t["source_" + f], f)
    mapped(m, loops[-1][::-1], t["source_" + f], f)


def details(m, t, f):
    # Closed side hub and a smaller silver spindle retain the source's round sections.
    for sign, x in ((-1, X0), (1, X1)):
        part = Mesh()
        part.frustum(0, 0, 0, 0.078, 0.078, 0.009, t["black"], 16)
        part.frustum(0, 0, 0.009, 0.018, 0.014, 0.004, t["silver"], 12)
        for ps, k, uv in part.faces:
            m.face(
                [(x + sign * z, -0.025 + y, 1.0 - sign * a) for a, y, z in ps], k, uv
            )
    # Sloped control pad is physical; graphic controls are not baked into its finish.
    low, high = 0.16, 0.33
    top = [
        (-0.265, low, deck_z(low) + 0.004),
        (0.25, low, deck_z(low) + 0.004),
        (0.25, high, deck_z(high) + 0.004),
        (-0.265, high, deck_z(high) + 0.004),
    ]
    bottom = [(x, y, z - 0.007) for x, y, z in top]
    m.face(bottom[::-1], t["black"])
    m.face(top, t["pad"])
    for i in range(4):
        j = (i + 1) % 4
        m.face([bottom[i], bottom[j], top[j], top[i]], t["black"])
    for px, py, key, r in [
        (32, 146, "lime", 0.014),
        (35, 143, "lime", 0.014),
        (38, 140, "lime", 0.014),
        (56, 151, "brightred", 0.013),
        (53, 154, "brightred", 0.013),
        (59, 151, "lime", 0.014),
        (62, 152, "lime", 0.014),
        (65, 153, "lime", 0.014),
        (64, 159, "lime", 0.005),
    ]:
        c = on_deck(px, py)
        p = Mesh()
        p.frustum(0, 0, 0.006, r, r * 0.88, 0.007, t[key], 8)
        deck_part(m, p, c)
    c = on_deck(48, 150)
    p = Mesh()
    p.frustum(0, 0, 0.005, 0.023, 0.021, 0.008, t["black"], 10)
    p.frustum(0, 0, 0.012, 0.007, 0.007, 0.040, t["black"], 8)
    p.ellipsoid(0, 0, 0.059, 0.018, 0.018, 0.018, t["brightred"], 10, 5)
    deck_part(m, p, c)
    c = on_deck(60, 160)
    p = Mesh()
    p.torus(0, 0, 0.009, 0.026, 0.005, t["silver"], 12, 6)
    deck_part(m, p, c)
    # Small original printed instruction decal on the green deck.
    ps = [
        (0.05, 0.09, deck_z(0.09) + 0.001),
        (0.29, 0.09, deck_z(0.09) + 0.001),
        (0.29, 0.14, deck_z(0.14) + 0.001),
        (0.05, 0.14, deck_z(0.14) + 0.001),
    ]
    mapped(m, ps, t["source_" + f], f)
    low = [(x, y, z - 0.002) for x, y, z in ps]
    m.face(low[::-1], t["green"])
    for i in range(4):
        j = (i + 1) % 4
        m.face([low[i], low[j], ps[j], ps[i]], t["green"])
    # Original lower compartment contains a separate equipment case, not a solid cabinet plinth.
    cpu = Mesh()
    cpu.box(-0.15, 0.25, -0.22, 0.12, 0.07, 0.55, t["gray"])
    for ps, k, uv in cpu.faces:
        key = (
            t["source_" + ("S" if ps[0][0] > 0.24 else "E")]
            if all(abs(p[0] - 0.25) < 1e-6 for p in ps)
            or all(abs(p[0] + 0.15) < 1e-6 for p in ps)
            else t["gray"]
        )
        if key != t["gray"]:
            mapped(m, ps, key, "S" if all(p[0] > 0.24 for p in ps) else "E")
        elif all(abs(p[1] - 0.12) < 1e-6 for p in ps):
            mapped(m, ps, t["source_" + f], f)
        else:
            m.face(ps, t["edge"], uv)
    # Supported power cable drops from the case into a loop on the base.
    pts = [
        (-0.065, 0.125, 0.43),
        (-0.05, 0.16, 0.30),
        (-0.09, 0.20, 0.16),
        (-0.18, 0.24, 0.085),
        (-0.28, 0.22, 0.0755),
        (-0.30, 0.17, 0.0755),
        (-0.312, 0.109, 0.0755),
    ]
    pipe(m, curve(pts, 3), 0.0055, t["red"], 6)
    # Closed recessed carrying pockets seat on the actual rear shoulder at both ends.
    for x in (-0.27, 0.24):
        uy, uz = 0.04 / math.hypot(0.04, 0.165), 0.165 / math.hypot(0.04, 0.165)
        ny, nz = -uz, uy
        length = math.hypot(0.04, 0.165)
        width = 0.055

        def loop(inset, d):
            return [
                (x - width / 2 + u, -0.52 + uy * v + ny * d, 1.49 + uz * v + nz * d)
                for u, v in (
                    (inset, inset),
                    (width - inset, inset),
                    (width - inset, length - inset),
                    (inset, length - inset),
                )
            ]

        rear = loop(0, 0)
        outer = loop(0, 0.035)
        m.face(rear[::-1], t["handle"])
        for i in range(4):
            j = (i + 1) % 4
            m.face([rear[i], rear[j], outer[j], outer[i]], t["handle"])
        rings = [outer, loop(0.010, 0.035), loop(0.010, 0.008)]
        for a, b in zip(rings, rings[1:]):
            for i in range(4):
                j = (i + 1) % 4
                m.face([a[i], a[j], b[j], b[i]], t["handle"])
        m.face(rings[-1], t["handle"])
        m.box(x - 0.0275, x + 0.0275, -0.522, -0.497, 1.49, 1.51, t["handle"])
        m.box(x - 0.0275, x + 0.0275, -0.483, -0.447, 1.64, 1.66, t["handle"])
    # Rear lower vent has a real finite rim and shallow grille bars.
    m.box(-0.30, -0.14, -0.511, -0.5, 0.08, 0.20, t["black"])
    for i in range(5):
        m.box(
            -0.29,
            -0.15,
            -0.513,
            -0.511,
            0.095 + i * 0.018,
            0.10 + i * 0.018,
            t["green"],
        )


def whole(images, art, f, viewf):
    t = materials(images, art)
    m = Mesh()
    # Each outside livery is recovered from an original view of that physical side.
    extrusion(
        m,
        X0,
        X0 + 0.03,
        PROFILE,
        t,
        t["source_E"],
        "E",
        dict.fromkeys(range(len(PROFILE)), t["edge"]),
    )
    extrusion(
        m,
        X1 - 0.03,
        X1,
        PROFILE,
        t,
        t["source_S"],
        "S",
        dict.fromkeys(range(len(PROFILE)), t["edge"]),
    )
    start = len(m.faces)
    extrusion(
        m,
        X0 + 0.023,
        X1 - 0.023,
        CORE,
        t,
        t["green"],
        edgekeys={len(CORE) - 1: t["shadow"]},
    )
    for i in (10, 11, 12):
        index = len(m.faces) - len(CORE) + i
        ps, k, uv = m.faces[index]
        ff = f if i == 10 else "S" if i == 11 else viewf if viewf in ("N", "W") else "N"
        m.faces[index] = (ps, t["source_" + ff], uvs(ps, ff))
    start = len(m.faces)
    m.box(X0 + 0.025, X1 - 0.025, -0.5, 0.28, 0, 0.07, t["edge"])
    for index in (start + 1, start + 3):
        ps, k, uv = m.faces[index]
        m.faces[index] = (ps, t["source_" + f], uvs(ps, f))
    # Green fascia and coin assembly bridge into the upper core above the open bay.
    start = len(m.faces)
    m.box(-0.28, 0.22, 0.075, 0.17, 0.50, 0.86, t["green"])
    ps, k, uv = m.faces[start + 3]
    m.faces[start + 3] = (ps, t["source_" + f], uvs(ps, f))
    # Actual original header face and the recessed screen.
    monitor(m, t, f)
    details(m, t, f)
    m.smooth({t["black"], t["brightred"], t["red"], t["lime"], t["silver"]})
    for i, (ps, k, uv) in enumerate(m.faces):
        if len(ps) > 4:
            m.face_normals.pop(i, None)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Arcade cabinet requires all four original facings")
    f = props["Facing"]
    m = whole(images, source_art, f if f in ("S", "E") else "S", f)
    scaled = Mesh()
    scale = XY_SCALE[f]
    for i, (ps, k, uv) in enumerate(m.faces):
        normals = None
        if i in m.face_normals:
            normals = []
            for a, b, c in m.face_normals[i]:
                n = (a / scale, b / scale, c / Z_SCALE[f])
                length = math.sqrt(sum(v * v for v in n))
                normals.append(tuple(v / length for v in n))
        scaled.face(
            [(x * scale, y * scale, z * Z_SCALE[f]) for x, y, z in ps], k, uv, normals
        )
    angle = ANGLES[f]
    dx, dy = OFFSETS[f]
    m = scaled.transformed(angle, dx=dx, dy=dy)
    return (
        m,
        "Green arcade cabinet with original blue striped sides, recessed game screen, joystick/buttons, open lower equipment bay, case/cable and supported rear handles",
    )
