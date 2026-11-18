"""Source-shaped ceiling CRT in its finite hinged gold hanger."""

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


P = "reception_room_monitor_"
NAMES = {"shisan_rpd4_80", "shisan_rpd4_81"}
K = 78.383666
STOREY = 2.4494896
ANCHOR = (-0.05859375, -0.08203125)
VIEWS = {"shisan_rpd4_80": (-72, 0, 0), "shisan_rpd4_81": (-115.5, 0, 0)}
CAM = (0.6123724357, 0.6123724357, 0.5)
COLORS = {
    "gold": (153, 128, 64),
    "housing": (39, 40, 38),
    "well": (19, 22, 19),
    "screen": (23, 36, 28),
    "panel": (43, 44, 42),
    "metal": (139, 143, 139),
    "shaft": (52, 54, 49),
}


def project(p):
    x, y, z = p
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - K * z


def unit(v):
    ll = math.sqrt(sum(q * q for q in v))
    return tuple(q / ll for q in v)


def lathe(m, profile, key, n=16):
    rows = [
        [
            (r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for z, r in profile
    ]
    shell(m, rows, P + key)


def segment(m, a, b, r, key, n=10):
    m.segment(a, b, r, P + key, n)


def box(m, x0, x1, y0, y1, z0, z1, key):
    a = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, P + key)
    for i in range(a, len(m.faces)):
        ps, k, u = m.faces[i]
        m.faces[i] = (ps, k, [(0, 0), (1, 0), (1, 1), (0, 1)])


def prism_x(m, x0, x1, yz, key):
    a = [(x0, y, z) for y, z in yz]
    b = [(x1, y, z) for y, z in yz]
    face(m, a[::-1], P + key)
    face(m, b, P + key)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        face(m, [a[i], a[j], b[j], b[i]], P + key)


def basez(y):
    return 1.70 - 0.143 * y


def build():
    m = Mesh()
    lathe(
        m,
        [
            (2.055, 0.014),
            (2.11, 0.014),
            (2.115, 0.035),
            (2.145, 0.035),
            (2.16, 0.025),
            (2.40, 0.025),
            (2.414, 0.032),
            (STOREY, 0.032),
        ],
        "shaft",
        24,
    )
    # Distinct silver ceiling and lower collars keep the shaft finish coherent.
    for i, (ps, k, uv) in enumerate(m.faces):
        if (
            min(p[2] for p in ps) >= 2.40
            or max(p[2] for p in ps) <= 2.16
            and min(p[2] for p in ps) >= 2.11
        ):
            m.faces[i] = (ps, P + "metal", uv)
    rows = []
    for x in [-0.155 + i * 0.31 / 12 for i in range(13)]:
        z = 2.025 + 0.04 * math.sqrt(max(0, 1 - (x / 0.155) ** 2))
        rows.append(
            [(x, -0.022, z - 0.04), (x, 0.022, z - 0.04), (x, 0.022, z), (x, -0.022, z)]
        )
    shell(m, rows, P + "gold")
    yz = [(-0.18, basez(-0.18)), (-0.03, 2.015), (0.045, 2.04), (0.13, basez(0.13))]
    prism_x(m, -0.16, -0.14, yz, "gold")
    prism_x(m, 0.14, 0.16, yz, "gold")
    rows = []
    for y in [-0.18, 0.13]:
        rows.append(
            [
                (-0.159, y, basez(y)),
                (0.159, y, basez(y)),
                (0.159, y, basez(y) + 0.018),
                (-0.159, y, basez(y) + 0.018),
            ]
        )
    shell(m, rows, P + "gold")
    # One closed tapered casing has an actual inset front well.
    outer = [
        (-0.13, 0.105, 1.705),
        (0.13, 0.105, 1.705),
        (0.13, 0.105, 1.90),
        (-0.13, 0.105, 1.90),
    ]
    rear = [
        (-0.075, -0.10, 1.74),
        (0.075, -0.10, 1.74),
        (0.075, -0.10, 1.90),
        (-0.075, -0.10, 1.90),
    ]
    inner = [
        (-0.110, 0.105, 1.727),
        (0.110, 0.105, 1.727),
        (0.110, 0.105, 1.878),
        (-0.110, 0.105, 1.878),
    ]
    floor = [(x, 0.085, z) for x, y, z in inner]
    face(m, rear[::-1], P + "housing")
    for i in range(4):
        j = (i + 1) % 4
        face(m, [rear[i], rear[j], outer[j], outer[i]], P + "housing")
        face(m, [outer[i], outer[j], inner[j], inner[i]], P + "housing")
        face(m, [inner[i], inner[j], floor[j], floor[i]], P + "well")
    face(m, floor, P + "well")
    box(m, -0.105, 0.105, 0.084, 0.096, 1.731, 1.874, "screen")
    box(m, -0.058, 0.058, -0.070, 0.015, 1.899, 1.904, "panel")
    for sign in [-1, 1]:
        for z in [1.89, 2.0]:
            segment(
                m,
                (sign * 0.148, -0.01, z),
                (sign * 0.170, -0.01, z),
                0.015,
                "metal",
                12,
            )
        segment(
            m,
            (sign * 0.08, -0.01, 1.89),
            (sign * 0.16, -0.01, 1.89),
            0.010,
            "metal",
            10,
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


def recover(images, m, values, image, view):
    src = Image.new("RGBA", (128, 256))
    src.alpha_composite(image, (values[4], values[5]))
    ids = visible(m)
    for label, color in COLORS.items():
        key = P + label
        target = P + view + "_" + label
        valid = []
        for at, owner in enumerate(ids):
            if owner != key:
                continue
            x = at % 128
            y = at // 128
            r, g, b, a = src.getpixel((x, y))
            ok = a >= 128
            if label == "gold":
                ok = ok and r > g * 0.91 and g > b * 1.14 and max(r, g, b) > 55
            elif label in ["housing", "well", "panel"]:
                ok = ok and max(r, g, b) < 130 and max(r, g, b) - min(r, g, b) < 12
            elif label == "screen":
                ok = ok and g > r * 1.05 and g > b * 0.98 and max(r, g, b) < 110
            elif label in ["metal", "shaft"]:
                ok = ok and max(r, g, b) - min(r, g, b) < 35
            if ok:
                valid.append((x, y))
        rgb = (
            tuple(
                round(sum(src.getpixel(p)[j] for p in valid) / len(valid))
                for j in range(3)
            )
            if valid
            else color
        )
        images[target] = Image.new("RGBA", (4, 4), rgb + (255,))
        points = [
            project(p)
            for ps, k, u in m.faces
            if k == key and sum(normal(ps)[j] * CAM[j] for j in range(3)) > 0
            for p in ps
        ]
        if points and valid:
            x0 = max(0, math.floor(min(p[0] for p in points)))
            x1 = min(128, math.ceil(max(p[0] for p in points)) + 1)
            y0 = max(0, math.floor(min(p[1] for p in points)))
            y1 = min(256, math.ceil(max(p[1] for p in points)) + 1)
            im = src.crop((x0, y0, x1, y1))
            known = {
                (x - x0, y - y0) for x, y in valid if x0 <= x < x1 and y0 <= y < y1
            }
            illumination = 0.85
            if label == "screen":
                candidates = [
                    ps
                    for ps, k, u in m.faces
                    if k == key and sum(normal(ps)[j] * CAM[j] for j in range(3)) > 0
                ]
                ps = max(
                    candidates,
                    key=lambda ps: math.sqrt(
                        sum(
                            q * q
                            for q in cross(
                                tuple(ps[1][a] - ps[0][a] for a in range(3)),
                                tuple(ps[2][a] - ps[0][a] for a in range(3)),
                            )
                        )
                    ),
                )
                nn = normal(ps)
                illumination = 0.65 + 0.35 * max(
                    0, sum(nn[j] * (0.3, 0.4, 0.8660254)[j] for j in range(3))
                )
            for x, y in known:
                c = im.getpixel((x, y))
                im.putpixel(
                    (x, y),
                    tuple(min(255, round(q / illumination)) for q in c[:3]) + (255,),
                )
            images[target + "_front"] = fill_seed(im, lambda x, y: (x, y) in known)
            for fi, (ps, k, u) in enumerate(m.faces):
                if k == key and sum(normal(ps)[j] * CAM[j] for j in range(3)) > 0:
                    m.faces[fi] = (
                        ps,
                        target + "_front",
                        [
                            (
                                max(
                                    0,
                                    min(1, (project(p)[0] - x0) / max(1, x1 - x0 - 1)),
                                ),
                                max(
                                    0,
                                    min(1, (project(p)[1] - y0) / max(1, y1 - y0 - 1)),
                                ),
                            )
                            for p in ps
                        ],
                    )
        for fi, (ps, k, u) in enumerate(m.faces):
            if k == key:
                m.faces[fi] = (ps, target, u)


_CACHE = {}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both original monitor facings are required")
    if P + "80_gold" not in images or not _CACHE:
        for n, (yaw, dx, dy) in VIEWS.items():
            m = build().transformed(yaw, dx=ANCHOR[0] + dx, dy=ANCHOR[1] + dy)
            v, im = source_art[n]
            recover(images, m, v, im, n.rsplit("_", 1)[1])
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
            _CACHE[n] = out
    return (
        _CACHE[name],
        "Original suspended CRT monitor with tapered finite casing, recessed static green screen, curved gold hanger/triangular side cheeks/sloped tray, actual pivot axles and ceiling-contact drop pole; source-derived facing pose and sampled finishes",
    )
