"""Four observed views of a gray-scrub clinician with relaxed gloved hands."""

import math
from PIL import Image
from model_geometry import Mesh

PREFIX = "institute_nurse_"
NAMES = {f"shisan_otherfurniture_{i}" for i in range(52, 56)}
POSES = {
    52: (0, 0.03125, 0.03125),
    53: (270, 0.0703125, 0.0703125),
    54: (180, 0.125, 0.03125),
    55: (90, 0.0546875, -0.0234375),
}
COLORS = {
    "cloth": (133, 136, 127),
    "skin": (186, 133, 84),
    "glove": (218, 211, 178),
    "cap": (63, 146, 183),
    "mask": (211, 222, 215),
    "shoe": (224, 227, 218),
    "sole": (170, 176, 160),
    "hair": (46, 40, 31),
    "eye": (73, 57, 41),
    "thread": (186, 211, 214),
}
ROOTS = []
ENVELOPES = []


def face(m, ps, key, uv=None):
    m.face(ps, key, uv or [(0.5, 0.5)] * len(ps))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm(v):
    ll = math.sqrt(sum(q * q for q in v))
    return tuple(q / ll for q in v)


def shell(m, rows, key, caps=True):
    if caps:
        face(m, rows[0][::-1], key)
        face(m, rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            face(m, [a[i], a[j], b[j], b[i]], key)


def zrows(rows, n=12, fold=False):
    rings = []
    for ri, (x, y, z, rx, ry) in enumerate(rows):
        ring = []
        for i in range(n):
            a = i * math.tau / n
            f = 1 + (0.016 * math.sin(i * 2.7 + ri * 1.6) if fold else 0)
            ring.append((x + rx * f * math.cos(a), y + ry * f * math.sin(a), z))
        rings.append(ring)
    return rings


def zloft(m, rows, key, n=12, fold=False):
    shell(m, zrows(rows, n, fold), key)


def pathrows(rows, n=10, initial=None):
    rings = []
    previous = None
    for i, (p, rx, ry) in enumerate(rows):
        a = rows[max(0, i - 1)][0]
        b = rows[min(len(rows) - 1, i + 1)][0]
        axis = norm(tuple(b[j] - a[j] for j in range(3)))
        if previous is None:
            if initial is None:
                u = norm(cross(axis, (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)))
            else:
                d = sum(initial[j] * axis[j] for j in range(3))
                u = norm(tuple(initial[j] - d * axis[j] for j in range(3)))
        else:
            dot = sum(previous[j] * axis[j] for j in range(3))
            u = norm(tuple(previous[j] - dot * axis[j] for j in range(3)))
        v = cross(axis, u)
        previous = u
        rings.append(
            [
                tuple(
                    p[j] + rx * math.cos(t) * u[j] + ry * math.sin(t) * v[j]
                    for j in range(3)
                )
                for t in [ii * math.tau / n for ii in range(n)]
            ]
        )
    return rings


def pathloft(m, rows, key, n=10):
    shell(m, pathrows(rows, n), key)


def shirt(m, k):
    rows = zrows(
        [
            (0.04, -0.035, 0.84, 0.185, 0.124),
            (0.04, -0.035, 0.90, 0.190, 0.130),
            (0.04, -0.035, 1.02, 0.174, 0.115),
            (0.04, -0.028, 1.16, 0.188, 0.134),
            (0.04, -0.020, 1.28, 0.209, 0.151),
            (0.04, -0.025, 1.405, 0.208, 0.120),
        ],
        12,
    )
    shell(m, rows, k["cloth"], False)
    face(m, rows[0][::-1], k["cloth"])
    neck = []
    for i in range(12):
        a = i * math.tau / 12
        neck.append(
            (
                0.04 + 0.064 * math.cos(a),
                -0.025 + 0.059 * math.sin(a),
                1.502 - 0.036 * max(0, math.sin(a)),
            )
        )
    for i in range(12):
        j = (i + 1) % 12
        face(m, [rows[-1][i], rows[-1][j], neck[j], neck[i]], k["cloth"])
    inner = [(x, y, 1.425) for x, y, z in neck]
    for i in range(12):
        j = (i + 1) % 12
        face(m, [neck[i], neck[j], inner[j], inner[i]], k["cloth"])
    face(m, inner, k["cloth"])
    # Neck starts inside the collar opening; there is no hidden shoulder skin hull.
    zloft(
        m,
        [
            (0.04, -0.025, 1.44, 0.047, 0.043),
            (0.04, -0.022, 1.50, 0.046, 0.042),
            (0.04, -0.015, 1.565, 0.044, 0.041),
        ],
        k["skin"],
        10,
    )
    ROOTS.append(
        {
            "name": "neck_root",
            "points": [
                p
                for row in zrows(
                    [
                        (0.04, -0.025, 1.44, 0.047, 0.043),
                        (0.04, -0.022, 1.50, 0.046, 0.042),
                    ],
                    10,
                )
                for p in row
            ],
            "envelope": "collar",
            "ellipse": (0.04, -0.025, 0.064, 0.059),
            "margin": 0.010,
        }
    )


def trousers(m, k):
    zloft(
        m,
        [(0.04, -0.03, 0.72, 0.15, 0.105), (0.04, -0.03, 0.87, 0.167, 0.117)],
        k["cloth"],
        12,
        True,
    )
    for sign in (-1, 1):
        x0 = 0.04 + sign * 0.095
        xa = -0.035 if sign < 0 else 0.160
        ya = -0.020 if sign < 0 else -0.027
        rows = [
            (xa, ya, 0.078, 0.076, 0.078),
            (xa, ya, 0.13, 0.079, 0.080),
            (xa + 0.003 * sign, ya - 0.004, 0.24, 0.073, 0.077),
            (x0 + sign * 0.014, ya - 0.008, 0.39, 0.074, 0.079),
            (x0 + sign * 0.008, -0.030, 0.51, 0.079, 0.086),
            (x0, -0.027, 0.64, 0.089, 0.096),
            (x0, -0.030, 0.78, 0.092, 0.103),
        ]
        rings = zrows(rows, 12, True)
        for i, p in enumerate(rings[0]):
            a = i * math.tau / 12
            rings[0][i] = (p[0], p[1], p[2] - 0.048 * max(0, -math.sin(a)) ** 2)
        shell(m, rings, k["cloth"])


def shoes(m, k):
    for x, y, angle in ((-0.035, -0.020, 30), (0.160, -0.027, -15)):
        s = Mesh()
        xy = [
            (-0.052, -0.055),
            (0.052, -0.055),
            (0.064, -0.015),
            (0.061, 0.084),
            (0.033, 0.128),
            (-0.010, 0.142),
            (-0.058, 0.108),
            (-0.068, 0.020),
        ]
        shell(
            s, [[(a, b, 0) for a, b in xy], [(a, b, 0.021) for a, b in xy]], k["sole"]
        )
        shell(
            s,
            [
                [(a, b, 0.022) for a, b in xy],
                [(a * 0.94, b * 0.94, 0.059 if b > 0.05 else 0.091) for a, b in xy],
                [(a * 0.72, b * 0.72, 0.075 if b > 0.05 else 0.104) for a, b in xy],
            ],
            k["shoe"],
        )
        m.add(s.transformed(angle, dx=x, dy=y))


def sleeve_and_arm(m, k, side):
    if side < 0:
        sleeve = [
            ((-0.145, -0.025, 1.365), 0.082, 0.068),
            ((-0.180, -0.025, 1.335), 0.090, 0.067),
            ((-0.185, -0.025, 1.260), 0.084, 0.064),
        ]
        arm = [
            ((-0.183, -0.027, 1.280), 0.038, 0.038),
            ((-0.195, 0.000, 1.232), 0.043, 0.042),
            ((-0.222, 0.040, 1.140), 0.044, 0.043),
            ((-0.232, 0.050, 1.050), 0.037, 0.036),
            ((-0.235, 0.050, 1.020), 0.030, 0.030),
        ]
        wrist = (-0.235, 0.050, 1.020)
        palm = (-0.250, 0.070, 0.915)
        tip = (-0.260, 0.085, 0.855)
    else:
        sleeve = [
            ((0.200, -0.025, 1.365), 0.082, 0.068),
            ((0.245, -0.045, 1.345), 0.091, 0.067),
            ((0.245, -0.070, 1.235), 0.084, 0.064),
        ]
        arm = [
            ((0.245, -0.068, 1.280), 0.033, 0.033),
            ((0.260, -0.050, 1.215), 0.044, 0.043),
            ((0.313, -0.012, 1.135), 0.043, 0.042),
            ((0.339, 0.025, 1.040), 0.035, 0.034),
            ((0.350, 0.040, 1.005), 0.029, 0.029),
        ]
        wrist = (0.350, 0.040, 1.005)
        palm = (0.350, 0.055, 0.890)
        tip = (0.340, 0.075, 0.830)
    initial = (1, 1, 0) if side < 0 else (1, -1, 0)
    outer = pathrows(sleeve, 12, initial)
    inner = pathrows([(p, rx - 0.012, ry - 0.012) for p, rx, ry in sleeve], 12, initial)
    # Closed wall around an actual sleeve bore, with attached roots buried inside.
    shell(m, outer, k["cloth"], False)
    for a, b in zip(inner, inner[1:]):
        for i in range(12):
            j = (i + 1) % 12
            face(m, [a[i], b[i], b[j], a[j]], k["cloth"])
    for which in (0, -1):
        a, b = outer[which], inner[which]
        for i in range(12):
            j = (i + 1) % 12
            face(
                m,
                [a[i], b[i], b[j], a[j]] if which == 0 else [a[i], a[j], b[j], b[i]],
                k["cloth"],
            )
    env = Mesh()
    shell(env, outer, "envelope")
    bore = Mesh()
    shell(bore, inner, "bore")
    ENVELOPES.append({"name": "sleeve_" + str(side), "mesh": env, "bore": bore})
    skinrows = pathrows(arm, 10)
    shell(m, skinrows, k["skin"])
    hem = sleeve[-1][0]
    before = sleeve[-2][0]
    axis = norm(tuple(hem[j] - before[j] for j in range(3)))
    edges = []
    for a, b in zip(skinrows, skinrows[1:]):
        for i in range(len(a)):
            edges.append((a[i], b[i]))
            edges.append((a[i], b[(i + 1) % len(b)]))
    ROOTS.append(
        {
            "name": "arm_root_" + str(side),
            "points": skinrows[0],
            "envelope": "sleeve_" + str(side),
            "covered_edges": edges,
            "hem": hem,
            "hem_axis": axis,
        }
    )
    glove(m, k, wrist, palm, tip, side)


def glove(m, k, wrist, palm, tip, side):
    axis = norm(tuple(tip[j] - wrist[j] for j in range(3)))
    u = norm(cross(axis, (0, 1, 0)))
    front = tuple(palm[j] + 0.027 * axis[j] for j in range(3))
    cuff = tuple(wrist[j] + 0.006 * axis[j] for j in range(3))
    pathloft(
        m,
        [
            (cuff, 0.033, 0.032),
            (tuple(wrist[j] + 0.036 * axis[j] for j in range(3)), 0.035, 0.030),
            (palm, 0.038, 0.024),
            (front, 0.034, 0.021),
        ],
        k["glove"],
        10,
    )
    for i in range(4):
        off = (i - 1.5) * 0.017
        length = (0.039, 0.052, 0.049, 0.038)[i]
        a = tuple(palm[j] + off * u[j] + 0.014 * axis[j] for j in range(3))
        b = tuple(a[j] + length * 0.6 * axis[j] + 0.006 * (j == 1) for j in range(3))
        c = tuple(a[j] + length * axis[j] + 0.011 * (j == 1) for j in range(3))
        pathloft(
            m,
            [(a, 0.009, 0.009), (b, 0.009, 0.0085), (c, 0.0065, 0.0065)],
            k["glove"],
            6,
        )
    a = tuple(palm[j] - side * 0.028 * u[j] - 0.012 * axis[j] for j in range(3))
    b = tuple(a[j] - side * 0.022 * u[j] + 0.022 * axis[j] for j in range(3))
    c = tuple(b[j] + 0.022 * axis[j] + 0.012 * (j == 1) for j in range(3))
    pathloft(
        m, [(a, 0.013, 0.012), (b, 0.011, 0.010), (c, 0.007, 0.007)], k["glove"], 6
    )


def head(m, k):
    zloft(
        m,
        [
            (0.04, -0.005, 1.480, 0.037, 0.037),
            (0.04, -0.015, 1.520, 0.052, 0.047),
            (0.04, -0.020, 1.575, 0.066, 0.059),
            (0.04, -0.025, 1.640, 0.077, 0.073),
            (0.04, -0.025, 1.690, 0.066, 0.069),
            (0.04, -0.025, 1.730, 0.035, 0.040),
        ],
        k["skin"],
        12,
    )
    for x in (-0.033, 0.113):
        m.ellipsoid(x, -0.025, 1.598, 0.012, 0.018, 0.024, k["skin"], 8, 4)
    m.ellipsoid(0.04, 0.057, 1.604, 0.015, 0.018, 0.021, k["skin"], 8, 4)
    for x in (0.011, 0.068):
        m.segment(
            (x - 0.009, 0.046, 1.622), (x + 0.009, 0.048, 1.621), 0.0025, k["eye"], 4
        )
    zloft(
        m,
        [
            (0.04, -0.01, 1.638, 0.080, 0.082),
            (0.04, -0.012, 1.660, 0.102, 0.100),
            (0.04, -0.016, 1.730, 0.106, 0.104),
            (0.04, -0.020, 1.786, 0.081, 0.081),
            (0.04, -0.020, 1.818, 0.029, 0.032),
        ],
        k["cap"],
        14,
    )
    # The observed black nape sits outside the neck and ends at the back collar.
    zloft(
        m,
        [
            (0.04, -0.070, 1.495, 0.019, 0.011),
            (0.04, -0.079, 1.545, 0.038, 0.015),
            (0.04, -0.075, 1.640, 0.042, 0.015),
        ],
        k["hair"],
        8,
    )
    xs = (-0.025, 0.008, 0.040, 0.072, 0.105)
    rows = []
    for z, y in ((1.603, 0.051), (1.580, 0.073), (1.538, 0.072), (1.505, 0.047)):
        rows.append(
            [
                (
                    x,
                    y - 0.013 * abs((x - 0.04) / 0.065),
                    z - 0.006 * abs((x - 0.04) / 0.065),
                )
                for x in xs
            ]
        )
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            face(m, [a[i], b[i], b[i + 1], a[i + 1]], k["mask"])
    rim = (
        rows[0]
        + [r[-1] for r in rows[1:]]
        + rows[-1][-2::-1]
        + [r[0] for r in rows[-2:0:-1]]
    )
    back = [(x, y - 0.008, z) for x, y, z in rim]
    center = tuple(sum(p[j] for p in back) / len(back) for j in range(3))
    for i in range(len(rim)):
        j = (i + 1) % len(rim)
        face(m, [rim[i], rim[j], back[j], back[i]], k["mask"])
        face(m, [center, back[i], back[j]], k["mask"])
    for sign in (-1, 1):
        x = 0.04 + sign * 0.064
        pts = [
            (x, 0.035, 1.595),
            (0.04 + sign * 0.086, -0.018, 1.625),
            (0.04 + sign * 0.086, -0.043, 1.585),
            (x, 0.035, 1.520),
        ]
        for a, b in zip(pts, pts[1:]):
            m.segment(a, b, 0.0025, k["thread"], 4)
    # Thin rear mask band follows the cap/head contact, rather than floating paint.
    pts = [
        (
            0.04 + 0.085 * math.cos(t),
            -0.024 + 0.081 * math.sin(t),
            1.622 + 0.010 * math.sin(t),
        )
        for t in [math.pi + i * math.pi / 10 for i in range(11)]
    ]
    for a, b in zip(pts, pts[1:]):
        m.segment(a, b, 0.0025, k["thread"], 4)


def rotate(p, deg, dx=0, dy=0):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, y, z = p
    return (x * c - y * s + dx, x * s + y * c + dy, z)


def orient_closed(m):
    edges = {}
    adj = [set() for _ in m.faces]
    for i, (ps, k, uv) in enumerate(m.faces):
        for a, b in zip(ps, ps[1:] + ps[:1]):
            edges.setdefault(tuple(sorted((a, b))), []).append(i)
    for ids in edges.values():
        for i in ids:
            adj[i].update(j for j in ids if j != i)
    seen = set()
    for start in range(len(m.faces)):
        if start in seen:
            continue
        stack = [start]
        seen.add(start)
        ids = []
        while stack:
            i = stack.pop()
            ids.append(i)
            for j in adj[i]:
                if j not in seen:
                    seen.add(j)
                    stack.append(j)
        volume = 0
        for i in ids:
            ps, k, u = m.faces[i]
            for j in range(1, len(ps) - 1):
                volume += (
                    sum(ps[0][a] * cross(ps[j], ps[j + 1])[a] for a in range(3)) / 6
                )
        if volume < 0:
            for i in ids:
                ps, k, u = m.faces[i]
                m.faces[i] = (ps[::-1], k, u[::-1])


def textures(m, images, art):
    rois = {
        "cloth": (38, 101, 96, 229),
        "skin": (41, 96, 96, 161),
        "glove": (38, 136, 98, 178),
        "cap": (53, 81, 80, 104),
        "mask": (52, 98, 83, 113),
        "shoe": (47, 211, 90, 240),
    }
    for cat, box in rois.items():
        for idx in range(52, 56):
            key = PREFIX + cat + "_" + str(idx)
            if key in images:
                continue
            vals, pic = art[f"shisan_otherfurniture_{idx}"]
            a = Image.new("RGBA", (128, 256))
            a.alpha_composite(pic, (vals[4], vals[5]))
            a = a.crop(box)
            for y in range(a.height):
                for x in range(a.width):
                    r, g, b, alpha = a.getpixel((x, y))
                    keep = alpha >= 128
                    if cat == "cloth":
                        keep &= (
                            abs(r - g) < 18
                            and abs(g - b) < 23
                            and max(r, g, b) - min(r, g, b) < 27
                            and r < 205
                            and max(r, g, b) > 45
                        )
                    if cat == "cloth" and y + box[1] < 108 and 55 < x + box[0] < 79:
                        keep = False
                    elif cat == "skin":
                        keep &= r > g * 1.10 and r > b * 1.22 and r > 80
                    elif cat == "glove":
                        keep &= (
                            min(r, g, b) > 105
                            and r > b * 1.02
                            and abs(r - g) < 30
                            and r < g * 1.13
                            and g < b * 1.25
                        )
                    elif cat == "cap":
                        keep &= b > r * 1.12 and g > r * 1.03
                    elif cat == "mask":
                        keep &= min(r, g, b) > 110 and max(r, g, b) - min(r, g, b) < 45
                    elif cat == "shoe":
                        keep &= min(r, g, b) > 155 and max(r, g, b) - min(r, g, b) < 55
                    a.putpixel((x, y), (r, g, b, 255) if keep else COLORS[cat] + (255,))
            images[key] = a
    for fi, (ps, key, uv) in enumerate(m.faces):
        cat = key.removeprefix(PREFIX)
        if cat not in rois:
            continue
        normal = norm(
            cross(
                tuple(ps[1][j] - ps[0][j] for j in range(3)),
                tuple(ps[2][j] - ps[0][j] for j in range(3)),
            )
        )
        selected = max(
            range(52, 56),
            key=lambda i: sum(
                rotate(normal, POSES[i][0])[j] * (0.6123724357, 0.6123724357, 0.5)[j]
                for j in range(3)
            ),
        )
        deg, dx, dy = POSES[selected]
        x0, y0, x1, y1 = rois[cat]
        uv = []
        for p in ps:
            x, y, z = rotate(p, deg, dx, dy)
            px = 64 * (x - y) + 64
            py = 224 + 32 * (x + y) - 78.383666 * z
            uv.append(
                (
                    max(0, min(1, (px - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (py - y0) / (y1 - y0 - 1))),
                )
            )
        m.faces[fi] = (ps, PREFIX + cat + "_" + str(selected), uv)


def normals(m):
    ns = []
    shared = {}
    for i, (ps, key, uv) in enumerate(m.faces):
        n = norm(
            cross(
                tuple(ps[1][j] - ps[0][j] for j in range(3)),
                tuple(ps[2][j] - ps[0][j] for j in range(3)),
            )
        )
        ns.append(n)
        for p in ps:
            shared.setdefault(
                (p, key.rsplit("_", 1)[0] if key[-2:].isdigit() else key), []
            ).append(i)
    for i, (ps, key, uv) in enumerate(m.faces):
        cat = key.rsplit("_", 1)[0] if key[-2:].isdigit() else key
        out = []
        for p in ps:
            near = [
                ns[j]
                for j in shared[p, cat]
                if sum(ns[i][a] * ns[j][a] for a in range(3)) > 0.45
            ]
            out.append(norm(tuple(sum(n[a] for n in near) for a in range(3))))
        m.face_normals[i] = out


def canonical(images, art):
    ROOTS.clear()
    ENVELOPES.clear()
    k = {a: PREFIX + a for a in COLORS}
    for cat, rgb in COLORS.items():
        if k[cat] not in images:
            images[k[cat]] = Image.new("RGBA", (4, 4), rgb + (255,))
    m = Mesh()
    shirt(m, k)
    trousers(m, k)
    shoes(m, k)
    sleeve_and_arm(m, k, -1)
    sleeve_and_arm(m, k, 1)
    m = m.transformed(dy=-0.020)
    for test in ROOTS:
        test["points"] = [(x, y - 0.020, z) for x, y, z in test["points"]]
        if "ellipse" in test:
            x, y, rx, ry = test["ellipse"]
            test["ellipse"] = (x, y - 0.020, rx, ry)
        if "covered_edges" in test:
            test["covered_edges"] = [
                ((a[0], a[1] - 0.020, a[2]), (b[0], b[1] - 0.020, b[2]))
                for a, b in test["covered_edges"]
            ]
            h = test["hem"]
            test["hem"] = (h[0], h[1] - 0.020, h[2])
    for envelope in ENVELOPES:
        envelope["mesh"] = envelope["mesh"].transformed(dy=-0.020)
        envelope["bore"] = envelope["bore"].transformed(dy=-0.020)
    head(m, k)
    orient_closed(m)
    textures(m, images, art)
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    normals(out)
    return out


_CACHE = None


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original Institute Nurse source images required")
    global _CACHE
    if PREFIX + "cap_55" not in images:
        _CACHE = canonical(images, source_art)
    deg, dx, dy = POSES[int(name.rsplit("_", 1)[1])]
    return (
        _CACHE.transformed(deg, dx=dx, dy=dy),
        "Standing gray-scrub clinician with relaxed arms, shaped mask/cap, hollow fitted sleeves, contained skin roots, separate trousers/crotch and finite pale glove fingers/shoes",
    )
