"""Finite turned timber display table, storage cases, books, hourglass and lidded trophies."""

from pathlib import Path
from collections import deque
import sys, math
from PIL import Image

ROOT = next(
    p
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = ("shisan_rpd4_37", "shisan_rpd4_36")
P = "directors_display_rack1_"
K = 78.383666
CAM = (0.612372436, 0.612372436, 0.5)
COLORS = {
    "wood": (97, 47, 25),
    "stone": (237, 237, 228),
    "beige": (180, 172, 144),
    "groove": (160, 164, 157),
    "book": (30, 29, 22),
    "pages": (221, 218, 191),
    "case": (26, 25, 21),
    "metal": (145, 153, 147),
    "bronze": (119, 65, 28),
    "brass": (181, 130, 48),
    "goldcup": (183, 168, 125),
    "silver": (190, 191, 177),
    "red": (153, 43, 26),
    "white": (217, 218, 201),
    "goldring": (225, 161, 21),
    "sand": (191, 139, 41),
    "glass": (216, 219, 208),
    "glass_inner": (216, 219, 208),
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][k] - ps[0][k] for k in range(3)]
    b = [ps[2][k] - ps[0][k] for k in range(3)]
    n = [
        a[(k + 1) % 3] * b[(k + 2) % 3] - a[(k + 2) % 3] * b[(k + 1) % 3]
        for k in range(3)
    ]
    length = math.sqrt(dot(n, n))
    return tuple(v / length for v in n)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, k, _ = m.faces[i]
        axes = [
            j for j in range(3) if max(p[j] for p in ps) - min(p[j] for p in ps) > 1e-8
        ]
        u = max(axes, key=lambda j: max(p[j] for p in ps) - min(p[j] for p in ps))
        v = next(j for j in axes if j != u)
        lo = [min(p[j] for p in ps) for j in range(3)]
        hi = [max(p[j] for p in ps) for j in range(3)]
        m.faces[i] = (
            ps,
            k,
            [
                ((p[u] - lo[u]) / (hi[u] - lo[u]), 1 - (p[v] - lo[v]) / (hi[v] - lo[v]))
                for p in ps
            ],
        )


def lathe(m, x, y, profile, key, n=10, closed_profile=False):
    rows = [
        [
            (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in profile
    ]
    if not closed_profile:
        m.face(rows[0][::-1], key)
        m.face(rows[-1], key)
    pairs = list(zip(rows, rows[1:])) + (
        [(rows[-1], rows[0])] if closed_profile else []
    )
    for j, (a, b) in enumerate(pairs):
        for i in range(n):
            h = (i + 1) % n
            m.face(
                [a[i], a[h], b[h], b[i]],
                (
                    "glass_inner"
                    if key == "glass"
                    and closed_profile
                    and len(rows) // 2 <= j < len(rows) - 1
                    else key
                ),
                [
                    (i / n, j / len(pairs)),
                    ((i + 1) / n, j / len(pairs)),
                    ((i + 1) / n, (j + 1) / len(pairs)),
                    (i / n, (j + 1) / len(pairs)),
                ],
            )


def handle(m, x, y, z, key="metal", scale=1):
    # A continuous closed bent tube leaves the observed pull-handle opening.
    path = [
        (x - 0.003, y - 0.022 * scale, z + 0.012 * scale),
        (x + 0.009, y - 0.022 * scale, z - 0.012 * scale),
        (x + 0.009, y + 0.022 * scale, z - 0.012 * scale),
        (x - 0.003, y + 0.022 * scale, z + 0.012 * scale),
    ]
    rows = []
    for i, point in enumerate(path):
        before = path[max(0, i - 1)]
        after = path[min(len(path) - 1, i + 1)]
        axis = [after[k] - before[k] for k in range(3)]
        length = math.sqrt(dot(axis, axis))
        axis = [v / length for v in axis]
        ref = (0, 0, 1) if abs(axis[2]) < 0.8 else (0, 1, 0)
        u = [
            axis[(k + 1) % 3] * ref[(k + 2) % 3] - axis[(k + 2) % 3] * ref[(k + 1) % 3]
            for k in range(3)
        ]
        length = math.sqrt(dot(u, u))
        u = [v / length for v in u]
        v = [
            axis[(k + 1) % 3] * u[(k + 2) % 3] - axis[(k + 2) % 3] * u[(k + 1) % 3]
            for k in range(3)
        ]
        rows.append(
            [
                tuple(
                    point[k]
                    + 0.003
                    * scale
                    * (
                        u[k] * math.cos(j * math.tau / 6)
                        + v[k] * math.sin(j * math.tau / 6)
                    )
                    for k in range(3)
                )
                for j in range(6)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for j in range(6):
            h = (j + 1) % 6
            m.face([a[j], a[h], b[h], b[j]], key)


def geometry():
    m = Mesh()
    x0, x1 = -0.5625, 0.125
    y0, y1 = -0.578125, 1.125
    TOP = 0.9
    box(m, x0, x1, y0, y1, 0.875, TOP, "stone")
    for xa in (-0.505, 0.098):
        for ya in (-0.515, 0.285, 1.085):
            profile = [
                (0.045, 0),
                (0.045, 0.045),
                (0.034, 0.07),
                (0.031, 0.145),
                (0.045, 0.16),
                (0.045, 0.20),
                (0.029, 0.23),
                (0.025, 0.34),
                (0.036, 0.39),
                (0.031, 0.44),
                (0.025, 0.53),
                (0.042, 0.56),
                (0.041, 0.60),
                (0.028, 0.65),
                (0.028, 0.78),
                (0.040, 0.80),
                (0.040, 0.88),
            ]
            lathe(m, xa, ya, profile, "wood", 8)
    for za, zb in [(0.14, 0.18), (0.52, 0.56)]:
        box(m, -0.53, 0.105, -0.54, 1.095, za, zb, "wood")
        for xa, xb in [(-0.529, -0.485), (0.060, 0.104)]:
            box(m, xa, xb, -0.539, 1.094, za - 0.045, za + 0.005, "wood")
    for xa, xb in [(-0.54, -0.49), (0.055, 0.105)]:
        box(m, xa, xb, -0.54, 1.095, 0.79, 0.878, "wood")
    for ya, yb in [(-0.55, -0.50), (1.05, 1.10)]:
        box(m, -0.529, 0.104, ya, yb, 0.79, 0.878, "wood")
    for shelf, height in [(0.18, 0.21), (0.56, 0.15)]:
        for j in range(4):
            ya = -0.49 + j * 0.39
            yb = ya + 0.33
            front = 0.035
            box(m, -0.45, front, ya, yb, shelf - 0.001, shelf + height, "case")
            box(
                m,
                -0.451,
                front + 0.002,
                ya - 0.001,
                yb + 0.001,
                shelf + height - 0.008,
                shelf + height + 0.002,
                "case",
            )
            # Original metal lid edge and small mounted latch/handle are finite fixtures.
            box(
                m,
                front - 0.001,
                front + 0.004,
                ya,
                yb,
                shelf + height - 0.009,
                shelf + height - 0.002,
                "metal",
            )
            yc = (ya + yb) / 2
            zc = shelf + height * 0.53
            box(
                m,
                front - 0.001,
                front + 0.006,
                yc - 0.026,
                yc + 0.026,
                zc - 0.015,
                zc + 0.017,
                "metal",
            )
            handle(m, front + 0.006, yc, zc)
    left_start = len(m.faces)
    # Pale ribbed block and the row of books seen immediately behind it.
    box(m, -0.54, -0.02, 0.675, 1.05, 0.899, 1.42, "beige")
    for j in range(7):
        z = 0.95 + j * 0.063
        box(m, -0.022, -0.014, 0.687, 1.039, z, z + 0.010, "groove")
    for j in range(5):
        ya = 0.345 + j * 0.054
        yb = ya + 0.045
        top = 1.25 + (j % 3) * 0.012
        box(m, -0.50, -0.18, ya, yb, 0.899, 0.906, "book")
        box(m, -0.495, -0.182, ya + 0.003, yb - 0.003, 0.905, top - 0.005, "pages")
        box(m, -0.50, -0.18, ya, yb, top - 0.006, top, "book")
        box(m, -0.184, -0.176, ya + 0.0005, yb - 0.0005, 0.901, top - 0.001, "book")
    # Turned bronze hourglass pedestal, frame, two-bulb glass envelope and observed lower sand.
    hx, hy = -0.025, 0.375
    lathe(
        m,
        hx,
        hy,
        [
            (0.20, 0.899),
            (0.22, 0.915),
            (0.22, 0.932),
            (0.185, 0.944),
            (0.17, 0.97),
            (0.17, 1.015),
            (0.20, 1.035),
            (0.20, 1.055),
            (0.17, 1.075),
            (0.185, 1.095),
        ],
        "bronze",
        12,
    )
    lathe(
        m,
        hx,
        hy,
        [
            (0.185, 1.60),
            (0.215, 1.62),
            (0.228, 1.645),
            (0.225, 1.665),
            (0.18, 1.69),
            (0.06, 1.705),
        ],
        "bronze",
        12,
    )
    lathe(
        m,
        hx,
        hy,
        [(0.035, 1.70), (0.035, 1.735), (0.025, 1.75), (0.025, 1.79), (0.012, 1.84)],
        "bronze",
        10,
    )
    for a in [0, math.pi / 2, math.pi, 3 * math.pi / 2]:
        xx, yy = hx + 0.145 * math.cos(a), hy + 0.145 * math.sin(a)
        lathe(
            m,
            xx,
            yy,
            [
                (0.014, 1.075),
                (0.014, 1.125),
                (0.009, 1.145),
                (0.009, 1.55),
                (0.014, 1.57),
                (0.014, 1.625),
            ],
            "brass",
            8,
        )
    outer = [
        (0.087, 1.085),
        (0.108, 1.115),
        (0.111, 1.18),
        (0.085, 1.27),
        (0.028, 1.34),
        (0.021, 1.36),
        (0.035, 1.39),
        (0.09, 1.46),
        (0.112, 1.54),
        (0.087, 1.62),
    ]
    inner = [(r - 0.004, z) for r, z in outer][::-1]
    lathe(m, hx, hy, outer + inner, "glass", 12, True)
    lathe(
        m,
        hx,
        hy,
        [
            (0.115, 1.083),
            (0.123, 1.10),
            (0.123, 1.13),
            (0.108, 1.145),
            (0.086, 1.145),
            (0.086, 1.083),
        ],
        "goldring",
        12,
        True,
    )
    lathe(
        m,
        hx,
        hy,
        [(0.083, 1.087), (0.087, 1.115), (0.065, 1.16), (0.025, 1.215), (0.005, 1.23)],
        "sand",
        12,
    )
    left_end = len(m.faces)
    # Four-column gold trophy with closed lid, red band, small ornaments and open cup handles.
    tx, ty = -0.02, 0
    box(m, tx - 0.11, tx + 0.11, ty - 0.11, ty + 0.11, 0.899, 0.935, "wood")
    box(m, tx - 0.10, tx + 0.10, ty - 0.10, ty + 0.10, 0.932, 0.95, "wood")
    box(m, tx + 0.100, tx + 0.113, ty - 0.055, ty + 0.055, 0.909, 0.931, "red")
    box(m, tx - 0.095, tx + 0.095, ty - 0.095, ty + 0.095, 1.19, 1.22, "wood")
    for dx in [-0.075, 0.075]:
        for dy in [-0.075, 0.075]:
            lathe(
                m,
                tx + dx,
                ty + dy,
                [(0.013, 0.943), (0.014, 0.96), (0.011, 1.18), (0.015, 1.20)],
                "brass",
                8,
            )
            lathe(
                m,
                tx + dx,
                ty + dy,
                [(0.013, 1.215), (0.019, 1.235), (0.017, 1.265), (0.008, 1.29)],
                "white",
                8,
            )
    lathe(
        m,
        tx,
        ty,
        [(0.03, 1.215), (0.034, 1.25), (0.022, 1.29), (0.022, 1.36), (0.035, 1.39)],
        "goldcup",
        10,
    )
    lathe(m, tx, ty, [(0.033, 1.36), (0.040, 1.385), (0.040, 1.41)], "red", 12)
    lathe(
        m,
        tx,
        ty,
        [(0.035, 1.405), (0.056, 1.445), (0.077, 1.49), (0.080, 1.535), (0.075, 1.55)],
        "goldcup",
        12,
    )
    lathe(
        m,
        tx,
        ty,
        [
            (0.081, 1.545),
            (0.085, 1.56),
            (0.060, 1.585),
            (0.035, 1.60),
            (0.015, 1.62),
            (0.015, 1.655),
        ],
        "goldcup",
        12,
    )
    for sign in [-1, 1]:
        q = Mesh()
        q.torus(0, 0, 0, 0.036, 0.006, "goldcup", 12, 4)
        for ps, k, uv in q.faces:
            m.face(
                [(tx + sign * 0.079 + a, ty + c, 1.51 + b) for a, b, c in ps[::-1]],
                k,
                uv[::-1],
            )
    # Silver fluted lidded cup on the small reddish round base and observed pale plaque.
    sx, sy = 0, -0.25
    lathe(
        m,
        sx,
        sy,
        [(0.09, 0.899), (0.10, 0.915), (0.10, 0.955), (0.085, 0.97)],
        "bronze",
        10,
    )
    box(m, sx + 0.090, sx + 0.101, sy - 0.034, sy + 0.034, 0.918, 0.946, "white")
    lathe(
        m,
        sx,
        sy,
        [(0.045, 0.963), (0.027, 0.99), (0.016, 1.02), (0.020, 1.055)],
        "silver",
        12,
    )
    lathe(
        m,
        sx,
        sy,
        [(0.025, 1.05), (0.049, 1.08), (0.061, 1.16), (0.075, 1.235), (0.079, 1.25)],
        "silver",
        12,
    )
    lathe(
        m,
        sx,
        sy,
        [
            (0.082, 1.245),
            (0.094, 1.26),
            (0.070, 1.285),
            (0.035, 1.30),
            (0.015, 1.32),
            (0.012, 1.34),
        ],
        "silver",
        12,
    )
    for i, (ps, key, uv) in enumerate(m.faces):
        if key == "silver":
            m.faces[i] = (
                [(sx + (x - sx) * 0.85, sy + (y - sy) * 0.85, z) for x, y, z in ps],
                key,
                uv,
            )
    out = Mesh()
    out.face_owners = []
    for index, (ps, key, uv) in enumerate(m.faces):
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
            out.face_owners.append(
                None if index < left_start else 1 if index < left_end else 0
            )
    # Hard lips/caps stay creased while curved sides receive shared outward normals.
    selected = {
        "bronze",
        "brass",
        "goldcup",
        "silver",
        "glass",
        "glass_inner",
        "goldring",
        "sand",
    }
    adj = {}
    vectors = {}
    for i, (ps, key, uv) in enumerate(out.faces):
        if key not in selected:
            continue
        n = normal(ps)
        vectors[i] = n
        for p in ps:
            adj.setdefault((key, p), []).append(n)
    for i, n in vectors.items():
        ps, key, uv = out.faces[i]
        ns = []
        for p in ps:
            group = [q for q in adj[key, p] if dot(q, n) > 0.5]
            total = [sum(q[k] for q in group) for k in range(3)]
            length = math.sqrt(dot(total, total))
            ns.append(tuple(v / length for v in total))
        out.face_normals[i] = ns
    return out


def source_sheet(art):
    im = Image.new("RGBA", (320, 330))
    for i, n in enumerate(NAMES):
        v, src = art[n]
        im.alpha_composite(src, (96 - 64 * i + v[4], 32 * i + v[5]))
    return im


def materials(images, art, m):
    if P + "wood" in images:
        return
    src = source_sheet(art)
    labels = [""] * (320 * 330)
    depth = [-1e9] * len(labels)
    shades = [1.0] * len(labels)
    for fi, (ps, key, uv) in enumerate(m.faces):
        if key in ["glass", "glass_inner"]:
            continue
        n = normal(ps)
        if dot(n, CAM) <= 0:
            continue
        pts = [(project(p)[0] + 96, project(p)[1], dot(p, CAM)) for p in ps]
        a, b, c = pts
        ax, ay, az = a
        bx, by, bz = b
        cx, cy, cz = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        ns = m.face_normals.get(fi, [n] * 3)
        light = [0.65 + 0.35 * max(0, dot(q, (0.3, 0.4, 0.8660254))) for q in ns]
        for y in range(
            max(0, int(min(ay, by, cy))), min(330, int(max(ay, by, cy)) + 1)
        ):
            for x in range(
                max(0, int(min(ax, bx, cx))), min(320, int(max(ax, bx, cx)) + 1)
            ):
                u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                w = 1 - u - v
                if min(u, v, w) < 0:
                    continue
                z = u * az + v * bz + w * cz
                ix = y * 320 + x
                if z > depth[ix]:
                    depth[ix] = z
                    labels[ix] = key
                    shades[ix] = sum(a * b for a, b in zip((u, v, w), light))
    for key, base in COLORS.items():
        if key in ["glass", "glass_inner"]:
            pale = [
                src.getpixel((x, y))
                for y in range(117, 141)
                for x in range(129, 138)
                if src.getpixel((x, y))[3] > 220
                and min(src.getpixel((x, y))[:3]) > 100
                and max(src.getpixel((x, y))[:3]) - min(src.getpixel((x, y))[:3]) < 35
            ]
            if pale:
                pale.sort(key=lambda c: sum(c[:3]))
                light = pale[len(pale) * 3 // 4 :]
                base = tuple(
                    round(sum(c[j] for c in light) / len(light)) for j in range(3)
                )
            images[P + key] = Image.new(
                "RGBA", (4, 4), base + (140 if key == "glass" else 70,)
            )
            images[P + key + "_plain"] = images[P + key]
            continue
        field = Image.new("RGBA", (320, 330), base + (255,))
        seeds = {}
        for ix, label in enumerate(labels):
            if label != key:
                continue
            x, y = ix % 320, ix // 320
            c = src.getpixel((x, y))
            if c[3] < 220:
                continue
            if key == "stone" and (min(c[:3]) < 230 or max(c[:3]) - min(c[:3]) > 16):
                continue
            if key in ["beige", "pages"] and max(c[:3]) - min(c[:3]) > 85:
                continue
            if key == "beige" and not (c[0] >= c[1] >= c[2] and c[0] - c[2] > 15):
                continue
            if key == "case" and (max(c[:3]) > 90 or max(c[:3]) - min(c[:3]) > 20):
                continue
            if key == "wood" and not (c[0] - c[1] > 10 and c[1] - c[2] > 7):
                continue
            if key == "bronze" and not (c[0] - c[1] > 10 and c[1] - c[2] > 10):
                continue
            if key == "goldring" and not (c[0] > c[1] * 1.2 and c[1] > c[2] * 1.8):
                continue
            if key == "sand" and not (c[0] > c[1] * 1.1 and c[1] > c[2] * 1.2):
                continue
            if key == "red" and c[0] - c[1] < 65:
                continue
            if key == "groove" and (
                max(c[:3]) - min(c[:3]) > 20 or min(c[:3]) < 120 or max(c[:3]) > 215
            ):
                continue
            if key == "metal" and max(c[:3]) - min(c[:3]) > 45:
                continue
            seeds[x, y] = tuple(min(255, round(v / shades[ix])) for v in c[:3]) + (255,)
        original = list(seeds.items())
        queue = deque(seeds)
        while queue:
            x, y = queue.popleft()
            for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (
                    0 <= a < 320
                    and 0 <= b < 330
                    and labels[b * 320 + a] == key
                    and (a, b) not in seeds
                ):
                    seeds[a, b] = seeds[x, y]
                    queue.append((a, b))
        for xy, c in seeds.items():
            field.putpixel(xy, c)
        points = [p for ps, k, uv in m.faces if k == key for p in ps]
        if points:
            us = [project(p)[0] + 96 for p in points]
            vs = [project(p)[1] for p in points]
            rect = (
                max(0, math.floor(min(us)) - 1),
                max(0, math.floor(min(vs)) - 1),
                min(320, math.ceil(max(us)) + 2),
                min(330, math.ceil(max(vs)) + 2),
            )
            field = field.crop(rect)
        else:
            rect = (0, 0, 320, 330)
        field.info["rect"] = rect
        images[P + key] = field
        hidden = Image.new("RGBA", (8, 32), base + (255,))
        if original:
            cs = [c for p, c in original]
            mid = tuple(sorted(c[k] for c in cs)[len(cs) // 2] for k in range(3))
            for y in range(32):
                for x in range(8):
                    c = cs[(y * 11 + x * 3) % len(cs)]
                    hidden.putpixel(
                        (x, y),
                        tuple(
                            max(0, min(255, max(mid[k] - 20, min(mid[k] + 20, c[k]))))
                            for k in range(3)
                        )
                        + (255,),
                    )
        images[P + key + "_plain"] = hidden


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both original display-rack cells are required")
    m = geometry()
    materials(images, source_art, m)
    textured = Mesh()
    for i, (ps, key, uv) in enumerate(m.faces):
        material = P + key
        if key not in ["glass", "glass_inner"] and dot(normal(ps), CAM) > 0:
            x0, y0, x1, y1 = images[material].info["rect"]
            uv = [
                (
                    max(0, min(1, (project(p)[0] + 96 - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0) / (y1 - y0 - 1))),
                )
                for p in ps
            ]
        elif key not in ["glass", "glass_inner"]:
            material += "_plain"
        textured.face(ps, material, uv, m.face_normals.get(i))
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    out = Mesh()
    for i, (ps, key, uv) in enumerate(textured.faces):
        owner = m.face_owners[i]
        if owner is not None:
            if gy != owner:
                continue
            verts = list(zip(ps, uv))
        else:
            cut = 0.2734375
            if gy == 1 and all(abs(p[1] - cut) < 1e-9 for p in ps):
                continue
            verts = (
                clean_polygon(clip_polygon(list(zip(ps, uv)), 0, 1, cut))
                if gy == 0
                else clean_polygon(clip_polygon(list(zip(ps, uv)), 0, -1, -cut))
            )
        if len(verts) < 3:
            continue
        normals = (
            textured.face_normals.get(i)
            if len(verts) == len(ps)
            and all(math.dist(p, q) < 1e-6 for (p, u), q in zip(verts, ps))
            else None
        )
        out.face(
            [(p[0] - gx, p[1] - gy, p[2]) for p, u in verts],
            key,
            [u for p, u in verts],
            normals,
        )
    return (
        out,
        "Turned dark wood two-shelf display table with pale top, eight black storage cases and finite hardware, ribbed beige block, five books, bronze framed sand hourglass with finite glass envelope, four-column lidded gold trophy and silver lidded trophy; whole built once then exclusively partitioned.",
    )
