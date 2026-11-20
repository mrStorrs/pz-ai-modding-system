"""Observed four-facing folding chair with real inclined frame, padding and folding joints."""

from collections import deque
import math
from PIL import Image
from model_geometry import Mesh

P = "police_folding_chair_"
NAMES = tuple(f"shisan_rpd4_{i}" for i in range(96, 100))
K = 78.383666
CAM = (0.612372436, 0.612372436, 0.5)
ANGLES = {"S": 0, "E": 270, "N": 180, "W": 90}
CX = -0.02
FRONT = 0.26
LEAN = 0.603
OFFSETS = {
    "S": (0.01953125, -0.01953125),
    "E": (-0.01953125, -0.02734375),
    "N": (-0.03515625, 0.00390625),
    "W": (0.01171875, 0.01953125),
}
COLORS = {
    "metal": (156, 150, 129),
    "seat": (25, 26, 24),
    "back": (23, 24, 22),
    "rubber": (26, 27, 24),
    "pivot": (59, 60, 52),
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


def rounded_outline(x0, x1, y0, y1, r, n=4):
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


def padded_seat(m):
    outline = rounded_outline(CX - 0.225, CX + 0.225, -0.22, 0.22, 0.038)
    rows = []
    for z, scale in [(0.365, 0.94), (0.374, 1), (0.406, 1), (0.420, 0.96)]:
        rows.append(
            [(CX - 0.015 + (x - CX) * scale, 0.03 + y * scale, z) for x, y in outline]
        )
    m.face(rows[0][::-1], "seat")
    m.face(rows[-1], "seat")
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face([a[i], a[j], b[j], b[i]], "seat")


def backrest(m):
    outline = (
        [(CX - 0.25, 0.68), (CX + 0.25, 0.68), (CX + 0.274, 0.70)]
        + [
            (
                CX + 0.274 * math.cos(j * math.pi / 16),
                0.735 + 0.125 * math.sin(j * math.pi / 16),
            )
            for j in range(17)
        ]
        + [(CX - 0.274, 0.70)]
    )
    front = [(x, FRONT - LEAN * z + 0.013, z) for x, z in outline]
    back = [(x, y - 0.025, z) for x, y, z in front]
    m.face(front[::-1], "back")
    m.face(back, "back")
    for i in range(len(front)):
        j = (i + 1) % len(front)
        m.face([front[i], front[j], back[j], back[i]], "back")


def frame_y(z):
    return FRONT - LEAN * z


def rear_y(z):
    return -0.26 + (frame_y(0.54) + 0.26) * z / 0.54


def geometry():
    m = Mesh()
    path = (
        [(CX - 0.26, FRONT, 0.018), (CX - 0.28, frame_y(0.737), 0.737)]
        + [
            (
                CX + 0.28 * math.cos(math.pi - j * math.pi / 16),
                frame_y(0.737 + 0.14 * math.sin(math.pi - j * math.pi / 16)),
                0.737 + 0.14 * math.sin(math.pi - j * math.pi / 16),
            )
            for j in range(1, 17)
        ]
        + [(CX + 0.26, FRONT, 0.018)]
    )
    tube(m, path, 0.012, "metal", 8)
    for side in (-1, 1):
        x = CX + side * 0.26
        lathe(m, x, FRONT, [(0.018, 0), (0.018, 0.031)], "rubber", 8)
        footx = CX + side * 0.235
        lathe(m, footx, -0.26, [(0.017, 0), (0.017, 0.031)], "rubber", 8)
        m.segment(
            (footx, -0.26, 0.018),
            (CX + side * 0.255, frame_y(0.54), 0.54),
            0.011,
            "metal",
            8,
        )
        # The observed folding link joins the seat carrier to the real upper pivot.
        m.segment(
            (CX + side * 0.255, frame_y(0.54), 0.54),
            (CX + side * 0.225, 0.18, 0.37),
            0.010,
            "metal",
            6,
        )
        m.segment(
            (CX + side * 0.26, frame_y(0.40), 0.40),
            (CX + side * 0.20, frame_y(0.40), 0.368),
            0.012,
            "metal",
            8,
        )
        m.segment(
            (CX + side * 0.243, frame_y(0.54), 0.54),
            (CX + side * 0.278, frame_y(0.54), 0.54),
            0.021,
            "metal",
            10,
        )
        m.segment(
            (CX + side * 0.272, frame_y(0.54), 0.54),
            (CX + side * 0.282, frame_y(0.54), 0.54),
            0.008,
            "pivot",
            8,
        )
    for z, y, width in [
        (0.15, frame_y(0.15), 0.264),
        (0.13, rear_y(0.13), 0.235 + 0.02 * 0.13 / 0.54),
        (0.25, rear_y(0.25), 0.235 + 0.02 * 0.25 / 0.54),
    ]:
        m.segment((CX - width, y, z), (CX + width, y, z), 0.009, "metal", 8)
    # Under-seat rails are concealed supports with positive intersections into the padding.
    for y in (-0.16, 0.16):
        m.segment((CX - 0.193, y, 0.374), (CX + 0.193, y, 0.374), 0.011, "metal", 8)
    for x in (CX - 0.19, CX + 0.19):
        m.segment((x, -0.17, 0.374), (x, 0.17, 0.374), 0.011, "metal", 8)
    padded_seat(m)
    backrest(m)
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    # Curved tube normals stay smooth within a hemisphere; cap/edge creases remain sharp.
    neighbors = {}
    for i, (ps, key, uv) in enumerate(out.faces):
        if key != "metal":
            continue
        n = normal(ps)
        for p in ps:
            neighbors.setdefault(tuple(round(v, 8) for v in p), []).append(n)
    for i, (ps, key, uv) in enumerate(out.faces):
        if key != "metal":
            continue
        n = normal(ps)
        norms = []
        for p in ps:
            ns = [
                q for q in neighbors[tuple(round(v, 8) for v in p)] if dot(q, n) > 0.70
            ]
            s = [sum(q[k] for q in ns) for k in range(3)]
            r = math.sqrt(dot(s, s))
            norms.append(tuple(v / r for v in s))
        out.face_normals[i] = norms
    return out


def oriented(m, f):
    dx, dy = OFFSETS[f]
    return m.transformed(ANGLES[f], dx=dx, dy=dy)


def materials(images, art):
    if P + "S_metal" in images:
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
                    u = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    v = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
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
                if key == "metal":
                    pale = (
                        min(c[:3]) >= 65
                        and max(c[:3]) >= 90
                        and max(c[:3]) - min(c[:3]) <= 65
                    )
                    rust = (
                        c[0] > c[1] * 1.15
                        and c[1] > c[2] * 1.15
                        and max(c[:3]) > 70
                        and max(c[:3]) - min(c[:3]) < 110
                    )
                    if not (pale or rust):
                        continue
                if key in ["seat", "back", "rubber", "pivot"] and (
                    c[3] < 180 or max(c[:3]) > 65 or max(c[:3]) - min(c[:3]) > 35
                ):
                    continue
                if key in ["seat", "back"]:
                    neighbors = [
                        (a, b)
                        for a in range(max(0, x - 1), min(W, x + 2))
                        for b in range(max(0, y - 1), min(H, y + 2))
                    ]
                    if any(
                        labels[b * W + a] != key
                        or src.getpixel((a, b))[3] < 180
                        or max(src.getpixel((a, b))[:3]) > 90
                        for a, b in neighbors
                    ):
                        continue
                seeds[x, y] = tuple(min(255, round(v / shades[ix])) for v in c[:3]) + (
                    255,
                )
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
        raise ValueError("All four original chair facings are required")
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
                max(0, min(1, (project(p)[0] - x0) / max(1, x1 - x0 - 1))),
                max(0, min(1, (project(p)[1] - y0) / max(1, y1 - y0 - 1))),
            )
            for p in sampleps
        ]
        out.face(ps, material, uv, m.face_normals.get(i))
    return (
        out,
        "Open black padded folding chair with source-inclined pale tubular U frame, separate grounded rear legs/four plugs, finite seat carrier/folding links/pivot washers, three low crossbars, rounded padded seat and inclined curved backrest; four original facings retain original finish and metadata.",
    )
