"""Finite tied refuse bags, nested folded chairs and edge-on folding board/frame."""

from collections import deque
import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

P = "reception_room_sundries_"
NAMES = ("shisan_rpd4_100", "shisan_rpd4_101")
K = 78.383666
CAM = (0.612372436, 0.612372436, 0.5)
COLORS = {
    **{f"bag{i}": (41, 43, 39) for i in range(6)},
    "chair": (17, 18, 16),
    "chairmetal": (129, 124, 105),
    "silver": (120, 128, 125),
    "wood": (102, 52, 25),
    "rubber": (27, 28, 24),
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


def prism(m, outline, yfront, thick, key, lean=0):
    front = [(x, yfront + lean * z, z) for x, z in outline]
    back = [(x, yfront - thick + lean * z, z) for x, z in outline]
    m.face(front[::-1], key)
    m.face(back, key)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        m.face([front[i], front[j], back[j], back[i]], key)


def rounded(m, x, y, z0, z1, w, key, lean=-0.15 / 0.97):
    r = 0.065
    outline = [
        (x - w, z0 + r),
        (x - w + r, z0),
        (x + w - r, z0),
        (x + w, z0 + r),
        (x + w, z1 - r),
        (x + w - r, z1),
        (x - w + r, z1),
        (x - w, z1 - r),
    ]
    prism(m, outline, y, 0.024, key, lean)


def refuse(m, cx, cy, rx, ry, h, i):
    key = f"bag{i}"
    n = 14
    rows = []
    profile = [
        (0.85 if i in (2, 4) else 0.78 if i == 3 else 0.60, 0),
        (0.89, 0.08),
        (1, 0.27),
        (0.95, 0.49),
        (0.78, 0.74),
        (0.44, 0.92),
        (0.14, 1),
        (0.10, 1.06),
    ]
    for j, (r, z) in enumerate(profile):
        row = []
        for a in range(n):
            t = a * math.tau / n
            wave = (
                1
                + 0.09 * math.sin(a * 2.7 + j * 1.3 + i * 2)
                + 0.035 * math.cos(a * 4.1 - j)
            )
            row.append(
                (
                    cx + rx * r * wave * math.cos(t) + 0.035 * z * math.sin(i + 1),
                    cy + ry * r * wave * math.sin(t) + 0.023 * z * math.cos(i + 1),
                    h * z,
                )
            )
        rows.append(row)
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(n):
            q = (k + 1) % n
            m.face(
                [a[k], a[q], b[q], b[k]],
                key,
                [
                    (k / n, j / (len(rows) - 1)),
                    ((k + 1) / n, j / (len(rows) - 1)),
                    ((k + 1) / n, (j + 1) / (len(rows) - 1)),
                    (k / n, (j + 1) / (len(rows) - 1)),
                ],
            )
    nx = cx + 0.035 * math.sin(i + 1)
    ny = cy + 0.023 * math.cos(i + 1)
    m.ellipsoid(nx, ny, h * 1.045, 0.038, 0.031, 0.027, key, 8, 4)
    # Pinched tied plastic tails are thin finite lobes, connected through the knot.
    for j in (-1, 1):
        tube(
            m,
            [
                (nx, ny, h * 1.035),
                (nx + j * 0.035, ny - 0.012, h * 1.09),
                (nx + j * 0.065, ny + 0.005, h * 1.075),
            ],
            0.012,
            key,
            5,
        )


def chair(m, cx, cy):
    H = 0.97
    lean = -0.15 / H

    def y(z):
        return cy + lean * z

    path = (
        [(-0.25, 0.015)]
        + [
            (
                0.25 * math.cos(math.pi - j * math.pi / 12),
                0.78 + 0.195 * math.sin(math.pi - j * math.pi / 12),
            )
            for j in range(13)
        ]
        + [(0.25, 0.015)]
    )
    tube(m, [(cx + x, y(z), z) for x, z in path], 0.009, "chairmetal", 8)
    for x in (-0.25, 0.25):
        lathe(m, cx + x, cy, [(0.018, 0), (0.018, 0.028)], "rubber", 8)
        tube(
            m,
            [
                (cx + x * 0.78, cy - 0.055, 0.015),
                (cx + x * 0.78, y(0.54) - 0.027, 0.54),
                (cx + x * 0.94, y(0.63), 0.63),
            ],
            0.009,
            "chairmetal",
            6,
        )
        lathe(m, cx + x * 0.78, cy - 0.055, [(0.016, 0), (0.016, 0.027)], "rubber", 8)
        m.segment(
            (cx + x, y(0.54), 0.54),
            (cx + x * 0.78, y(0.54) - 0.027, 0.54),
            0.012,
            "chairmetal",
            6,
        )
    arch = (
        [(cx - 0.22, 0.64), (cx + 0.22, 0.64), (cx + 0.244, 0.665)]
        + [
            (
                cx + 0.244 * math.cos(j * math.pi / 12),
                0.78 + 0.176 * math.sin(j * math.pi / 12),
            )
            for j in range(13)
        ]
        + [(cx - 0.244, 0.665)]
    )
    prism(m, arch, cy + 0.020, 0.024, "chair", lean)
    rounded(m, cx, cy + 0.022, 0.22, 0.635, 0.246, "chair", lean)
    m.segment(
        (cx - 0.244, y(0.638) + 0.014, 0.638),
        (cx + 0.244, y(0.638) + 0.014, 0.638),
        0.008,
        "chairmetal",
        6,
    )
    # Folded leg crossbar remains a real open frame below the folded seat.
    m.segment(
        (cx - 0.195, cy - 0.055, 0.14),
        (cx + 0.195, cy - 0.055, 0.14),
        0.008,
        "chairmetal",
        6,
    )


def board(m):
    c = (1.499375, -0.235)
    s = math.sqrt(0.5)
    H = 1.64
    w = 0.42
    t = 0.027

    def point(u, v, z):
        return (
            c[0] + s * (u + v + 0.08 * z / H),
            c[1] + s * (u - v - 0.08 * z / H),
            z * 0.84,
        )

    # A vertical wooden edge with conservative hidden board width, not a printed person/object plane.
    base = Mesh()
    box(base, -w / 2, w / 2, -t / 2, t / 2, 0, H, "wood")
    for ps, key, uv in base.faces:
        m.face([point(u, v, z) for u, v, z in ps][::-1], key, uv[::-1])
    # Folded silver tubular frame and four real mounting links to the board.
    for offset, width, top in [(-0.062, 0.15, 1.48), (-0.090, 0.125, 1.43)]:
        for u in (-width, width):
            path = [
                point(u, offset, 0.018),
                point(u, offset, top - 0.08),
                point(u * 0.85, offset, top),
            ]
            tube(m, path, 0.013, "silver", 6)
            foot = point(u, offset, 0)
            lathe(m, foot[0], foot[1], [(0.018, 0), (0.018, 0.030)], "rubber", 8)
        for z in (0.10, 0.71, top - 0.08):
            m.segment(
                point(-width, offset, z), point(width, offset, z), 0.011, "silver", 6
            )
        for u in (-width, width):
            for z in (0.24, 1.27):
                m.segment(
                    point(u, offset - 0.006, z), point(u, 0.003, z), 0.014, "silver", 6
                )


def geometry():
    m = Mesh()
    for i, args in enumerate(
        [
            (0.30, 0.20, 0.25, 0.21, 0.55),
            (0.70, -0.02, 0.30, 0.23, 0.46),
            (0.9425, 0.2325, 0.29, 0.27, 0.49),
            (1.204375, -0.105625, 0.25, 0.23, 0.45),
            (0.849375, 0.304375, 0.25, 0.22, 0.35),
            (0.51, 0.01, 0.24, 0.21, 0.49),
        ]
    ):
        refuse(m, *args, i)
    start = len(m.faces)
    roles = [key for ps, key, uv in m.faces]
    for j in range(3):
        first = len(m.faces)
        chair(m, 1.095 + 0.005 * j, -0.180 - 0.030 * j)
        for fi in range(first, len(m.faces)):
            ps, key, uv = m.faces[fi]
            m.faces[fi] = ([(x, y, z * 0.93) for x, y, z in ps], key, uv)
        roles.extend([f"chair{j}"] * (len(m.faces) - first))
    first = len(m.faces)
    board(m)
    roles.extend(["board"] * (len(m.faces) - first))
    owners = [None] * start + [1] * (len(m.faces) - start)
    out = Mesh()
    out.face_owners = []
    out.face_roles = []
    for i, (ps, key, uv) in enumerate(m.faces):
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
            out.face_owners.append(owners[i])
            out.face_roles.append(roles[i])
    return out


def source_sheet(art):
    im = Image.new("RGBA", (360, 340))
    for i, n in enumerate(NAMES):
        v, src = art[n]
        im.alpha_composite(src, (60 + 64 * i + v[4], 32 * i + v[5]))
    return im


def materials(images, art, m):
    if P + "chair" in images:
        return
    W, H = 360, 340
    src = source_sheet(art)
    labels = [""] * (W * H)
    depth = [-1e9] * len(labels)
    shades = [1.0] * len(labels)
    for ps, key, uv in m.faces:
        n = normal(ps)
        if dot(n, CAM) <= 0:
            continue
        pts = [(project(p)[0] + 60, project(p)[1], dot(p, CAM)) for p in ps]
        a, b, c = pts
        ax, ay, az = a
        bx, by, bz = b
        cx, cy, cz = c
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-12:
            continue
        shade = 0.65 + 0.35 * max(0, dot(n, (0.3, 0.4, 0.8660254)))
        for y in range(max(0, int(min(ay, by, cy))), min(H, int(max(ay, by, cy)) + 1)):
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
                    shades[ix] = shade
    for key, base in COLORS.items():
        field = Image.new("RGBA", (W, H), base + (255,))
        seeds = {}
        for ix, label in enumerate(labels):
            if label != key:
                continue
            x, y = ix % W, ix // W
            c = src.getpixel((x, y))
            if c[3] < 180:
                continue
            if key.startswith("bag") and (
                max(c[:3]) > 100 or max(c[:3]) - min(c[:3]) > 32
            ):
                continue
            if key == "chair" and (max(c[:3]) > 80 or max(c[:3]) - min(c[:3]) > 25):
                continue
            if key == "chairmetal" and (min(c[:3]) < 85 or max(c[:3]) < 100):
                continue
            if key in ["silver", "chairmetal"] and (
                max(c[:3]) < 55 or max(c[:3]) - min(c[:3]) > 65
            ):
                continue
            if key == "wood" and not (c[0] > c[1] * 1.2 and c[1] > c[2] * 1.1):
                continue
            seeds[x, y] = tuple(min(255, round(v / shades[ix])) for v in c[:3]) + (255,)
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
        ps = [p for face, k, uv in m.faces if k == key for p in face]
        xs = [project(p)[0] + 60 for p in ps]
        ys = [project(p)[1] for p in ps]
        rect = (
            max(0, math.floor(min(xs)) - 1),
            max(0, math.floor(min(ys)) - 1),
            min(W, math.ceil(max(xs)) + 2),
            min(H, math.ceil(max(ys)) + 2),
        )
        field = field.crop(rect)
        field.info["rect"] = rect
        images[P + key] = field
        hidden = Image.new("RGBA", (8, 32), base + (255,))
        if original:
            for y in range(32):
                for x in range(8):
                    c = cs[(y * 11 + x * 3) % len(cs)]
                    hidden.putpixel(
                        (x, y),
                        tuple(
                            max(0, min(255, max(mid[k] - 5, min(mid[k] + 5, c[k]))))
                            for k in range(3)
                        )
                        + (255,),
                    )
        images[P + key + "_plain"] = hidden.resize((16, 64), Image.Resampling.BILINEAR)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both original reception-room sundries sections required")
    m = geometry()
    materials(images, source_art, m)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    out = Mesh()
    for i, (ps, key, uv) in enumerate(m.faces):
        material = P + key
        if dot(normal(ps), CAM) > 0:
            x0, y0, x1, y1 = images[material].info["rect"]
            uv = [
                (
                    max(0, min(1, (project(p)[0] + 60 - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (project(p)[1] - y0) / (y1 - y0 - 1))),
                )
                for p in ps
            ]
        else:
            material += "_plain"
        own = m.face_owners[i]
        if own is not None:
            if gx != own:
                continue
            verts = list(zip(ps, uv))
        else:
            cut = 0.21875
            if gx == 1 and all(abs(p[0] - p[1] - cut) < 1e-9 for p in ps):
                continue
            verts = (
                clean_polygon(clip_polygon(list(zip(ps, uv)), 1, -1, cut))
                if gx == 0
                else clean_polygon(clip_polygon(list(zip(ps, uv)), -1, 1, -cut))
            )
        if len(verts) >= 3:
            out.face(
                [(p[0] - gx, p[1] - gy, p[2]) for p, u in verts],
                material,
                [u for p, u in verts],
            )
    return (
        out,
        "Two-cell clutter assembly: six finite crumpled tied refuse bags, three nested folded black chairs with pale metal U frames/real folded legs and openings, and a thin upright brown folding board with mounted folded silver frame; whole built once then exclusively partitioned, original sections/properties retained.",
    )
