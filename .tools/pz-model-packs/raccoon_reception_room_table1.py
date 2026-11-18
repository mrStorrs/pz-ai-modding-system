"""Source-shaped reception medicine-table vignette, built whole before partition."""

import math
from collections import deque, Counter
from PIL import Image
from model_geometry import Mesh
from mesh_clip import clean_polygon

P = "reception_room_table1_"
NAMES = ("shisan_rpd4_102", "shisan_rpd4_103")
K = 78.383666
TOP = 0.56
THICK = 0.044
CAM = (0.6123724357, 0.6123724357, 0.5)
HASHES = {
    "shisan_rpd4_102": "d8d401ec3f324693f9d5a7cb5a680f95934373d3a72c02ffebfa39573d9aee0c",
    "shisan_rpd4_103": "554430e6bad5f189e5738b4f0fcdbaf66ecfb4741fc66b48fed0368b5c8f39f6",
}
LONG = (0.97265625, -1.39453125)
L = math.hypot(*LONG)
A = (LONG[0] / L, LONG[1] / L)
B = (-A[1], A[0])
W = 0.58
Q = math.sqrt(0.5)
CAPS = [
    (26.2, 186.5, 0.12, 0.036),
    (33, 184.9, 0.135, 0.037),
    (24.6, 190.4, 0.11, 0.037),
    (35.8, 191.5, 0.10, 0.036),
    (43.2, 191.7, 0.08, 0.032),
    (47.7, 185.7, 0.11, 0.028),
    (53, 184.2, 0.14, 0.035),
    (57.5, 179.9, 0.16, 0.037),
    (52.7, 189.1, 0.10, 0.038),
    (61.8, 186.3, 0.12, 0.037),
    (60.6, 190.5, 0.10, 0.034),
    (67.6, 194.8, 0.085, 0.030),
    (68.5, 182.7, 0.14, 0.037),
    (72.2, 184.4, 0.12, 0.034),
    (74.5, 189.9, 0.10, 0.036),
    (76.6, 181.8, 0.135, 0.031),
    (78.4, 186.4, 0.11, 0.032),
]
BASE_Y = [
    194,
    192,
    200,
    200,
    198,
    193,
    191,
    188.8,
    198,
    194,
    199,
    200,
    190,
    195.5,
    199.5,
    190,
    196,
]
CAPS[6] = (53, 183, CAPS[6][2], CAPS[6][3])
CAPS[8] = (52.7, 188.3, CAPS[8][2], CAPS[8][3])
CAPS[9] = (61.8, 184.5, CAPS[9][2], CAPS[9][3])
CAPS = [(u, y, (ground - y) / K, r) for (u, y, h, r), ground in zip(CAPS, BASE_Y)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norm(v):
    d = math.sqrt(dot(v, v))
    assert d > 1e-12
    return tuple(x / d for x in v)


def normal(ps):
    return norm(
        cross(
            tuple(ps[1][j] - ps[0][j] for j in range(3)),
            tuple(ps[2][j] - ps[0][j] for j in range(3)),
        )
    )


def lift(u, py, z):
    d = (u - 128) / 64
    s = (py - 224 + K * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def project(p):
    x, y, z = p
    return (128 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


ORIGIN = lift(5.5, 179.9, TOP)


def point(a, b, z):
    return (
        ORIGIN[0] + A[0] * L * a + B[0] * W * b,
        ORIGIN[1] + A[1] * L * a + B[1] * W * b,
        z,
    )


def canvas(art):
    src = Image.new("RGBA", (256, 320))
    for n in NAMES:
        v, im = art[n]
        gy = 1 if n == NAMES[0] else 0
        src.alpha_composite(im, (v[4] + 64 - 64 * gy, v[5] + 32 * gy))
    return src


def geometry():
    m = Mesh()
    parts = []

    def record(start, label, parent=None, contact=None, owner=None):
        parts.append(
            {
                "label": label,
                "start": start,
                "end": len(m.faces),
                "parent": parent,
                "contact": contact,
                "owner": owner,
            }
        )
        return len(parts) - 1

    def loft(rows, key, label, parent=None, contact=None, owner=None, keys=None):
        start = len(m.faces)
        m.face(rows[0][::-1], key)
        m.face(rows[-1], key)
        for row, (a, b) in enumerate(zip(rows, rows[1:])):
            mat = keys[row] if keys else key
            for i in range(len(a)):
                j = (i + 1) % len(a)
                for ps in ([a[i], a[j], b[j]], [a[i], b[j], b[i]]):
                    m.face(ps, mat)
        return record(start, label, parent, contact, owner)

    def slab(a0, a1, b0, b1, z0, z1, key, label, parent=None, contact=None, owner=None):
        rows = [
            [point(a, b, z) for a, b in [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]]
            for z in [z0, z1]
        ]
        return loft(rows, key, label, parent, contact, owner)

    def tube(path, r, key, label, parent=None, owner=None, sides=8, steps=2):
        old = path
        path = []
        for i in range(len(old) - 1):
            a, b, c, d = (
                old[max(0, i - 1)],
                old[i],
                old[i + 1],
                old[min(len(old) - 1, i + 2)],
            )
            for k in range(steps):
                t = k / steps
                path.append(
                    tuple(
                        0.5
                        * (
                            2 * b[j]
                            + (-a[j] + c[j]) * t
                            + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                            + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t * t * t
                        )
                        for j in range(3)
                    )
                )
        path.append(old[-1])
        rows = []
        last = None
        for i, p in enumerate(path):
            a = path[max(0, i - 1)]
            b = path[min(len(path) - 1, i + 1)]
            axis = norm(tuple(b[j] - a[j] for j in range(3)))
            if last is None:
                u = norm(cross(axis, (1, 0, 0) if abs(axis[0]) < 0.9 else (0, 1, 0)))
            else:
                u = norm(tuple(last[j] - axis[j] * dot(last, axis) for j in range(3)))
            v = cross(axis, u)
            last = u
            row = [
                tuple(
                    p[j]
                    + r
                    * (
                        u[j] * math.cos(k * math.tau / sides)
                        + v[j] * math.sin(k * math.tau / sides)
                    )
                    for j in range(3)
                )
                for k in range(sides)
            ]
            if abs(p[2]) < 1e-10:
                row = [(x, y, 0) for x, y, z in row]
            rows.append(row)
        index = loft(
            rows,
            key,
            label,
            parent,
            path[-1] if parent is not None and abs(path[0][2]) < 1e-9 else path[0],
            owner,
        )
        parts[index]["endpoints"] = [path[0], path[-1]]
        parts[index]["center_path"] = path
        return index

    def lathe(
        cx, cy, profile, key, label, parent=None, owner=None, sides=10, keys=None
    ):
        rows = [
            [
                (
                    cx + r * math.cos(i * math.tau / sides),
                    cy + r * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
            for r, z in profile
        ]
        return loft(
            rows, key, label, parent, (cx, cy, profile[0][1] + 0.0004), owner, keys
        )

    # One physical slab and a supported tubular frame.
    table = slab(0, 1, 0, 1, TOP - THICK, TOP, "wood_top", "wood tabletop")
    starts = [
        point(0.10, 0.10, TOP - THICK + 0.004),
        point(0.10, 0.90, TOP - THICK + 0.004),
        point(0.91, 0.10, TOP - THICK + 0.004),
        point(0.91, 0.90, TOP - THICK + 0.004),
    ]
    feet = [lift(20, 230, 0), lift(26, 248, 0), lift(146, 218, 0), lift(151, 241, 0)]
    legs = []
    for i, (a, b) in enumerate(zip(starts, feet)):
        mid = tuple((a[j] + b[j]) / 2 for j in range(3))
        legs.append(
            tube(
                [a, mid, b],
                0.018,
                "table_metal",
                "table leg " + str(i),
                table,
                0 if i < 2 else 1,
            )
        )

    def leg_center(index, z):
        a, b = starts[index], feet[index]
        t = (a[2] - z) / a[2]
        return tuple(a[j] + t * (b[j] - a[j]) for j in range(3))

    for side in [0, 1]:
        first, last = side, side + 2
        path = [leg_center(first, TOP - 0.155), leg_center(last, TOP - 0.155)]
        if side == 1:
            path.insert(1, lift(135, 205, TOP - 0.155))
        index = tube(path, 0.014, "table_metal", "long under-slab rail", legs[first])
        parts[index]["extra"] = [(legs[last], parts[index]["endpoints"][-1])]
    for index in [0, 2]:
        bar = tube(
            [leg_center(index, TOP - 0.155), leg_center(index + 1, TOP - 0.155)],
            0.012,
            "table_metal",
            "end support rail",
            legs[index],
            0 if index == 0 else 1,
        )
        parts[bar]["extra"] = [(legs[index + 1], parts[bar]["endpoints"][-1])]
    # Individual original standing containers; cap positions determine their supported bases.
    for i, (u, y, h, r) in enumerate(CAPS):
        cx, cy, z = lift(u, y, TOP + h)
        label = "paper" if i not in [4, 10] else "olive" if i == 10 else "amber"
        profile = [
            (r * 0.88, TOP - 0.001),
            (r * 0.92, TOP + 0.008),
            (r * 0.92, TOP + h - 0.035),
            (r * 0.75, TOP + h - 0.025),
            (r * 0.75, TOP + h - 0.015),
            (r, TOP + h - 0.014),
            (r, TOP + h),
        ]
        lathe(
            cx,
            cy,
            profile,
            "cap",
            "white-cap medicine vessel " + str(i),
            table,
            0,
            8,
            [label, label, "amber", "amber", "cap", "cap"],
        )
    for i, (u, y, h) in enumerate([(82, 177, 0.19), (86, 181, 0.18), (92, 177, 0.19)]):
        cx, cy, z = lift(u, y, TOP + h)
        r = 0.022
        profile = [
            (r * 0.9, TOP - 0.001),
            (r, TOP + 0.008),
            (r, TOP + 0.074),
            (r, TOP + 0.108),
            (r * 0.65, TOP + 0.125),
            (r * 0.42, TOP + h - 0.023),
            (r * 0.48, TOP + h - 0.020),
            (r * 0.48, TOP + h),
        ]
        lathe(
            cx,
            cy,
            profile,
            "cap_tan",
            "narrow amber medicine bottle " + str(i),
            table,
            0,
            8,
            ["amber", "paper", "amber", "amber", "amber", "cap_tan", "cap_tan"],
        )
    # Thermos with a real attached handle, plus the observed loose tabletop pieces.
    tx, ty, z = lift(132, 153, TOP + 0.315)
    thermos = lathe(
        tx,
        ty,
        [
            (0.049, TOP - 0.001),
            (0.055, TOP + 0.015),
            (0.055, TOP + 0.045),
            (0.055, TOP + 0.155),
            (0.061, TOP + 0.168),
            (0.062, TOP + 0.196),
            (0.045, TOP + 0.205),
        ],
        "black",
        "closed thermos",
        table,
        1,
        16,
        ["black", "thermos_white", "thermos_white", "black", "black", "black"],
    )
    handle = [
        (tx - Q * d, ty + Q * d, TOP + h)
        for d, h in [(0.043, 0.15), (0.080, 0.14), (0.09, 0.065), (0.043, 0.045)]
    ]
    handle_index = tube(handle, 0.009, "black", "thermos handle", thermos, 1, 8, 3)
    parts[handle_index]["extra"] = [(thermos, handle[-1])]
    # Sideways amber container with its observed white band and cap.
    center = lift(113, 174, TOP + 0.0225)
    axis = norm((0.934, -0.359, 0))
    uvec = (0, 0, 1)
    vvec = cross(axis, uvec)
    rows = []
    for pos, r in [
        (-0.07, 0.019),
        (-0.05, 0.023),
        (-0.025, 0.023),
        (0.035, 0.023),
        (0.06, 0.015),
        (0.075, 0.011),
    ]:
        rows.append(
            [
                tuple(
                    center[j]
                    + axis[j] * pos
                    + r
                    * (
                        uvec[j] * math.cos(k * math.tau / 10)
                        + vvec[j] * math.sin(k * math.tau / 10)
                    )
                    for j in range(3)
                )
                for k in range(10)
            ]
        )
    loft(
        rows,
        "paper",
        "sideways small medicine container",
        table,
        (center[0], center[1], TOP - 0.0002),
        1,
        ["paper", "paper", "amber", "amber", "cap_tan"],
    )
    p0 = lift(120, 178, TOP + 0.004)
    p1 = lift(122, 173, TOP + 0.075)
    p2 = lift(122, 167, TOP + 0.12)
    piece = tube(
        [p0, p1, p2], 0.018, "cloth", "upright folded white piece", table, 1, 8, 2
    )
    parts[piece]["contact"] = (p0[0] + 0.013, p0[1] - 0.003, TOP - 0.0003)
    cx, cy, cz = lift(140, 179, TOP + 0.022)
    start = len(m.faces)
    m.ellipsoid(cx, cy, cz, 0.045, 0.025, 0.023, "cloth", 12, 4)
    record(start, "loose white folded piece", table, (cx, cy, TOP - 0.0004), 1)
    # Folding chair: full back frame, separate rear legs, two depth-separated lower rails.
    DROP = 1.5 / K
    cc = lift(57.5, 272.5, 0)
    CA = (0.771, -0.63685)
    CB = (0.63685, 0.771)

    def chair(s, d, z):
        return (
            cc[0] + CA[0] * s + CB[0] * d,
            cc[1] + CA[1] * s + CB[1] * d,
            max(0, z - DROP) if z else 0,
        )

    framepath = [
        chair(-0.235, 0, 0),
        chair(-0.235, 0, 0.35),
        chair(-0.235, -0.02, 0.75),
        chair(-0.21, -0.03, 0.815),
        chair(0, -0.03, 0.815),
        chair(0.21, -0.03, 0.815),
        chair(0.235, -0.02, 0.75),
        chair(0.235, 0, 0.35),
        chair(0.235, 0, 0),
    ]
    frame = tube(
        framepath,
        0.012,
        "chair_metal",
        "continuous chair back and near leg frame",
        owner=0,
        steps=2,
    )
    rearlegs = []
    for s in [-0.235, 0.235]:
        rearlegs.append(
            tube(
                [
                    chair(s - 0.03049, -0.32, 0),
                    chair(s - 0.015, -0.21, 0.24),
                    chair(s, -0.005, 0.45),
                ],
                0.011,
                "chair_metal",
                "chair rear folding leg",
                frame,
                0,
                8,
                2,
            )
        )
    nearbar = tube(
        [chair(-0.235, 0, 0.159), chair(0.235, 0, 0.159)],
        0.0072,
        "chair_metal",
        "near lower chair rail",
        frame,
        0,
    )
    parts[nearbar]["extra"] = [(frame, parts[nearbar]["endpoints"][-1])]

    def rear_center(index, z):
        path = parts[index]["center_path"]
        for a, b in zip(path, path[1:]):
            if a[2] <= z <= b[2]:
                t = (z - a[2]) / (b[2] - a[2])
                return tuple(a[j] + t * (b[j] - a[j]) for j in range(3))
        raise ValueError("Rear frame height outside support")

    farbar = tube(
        [rear_center(index, 0.195 - DROP) for index in rearlegs],
        0.0072,
        "chair_metal",
        "far lower chair rail",
        rearlegs[0],
        0,
    )
    parts[farbar]["extra"] = [(rearlegs[1], parts[farbar]["endpoints"][-1])]
    for x, y, z, parent in [
        (*chair(-0.235, 0, 0), frame),
        (*chair(0.235, 0, 0), frame),
        (*chair(-0.235 - 0.03049, -0.32, 0), rearlegs[0]),
        (*chair(0.235 - 0.03049, -0.32, 0), rearlegs[1]),
    ]:
        lathe(
            x,
            y,
            [(0.014, 0), (0.014, 0.022), (0.012, 0.027)],
            "foot",
            "dark chair foot tip",
            parent,
            0,
            8,
        )
    # Rounded finite black back panel, with clean fabric on the unseen face.
    outline = [
        (-0.205, 0.445),
        (0.205, 0.445),
        (0.226, 0.46),
        (0.226, 0.77),
        (0.202, 0.792),
        (-0.202, 0.792),
        (-0.226, 0.77),
        (-0.226, 0.46),
    ]
    front = [
        chair(s, 0.003 - 0.025 * (z - 0.445) / (0.792 - 0.445), z) for s, z in outline
    ]
    back = [(x - CB[0] * 0.018, y - CB[1] * 0.018, z) for x, y, z in front]
    start = len(m.faces)
    m.face(front[::-1], "chair_black")
    m.face(back, "chair_black")
    for i in range(len(front)):
        j = (i + 1) % len(front)
        m.face([front[i], front[j], back[j], back[i]], "chair_black")
    panel = record(
        start, "rounded black chair back panel", frame, chair(-0.2257, -0.0185, 0.72), 0
    )
    parts[panel]["extra"] = [(frame, chair(0.2257, -0.0185, 0.72))]
    seatrows = []
    for z in [0.423, 0.451]:
        seatrows.append(
            [
                chair(s, d, z)
                for s, d in [
                    (-0.23, -0.34),
                    (0.23, -0.34),
                    (0.23, 0.003),
                    (-0.23, 0.003),
                ]
            ]
        )
    seat = loft(
        seatrows,
        "chair_black",
        "black chair seat",
        frame,
        chair(-0.2297, -0.004, 0.44),
        0,
    )
    parts[seat]["extra"] = [(frame, chair(0.2297, -0.004, 0.44))]
    # Soft cream/blue container under the right end, shaped corners and a folded upper rim.
    bc = point(0.765, 0.78, 0)
    rows = []
    sides = 20
    for z, scale in [
        (0, 0.90),
        (0.025, 1),
        (0.10, 1),
        (0.115, 1),
        (0.25, 0.97),
        (0.28, 0.94),
        (0.295, 0.83),
    ]:
        row = []
        for i in range(sides):
            t = i * math.tau / sides
            x = 0.251 * math.copysign(abs(math.cos(t)) ** 0.18, math.cos(t)) * scale
            y = 0.16 * math.copysign(abs(math.sin(t)) ** 0.18, math.sin(t)) * scale
            zz = z + (0.008 * math.sin(3 * t) if z > 0.20 else 0)
            row.append((bc[0] + A[0] * x + B[0] * y, bc[1] + A[1] * x + B[1] * y, zz))
        rows.append(row)
    bag = loft(
        rows,
        "bag_top",
        "soft cream-blue under-table container",
        owner=1,
        keys=[
            "bag_lower",
            "bag_lower",
            "bag_lower",
            "bag_upper",
            "bag_upper",
            "bag_top",
        ],
    )
    # One connected finite sheet, including its hanging corner strip.
    verts = []
    faces = []
    ts = [0.12, 0.35, 0.78, 1.02]
    amin = [0.89, 0.85, 0.87, 0.98]
    amax = [0.99, 1.015, 1.025, 1.015]
    for i in range(3):
        for j, t in enumerate(ts):
            a = amin[j] + i / 2 * (amax[j] - amin[j])
            verts.append(
                point(a, t, TOP + 0.0015 + 0.001 * math.sin(i * 1.7 + j * 0.8))
            )
    for i in range(2):
        for j in range(3):
            a = i * 4 + j
            b = a + 4
            faces.extend([(a, b, b + 1), (a, b + 1, a + 1)])
    previous = [10, 11]
    for drop, shift in [(0.10, 0.008), (0.23, 0.016), (0.34, -0.004)]:
        current = []
        for j in [2, 3]:
            current.append(len(verts))
            verts.append(point(amax[j] + shift, ts[j], TOP - drop))
        a, b = previous
        c, d = current
        faces.extend([(a, c, d), (a, d, b)])
        previous = current
    normals = [[0.0, 0.0, 0.0] for p in verts]
    for ids in faces:
        nn = normal([verts[i] for i in ids])
        for i in ids:
            for j in range(3):
                normals[i][j] += nn[j]
    normals = [norm(n) for n in normals]
    lower = [
        tuple(p[j] - 0.0024 * normals[i][j] for j in range(3))
        for i, p in enumerate(verts)
    ]
    start = len(m.faces)
    edges = Counter()
    for ids in faces:
        m.face([verts[i] for i in ids], "cloth")
        m.face([lower[i] for i in ids[::-1]], "cloth")
        for a, b in zip(ids, ids[1:] + ids[:1]):
            edges[a, b] += 1
    for (a, b), count in edges.items():
        if not edges[b, a]:
            m.face([verts[a], lower[a], lower[b], verts[b]], "cloth")
    record(
        start,
        "connected folded tabletop cloth and hanging strip",
        table,
        point(0.94, 0.45, TOP - 0.0003),
        1,
    )
    m.smooth(
        {
            "amber",
            "paper",
            "cap",
            "cap_tan",
            "olive",
            "thermos_white",
            "black",
            "table_metal",
            "chair_metal",
            "cloth",
            "bag_lower",
            "bag_upper",
            "bag_top",
        }
    )
    for fi, (ps, key, uv) in enumerate(m.faces):
        nn = normal(ps)
        if (
            fi not in m.face_normals
            or len(ps) > 3
            or any(dot(nn, n) < 0.08 for n in m.face_normals[fi])
        ):
            m.face_normals[fi] = [nn] * len(ps)
    m.parts = parts
    return m


# Source finishes are restricted to their own physical surface and color class.
def bilinear(src, u, v):
    u -= 0.5
    v -= 0.5
    x = math.floor(u)
    y = math.floor(v)
    fx = u - x
    fy = v - y
    out = [0.0, 0.0, 0.0, 0.0]
    for dx, dy, w in [
        (0, 0, (1 - fx) * (1 - fy)),
        (1, 0, fx * (1 - fy)),
        (0, 1, (1 - fx) * fy),
        (1, 1, fx * fy),
    ]:
        if 0 <= x + dx < 256 and 0 <= y + dy < 320:
            c = src.getpixel((x + dx, y + dy))
            for j in range(4):
                out[j] += c[j] * w
    return out


def raster_labels(m):
    depth = [-1e9] * (256 * 320)
    labels = [""] * (256 * 320)
    for ps, key, uv in m.faces:
        if dot(normal(ps), CAM) <= 0:
            continue
        group = (
            "wood"
            if key == "wood_top" and normal(ps)[2] > 0.5
            else (
                "bag"
                if key.startswith("bag_")
                else (
                    "chair"
                    if key == "chair_black"
                    else "cloth" if key == "cloth" else key
                )
            )
        )
        pp = [project(p) + (dot(p, CAM),) for p in ps]
        for j in range(1, len(pp) - 1):
            a, b, c = pp[0], pp[j], pp[j + 1]
            ax, ay, az = a
            bx, by, bz = b
            cx, cy, cz = c
            den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(den) < 1e-10:
                continue
            for y in range(
                max(0, int(min(ay, by, cy))), min(320, int(max(ay, by, cy)) + 1)
            ):
                for x in range(
                    max(0, int(min(ax, bx, cx))), min(256, int(max(ax, bx, cx)) + 1)
                ):
                    aa = ((by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)) / den
                    bb = ((cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)) / den
                    cc = 1 - aa - bb
                    if min(aa, bb, cc) < 0:
                        continue
                    z = aa * az + bb * bz + cc * cz
                    i = y * 256 + x
                    if z > depth[i]:
                        depth[i] = z
                        labels[i] = group
    return labels


def prepare(images, art):
    if P + "wood_top" in images:
        return
    src = canvas(art)
    labels = raster_labels(geometry())
    colors = {
        "table_metal": (125, 131, 119),
        "chair_metal": (222, 212, 184),
        "amber": (83, 35, 24),
        "paper": (221, 229, 216),
        "cap": (242, 246, 235),
        "cap_tan": (196, 183, 129),
        "olive": (122, 113, 76),
        "thermos_white": (215, 225, 211),
        "black": (19, 24, 23),
        "foot": (39, 35, 29),
        "cloth_back": (198, 202, 190),
        "bag_lower_back": (71, 103, 116),
        "bag_upper_back": (204, 192, 137),
        "bag_top_back": (214, 207, 161),
    }
    palette = {key: [] for key in colors}
    for y in range(320):
        for x in range(256):
            key = labels[y * 256 + x]
            r, g, b, a = src.getpixel((x, y))
            valid = a >= 64
            if key == "cap":
                valid = (
                    valid and min(r, g, b) > 135 and max(r, g, b) - min(r, g, b) < 55
                )
            elif key == "paper":
                valid = (
                    valid and min(r, g, b) > 100 and max(r, g, b) - min(r, g, b) < 60
                )
            elif key == "amber":
                valid = valid and r > g * 1.3 and r > b * 1.5 and r < 180
            elif key == "cap_tan":
                valid = valid and r > 80 and r > g * 0.95 and g > b * 1.15
            elif key == "olive":
                valid = valid and 50 < r < 160 and g > b * 1.1
            elif key == "chair_metal":
                valid = valid and min(r, g, b) > 85 and max(r, g, b) - min(r, g, b) < 75
            elif key == "table_metal":
                valid = (
                    valid
                    and 45 < max(r, g, b) < 190
                    and max(r, g, b) - min(r, g, b) < 45
                )
            elif key == "thermos_white":
                valid = (
                    valid and min(r, g, b) > 125 and max(r, g, b) - min(r, g, b) < 55
                )
            elif key == "black":
                valid = valid and max(r, g, b) < 65
            else:
                valid = False
            if valid and key in palette:
                palette[key].append((r, g, b))
    for key, cs in palette.items():
        if cs:
            shade = 0.953 if key == "cap" else 0.82
            colors[key] = tuple(
                min(255, round(sum(c[j] for c in cs) / len(cs) / shade))
                for j in range(3)
            )
    for key, rgb in colors.items():
        images[P + key] = Image.new("RGBA", (1, 1), rgb + (255,))
    specs = {
        "wood_top": ((128, 48), lambda u, v: point(u, v, TOP), "wood"),
        "wood_edge": ((128, 8), lambda u, v: point(u, 1, TOP - THICK * v), "wood"),
        "chair_black": ((48, 48), None, "black"),
        "cloth": ((48, 48), None, "cloth"),
        "bag_lower": ((64, 48), None, "bag"),
        "bag_upper": ((64, 48), None, "bag"),
        "bag_top": ((64, 48), None, "bag"),
    }
    for key, (size, mapper, kind) in specs.items():
        w, h = size
        values = {}
        queue = deque()
        box = (
            (30, 204, 84, 244)
            if kind == "black"
            else (132, 162, 175, 223) if kind == "cloth" else (103, 203, 156, 243)
        )
        for y in range(h):
            for x in range(w):
                u = (x + 0.5) / w
                v = (y + 0.5) / h
                if mapper:
                    pp = project(mapper(u, v))
                    c = bilinear(src, *pp)
                else:
                    pp = (
                        box[0] + u * (box[2] - box[0]),
                        box[1] + v * (box[3] - box[1]),
                    )
                    c = bilinear(src, *pp)
                r, g, b, a = c
                px, py = map(int, pp)
                valid = (
                    a >= 32
                    and 0 <= px < 256
                    and 0 <= py < 320
                    and (
                        labels[py * 256 + px] == ("chair" if kind == "black" else kind)
                        or key == "wood_edge"
                    )
                )
                if kind == "wood":
                    valid = (
                        valid
                        and r > g * 1.14
                        and r > b * 1.28
                        and r > 40
                        and not (18 < pp[0] < 98 and 172 < pp[1] < 202)
                        and not (105 < pp[0] < 142 and pp[1] < 184)
                        and not (pp[0] > 132 and pp[1] < 198)
                    )
                elif kind == "black":
                    valid = valid and max(r, g, b) < 65
                elif kind == "cloth":
                    valid = (
                        valid
                        and min(r, g, b) > 100
                        and max(r, g, b) - min(r, g, b) < 55
                    )
                elif kind == "bag":
                    valid = valid and (
                        (b > r * 1.05 and g > r * 1.1)
                        or (r > g * 0.98 and g > b * 1.02)
                    )
                if valid:
                    values[x, y] = tuple(
                        min(255, round(q / (0.953 if key == "wood_top" else 0.82)))
                        for q in c[:3]
                    ) + (255,)
                    queue.append((x, y))
        assert values, key
        while queue:
            x, y = queue.popleft()
            for q in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]:
                if 0 <= q[0] < w and 0 <= q[1] < h and q not in values:
                    values[q] = values[x, y]
                    queue.append(q)
        tex = Image.new("RGBA", size)
        tex.putdata([values[x, y] for y in range(h) for x in range(w)])
        images[P + key] = tex
    images[P + "wood_back"] = images[P + "wood_edge"].copy()
    images[P + "wood_top"].info["palette_samples"] = {
        key: len(cs) for key, cs in palette.items()
    }


def whole(images, art):
    prepare(images, art)
    m = geometry()
    out = Mesh()
    for fi, (ps, key, uv) in enumerate(m.faces):
        material = key
        if key == "wood_top":
            nn = normal(ps)
            if nn[2] > 0.5:
                uv = [
                    (
                        dot((x - ORIGIN[0], y - ORIGIN[1]), A) / L,
                        dot((x - ORIGIN[0], y - ORIGIN[1]), B) / W,
                    )
                    for x, y, z in ps
                ]
            elif nn[2] < -0.5:
                material = "wood_back"
                uv = [(0.5, 0.5)] * len(ps)
            else:
                material = "wood_edge"
                uv = [
                    (dot((x - ORIGIN[0], y - ORIGIN[1]), A) / L, (TOP - z) / THICK)
                    for x, y, z in ps
                ]
        elif key in ["chair_black", "cloth", "bag_lower", "bag_upper", "bag_top"]:
            box = (
                (30, 204, 84, 244)
                if key == "chair_black"
                else (132, 162, 175, 223) if key == "cloth" else (103, 203, 156, 243)
            )
            if key == "cloth" and dot(normal(ps), CAM) < 0:
                material = "cloth_back"
            elif key.startswith("bag_") and dot(normal(ps), CAM) < 0:
                material = key + "_back"
            uv = [
                (
                    max(0, min(1, (project(p)[0] - box[0]) / (box[2] - box[0]))),
                    max(0, min(1, (project(p)[1] - box[1]) / (box[3] - box[1]))),
                )
                for p in ps
            ]
        else:
            uv = [(0.5, 0.5)] * len(ps)
        out.face(
            ps,
            P + material,
            [(max(0, min(1, u)), max(0, min(1, v))) for u, v in uv],
            m.face_normals[fi],
        )
    out.parts = m.parts
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == HASHES[name], "Original source drift"
    assert source_art and all(n in source_art for n in NAMES)
    for n in NAMES:
        assert art_hash(*source_art[n]) == HASHES[n], "Context source drift"
    rear = name == NAMES[0]
    assert props["Facing"] == "E" and props["SpriteGridPos"] == (
        "0,1" if rear else "0,0"
    )
    m = whole(images, source_art)
    out = Mesh()

    def clipped(vertices):
        nx, ny, limit = (1, -1, -0.4765625) if rear else (-1, 1, 0.4765625)
        result = []
        prev = vertices[-1]
        before = nx * prev[0][0] + ny * prev[0][1] - limit
        for cur in vertices:
            after = nx * cur[0][0] + ny * cur[0][1] - limit
            if (before <= 0) != (after <= 0):
                t = before / (before - after)
                result.append(
                    (
                        tuple(
                            prev[0][j] + t * (cur[0][j] - prev[0][j]) for j in range(3)
                        ),
                        tuple(
                            prev[1][j] + t * (cur[1][j] - prev[1][j]) for j in range(5)
                        ),
                    )
                )
            if after <= 0:
                result.append(cur)
            prev = cur
            before = after
        return result

    for part in m.parts:
        if part["owner"] is not None and rear != (part["owner"] == 0):
            continue
        for fi in range(part["start"], part["end"]):
            ps, key, uv = m.faces[fi]
            ns = m.face_normals[fi]
            for fan in range(1, len(ps) - 1):
                ids = [0, fan, fan + 1]
                verts = [(ps[j], tuple(uv[j]) + tuple(ns[j])) for j in ids]
                if part["owner"] is None:
                    verts = clipped(verts)
                verts = clean_polygon(verts)
                if len(verts) < 3:
                    continue
                points = [(p[0], p[1] - (1 if rear else 0), p[2]) for p, a in verts]
                attrs = [a for p, a in verts]
                for j in range(1, len(points) - 1):
                    ids = [0, j, j + 1]
                    tri = [points[k] for k in ids]
                    nn = normal(tri)
                    normals = [norm(attrs[k][2:]) for k in ids]
                    if any(dot(nn, n) < 0.08 for n in normals):
                        normals = [nn] * 3
                    out.face(tri, key, [attrs[k][:2] for k in ids], normals)
    assert out.triangles() <= 5000, out.triangles()
    return (
        out,
        "Whole original medicine table vignette: wood slab/metal frame, twenty standing medicine vessels, thermos and loose pieces, connected draped white sheet, black folding chair and cream-blue soft container; exclusively partitioned source sections",
    )
