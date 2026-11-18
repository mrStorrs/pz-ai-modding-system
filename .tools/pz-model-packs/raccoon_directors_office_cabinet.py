"""Source-shaped Director office vignette with real furniture, lamp and bouquet."""

import math
from collections import deque
from PIL import Image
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


P = "directors_office_cabinet_"
NAME = "shisan_rpd4_7"
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
COLORS = {
    "case": (77, 34, 12),
    "top": (105, 45, 13),
    "leg": (60, 28, 12),
    "lamp": (75, 22, 10),
    "shade": (224, 224, 209),
    "shadeinside": (190, 189, 172),
    "soil": (47, 32, 12),
    "vase": (125, 108, 52),
    "leaf": (65, 77, 40),
    "purple": (102, 48, 123),
    "red": (124, 33, 16),
    "white": (189, 191, 160),
    "ornament": (165, 42, 10),
    "bulb": (218, 211, 176),
    "dark": (20, 13, 7),
}


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def invert(px, py, z):
    return ((py + px / 2 - 256 + K * z) / 64, (py - px / 2 - 192 + K * z) / 64, z)


def unit(v):
    ll = math.sqrt(sum(q * q for q in v))
    return tuple(q / ll for q in v)


def add(a, b, s=1):
    return tuple(a[j] + b[j] * s for j in range(3))


def box(m, x0, x1, y0, y1, z0, z1, key):
    old = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, P + key)
    for i in range(old, len(m.faces)):
        ps, k, u = m.faces[i]
        m.faces[i] = (ps, k, [(0, 0), (1, 0), (1, 1), (0, 1)])


def lathe(m, cx, cy, profile, key, n=16, caps=True):
    rows = [
        [
            (
                cx + r * math.cos(i * math.tau / n),
                cy + r * math.sin(i * math.tau / n),
                z,
            )
            for i in range(n)
        ]
        for z, r in profile
    ]
    shell(m, rows, P + key, caps)


def tube(m, a, b, r, key, n=6):
    m.segment(a, b, r, P + key, n)


def blade(m, a, b, width, key, curve=0.025, coarse=False):
    d = unit(tuple(b[j] - a[j] for j in range(3)))
    w = unit(cross(d, (0.612372, 0.612372, 0.5)))
    nn = unit(cross(d, w))
    rows = []
    for t, f in (
        [(0, 0.04), (0.55, 1), (1, 0.015)]
        if coarse
        else [(0, 0.04), (0.3, 0.8), (0.65, 1), (1, 0.015)]
    ):
        c = add(
            add(a, tuple(b[j] - a[j] for j in range(3)), t),
            (0, 0, curve * 4 * t * (1 - t)),
        )
        ww = width * f
        rows.append(
            [
                add(c, w, -ww),
                add(c, nn, ww * 0.12 + 0.001),
                add(c, w, ww),
                add(c, nn, -0.001),
            ]
        )
    shell(m, rows, P + key)


CABX = (-0.1875, 0.25)
CABY = (0.0925, 0.50)
TOP = 0.90
LAMP = invert(13, 217.5, 0)
VASE = invert(47, 157, 0.951)
ORNAMENT = invert(69.5, 248.5, 0)
LEAVES = [
    (35, 120, 0.08),
    (34, 129, -0.07),
    (35, 138, 0.09),
    (40, 140, -0.1),
    (44, 143, 0.07),
    (50, 141, -0.08),
    (57, 142, 0.10),
    (61, 138, -0.08),
    (64, 133, 0.09),
    (61, 128, -0.09),
    (59, 115, 0.08),
    (53, 112, -0.09),
    (48, 111, 0.07),
    (44, 112, -0.08),
    (39, 113, 0.07),
    (33, 117, -0.08),
    (39, 128, 0.09),
    (41, 132, -0.08),
    (52, 137, 0.08),
    (55, 122, -0.08),
    (43, 117, 0.08),
    (48, 127, -0.08),
    (58, 134, 0.08),
    (37, 135, -0.08),
]
BLOOMS = [
    (44, 121.7, "purple", 0.028, 0.02),
    (48, 121.8, "purple", 0.026, -0.05),
    (52.8, 129.7, "purple", 0.037, 0.07),
    (57, 120.5, "purple", 0.022, -0.07),
    (40.2, 117.8, "purple", 0.022, 0.04),
    (45.6, 124.9, "red", 0.023, 0.04),
    (53.5, 116.5, "red", 0.017, -0.06),
    (48.3, 114.3, "red", 0.016, 0.05),
    (58.4, 126.4, "red", 0.021, -0.03),
    (35.8, 130.2, "red", 0.018, 0.04),
    (53.9, 120.5, "red", 0.020, 0.02),
    (51.3, 135.4, "red", 0.019, 0.01),
    (41.1, 130.1, "red", 0.019, 0.03),
    (33, 118, "white", 0.018, -0.04),
    (62, 133, "white", 0.019, 0.06),
    (40, 137, "white", 0.018, -0.05),
]

LEAF_FITS = [
    [0.8, 0.5, 0.5, 0.033],
    [1.4, 1.0, 0.0, 0.041],
    [1.4, 0.0, 0.0, 0.025],
    [1.0, 0.0, -0.5, 0.025],
    [1.0, 0.0, 0.0, 0.025],
    [1.0, 0.0, 0.0, 0.025],
    [1.4, -0.5, -0.5, 0.017],
    [1.2, -0.5, 0.0, 0.025],
    [0.6000000000000001, -0.5, 1.0, 0.0010000000000000009],
    [1.0, -1.0, -0.5, 0.033],
    [0.5, -1.5, 0.5, 0.033],
    [1.0, -0.5, 0.0, 0.025],
    [0.8, 0.5, 0.0, 0.025],
    [1.2, -0.5, 0.0, 0.025],
    [0.8, 0.5, 0.0, 0.025],
    [0.8, 0.5, -0.5, 0.025],
    [1.0, 0.0, 0.0, 0.025],
    [1.0, 0.0, 0.0, 0.025],
    [1.0, 0.0, 0.0, 0.025],
    [1.4, 0.0, 0.0, 0.017],
    [1.0, 0.0, 0.0, 0.025],
    [1.0, 0.0, 0.0, 0.025],
    [1.0, 0.0, 0.0, 0.025],
    [1.0, 0.0, 0.0, 0.025],
]


def bouquet(m):
    mouth = add(VASE, (0, 0, 0.215))
    hub = invert(47, 123, 1.34)
    tube(m, (VASE[0], VASE[1], 0.991), add(hub, (0, 0, 0.025)), 0.018, "leaf", 8)
    lower = invert(47, 130, 1.25)
    base = (VASE[0], VASE[1], 0.991)
    tip = add(hub, (0, 0, 0.025))
    t = (1.25 - base[2]) / (tip[2] - base[2])
    join = add(base, tuple(tip[j] - base[j] for j in range(3)), t)
    direction = unit(tuple(lower[j] - join[j] for j in range(3)))
    tube(m, join, add(lower, direction, 0.010), 0.009, "leaf", 8)
    for i, (px, py, depth) in enumerate(LEAVES):
        z = 1.21 + (130 - py) / K
        end = invert(px, py, z)
        end = add(end, (depth / 2, depth / 2, 32 * depth / K))
        start = hub if py < 125 else invert(47, 130, 1.25)
        fit = LEAF_FITS[i]
        end = add(end, (fit[1] / 128, -fit[1] / 128, -fit[2] / K))
        tube(
            m,
            start,
            add(start, tuple(end[j] - start[j] for j in range(3)), 0.65),
            0.003,
            "leaf",
        )
        blade(m, start, end, (0.025 + (i % 4) * 0.003) * fit[0], "leaf", curve=fit[3])
    for i, (px, py, key, r, depth) in enumerate(BLOOMS):
        center = invert(px, py, 1.28 + (125 - py) / K)
        center = add(add(center, (depth / 2, depth / 2, 32 * depth / K)), CAM, 0.10)
        axis = unit((0.5, 0.7, 0.55))
        w = unit(cross(axis, (0, 0, 1)))
        v = cross(axis, w)
        root = add(center, axis, -0.012)
        tube(m, mouth, root, 0.0035, "leaf")
        rows = []
        n = 10
        # A finite cupped, lobed flower has its own inner throat, not a painted ball.
        for z, rr in [
            (-0.018, r * 0.15),
            (-0.006, r * 0.9),
            (0.006, r),
            (0.006, r * 0.70),
            (-0.003, r * 0.13),
        ]:
            ring = []
            for j in range(n):
                angle = j * math.tau / n
                rad = rr * (1 + 0.10 * math.cos(angle * 4))
                p = add(
                    add(add(center, axis, z), w, rad * math.cos(angle)),
                    v,
                    rad * math.sin(angle),
                )
                ring.append(p)
            rows.append(ring)
        shell(m, rows, P + key)


def build():
    m = Mesh()
    x0, x1 = CABX
    y0, y1 = CABY
    # Inset structural plates avoid overlapping coplanar cabinet panels.
    box(m, x0 + 0.015, x1 - 0.015, y0 + 0.015, y1 - 0.015, 0.245, 0.275, "case")
    box(m, x0 + 0.015, x1 - 0.015, y0 + 0.015, y1 - 0.015, 0.874, 0.902, "case")
    for xi, x in enumerate([x0 + 0.02, x1 - 0.02]):
        for yi, y in enumerate([y0 + 0.02, y1 - 0.02]):
            anchor = {
                (0, 0): (-0.25, 0.04, 0),
                (0, 1): invert(21, 229, 0),
                (1, 0): invert(73, 228, 0),
                (1, 1): invert(47, 242, 0),
            }[xi, yi]
            rows = []
            for z, h in [(0.27, 0.026), (0.899, 0.026)]:
                rows.append(
                    [
                        (x - h, y - h, z),
                        (x + h, y - h, z),
                        (x + h, y + h, z),
                        (x - h, y + h, z),
                    ]
                )
            shell(m, rows, P + "leg")
            rows = []
            for z, h, xx, yy in [(0, 0.017, anchor[0], anchor[1]), (0.31, 0.023, x, y)]:
                rows.append(
                    [
                        (xx - h, yy - h, z),
                        (xx + h, yy - h, z),
                        (xx + h, yy + h, z),
                        (xx - h, yy + h, z),
                    ]
                )
            shell(m, rows, P + "leg")
    for x in [x0 + 0.02, x1 - 0.02]:
        box(m, x - 0.012, x + 0.012, y0 + 0.06, y1 - 0.06, 0.29, 0.871, "case")
    for y in [y0 + 0.02, y1 - 0.02]:
        box(m, x0 + 0.06, x1 - 0.06, y - 0.012, y + 0.012, 0.29, 0.871, "case")
    for y in [y0 + 0.035, y1 - 0.035]:
        for z in [0.29, 0.856]:
            box(m, x0 + 0.025, x1 - 0.025, y - 0.023, y + 0.023, z, z + 0.025, "case")
    for x in [x0 + 0.035, x1 - 0.035]:
        for z in [0.29, 0.856]:
            box(m, x - 0.023, x + 0.023, y0 + 0.025, y1 - 0.025, z, z + 0.025, "case")
    # Closed beveled slab with a true overhanging rim.
    rows = []
    for z, ex in [(0.895, 0), (0.904, 0.022), (0.934, 0.022), (0.951, 0.005)]:
        rows.append(
            [
                (x0 - ex, y0 - ex, z),
                (x1 + ex, y0 - ex, z),
                (x1 + ex, y1 + ex, z),
                (x0 - ex, y1 + ex, z),
            ]
        )
    shell(m, rows, P + "top")
    cx, cy, _ = LAMP
    lathe(
        m,
        cx,
        cy,
        [
            (z, r * 0.85 if z < 0.1 else r * 0.8)
            for z, r in [
                (0, 0.105),
                (0.012, 0.140),
                (0.032, 0.145),
                (0.058, 0.105),
                (0.085, 0.055),
                (0.12, 0.035),
                (0.24, 0.028),
                (0.34, 0.043),
                (0.43, 0.044),
                (0.50, 0.026),
                (0.63, 0.025),
                (0.78, 0.030),
                (0.94, 0.022),
                (1.035, 0.025),
            ]
        ],
        "lamp",
        16,
    )
    # Thick open shade with rolled lower and upper lips, continuous inner wall.
    lathe(
        m,
        cx,
        cy,
        [
            (z - 0.014 if z > 1.34 else z, r * 0.9)
            for z, r in [
                (0.992, 0.139),
                (0.998, 0.148),
                (1.016, 0.146),
                (1.352, 0.109),
                (1.359, 0.106),
                (1.358, 0.099),
                (1.345, 0.101),
                (1.014, 0.138),
                (0.999, 0.132),
            ]
        ],
        "shade",
        20,
        False,
    )
    # Close the annular shade section, leaving both central openings genuinely open.
    n = 20
    bottom = [
        (
            cx + 0.1251 * math.cos(i * math.tau / n),
            cy + 0.1251 * math.sin(i * math.tau / n),
            0.992,
        )
        for i in range(n)
    ]
    inner = [
        (
            cx + 0.1188 * math.cos(i * math.tau / n),
            cy + 0.1188 * math.sin(i * math.tau / n),
            0.999,
        )
        for i in range(n)
    ]
    for i in range(n):
        j = (i + 1) % n
        face(m, [inner[i], inner[j], bottom[j], bottom[i]], P + "shade")
    for i in range(3):
        a = i * math.tau / 3
        tube(
            m,
            (cx, cy, 1.015),
            (cx + 0.127 * math.cos(a), cy + 0.127 * math.sin(a), 1.015),
            0.003,
            "vase",
        )
    m.ellipsoid(cx, cy, 1.065, 0.022, 0.022, 0.040, P + "bulb", sides=8, rings=5)
    vx, vy, _ = VASE
    vz = 0.951
    delta = vz - TOP
    lathe(
        m,
        vx,
        vy,
        [
            (vz, 0.036),
            (vz + 0.012, 0.041),
            (vz + 0.028, 0.029),
            (vz + 0.065, 0.022),
            (vz + 0.115, 0.045),
            (vz + 0.155, 0.046),
            (vz + 0.185, 0.027),
            (vz + 0.215, 0.031),
            (vz + 0.222, 0.036),
            (vz + 0.220, 0.028),
            (vz + 0.19, 0.021),
            (vz + 0.05, 0.017),
        ],
        "vase",
        12,
        True,
    )
    # Floral roots embed inside the open-neck vessel.
    bouquet(m)
    ox, oy, _ = ORNAMENT
    lathe(
        m,
        ox,
        oy,
        [
            (0, 0.038),
            (0.012, 0.045),
            (0.06, 0.045),
            (0.325, 0.041),
            (0.389, 0.043),
            (0.400, 0.036),
        ],
        "ornament",
        16,
    )
    outward(m)
    return m


def visible(m):
    width, height = 128, 256
    depth = [-1e9] * (width * height)
    ids = [None] * (width * height)
    camera = (0.6123724357, 0.6123724357, 0.5)
    for ps, key, uv in m.faces:
        nn = normal(ps)
        if sum(nn[j] * camera[j] for j in range(3)) <= 0:
            continue
        points = [project(p) + (sum(p[j] * camera[j] for j in range(3)),) for p in ps]
        for j in range(1, len(points) - 1):
            a, b, c = points[0], points[j], points[j + 1]
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-12:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(height, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(width, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
                    bb = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < -1e-7:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    index = y * width + x
                    if z > depth[index]:
                        depth[index] = z
                        ids[index] = key
    return ids


def recover(m, images, values, image):
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, (values[4], values[5]))
    owners = visible(m)
    for label, color in COLORS.items():
        key = P + label
        valid = []
        for at, owner in enumerate(owners):
            if owner != key:
                continue
            x = at % 128
            y = at // 128
            r, g, b, a = src.getpixel((x, y))
            ok = a >= 128
            if label in ["case", "top", "leg", "lamp"]:
                ok = ok and r > g * 1.04 and g > b * 0.95
            elif label in ["shade", "shadeinside", "bulb"]:
                ok = ok and min(r, g, b) > 100 and max(r, g, b) - min(r, g, b) < 65
            elif label == "leaf":
                ok = ok and g > r * 0.99 and g > b * 1.20
            elif label == "purple":
                ok = ok and b > g * 1.05 and r > g * 0.85
            elif label == "red":
                ok = ok and r > g * 1.25 and r > b * 1.2
            elif label == "white":
                ok = ok and min(r, g, b) > 95 and max(r, g, b) - min(r, g, b) < 95
            elif label in ["vase", "ornament"]:
                ok = ok and r > g * 0.92 and g > b * 1.05
            if ok:
                valid.append((x, y))
        if valid:
            mean = tuple(
                round(sum(src.getpixel(p)[j] for p in valid) / len(valid))
                for j in range(3)
            )
            images[key] = Image.new("RGBA", (4, 4), mean + (255,))
            pts = [
                project(p)
                for ps, k, u in m.faces
                if k == key and sum(normal(ps)[j] * CAM[j] for j in range(3)) > 0
                for p in ps
            ]
            x0 = max(0, math.floor(min(p[0] for p in pts)))
            y0 = max(0, math.floor(min(p[1] for p in pts)))
            x1 = min(128, math.ceil(max(p[0] for p in pts)) + 1)
            y1 = min(256, math.ceil(max(p[1] for p in pts)) + 1)
            im = src.crop((x0, y0, x1, y1))
            known = {
                (x - x0, y - y0) for x, y in valid if x0 <= x < x1 and y0 <= y < y1
            }
            for x, y in known:
                c = im.getpixel((x, y))
                im.putpixel(
                    (x, y), tuple(min(255, round(q / 0.86)) for q in c[:3]) + (255,)
                )
            if known:
                images[key + "_front"] = fill_seed(im, lambda x, y: (x, y) in known)
                for fi, (ps, k, u) in enumerate(m.faces):
                    if k == key and sum(normal(ps)[j] * CAM[j] for j in range(3)) > 0:
                        m.faces[fi] = (
                            ps,
                            key + "_front",
                            [
                                (
                                    max(
                                        0,
                                        min(
                                            1,
                                            (project(p)[0] - x0) / max(1, x1 - x0 - 1),
                                        ),
                                    ),
                                    max(
                                        0,
                                        min(
                                            1,
                                            (project(p)[1] - y0) / max(1, y1 - y0 - 1),
                                        ),
                                    ),
                                )
                                for p in ps
                            ],
                        )
        else:
            images[key] = Image.new("RGBA", (4, 4), color + (255,))


_CACHE = None


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    global _CACHE
    if P + "case_front" not in images or _CACHE is None:
        m = build()
        recover(m, images, values, image)
        out = Mesh()
        for ps, key, uv in m.faces:
            for j in range(1, len(ps) - 1):
                qs = [ps[0], ps[j], ps[j + 1]]
                cr = cross(
                    tuple(qs[1][a] - qs[0][a] for a in range(3)),
                    tuple(qs[2][a] - qs[0][a] for a in range(3)),
                )
                if sum(q * q for q in cr) > 1e-18:
                    out.face(qs, key, [uv[0], uv[j], uv[j + 1]])
        crease_normals(out)
        _CACHE = out
    return (
        _CACHE,
        "Original Director office vignette: framed paneled wood cabinet with bevel slab and raised legs, separate turned floorlamp with open finite shade, metallic vase with individually finite mixed blossom/leaf stems, and original red-gold narrow floor-side case",
    )
