"""Three-bay open metal locker assembly with original speaker and floor contents."""

import math
from collections import deque
from PIL import Image, ImageDraw, ImageEnhance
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


def partition_normals(mesh, gx, gy, cells):
    out = Mesh()
    for fi, (points, key, uv) in enumerate(mesh.faces):
        ns = mesh.face_normals.get(fi)
        vertices = [
            (p, t, None if ns is None else ns[i])
            for i, (p, t) in enumerate(zip(points, uv))
        ]
        for x, y in cells:
            dx, dy = x - gx, y - gy
            if not (dx or dy) or not vertices:
                continue
            lim = (dx * dx + dy * dy) / 2
            if (x, y) < (gx, gy) and all(
                abs(dx * (p[0] - gx) + dy * (p[1] - gy) - lim) < 1e-10
                for p, t, n in vertices
            ):
                vertices = []
                break
            result = []
            prev = vertices[-1]
            before = dx * (prev[0][0] - gx) + dy * (prev[0][1] - gy) - lim
            for current in vertices:
                d = dx * (current[0][0] - gx) + dy * (current[0][1] - gy) - lim
                if (before <= 0) != (d <= 0):
                    t = before / (before - d)
                    p = tuple(
                        prev[0][j] + t * (current[0][j] - prev[0][j]) for j in range(3)
                    )
                    uv0 = tuple(
                        prev[1][j] + t * (current[1][j] - prev[1][j]) for j in range(2)
                    )
                    normal = None
                    if ns is not None:
                        normal = tuple(
                            prev[2][j] + t * (current[2][j] - prev[2][j])
                            for j in range(3)
                        )
                        length = math.sqrt(sum(q * q for q in normal))
                        normal = tuple(q / length for q in normal)
                    result.append((p, uv0, normal))
                if d <= 0:
                    result.append(current)
                prev, before = current, d
            vertices = result
        cleaned = []
        for p, u, n in vertices:
            p = tuple(round(q, 7) for q in p)
            if not cleaned or math.dist(p, cleaned[-1][0]) > 1e-7:
                cleaned.append((p, u, n))
        if len(cleaned) > 1 and math.dist(cleaned[0][0], cleaned[-1][0]) < 1e-7:
            cleaned.pop()
        if len(cleaned) < 3:
            continue
        # Convex source faces may acquire collinear cut points; remove them.
        changed = True
        while changed and len(cleaned) >= 3:
            changed = False
            for i, (p, u, n) in enumerate(cleaned):
                a = cleaned[i - 1][0]
                b = cleaned[(i + 1) % len(cleaned)][0]
                v = [p[j] - a[j] for j in range(3)]
                w = [b[j] - p[j] for j in range(3)]
                cr = [
                    v[1] * w[2] - v[2] * w[1],
                    v[2] * w[0] - v[0] * w[2],
                    v[0] * w[1] - v[1] * w[0],
                ]
                if sum(q * q for q in cr) < 1e-18:
                    cleaned.pop(i)
                    changed = True
                    break
        if len(cleaned) >= 3:
            out.face(
                [(p[0] - gx, p[1] - gy, p[2]) for p, u, n in cleaned],
                key,
                [u for p, u, n in cleaned],
                None if ns is None else [n for p, u, n in cleaned],
            )
    return out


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


PREFIX = "metal_locker_"
NAMES = {f"shisan_bar_{i}" for i in range(64, 70)}
VIEWS = {
    "S": (0, 0, 0),
    "E": (270, -0.0078125, 1.1015625),
    "N": (180, 1.0625, 0.015625),
}
VIEW_NAMES = {"S": (64, 65), "E": (67, 66), "N": (68, 69)}
X0 = -0.109375
X1 = 1.21875
YB = -0.46875
YF = 0.078125
H = 164 / 78.383666
T = 0.018
BAY = (X1 - X0 - 2 * T) / 3
DW = 0.421875
DZ0 = 0.06
DZ1 = H - 0.025
PALETTE = {
    "trim": (168, 174, 167),
    "hinge": (145, 151, 143),
    "dark": (22, 24, 24),
    "vent": (35, 38, 36),
    "ventrib": (66, 72, 68),
    "grip": (52, 56, 52),
    "inside": (113, 113, 102),
    "outside": (110, 100, 69),
    "door": (123, 111, 75),
    "speaker": (39, 40, 36),
    "speaker_plate": (39, 40, 36),
    "speaker_rear_plate": (23, 24, 23),
    "dustcap": (24, 26, 24),
    "cone": (24, 26, 24),
    "prop_brown": (92, 43, 21),
    "prop_edge": (192, 183, 158),
    "sole_dark": (17, 15, 12),
    "blue": (70, 92, 108),
    "teal": (43, 91, 88),
    "pink": (153, 92, 93),
    "tan": (151, 113, 65),
    "green": (92, 110, 64),
    "cream": (192, 183, 158),
}


def rotate(p, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    x, y, z = p
    return (c * x - s * y, s * x + c * y, z)


def transform(p, view):
    degrees, dx, dy = VIEWS[view]
    x, y, z = rotate(p, degrees)
    return (x + dx, y + dy, z)


def project(p):
    x, y, z = p
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)


def canvas(art, view):
    im = Image.new("RGBA", (400, 350))
    for i in VIEW_NAMES[view]:
        v, a = art[f"shisan_bar_{i}"]
        gx, gy = (
            (i - 64, 0)
            if view == "S"
            else ((0, 0) if i == 67 else (0, 1)) if view == "E" else (i - 68, 0)
        )
        im.alpha_composite(a, (100 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5]))
    return im


def painted(m, records, ps, key, kind, size=(64, 128), view=None):
    face(m, ps, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    records[key] = (
        lambda u, v, q=ps: tuple(
            (1 - v) * ((1 - u) * q[0][j] + u * q[1][j])
            + v * ((1 - u) * q[3][j] + u * q[2][j])
            for j in range(3)
        ),
        kind,
        size,
        view,
    )


def shell_case(m, k, records):
    def rect(y, x0, x1, z0, z1):
        return [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)]

    front = rect(YF, X0, X1, 0, H)
    back = rect(YB, X0, X1, 0, H)
    inner = rect(YF, X0 + T, X1 - T, 0.025, H - T)
    innerback = rect(YB + T, X0 + T, X1 - T, 0.025, H - T)
    painted(m, records, back[::-1], PREFIX + "back", "outside", (128, 192), "N")
    painted(m, records, innerback, PREFIX + "innerback", "inside", (128, 192))
    for i, label in enumerate(("left", "roof", "right", "bottom")):
        j = (i + 1) % 4
        painted(
            m,
            records,
            [front[j], front[i], back[i], back[j]],
            PREFIX + "case_" + label,
            "outside",
            (128, 64) if i in (1, 3) else (64, 192),
        )
        painted(
            m,
            records,
            [inner[i], inner[j], innerback[j], innerback[i]],
            PREFIX + "inside_" + label,
            "inside",
            (128, 64) if i in (1, 3) else (64, 192),
        )
        face(m, [front[i], front[j], inner[j], inner[i]], k["trim"])
    for q in (1, 2):
        x = X0 + T + q * BAY
        part = Mesh()
        part.box(
            x - T / 2, x + T / 2, YB + T - 0.004, YF, 0.022, H - 0.012, k["inside"]
        )
        for j, (ps, key, uv) in enumerate(part.faces):
            if all(abs(p[1] - YF) < 1e-8 for p in ps):
                face(m, ps, k["trim"])
            else:
                painted(m, records, ps, PREFIX + f"divider{q}_{j}", "inside", (64, 192))


def door_point(p, index):
    hinge = X0 + T + index * BAY
    angle = (123, 0, 25)[index]
    x, y, z = rotate(p, angle)
    return (x + hinge, y + YF + 0.004, z)


def door(m, k, records, index):
    y0, y1 = -0.011, 0.011
    xs = [0, 0.035, DW - 0.035, DW]
    zs = [DZ0, 0.195, 0.365, 1.795, 1.965, DZ1]
    keys = {sgn: PREFIX + f"door{index}_{sgn}" for sgn in ("outer", "inner")}
    for side, y in [("outer", y1), ("inner", y0)]:
        for ix in range(3):
            for iz in range(5):
                if ix == 1 and iz in (1, 3):
                    continue
                ps = [
                    (xs[ix], y, zs[iz]),
                    (xs[ix + 1], y, zs[iz]),
                    (xs[ix + 1], y, zs[iz + 1]),
                    (xs[ix], y, zs[iz + 1]),
                ]
                uv = [(x / DW, (z - DZ0) / (DZ1 - DZ0)) for x, yy, z in ps]
                if side == "outer":
                    ps.reverse()
                    uv.reverse()
                face(m, [door_point(p, index) for p in ps], keys[side], uv)
        records[keys[side]] = (
            lambda u, v, ii=index, yy=y: door_point(
                (u * DW, yy, DZ0 + v * (DZ1 - DZ0)), ii
            ),
            "door",
            (64, 192),
            None,
        )
    # Every perimeter segment shares the same grid as the perforated front/back skin.
    for iz in range(5):
        for xx in (0, DW):
            ps = [
                (xx, y0, zs[iz]),
                (xx, y1, zs[iz]),
                (xx, y1, zs[iz + 1]),
                (xx, y0, zs[iz + 1]),
            ]
            if xx == 0:
                ps.reverse()
            face(m, [door_point(p, index) for p in ps], k["trim"])
    for ix in range(3):
        for zz in (DZ0, DZ1):
            ps = [
                (xs[ix], y0, zz),
                (xs[ix + 1], y0, zz),
                (xs[ix + 1], y1, zz),
                (xs[ix], y1, zz),
            ]
            if zz == DZ0:
                ps.reverse()
            face(m, [door_point(p, index) for p in ps], k["trim"])
    for zlo, zhi in ((0.195, 0.365), (1.795, 1.965)):
        xlo, xhi = 0.035, DW - 0.035
        for qi, ps in enumerate(
            [
                [(xlo, y0, zlo), (xhi, y0, zlo), (xhi, y1, zlo), (xlo, y1, zlo)],
                [(xlo, y0, zhi), (xhi, y0, zhi), (xhi, y1, zhi), (xlo, y1, zhi)],
                [(xlo, y0, zlo), (xlo, y1, zlo), (xlo, y1, zhi), (xlo, y0, zhi)],
                [(xhi, y0, zlo), (xhi, y1, zlo), (xhi, y1, zhi), (xhi, y0, zhi)],
            ]
        ):
            if qi in (1, 3):
                ps.reverse()
            face(m, [door_point(p, index) for p in ps], k["vent"])
        flange = Mesh()
        ring(
            flange,
            xlo - 0.012,
            xhi + 0.012,
            zlo - 0.012,
            zhi + 0.012,
            xlo - 0.0005,
            xhi + 0.0005,
            zlo - 0.0005,
            zhi + 0.0005,
            -0.017,
            0.017,
            k["trim"],
        )
        for ps, key, uv in flange.faces:
            face(m, [door_point((x, y, z), index) for x, z, y in ps], key, uv)
        # Sloped finite louver blades leave actual gaps through each door aperture.
        for row in range(7):
            z = zlo + 0.015 + row * (zhi - zlo - 0.03) / 6
            part = Mesh()
            profile = [
                (-0.0225, z - 0.010),
                (0.0225, z - 0.006),
                (0.0225, z + 0.010),
                (-0.0225, z + 0.006),
            ]
            a = [(xlo - 0.003, y, z) for y, z in profile]
            b = [(xhi + 0.003, y, z) for y, z in profile]
            face(part, a[::-1], k["vent"])
            face(part, b, k["vent"])
            for j in range(4):
                jj = (j + 1) % 4
                face(
                    part,
                    [a[j], a[jj], b[jj], b[j]],
                    k["ventrib"] if j in (1, 3) else k["vent"],
                )
            for ps, key, uv in part.faces:
                face(m, [door_point(p, index) for p in ps], key, uv)
    for zz in (0.46, 1.61):
        p = door_point((0, 0, zz), index)
        m.segment(
            (p[0], p[1], zz - 0.045), (p[0], p[1], zz + 0.045), 0.013, k["hinge"], 10
        )
    for zz in (0.94, 1.15):
        part = Mesh()
        part.box(
            DW - 0.042, DW - 0.017, 0.010, 0.042, zz - 0.015, zz + 0.015, k["grip"]
        )
        for ps, key, uv in part.faces:
            face(m, [door_point(p, index) for p in ps], key, uv)
    a = door_point((DW - 0.029, 0.042, 0.94), index)
    b = door_point((DW - 0.029, 0.042, 1.15), index)
    m.segment(a, b, 0.009, k["grip"], 8)


def speaker(m, k, records):
    x0, x1 = 0.640625, 1.0625
    yb, yf = -0.359375, 0.0625
    z0, z1 = H, H + 34 / 78.383666
    xc = (x0 + x1) / 2
    zc = (z0 + z1) / 2
    n = 32
    outer = []
    for i in range(n):
        angle = i * math.tau / n
        cx, sz = math.cos(angle), math.sin(angle)
        r = min((x1 - xc) / max(abs(cx), 1e-10), (z1 - zc) / max(abs(sz), 1e-10))
        outer.append((xc + r * cx, yf, zc + r * sz))
    rear = [(x, yb, z) for x, y, z in outer]
    for i in range(n):
        j = (i + 1) % n
        face(m, [(xc, yb, zc), rear[j], rear[i]], k["speaker"])
    # Rectangular outer shell facets keep source grain and handles on their real faces.
    for i in range(n):
        j = (i + 1) % n
        face(m, [outer[j], outer[i], rear[i], rear[j]], k["speaker"])
    rings = [
        [
            (
                xc + r * math.cos(i * math.tau / n),
                y,
                zc + r * math.sin(i * math.tau / n),
            )
            for i in range(n)
        ]
        for r, y in (
            (0.173, yf),
            (0.157, yf - 0.010),
            (0.106, yf - 0.028),
            (0.045, yf - 0.070),
        )
    ]
    for a, b in zip([outer] + rings, rings):
        for i in range(n):
            j = (i + 1) % n
            face(m, [a[i], a[j], b[j], b[i]], k["cone"])
    face(m, rings[-1], k["cone"])
    m.ellipsoid(xc, yf - 0.050, zc, 0.055, 0.026, 0.055, k["dustcap"], 16, 8)
    for xx in (x0 + 0.020, x1 - 0.020):
        for zz in (z0 + 0.023, z1 - 0.023):
            m.segment((xx, yf - 0.002, zz), (xx, yf + 0.006, zz), 0.008, k["trim"], 8)
    # Both original sides have inset carry fittings; their grips meet paired sockets.
    for side in (-1, 1):
        xx = x0 if side < 0 else x1
        part = Mesh()
        part.box(
            xx - 0.004,
            xx + 0.004,
            -0.23,
            -0.075,
            z0 + 0.135,
            z0 + 0.315,
            k["speaker_plate"],
        )
        m.add(part)
        for yy in (-0.218, -0.088):
            m.box(
                xx - 0.030 if side < 0 else xx - 0.004,
                xx + 0.004 if side < 0 else xx + 0.030,
                yy - 0.012,
                yy + 0.012,
                z0 + 0.205,
                z0 + 0.242,
                k["dark"],
            )
        m.segment(
            (xx + side * 0.028, -0.218, z0 + 0.223),
            (xx + side * 0.028, -0.088, z0 + 0.223),
            0.009,
            k["dark"],
            8,
        )
    # Rear source connection plate is a finite attached fitting, without invented text.
    m.box(
        xc - 0.075,
        xc + 0.075,
        yb - 0.005,
        yb + 0.002,
        z0 + 0.045,
        z0 + 0.145,
        k["speaker_rear_plate"],
    )
    for xx in (xc - 0.05, xc + 0.05):
        m.segment(
            (xx, yb - 0.008, z0 + 0.095),
            (xx, yb - 0.004, z0 + 0.095),
            0.010,
            k["vent"],
            8,
        )


def floor_prop(m, k):
    xc = 0.145
    sections = [
        (-0.07, 0.108, 0.080, 0.075),
        (0.035, 0.113, 0.090, 0.080),
        (0.14, 0.078, 0.072, 0.045),
        (0.27, 0.068, 0.056, 0.032),
        (0.325, 0.068, 0.061, 0.032),
    ]
    n = 12
    rows = [
        [
            (
                xc + rx * math.cos(i * math.tau / n),
                y,
                zc + rz * math.sin(i * math.tau / n),
            )
            for i in range(n)
        ]
        for y, zc, rx, rz in sections
    ]
    face(m, rows[0][::-1], k["prop_brown"])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            face(m, [a[i], a[j], b[j], b[i]], k["prop_brown"])
    inner = [
        (
            xc + 0.024 * math.cos(i * math.tau / n),
            0.325,
            0.063 + 0.010 * math.sin(i * math.tau / n),
        )
        for i in range(n)
    ]
    for i in range(n):
        j = (i + 1) % n
        face(m, [rows[-1][i], rows[-1][j], inner[j], inner[i]], k["prop_brown"])
    face(m, inner, k["sole_dark"])
    # The pale lower edge is a finite band supporting the brown upper.
    sole = []
    for y, r in (
        (-0.07, 0.080),
        (0.035, 0.090),
        (0.14, 0.072),
        (0.27, 0.056),
        (0.325, 0.064),
        (0.340, 0.024),
    ):
        sole.append(
            [
                (xc - r, y, 0.025),
                (xc + r, y, 0.025),
                (xc + r, y, 0.037),
                (xc - r, y, 0.037),
            ]
        )
    shell(m, sole, k["prop_edge"])


def contents(m, k):
    start = len(m.faces)
    floor_prop(m, k)
    for fi in range(start, len(m.faces)):
        ps, key, uv = m.faces[fi]
        new = []
        for x, y, z in ps:
            xx, yy, zz = rotate((x - 0.145, (y - 0.035) * 0.8, z), -35)
            new.append((xx + 0.10, yy + 0.10, zz))
        m.faces[fi] = (new, key, uv)
    # Small irregular folded piles rest on the original case floor and one another.
    for pile, (base_x, base_y) in enumerate(((0.16, 0), (1.0, 0))):
        folds = [
            (-0.035, 0.010, 0.052, 0.095, 0.070, 0.027, "blue"),
            (0.035, -0.020, 0.080, 0.075, 0.090, 0.035, "tan"),
            (-0.020, -0.015, 0.114, 0.080, 0.070, 0.024, "teal"),
            (0.025, -0.050, 0.145, 0.065, 0.070, 0.025, "pink"),
            (-0.035, -0.040, 0.172, 0.085, 0.060, 0.022, "blue"),
            (0.045, -0.025, 0.198, 0.065, 0.060, 0.021, "green"),
            (0.010, -0.055, 0.224, 0.060, 0.050, 0.016, "pink"),
        ]
        for fold, (dx, dy, z, rx, ry, rz, label) in enumerate(folds):
            m.ellipsoid(
                base_x + dx,
                base_y + dy,
                z,
                rx,
                ry,
                rz,
                PREFIX + f"cloth_{pile}_{fold}_{label}",
                10,
                6,
            )


def visible_surfaces(m, view):
    width, height = 400, 350
    depth = [-1e9] * (width * height)
    ids = [None] * (width * height)
    camera = (0.6123724357, 0.6123724357, 0.5)
    for ps, key, uv in m.faces:
        transformed = [transform(p, view) for p in ps]
        nn = normal(transformed)
        if sum(nn[j] * camera[j] for j in range(3)) <= 0:
            continue
        points = [
            project(p) + (sum(p[j] * camera[j] for j in range(3)),) for p in transformed
        ]
        points = [(x + 100, y, z) for x, y, z in points]
        for j in range(1, len(points) - 1):
            a, b, c = points[0], points[j], points[j + 1]
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-10:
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
                    at = y * width + x
                    if z > depth[at]:
                        depth[at] = z
                        ids[at] = key
    return ids


def recover(images, art, m, records):
    refs = {view: canvas(art, view) for view in VIEWS}
    vis = {view: visible_surfaces(m, view) for view in VIEWS}
    for key, (point, kind, size, only) in records.items():
        if key in images:
            continue
        im = Image.new("RGBA", size, PALETTE.get(kind, PALETTE["outside"]) + (255,))
        valid = set()
        for yy in range(size[1]):
            for xx in range(size[0]):
                p = point(xx / (size[0] - 1), yy / (size[1] - 1))
                samples = []
                for view in [only] if only else VIEWS:
                    px, py = project(transform(p, view))
                    x, y = round(px) + 100, round(py)
                    if not (1 <= x < 399 and 1 <= y < 349) or any(
                        vis[view][(y + dy) * 400 + x + dx] != key
                        for dx, dy in (
                            (0, 0),
                            (-1, 0),
                            (1, 0),
                            (0, -1),
                            (0, 1),
                            (-2, 0),
                            (2, 0),
                            (0, -2),
                            (0, 2),
                        )
                    ):
                        continue
                    r, g, b, a = refs[view].getpixel((x, y))
                    accept = (
                        a > 128
                        and r > 40
                        and g > 30
                        and b > 18
                        and 0.7 * g < r < 1.8 * g
                        and 0.45 * g < b < 1.55 * g
                    )
                    if kind == "inside":
                        accept = (
                            a > 128
                            and 10 < r < 185
                            and 10 < g < 185
                            and 8 < b < 185
                            and 0.65 * g < r < 1.8 * g
                            and 0.45 * g < b < 1.6 * g
                        )
                    if kind == "door":
                        accept = accept and r > 55 and g > 45 and b < g * 1.3
                    if accept:
                        samples.append((r, g, b))
                if samples:
                    im.putpixel(
                        (xx, yy),
                        tuple(
                            sorted(c[j] for c in samples)[len(samples) // 2]
                            for j in range(3)
                        )
                        + (255,),
                    )
                    valid.add((xx, yy))
        if valid:
            im = fill_seed(im, lambda x, y: (x, y) in valid)
        images[key] = ImageEnhance.Brightness(im).enhance(1.12)
    # Retain every observed speaker face using only its own projected physical pixels.
    for fi, (ps, key, uv) in enumerate(m.faces):
        if key not in (
            PREFIX + "speaker",
            PREFIX + "cone",
            PREFIX + "speaker_plate",
            PREFIX + "speaker_rear_plate",
            PREFIX + "dustcap",
        ):
            continue
        nn = normal(ps)
        view = max(
            VIEWS,
            key=lambda v: sum(
                rotate(nn, VIEWS[v][0])[j] * (0.612372, 0.612372, 0.5)[j]
                for j in range(3)
            ),
        )
        if key in (PREFIX + "cone", PREFIX + "dustcap"):
            view = "S"
        if key == PREFIX + "speaker_rear_plate":
            view = "N"
        group = (
            "dustcap"
            if key == PREFIX + "dustcap"
            else (
                "speaker_plate"
                if key == PREFIX + "speaker_plate"
                else (
                    "speaker_rear_plate"
                    if key == PREFIX + "speaker_rear_plate"
                    else "speaker"
                )
            )
        )
        allowed = (
            {PREFIX + group}
            if group != "speaker"
            else {PREFIX + "speaker", PREFIX + "cone"}
        )
        material = PREFIX + group + "_finish_" + view
        if material not in images:
            original = refs[view]
            box = {
                "S": (94, 30, 160, 104),
                "E": (4, 12, 61, 88),
                "N": (38, 20, 94, 95),
            }[view]
            x0, y0, x1, y1 = box
            im = original.crop((x0 + 100, y0, x1 + 100, y1))
            valid = set()
            for y in range(im.height):
                for x in range(im.width):
                    r, g, b, a = im.getpixel((x, y))
                    at = (y + y0) * 400 + x + x0 + 100
                    if (
                        vis[view][at] in allowed
                        and a > 128
                        and max(r, g, b) < 245
                        and max(r, g, b) - min(r, g, b) < 80
                    ):
                        im.putpixel((x, y), (r, g, b, 255))
                        valid.add((x, y))
            if valid:
                im = fill_seed(im, lambda x, y: (x, y) in valid)
            else:
                im = Image.new("RGBA", im.size, PALETTE["speaker"] + (255,))
            images[material] = ImageEnhance.Brightness(im).enhance(1.14)
        x0, y0, x1, y1 = {
            "S": (94, 30, 160, 104),
            "E": (4, 12, 61, 88),
            "N": (38, 20, 94, 95),
        }[view]
        coords = [project(transform(p, view)) for p in ps]
        m.faces[fi] = (
            ps,
            material,
            [
                (
                    max(0, min(1, (x - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (y - y0) / (y1 - y0 - 1))),
                )
                for x, y in coords
            ],
        )


def prop_finish(m, images, art):
    refs = {view: canvas(art, view) for view in ("S", "E")}
    vis = {view: visible_surfaces(m, view) for view in refs}
    for fi, (ps, key, uv) in enumerate(m.faces):
        if key not in (PREFIX + "prop_brown", PREFIX + "prop_edge"):
            continue
        nn = normal(ps)
        view = max(
            refs,
            key=lambda v: sum(
                rotate(nn, VIEWS[v][0])[j] * (0.612372, 0.612372, 0.5)[j]
                for j in range(3)
            ),
        )
        material = key + "_" + view
        box = {"S": (48, 203, 83, 242), "E": (-15, 234, 38, 271)}[view]
        x0, y0, x1, y1 = box
        if material not in images:
            im = refs[view].crop((x0 + 100, y0, x1 + 100, y1))
            valid = set()
            for yy in range(im.height):
                for xx in range(im.width):
                    x, y = x0 + xx + 100, y0 + yy
                    r, g, b, a = im.getpixel((xx, yy))
                    if any(
                        vis[view][(y + dy) * 400 + x + dx] != key
                        for dx, dy in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))
                    ):
                        continue
                    brown = (
                        r > 35 and g > 15 and b > 8 and r > g * 1.25 and g > b * 1.08
                    )
                    pale = (
                        r > 100
                        and g > 90
                        and b > 65
                        and abs(r - g) < 50
                        and abs(g - b) < 55
                    )
                    if a > 128 and (brown or pale):
                        im.putpixel((xx, yy), (r, g, b, 255))
                        valid.add((xx, yy))
            if valid:
                im = fill_seed(im, lambda x, y: (x, y) in valid)
            else:
                im = Image.new(
                    "RGBA",
                    im.size,
                    PALETTE["prop_brown" if key.endswith("prop_brown") else "prop_edge"]
                    + (255,),
                )
            images[material] = ImageEnhance.Brightness(im).enhance(1.14)
        coords = [project(transform(p, view)) for p in ps]
        m.faces[fi] = (
            ps,
            material,
            [
                (
                    max(0, min(1, (x - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (y - y0) / (y1 - y0 - 1))),
                )
                for x, y in coords
            ],
        )


def build(images, art):
    k = {label: PREFIX + label for label in PALETTE}
    for label, rgb in PALETTE.items():
        images.setdefault(k[label], Image.new("RGBA", (4, 4), rgb + (255,)))
    records = {}
    m = Mesh()
    shell_case(m, k, records)
    for i in range(3):
        door(m, k, records, i)
    speaker(m, k, records)
    contents(m, k)
    outward(m)
    cloth_finish(m, images, art)
    prop_finish(m, images, art)
    recover(images, art, m, records)
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            qs = [ps[0], ps[j], ps[j + 1]]
            if (
                sum(
                    q * q
                    for q in cross(
                        [qs[1][a] - qs[0][a] for a in range(3)],
                        [qs[2][a] - qs[0][a] for a in range(3)],
                    )
                )
                > 1e-18
            ):
                out.face(qs, key, [uv[0], uv[j], uv[j + 1]])
    crease_normals(out)
    return out


_CACHE = None


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("Every original Metal Locker facing/cell is required")
    global _CACHE
    if PREFIX + "back" not in images or _CACHE is None:
        _CACHE = build(images, source_art)
    idx = int(name.rsplit("_", 1)[1])
    view = "S" if idx < 66 else "E" if idx < 68 else "N"
    degrees, dx, dy = VIEWS[view]
    whole = _CACHE.transformed(degrees, dx=dx, dy=dy)
    cells = [(0, 0), (0, 1)] if view == "E" else [(0, 0), (1, 0)]
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    return (
        partition_normals(whole, gx, gy, cells),
        "Original three-bay worn metal locker assembly with true case cavities, one closed and two posed vented doors, attached hinges/pulls, source speaker with recessed driver/carry fittings, brown footwear-shaped floor prop and mixed folded floor contents",
    )


def ring(m, x0, x1, y0, y1, ix0, ix1, iy0, iy1, z0, z1, key):
    outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inner = [(ix0, iy0), (ix1, iy0), (ix1, iy1), (ix0, iy1)]
    for i in range(4):
        j = (i + 1) % 4
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        face(
            m,
            [(a[0], a[1], z1), (b[0], b[1], z1), (d[0], d[1], z1), (c[0], c[1], z1)],
            key,
        )
        face(
            m,
            [(b[0], b[1], z0), (a[0], a[1], z0), (c[0], c[1], z0), (d[0], d[1], z0)],
            key,
        )
        face(
            m,
            [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)],
            key,
        )
        face(
            m,
            [(d[0], d[1], z0), (c[0], c[1], z0), (c[0], c[1], z1), (d[0], d[1], z1)],
            key,
        )


def cloth_finish(m, images, art):
    refs = {view: canvas(art, view) for view in ("S", "E")}
    vis = {view: visible_surfaces(m, view) for view in refs}
    polygons = {
        ("S", 0): [
            (78, 205),
            (70, 208),
            (65, 215),
            (67, 220),
            (76, 225),
            (81, 220),
            (81, 208),
        ],
        ("S", 1): [
            (134, 231),
            (126, 236),
            (123, 245),
            (128, 253),
            (134, 253),
            (136, 244),
        ],
        ("E", 0): [(-6, 230), (3, 233), (8, 240), (3, 248), (-4, 247), (-7, 239)],
    }
    boxes = {
        ("S", 0): (63, 203, 83, 228),
        ("S", 1): (121, 230, 139, 256),
        ("E", 0): (-9, 228, 11, 250),
        ("E", 1): (2, 230, 28, 270),
    }
    masks = {}
    for pair, poly in polygons.items():
        mask = Image.new("L", (400, 350))
        ImageDraw.Draw(mask).polygon([(x + 100, y) for x, y in poly], fill=255)
        masks[pair] = mask
    means = {}
    for pile in (0, 1):
        samples = []
        for view in refs:
            if (view, pile) not in masks:
                continue
            x0, y0, x1, y1 = boxes[(view, pile)]
            for y in range(y0, y1):
                for x in range(x0, x1):
                    key = vis[view][y * 400 + x + 100]
                    r, g, b, a = refs[view].getpixel((x + 100, y))
                    if (
                        key is not None
                        and key.startswith(PREFIX + f"cloth_{pile}_")
                        and masks[(view, pile)].getpixel((x + 100, y))
                        and a > 128
                        and max(r, g, b) > 25
                    ):
                        samples.append((r, g, b))
        means[pile] = (
            tuple(round(sum(c[j] for c in samples) / len(samples)) for j in range(3))
            if samples
            else (88, 98, 101)
        )
    for fi, (ps, key, uv) in enumerate(m.faces):
        if not key.startswith(PREFIX + "cloth_"):
            continue
        pile = int(key.removeprefix(PREFIX).split("_")[1])
        nn = normal(ps)
        view = max(
            refs,
            key=lambda v: sum(
                rotate(nn, VIEWS[v][0])[j] * (0.612372, 0.612372, 0.5)[j]
                for j in range(3)
            ),
        )
        material = key + "_finish_" + view
        x0, y0, x1, y1 = boxes[(view, pile)]
        if material not in images:
            im = refs[view].crop((x0 + 100, y0, x1 + 100, y1))
            valid = set()
            if (view, pile) in masks:
                for yy in range(im.height):
                    for xx in range(im.width):
                        x, y = xx + x0 + 100, yy + y0
                        r, g, b, a = im.getpixel((xx, yy))
                        if (
                            vis[view][y * 400 + x] == key
                            and masks[(view, pile)].getpixel((x, y))
                            and a > 128
                            and max(r, g, b) > 25
                        ):
                            im.putpixel((xx, yy), (r, g, b, 255))
                            valid.add((xx, yy))
            if valid:
                im = fill_seed(im, lambda x, y: (x, y) in valid)
            else:
                im = Image.new("RGBA", (4, 4), means[pile] + (255,))
            images[material] = ImageEnhance.Brightness(im).enhance(1.14)
        coords = [project(transform(p, view)) for p in ps]
        m.faces[fi] = (
            ps,
            material,
            [
                (
                    max(0, min(1, (x - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (y - y0) / (y1 - y0 - 1))),
                )
                for x, y in coords
            ],
        )
