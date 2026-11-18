"""Four-facing tufted leather swivel boss chair with curved wood frames and five casters."""

from collections import deque
import math
from PIL import Image
from model_geometry import Mesh

P = "directors_boss_chair1_"
NAMES = tuple(f"shisan_rpd4_{i}" for i in range(8, 12))
K = 78.383666
CAM = (0.612372436, 0.612372436, 0.5)
ANGLES = {"S": 0, "E": 270, "N": 180, "W": 90}
OFFSETS = {f: (0, 0) for f in "SENW"}
COLORS = {
    "wood": (105, 49, 20),
    "tuft": (43, 43, 29),
    "rear": (32, 33, 23),
    "side": (35, 36, 25),
    "seat": (43, 43, 30),
    "roll": (45, 45, 32),
    "metal": (45, 47, 43),
    "rubber": (29, 31, 29),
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
    r = math.sqrt(dot(n, n))
    return tuple(v / r for v in n)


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
        u = axes[0]
        v = axes[1]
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


def lathe(m, x, y, profile, key, n=10):
    rows = [
        [
            (x + r * math.cos(i * math.tau / n), y + r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in profile
    ]
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            h = (i + 1) % n
            m.face(
                [a[i], a[h], b[h], b[i]],
                key,
                [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)],
            )


def tube(m, path, r, key, n=6):
    rows = []
    for i, point in enumerate(path):
        a = path[max(0, i - 1)]
        b = path[min(len(path) - 1, i + 1)]
        axis = [b[k] - a[k] for k in range(3)]
        mag = math.sqrt(dot(axis, axis))
        axis = [v / mag for v in axis]
        fixed = min(
            range(3), key=lambda k: max(p[k] for p in path) - min(p[k] for p in path)
        )
        ref = tuple(1 if k == fixed else 0 for k in range(3))
        u = [
            axis[(k + 1) % 3] * ref[(k + 2) % 3] - axis[(k + 2) % 3] * ref[(k + 1) % 3]
            for k in range(3)
        ]
        mag = math.sqrt(dot(u, u))
        u = [v / mag for v in u]
        v = [
            axis[(k + 1) % 3] * u[(k + 2) % 3] - axis[(k + 2) % 3] * u[(k + 1) % 3]
            for k in range(3)
        ]
        rows.append(
            [
                tuple(
                    point[k]
                    + r
                    * (
                        u[k] * math.cos(j * math.tau / n)
                        + v[k] * math.sin(j * math.tau / n)
                    )
                    for k in range(3)
                )
                for j in range(n)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for j in range(n):
            h = (j + 1) % n
            m.face([a[j], a[h], b[h], b[j]], key)


def rounded_outline(x0, x1, y0, y1, r, n=3):
    points = []
    for cx, cy, start in [
        (x1 - r, y1 - r, 0),
        (x0 + r, y1 - r, math.pi / 2),
        (x0 + r, y0 + r, math.pi),
        (x1 - r, y0 + r, math.pi * 1.5),
    ]:
        for j in range(n + 1):
            t = start + j * math.pi / (2 * n)
            points.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return points


def pad(m, x0, x1, y0, y1, z0, z1, key, r=0.035, slope=0):
    outline = rounded_outline(x0, x1, y0, y1, min(r, (x1 - x0) / 3, (y1 - y0) / 3))
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    rows = []
    if key == "roll" and x1 - x0 < 0.10:
        for h, scale in [(0, 0.94), (0.2, 1), (0.5, 0.95), (0.85, 0.65), (1, 0.15)]:
            ends = (1 - scale) * min(r, (x1 - x0) / 3)
            ring = rounded_outline(
                cx + (x0 - cx) * scale,
                cx + (x1 - cx) * scale,
                y0 + ends,
                y1 - ends,
                min(r * scale, (x1 - x0) * scale / 3),
            )
            rows.append(
                [(x, y, z0 + h * (z1 - z0) + slope * (y - y0)) for x, y in ring]
            )
    else:
        for z, scale in [(z0, 0.94), (z0 + 0.012, 1), (z1 - 0.012, 1), (z1, 0.96)]:
            rows.append(
                [
                    (cx + (x - cx) * scale, cy + (y - cy) * scale, z + slope * (y - y0))
                    for x, y in outline
                ]
            )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j], b[i]], key)


def yz_prism(m, x0, x1, profile, key):
    a = [(x0, y, z) for y, z in profile]
    b = [(x1, y, z) for y, z in profile]
    m.face(a[::-1], key)
    m.face(b, key)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        m.face([a[i], a[j], b[j], b[i]], key)


def roll(m, x0, x1, y, z, ry, rz, key, n=20):
    rows = [
        [
            (
                x,
                y + ry * math.cos(j * math.tau / n),
                z + rz * math.sin(j * math.tau / n),
            )
            for j in range(n)
        ]
        for x in (x0, x1)
    ]
    m.face(rows[0][::-1], key)
    m.face(rows[1], key)
    for i in range(n):
        j = (i + 1) % n
        m.face([rows[0][i], rows[0][j], rows[1][j], rows[1][i]], key)


def scroll(m, x, y, z):
    rows = [
        [
            (
                x + dx,
                y + 0.038 * scale * math.cos(i * math.tau / 12),
                z + 0.036 * scale * math.sin(i * math.tau / 12),
            )
            for i in range(12)
        ]
        for dx, scale in [
            (-0.045, 0.65),
            (-0.035, 0.90),
            (-0.020, 1),
            (0.020, 1),
            (0.035, 0.90),
            (0.045, 0.65),
        ]
    ]
    m.face(rows[0][::-1], "wood")
    m.face(rows[-1], "wood")
    for a, b in zip(rows, rows[1:]):
        for i in range(12):
            j = (i + 1) % 12
            m.face([a[i], a[j], b[j], b[i]], "wood")


def backrest(m):
    nx, nz = 14, 18
    front = []
    back = []
    for j in range(nz + 1):
        v = j / nz
        z = 0.46 + 0.58 * v
        half = 0.25 + 0.02 * v
        y = -0.075 - 0.255 * v
        fr = []
        br = []
        for i in range(nx + 1):
            u = i / nx
            x = (u - 0.5) * 2 * half
            bulge = 0.016 * math.sin(math.pi * u) * math.sin(math.pi * v)
            indent = sum(
                0.009 * math.exp(-(((u - a) / 0.055) ** 2) - ((v - b) / 0.045) ** 2)
                for a in (0.22, 0.50, 0.78)
                for b in (0.16, 0.39, 0.62, 0.84)
            )
            fr.append((x, y + bulge - indent, z))
            br.append((x, y - 0.10, z))
        front.append(fr)
        back.append(br)
    for j in range(nz):
        for i in range(nx):
            m.face(
                [front[j][i], front[j + 1][i], front[j + 1][i + 1], front[j][i + 1]],
                "tuft",
            )
            m.face(
                [back[j][i + 1], back[j + 1][i + 1], back[j + 1][i], back[j][i]], "rear"
            )
    for j in range(nz):
        m.face([front[j][0], back[j][0], back[j + 1][0], front[j + 1][0]], "rear")
        m.face([front[j + 1][-1], back[j + 1][-1], back[j][-1], front[j][-1]], "rear")
    for i in range(nx):
        m.face([front[0][i + 1], back[0][i + 1], back[0][i], front[0][i]], "rear")
        m.face([front[-1][i], back[-1][i], back[-1][i + 1], front[-1][i + 1]], "rear")


def spoke(m, angle):
    c, s = math.cos(angle), math.sin(angle)
    rows = []
    for radius, w, h, z in [
        (0.025, 0.080, 0.060, 0.105),
        (0.143, 0.074, 0.050, 0.100),
        (0.267, 0.058, 0.044, 0.083),
        (0.300, 0.050, 0.034, 0.078),
    ]:
        rows.append(
            [
                (
                    c * radius - s * w * 0.5 * math.cos(j * math.tau / 8),
                    s * radius + c * w * 0.5 * math.cos(j * math.tau / 8),
                    z + h * 0.5 * math.sin(j * math.tau / 8),
                )
                for j in range(8)
            ]
        )
    m.face(rows[0][::-1], "wood")
    m.face(rows[-1], "wood")
    for a, b in zip(rows, rows[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m.face([a[i], a[j], b[j], b[i]], "wood")
    cx, cy = 0.300 * c, 0.300 * s
    axis = (-s, c, 0)
    R = 0.027
    z = R * math.cos(math.pi / 12)
    rows = []
    for d in (-0.019, 0.019):
        rows.append(
            [
                (
                    cx
                    + axis[0] * d
                    + c * R * math.sin(math.pi / 12 + j * math.tau / 12),
                    cy
                    + axis[1] * d
                    + s * R * math.sin(math.pi / 12 + j * math.tau / 12),
                    z + R * math.cos(math.pi / 12 + j * math.tau / 12),
                )
                for j in range(12)
            ]
        )
    m.face(rows[0][::-1], "rubber")
    m.face(rows[1], "rubber")
    for i in range(12):
        j = (i + 1) % 12
        m.face([rows[0][i], rows[0][j], rows[1][j], rows[1][i]], "rubber")
    lathe(m, cx, cy, [(0.012, 0.035), (0.013, 0.084)], "metal", 8)
    for side in (-1, 1):
        m.segment(
            (cx + axis[0] * 0.017 * side, cy + axis[1] * 0.017 * side, z),
            (cx + axis[0] * 0.021 * side, cy + axis[1] * 0.021 * side, z),
            0.011,
            "metal",
            10,
        )


def geometry():
    m = Mesh()
    for i in range(5):
        spoke(m, i * math.tau / 5)
    lathe(
        m,
        0,
        0,
        [(0.069, 0.076), (0.080, 0.100), (0.073, 0.143), (0.050, 0.160)],
        "wood",
        12,
    )
    lathe(
        m,
        0,
        0,
        [(0.036, 0.125), (0.036, 0.290), (0.050, 0.325), (0.050, 0.351)],
        "metal",
        12,
    )
    box(m, -0.12, 0.12, -0.12, 0.12, 0.315, 0.365, "metal")
    pad(m, -0.278, 0.278, -0.265, 0.245, 0.350, 0.435, "side", 0.04)
    for side in (-1, 1):
        x = side * 0.250
        yz_prism(
            m,
            min(side * 0.245, side * 0.282),
            max(side * 0.245, side * 0.282),
            [(-0.24, 0.37), (0.22, 0.37), (0.165, 0.625), (-0.23, 0.610)],
            "side",
        )
        tube(
            m,
            [
                (x, 0.22, 0.350),
                (x, 0.215, 0.43),
                (x, 0.20, 0.50),
                (x, 0.155, 0.57),
                (x, 0.145, 0.625),
                (x, 0.16, 0.65),
            ],
            0.031,
            "wood",
            8,
        )
        pad(
            m,
            x - 0.043,
            x + 0.043,
            -0.23,
            0.14,
            0.600,
            0.652,
            "wood",
            0.027,
            0.03 / 0.39,
        )
        pad(
            m,
            x - 0.035,
            x + 0.035,
            -0.22,
            0.12,
            0.649,
            0.680,
            "roll",
            0.024,
            0.03 / 0.36,
        )
        scroll(m, x, 0.16, 0.650)
        tube(
            m,
            [
                (side * 0.265, -0.16, 0.43),
                (side * 0.265, -0.20, 0.62),
                (side * 0.265, -0.26, 0.84),
                (side * 0.265, -0.31, 0.98),
                (side * 0.265, -0.32, 1.035),
                (side * 0.265, -0.35, 1.060),
                (side * 0.265, -0.39, 1.060),
                (side * 0.265, -0.40, 1.020),
                (side * 0.265, -0.39, 0.990),
            ],
            0.022,
            "wood",
            8,
        )
    # Concealed wood base is connected to both side scrolls and the upholstered shell.
    box(m, -0.260, 0.260, 0.218, 0.255, 0.330, 0.405, "wood")
    for xa, xb in [(-0.285, -0.245), (0.245, 0.285)]:
        box(m, xa, xb, -0.25, 0.235, 0.333, 0.382, "wood")
    pad(m, -0.26, 0.26, -0.27, -0.20, 0.370, 0.670, "rear", 0.025)
    pad(m, -0.245, 0.245, -0.18, 0.24, 0.420, 0.500, "seat", 0.045)
    backrest(m)
    roll(m, -0.270, 0.270, -0.375, 1.029, 0.075, 0.065, "roll", 24)
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    neighbors = {}
    for ps, key, uv in out.faces:
        n = normal(ps)
        for p in ps:
            neighbors.setdefault((key, tuple(round(v, 8) for v in p)), []).append(n)
    for i, (ps, key, uv) in enumerate(out.faces):
        ns = []
        n = normal(ps)
        for p in ps:
            nearby = [
                q
                for q in neighbors[key, tuple(round(v, 8) for v in p)]
                if dot(q, n) > 0.70
            ]
            v = [sum(q[k] for q in nearby) for k in range(3)]
            r = math.sqrt(dot(v, v))
            ns.append(tuple(x / r for x in v))
        out.face_normals[i] = ns
    return out


def oriented(m, f):
    dx, dy = OFFSETS[f]
    return m.transformed(ANGLES[f], dx=dx, dy=dy)


def materials(images, art):
    if P + "S_wood" in images:
        return
    base = geometry()
    W, H = 128, 256
    for name, f in zip(NAMES, "SENW"):
        values, packed = art[name]
        src = Image.new("RGBA", (W, H))
        src.alpha_composite(packed, (values[4], values[5]))
        m = oriented(base, f)
        labels = [""] * (W * H)
        depth = [-1e9] * len(labels)
        shades = [1.0] * len(labels)
        for fi, (ps, key, uv) in enumerate(m.faces):
            n = normal(ps)
            if dot(n, CAM) <= 0:
                continue
            pts = [project(p) + (dot(p, CAM),) for p in ps]
            a, b, c = pts
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-12:
                continue
            ns = m.face_normals.get(fi, [n] * 3)
            light = [0.65 + 0.35 * max(0, dot(n, (0.3, 0.4, 0.8660254))) for n in ns]
            for y in range(
                max(0, int(min(ay, by, cy))), min(H, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(W, int(max(ax, bx, cx)) + 1)
                ):
                    u = ((by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)) / den
                    v = ((cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)) / den
                    w = 1 - u - v
                    if min(u, v, w) < 0:
                        continue
                    z = u * az + v * bz + w * cz
                    ix = y * W + x
                    if z > depth[ix]:
                        depth[ix] = z
                        labels[ix] = key
                        shades[ix] = sum(a * b for a, b in zip((u, v, w), light))
        for key, basecolor in COLORS.items():
            field = Image.new("RGBA", (W, H), basecolor + (255,))
            seeds = {}
            for ix, label in enumerate(labels):
                if label != key:
                    continue
                x, y = ix % W, ix // W
                c = src.getpixel((x, y))
                if c[3] < 24:
                    continue
                if key == "wood":
                    pale = False
                    rust = c[0] > c[1] * 1.25 and c[1] > c[2] * 1.15 and max(c[:3]) > 30
                    if not (pale or rust):
                        continue
                if key in ["tuft", "rear", "side", "seat", "roll"] and (
                    c[3] < 120
                    or max(c[:3]) > 100
                    or c[0] > c[1] * 1.25
                    or max(c[:3]) - min(c[:3]) > 65
                ):
                    continue
                if key in ["metal", "rubber"] and (
                    max(c[:3]) > 110 or max(c[:3]) - min(c[:3]) > 35
                ):
                    continue
                if key in ["tuft", "rear", "side", "seat", "roll"]:
                    neighbors = [
                        (a, b)
                        for a in range(max(0, x - 1), min(W, x + 2))
                        for b in range(max(0, y - 1), min(H, y + 2))
                    ]
                    if any(
                        labels[b * W + a] != key
                        or src.getpixel((a, b))[3] < 180
                        or max(src.getpixel((a, b))[:3]) > 130
                        for a, b in neighbors
                    ):
                        continue
                seeds[x, y] = tuple(min(255, round(v / shades[ix])) for v in c[:3]) + (
                    255,
                )
            if key in ["rear", "wood"] and seeds:
                mid = tuple(
                    sorted(c[k] for c in seeds.values())[len(seeds) // 2]
                    for k in range(3)
                )
                limit = 12 if key == "rear" else 40
                seeds = {
                    xy: tuple(
                        max(mid[k] - limit, min(mid[k] + limit, c[k])) for k in range(3)
                    )
                    + (255,)
                    for xy, c in seeds.items()
                }
            original = list(seeds.items())
            if original:
                cs = [c for xy, c in original]
                mid = tuple(sorted(c[k] for c in cs)[len(cs) // 2] for k in range(3))
                field = Image.new("RGBA", (W, H), mid + (255,))
            queue = deque(seeds)
            while queue:
                x, y = queue.popleft()
                for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if (
                        0 <= a < W
                        and 0 <= b < H
                        and labels[b * W + a] == key
                        and (a, b) not in seeds
                    ):
                        seeds[a, b] = seeds[x, y]
                        queue.append((a, b))
            for xy, c in seeds.items():
                field.putpixel(xy, c)
            points = [p for ps, k, uv in m.faces if k == key for p in ps]
            xs = [project(p)[0] for p in points]
            ys = [project(p)[1] for p in points]
            rect = (
                max(0, math.floor(min(xs)) - 1),
                max(0, math.floor(min(ys)) - 1),
                min(W, math.ceil(max(xs)) + 2),
                min(H, math.ceil(max(ys)) + 2),
            )
            field = field.crop(rect)
            field.info["rect"] = rect
            images[P + f + "_" + key] = field


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("All four original boss-chair facings are required")
    materials(images, source_art)
    f = "SENW"[NAMES.index(name)]
    base = geometry()
    views = {v: oriented(base, v) for v in "SENW"}
    m = views[f]
    out = Mesh()
    for i, (ps, key, uv) in enumerate(m.faces):
        view = f
        if dot(normal(ps), CAM) <= 0:
            view = max(views, key=lambda v: dot(normal(views[v].faces[i][0]), CAM))
        sampleps = views[view].faces[i][0]
        material = P + view + "_" + key
        x0, y0, x1, y1 = images[material].info["rect"]
        uv = [
            (
                max(0, min(1, (project(p)[0] - x0 - 0.5) / max(1, x1 - x0 - 1))),
                max(0, min(1, (project(p)[1] - y0 - 0.5) / max(1, y1 - y0 - 1))),
            )
            for p in sampleps
        ]
        out.face(ps, material, uv, m.face_normals.get(i))
    return (
        out,
        "High-backed olive-black tufted boss swivel chair with finite curved wood frames, padded arms/seat, plain upholstered rear and closed side panels, five wood base spokes, actual caster forks/wheels/hubs and supported central pedestal; original four facings and metadata preserved.",
    )
