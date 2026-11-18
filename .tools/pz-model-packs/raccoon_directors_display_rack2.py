"""Two-cell Director rack with an open-jawed head and coffee machine."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon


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


P = "directors_display_rack2_"
NAMES = {"shisan_rpd4_38", "shisan_rpd4_39"}
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
TOP = 79 / K
X0 = -0.5
X1 = 0.234375
Y0 = -0.1875
Y1 = 1.5
POSTX = [X0 + 0.055, X1 - 0.055]
POSTY = [Y0 + 0.055, (Y0 + Y1) / 2, Y1 - 0.055]
COLORS = {
    "wood": (75, 32, 12),
    "ivory": (211, 211, 201),
    "skin": (79, 82, 58),
    "mouth": (121, 84, 36),
    "jaw": (149, 125, 69),
    "tooth": (218, 203, 147),
    "eye": (14, 14, 8),
    "stand": (12, 12, 9),
    "base": (91, 98, 95),
    "case": (22, 24, 22),
    "metal": (112, 118, 112),
    "reservoir": (200, 196, 169),
    "cream": (200, 196, 169),
    "coffee": (40, 20, 7),
    "glass": (205, 213, 200),
    "handle": (203, 199, 175),
}


def project(p):
    x, y, z = p
    return 64 * (x - y) + 128, 224 + 32 * (x + y) - K * z


def invert(px, py, z):
    return ((py + px / 2 - 288 + K * z) / 64, (py - px / 2 - 160 + K * z) / 64, z)


def unit(v):
    ll = math.sqrt(sum(q * q for q in v))
    return tuple(q / ll for q in v)


def add(a, b, s=1):
    return tuple(a[j] + b[j] * s for j in range(3))


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, P + key)
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        m.faces[i] = (ps, k, [(0, 0), (1, 0), (1, 1), (0, 1)])


def lathe(m, cx, cy, profile, key, n=12, caps=True, shift_foot=False):
    rows = []
    for z, r in profile:
        shift = -0.03125 * max(0, 1 - z / 0.12) ** 2 if shift_foot else 0
        rows.append(
            [
                (
                    cx + shift + r * math.cos(i * math.tau / n),
                    cy + shift + r * math.sin(i * math.tau / n),
                    z,
                )
                for i in range(n)
            ]
        )
    shell(m, rows, P + key, caps)


def segment(m, a, b, r, key, n=8):
    m.segment(a, b, r, P + key, n)


def rod(m, path, rx, rz, key, n=8, closed=False, radii=None):
    rows = []
    for i, p in enumerate(path):
        aa = path[(i - 1) % len(path)] if closed else path[max(0, i - 1)]
        bb = path[(i + 1) % len(path)] if closed else path[min(len(path) - 1, i + 1)]
        d = unit(tuple(bb[j] - aa[j] for j in range(3)))
        u = unit(cross(d, (0, 1, 0) if closed else (0, 0, 1)))
        v = cross(d, u)
        rr, zz = radii[i] if radii else (rx, rz)
        rows.append(
            [
                add(
                    add(p, u, rr * math.cos(j * math.tau / n)),
                    v,
                    zz * math.sin(j * math.tau / n),
                )
                for j in range(n)
            ]
        )
    shell(m, rows + [rows[0]] if closed else rows, P + key, not closed)


def rounded_outline(x0, x1, y0, y1, r):
    return [
        (x0 + r, y0),
        (x1 - r, y0),
        (x1, y0 + r),
        (x1, y1 - r),
        (x1 - r, y1),
        (x0 + r, y1),
        (x0, y1 - r),
        (x0, y0 + r),
    ]


def slab(m, x0, x1, y0, y1, z0, z1, key, r=0.012):
    rows = [
        [(x, y, z0) for x, y in rounded_outline(x0, x1, y0, y1, r)],
        [(x, y, z1) for x, y in rounded_outline(x0, x1, y0, y1, r)],
    ]
    shell(m, rows, P + key)


def frame(m):
    for x in POSTX:
        for y in POSTY:
            lathe(
                m,
                x,
                y,
                [
                    (0, 0.027),
                    (0.025, 0.040),
                    (0.08, 0.034),
                    (0.18, 0.030),
                    (0.205, 0.041),
                    (0.235, 0.042),
                    (0.27, 0.029),
                    (0.40, 0.029),
                    (0.425, 0.041),
                    (0.46, 0.042),
                    (0.49, 0.030),
                    (0.60, 0.030),
                    (0.63, 0.042),
                    (0.66, 0.042),
                    (0.70, 0.029),
                    (0.88, 0.029),
                    (0.91, 0.042),
                    (0.98, 0.042),
                ],
                "wood",
                8,
                shift_foot=True,
            )
    for z in [0.15, 0.635]:
        slab(m, X0 + 0.024, X1 - 0.024, Y0 + 0.02, Y1 - 0.02, z - 0.03, z, "wood")
    for x in [X0 + 0.045, X1 - 0.045]:
        box(m, x - 0.017, x + 0.017, Y0 + 0.05, Y1 - 0.05, 0.885, TOP - 0.018, "wood")
        box(m, x - 0.017, x + 0.017, Y0 + 0.05, Y1 - 0.05, 0.09, 0.145, "wood")
    for y in [Y0 + 0.045, Y1 - 0.045]:
        box(m, X0 + 0.045, X1 - 0.045, y - 0.017, y + 0.017, 0.885, TOP - 0.018, "wood")
        box(m, X0 + 0.045, X1 - 0.045, y - 0.017, y + 0.017, 0.09, 0.145, "wood")
    slab(m, X0, X1, Y0, Y1, TOP - 0.022, TOP, "ivory", 0.012)


CASE_CENTERS = [0.075, 0.455, 0.875, 1.255]


def cases(m):
    for z, h in [(0.15, 0.245), (0.635, 0.13)]:
        for cy in CASE_CENTERS:
            xa = X0 + 0.12
            xb = X1 - 0.10
            ya = cy - 0.145
            yb = cy + 0.145
            slab(m, xa, xb, ya, yb, z, z + h - 0.022, "case", 0.018)
            slab(
                m,
                xa - 0.003,
                xb + 0.003,
                ya - 0.003,
                yb + 0.003,
                z + h - 0.024,
                z + h,
                "case",
                0.020,
            )
            # The raised clasps and lid seam remain real small fittings.
            for y in [cy - 0.085, cy + 0.085]:
                box(
                    m,
                    xb - 0.002,
                    xb + 0.008,
                    y - 0.012,
                    y + 0.012,
                    z + h - 0.062,
                    z + h - 0.015,
                    "metal",
                )
            for y in [cy - 0.055, cy + 0.055]:
                box(
                    m,
                    xb - 0.003,
                    xb + 0.012,
                    y - 0.006,
                    y + 0.006,
                    z + h * 0.4,
                    z + h * 0.4 + 0.025,
                    "case",
                )
            segment(
                m,
                (xb + 0.012, cy - 0.055, z + h * 0.4 + 0.025),
                (xb + 0.012, cy + 0.055, z + h * 0.4 + 0.025),
                0.006,
                "metal",
                6,
            )


UPPER = [
    (22, 153, 1.18, 0.20, 0.14, 0.075),
    (30, 149, 1.22, 0.235, 0.14, 0.105),
    (43, 148, 1.24, 0.22, 0.155, 0.12),
    (57, 147, 1.25, 0.14, 0.10, 0.09),
    (72, 145, 1.27, 0.10, 0.085, 0.07),
    (87, 142, 1.29, 0.075, 0.09, 0.055),
    (96, 138, 1.31, 0.060, 0.07, 0.05),
    (99, 137, 1.31, 0.018, 0.025, 0.025),
]
U = unit((0.89, 0.45, 0))


def upper_center(row):
    return invert(row[0], row[1], row[2])


JAW_POINTS = [
    (29, 167, 1.07, 0.155),
    (40, 178, 1.06, 0.145),
    (57, 181, 1.05, 0.105),
    (74, 179, 1.043, 0.070),
    (88, 173, 1.04, 0.025),
]
JAW_RADII = [
    (0.055, 0.058),
    (0.048, 0.047),
    (0.040, 0.036),
    (0.032, 0.030),
    (0.025, 0.023),
]


def lower_branch(sign):
    return [add(invert(px, py, z), U, sign * w) for px, py, z, w in JAW_POINTS]


def head(m):
    rows = []
    n = 16
    for idx, row in enumerate(UPPER):
        c = upper_center(row)
        w, ht, hb = row[3:]
        ring = []
        for j in range(n):
            angle = j * math.tau / n
            s = math.sin(angle)
            v = ht * s if s >= 0 else hb * s
            p = add(add(c, U, w * math.cos(angle)), (0, 0, 1), v)
            # The small eye recess is part of the skull surface itself.
            if (idx == 2 and j in [1, 2]) or (idx == 6 and j in [2, 6]):
                p = add(p, tuple(c[a] - p[a] for a in range(3)), 0.17)
            ring.append(p)
        rows.append(ring)
    shell(m, rows, P + "skin")
    near = lower_branch(1)
    far = lower_branch(-1)
    path = near + far[::-1]
    rod(m, path, 0.032, 0.027, "jaw", 8, radii=JAW_RADII + JAW_RADII[::-1])
    for sign in [-1, 1]:
        low = lower_branch(sign)[0]
        up = add(upper_center(UPPER[1]), U, sign * 0.14)
        segment(m, low, up, 0.032, "skin", 10)
    # Observed warm inner cheek webs close the back of the gape, not the mouth.
    for sign in [-1, 1]:
        a = lower_branch(sign)[0]
        b = lower_branch(sign)[1]
        c = add(add(upper_center(UPPER[1]), U, sign * 0.14), (0, 0, 1), -0.07)
        near = [add(p, U, 0.018) for p in [a, b, c]]
        far = [add(p, U, -0.018) for p in [a, b, c]]
        face(m, near, P + "mouth")
        face(m, far[::-1], P + "mouth")
        for i in range(3):
            j = (i + 1) % 3
            face(m, [near[j], near[i], far[i], far[j]], P + "mouth")
    for i, row in enumerate(UPPER[1:-1], 1):
        c = upper_center(row)
        for sign in [-1, 1]:
            root = add(add(c, U, sign * row[3] * 0.72), (0, 0, 1), -row[5] * 0.60)
            lathe(
                m,
                root[0],
                root[1],
                [(root[2] - 0.028 - (i % 2) * 0.013, 0.001), (root[2] + 0.008, 0.0065)],
                "tooth",
                6,
            )
    for sign in [-1, 1]:
        path = lower_branch(sign)
        for i in range(len(path) - 1):
            for t in [0.20, 0.65]:
                p = add(
                    path[i], tuple(path[i + 1][a] - path[i][a] for a in range(3)), t
                )
                rz = JAW_RADII[i][1] * (1 - t) + JAW_RADII[i + 1][1] * t
                lathe(
                    m,
                    p[0],
                    p[1],
                    [
                        (p[2] + rz * 0.7, 0.0065),
                        (p[2] + rz + 0.027 + (i % 2) * 0.006, 0.001),
                    ],
                    "tooth",
                    6,
                )
    # The eye and its curved brow sit inside the sculpted skull recess.
    for sign in [-1, 1]:
        mid = add(
            upper_center(UPPER[1]),
            tuple(
                upper_center(UPPER[2])[a] - upper_center(UPPER[1])[a] for a in range(3)
            ),
            0.55,
        )
        c = add(add(mid, U, sign * 0.17), (0, 0, 1), 0.086)
        m.ellipsoid(*c, 0.020, 0.020, 0.014, P + "eye", sides=8, rings=4)
        brow = [
            add(add(c, U, -0.026), CAM, -0.045),
            add(c, (0, 0, 0.014)),
            add(add(c, U, 0.026), CAM, -0.045),
        ]
        rod(m, brow, 0.006, 0.006, "skin", 6)
        nose = add(add(upper_center(UPPER[6]), U, sign * 0.035), (0, 0, 0.045))
        m.ellipsoid(*nose, 0.012, 0.012, 0.010, P + "eye", sides=8, rings=4)
    base = invert(70, 170, TOP)
    lathe(
        m,
        base[0],
        base[1],
        [(TOP, 0.080), (TOP + 0.007, 0.085), (TOP + 0.015, 0.080)],
        "base",
        16,
    )
    foot = invert(64, 172, TOP + 0.007)
    tip = add(add(upper_center(UPPER[3]), U, 0.10), (0, 0, 1), -0.05)
    segment(m, foot, tip, 0.023, "stand", 8)
    # Two visible dorsal bony ridges follow the real skull volume.
    for sign in [-1, 1]:
        for i in [2, 3, 4, 5]:
            c = add(
                add(upper_center(UPPER[i]), U, sign * UPPER[i][3] * 0.45),
                (0, 0, 1),
                UPPER[i][4] * 0.88,
            )
            m.ellipsoid(*c, 0.030, 0.023, 0.018, P + "skin", sides=6, rings=3)


MACHINE = invert(107, 152, TOP)


def coffee(m):
    cx, cy, _ = MACHINE
    slab(
        m, cx - 0.26, cx + 0.13, cy - 0.17, cy + 0.12, TOP, TOP + 0.023, "cream", 0.035
    )
    # Rear reservoir and attached upright carry the filter housing.
    rx = cx - 0.16
    ry = cy - 0.035
    lathe(
        m,
        rx,
        ry,
        [
            (TOP + 0.02, 0.090),
            (TOP + 0.04, 0.096),
            (TOP + 0.35, 0.096),
            (TOP + 0.365, 0.092),
        ],
        "reservoir",
        16,
    )
    lathe(m, rx, ry, [(TOP + 0.359, 0.094), (TOP + 0.378, 0.090)], "reservoir", 16)
    fx = cx + 0.025
    fy = cy + 0.01
    lathe(
        m,
        fx,
        fy,
        [
            (TOP + 0.19, 0.0495),
            (TOP + 0.23, 0.0594),
            (TOP + 0.375, 0.081),
            (TOP + 0.39, 0.0774),
        ],
        "cream",
        16,
    )
    box(m, rx, fx, ry, fy, TOP + 0.24, TOP + 0.31, "cream")
    # The carafe is a real transparent vessel around an opaque coffee volume.
    lathe(
        m,
        fx,
        fy,
        [
            (TOP + 0.023, 0.075),
            (TOP + 0.04, 0.082),
            (TOP + 0.16, 0.077),
            (TOP + 0.175, 0.055),
            (TOP + 0.19, 0.054),
            (TOP + 0.19, 0.048),
            (TOP + 0.169, 0.049),
            (TOP + 0.155, 0.070),
            (TOP + 0.045, 0.075),
            (TOP + 0.032, 0.068),
        ],
        "glass",
        16,
    )
    lathe(
        m,
        fx,
        fy,
        [(TOP + 0.032, 0.066), (TOP + 0.046, 0.074), (TOP + 0.125, 0.0705)],
        "coffee",
        16,
    )
    lathe(
        m,
        fx,
        fy,
        [(TOP + 0.145, 0.061), (TOP + 0.175, 0.058), (TOP + 0.19, 0.051)],
        "cream",
        16,
    )
    # Closed finite handle ring has a real central grip opening.
    path = []
    for i in range(12):
        a = i * math.tau / 12
        path.append(
            (
                fx + 0.079 + 0.045 * math.cos(a),
                fy + 0.03,
                TOP + 0.11 + 0.070 * math.sin(a),
            )
        )
    rod(m, path, 0.009, 0.010, "handle", 8, True)
    for z in [TOP + 0.06, TOP + 0.165]:
        segment(
            m, (fx + 0.04, fy + 0.03, z), (fx + 0.085, fy + 0.03, z), 0.012, "handle", 8
        )


def build():
    m = Mesh()
    frame(m)
    cases(m)
    head(m)
    coffee(m)
    outward(m)
    return m


def visible(m):
    width, height = 256, 320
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


def source_canvas(art):
    im = Image.new("RGBA", (256, 320))
    for name, dx, dy in [("shisan_rpd4_39", 64, 0), ("shisan_rpd4_38", 0, 32)]:
        v, src = art[name]
        im.alpha_composite(src, (dx + v[4], dy + v[5]))
    return im


def recover(m, images, art):
    src = source_canvas(art)
    owners = visible(m)
    for label, color in COLORS.items():
        key = P + label
        if label == "glass":
            images[key] = Image.new("RGBA", (4, 4), color + (75,))
            continue
        valid = []
        for at, owner in enumerate(owners):
            if owner != key:
                continue
            x = at % 256
            y = at // 256
            r, g, b, a = src.getpixel((x, y))
            ok = a >= 128
            if label == "wood":
                ok = ok and r > g * 1.05 and g > b * 0.95
            elif label == "ivory":
                ok = ok and min(r, g, b) > 70 and max(r, g, b) - min(r, g, b) < 35
            elif label in ["reservoir", "cream", "handle"]:
                ok = ok and min(r, g, b) > 100 and max(r, g, b) - min(r, g, b) < 85
            elif label == "skin":
                ok = (
                    ok
                    and min(r, g, b) > 18
                    and g > r * 0.88
                    and b > r * 0.65
                    and max(r, g, b) < 180
                )
            elif label in ["mouth", "jaw", "tooth"]:
                ok = (
                    ok
                    and r > g * 0.9
                    and g > b * 1.05
                    and (min(r, g, b) > 70 if label == "tooth" else True)
                )
            elif label == "eye":
                ok = ok and max(r, g, b) < 65
            elif label in ["case", "stand"]:
                ok = ok and max(r, g, b) < 145
            elif label == "coffee":
                ok = ok and r > g * 0.9 and g > b * 0.9 and max(r, g, b) < 140
            if ok:
                valid.append((x, y))
        images[key] = Image.new("RGBA", (4, 4), color + (255,))
        if not valid:
            continue
        mean = tuple(
            round(sum(src.getpixel(p)[j] for p in valid) / len(valid)) for j in range(3)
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
        x1 = min(256, math.ceil(max(p[0] for p in pts)) + 1)
        y1 = min(320, math.ceil(max(p[1] for p in pts)) + 1)
        im = src.crop((x0, y0, x1, y1))
        known = {(x - x0, y - y0) for x, y in valid if x0 <= x < x1 and y0 <= y < y1}
        for x, y in known:
            c = im.getpixel((x, y))
            im.putpixel(
                (x, y), tuple(min(255, round(q / 0.84)) for q in c[:3]) + (255,)
            )
        if not known:
            continue
        images[key + "_front"] = fill_seed(im, lambda x, y: (x, y) in known)
        for fi, (ps, k, u) in enumerate(m.faces):
            if k == key and sum(normal(ps)[j] * CAM[j] for j in range(3)) > 0:
                m.faces[fi] = (
                    ps,
                    key + "_front",
                    [
                        (
                            max(0, min(1, (project(p)[0] - x0) / max(1, x1 - x0 - 1))),
                            max(0, min(1, (project(p)[1] - y0) / max(1, y1 - y0 - 1))),
                        )
                        for p in ps
                    ],
                )


_CACHE = None


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original grid sections are required")
    global _CACHE
    if P + "wood_front" not in images or _CACHE is None:
        m = build()
        recover(m, images, source_art)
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
    gy = int(props["SpriteGridPos"].split(",")[1])
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(_CACHE.faces):
        verts = list(zip(ps, uv))
        verts = (
            clean_polygon(clip_polygon(verts, 1, -1, -0.40625))
            if gy == 1
            else clean_polygon(clip_polygon(verts, -1, 1, 0.40625))
        )
        for j in range(1, len(verts) - 1):
            tri = [verts[0], verts[j], verts[j + 1]]
            ns = []
            a, b, c = ps
            v0 = tuple(b[i] - a[i] for i in range(3))
            v1 = tuple(c[i] - a[i] for i in range(3))
            dot = lambda a, b: sum(a[i] * b[i] for i in range(3))
            d00 = dot(v0, v0)
            d01 = dot(v0, v1)
            d11 = dot(v1, v1)
            den = d00 * d11 - d01 * d01
            for p, u in tri:
                v2 = tuple(p[i] - a[i] for i in range(3))
                bb = (d11 * dot(v2, v0) - d01 * dot(v2, v1)) / den
                cc = (d00 * dot(v2, v1) - d01 * dot(v2, v0)) / den
                aa = 1 - bb - cc
                ns.append(
                    unit(
                        tuple(
                            sum(
                                w * _CACHE.face_normals[fi][j][i]
                                for j, w in enumerate([aa, bb, cc])
                            )
                            for i in range(3)
                        )
                    )
                )
            out.face(
                [(p[0], p[1] - gy, p[2]) for p, uv in tri],
                key,
                [uv for p, uv in tri],
                ns,
            )
    return (
        out,
        "Original two-cell six-post Director display rack with ivory top, two open wood shelves and finite clasped cases, source-finished open-jawed crocodilian head with paired teeth/hinge/mount, and supported cream coffee machine with transparent finite carafe and open handle",
    )
