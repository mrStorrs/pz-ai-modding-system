"""Articulated gold bartender robot with a source-finished apron and held green bottle."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_bar_7"}
PREFIX = "bar_robot_"
K = 78.383666
R = (0.819152, -0.573576)
F = (0.573576, 0.819152)
CENTER = (0.03, 0.06)
HR = (0.990268, -0.139173)
HF = (0.139173, 0.990268)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def point(r, f, z):
    return (CENTER[0] + R[0] * r + F[0] * f, CENTER[1] + R[1] * r + F[1] * f, z)


def headpoint(r, f, z):
    t = max(0, (z - 1.43) / 0.14)
    f -= 0.07 * t
    z -= 0.055 * t
    return (HR[0] * r + HF[0] * f, 0.09 + HR[1] * r + HF[1] * f, z)


def unproject(px, py, z):
    s = (py - 224 + K * z) / 32
    d = (px - 64) / 64
    return ((s + d) / 2, (s - d) / 2, z)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normalized(v):
    l = math.sqrt(dot(v, v))
    return tuple(x / l for x in v)


def inside(p, poly):
    n = 0
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            n += 1
    return bool(n % 2)


def apron_point(u, z, back=False):
    t = (z - 0.60) / 0.35
    width = 0.20 - 0.05 * t
    fb = 0.04 + 0.02 * t
    amp = 0.20 - 0.06 * t
    # Source rectification follows the same finite facets as the cloth geometry.
    samples = [-1 + i / 4 for i in range(9)]
    j = min(7, max(0, int((u + 1) * 4)))
    a, b = samples[j], samples[j + 1]
    q = (u - a) / (b - a)
    curve = math.sqrt(max(0, 1 - a * a)) * (1 - q) + math.sqrt(max(0, 1 - b * b)) * q
    lift = (0.085 * max(0, -u) ** 2 + 0.025 * max(0, u) ** 2) * (1 - t) ** 2
    return point(width * u, fb + amp * curve - (0.007 if back else 0), z + lift)


def materials(images, art):
    if PREFIX + "apron" in images:
        return
    v, im = art["shisan_bar_7"]
    source = Image.new("RGBA", (128, 256))
    source.alpha_composite(im, (v[4], v[5]))
    colors = {
        "gold": (157, 113, 37),
        "goldlight": (199, 169, 88),
        "bronze": (113, 76, 27),
        "black": (27, 30, 28),
        "dark": (16, 21, 20),
        "steel": (139, 148, 143),
        "silver": (190, 197, 181),
        "red": (144, 36, 20),
        "pink": (138, 45, 81),
        "green": (14, 57, 18),
        "patina": (33, 62, 36),
        "clothback": (121, 119, 108),
        "visor": (34, 27, 24),
        "darksteel": (52, 60, 55),
        "orange": (160, 76, 19),
    }
    for key, c in colors.items():
        images[PREFIX + key] = Image.new("RGBA", (4, 4), c + (255,))
    tex = Image.new("RGBA", (64, 64))
    data = []
    seeds = []
    for v in range(64):
        for u in range(64):
            p = apron_point(-1 + 2 * (u + 0.5) / 64, 0.95 - 0.35 * (v + 0.5) / 64)
            px, py = project(p)
            col = source.getpixel((round(px), round(py)))
            good = (
                col[3] > 220
                and max(col[:3]) - min(col[:3]) < 38
                and min(col[:3]) > 65
                and not (54 <= px <= 70 and 151 <= py <= 175)
                and p[2] < 0.90
            )
            data.append(col[:3] if good else None)
            if good:
                seeds.append(col[:3])
    assert seeds
    base = tuple(sorted(c[j] for c in seeds)[len(seeds) // 2] for j in range(3))
    tex.putdata([(c or base) + (255,) for c in data])
    tex.info["seed_count"] = len(seeds)
    tex.info["domain"] = (
        "actual apron facets only; foreground bottle/hand explicitly excluded"
    )
    images[PREFIX + "apron"] = tex
    images[PREFIX + "bottle"] = Image.new("RGBA", (32, 48), (6, 43, 12, 255))
    tex = images[PREFIX + "bottle"]
    count = 0
    for v in range(48):
        z = 0.83 + 0.25 * (1 - (v + 0.5) / 48)
        rad = 0.030 if z < 1.0 else 0.013
        for u in range(32):
            a = (u + 0.5) / 32 * math.tau
            p = point(
                0.015 + 0.025 * (z - 0.83) / 0.25 + rad * math.cos(a),
                0.27 + rad * math.sin(a),
                z,
            )
            px, py = project(p)
            col = source.getpixel((round(px), round(py)))
            if col[3] > 220 and col[1] > col[0] * 1.12 and col[1] > col[2] * 1.12:
                tex.putpixel((u, v), col[:3] + (255,))
                count += 1
    tex.info["seed_count"] = count
    tex.info["domain"] = "physical bottle green pixels only; gold gripper rejected"


def whole_mesh(images):
    m = Mesh()

    def face(ps, key, uv=None):
        if key in ("apron", "clothback", "visor"):
            ps = ps[::-1]
            uv = uv[::-1] if uv else None
        if (
            len(ps) == 4
            and abs(
                dot(
                    cross(
                        tuple(ps[1][j] - ps[0][j] for j in range(3)),
                        tuple(ps[2][j] - ps[0][j] for j in range(3)),
                    ),
                    tuple(ps[3][j] - ps[0][j] for j in range(3)),
                )
            )
            > 1e-10
        ):
            for ids in ((0, 1, 2), (0, 2, 3)):
                m.face(
                    [ps[j] for j in ids],
                    PREFIX + key,
                    [uv[j] for j in ids] if uv else None,
                )
        else:
            m.face(ps, PREFIX + key, uv)

    def add(q):
        m.add(q)

    def local_box(r0, r1, f0, f1, z0, z1, key, mapper=point):
        q = Mesh()
        q.box(r0, r1, f0, f1, z0, z1, PREFIX + key)
        for ps, ma, uv in q.faces:
            face([mapper(*p) for p in ps], key, [(0, 1), (1, 1), (1, 0), (0, 0)])

    def ell(p, rx, ry, rz, key, s=10, rings=4):
        q = Mesh()
        q.ellipsoid(*p, rx, ry, rz, PREFIX + key, s, rings)
        q.smooth({PREFIX + key})
        m.add(q)

    def bone(a, b, r, key, s=8):
        q = Mesh()
        q.segment(a, b, r, PREFIX + key, s)
        q.smooth({PREFIX + key})
        m.add(q)

    def local_bone(a, b, r, key, s=8):
        bone(point(*a), point(*b), r, key, s)

    def sleeve(a, b, r, key):
        aa = point(*a)
        bb = point(*b)
        d = [bb[j] - aa[j] for j in range(3)]
        bone(aa, bb, r * 0.72, "black")
        bone(
            tuple(aa[j] + 0.13 * d[j] for j in range(3)),
            tuple(aa[j] + 0.86 * d[j] for j in range(3)),
            r,
            key,
        )

    def ellipse_ring(rr, ff, z, tube, key, n=16):
        start = len(m.faces)
        rows = []
        for j in range(n):
            a = j * math.tau / n
            normal = normalized((math.cos(a) / rr, math.sin(a) / ff, 0))
            rows.append(
                [
                    point(
                        rr * math.cos(a) + tube * normal[0] * math.cos(k * math.pi / 2),
                        ff * math.sin(a) + tube * normal[1] * math.cos(k * math.pi / 2),
                        z + tube * math.sin(k * math.pi / 2),
                    )
                    for k in range(4)
                ]
            )
        for j in range(n):
            for k in range(4):
                face(
                    [
                        rows[j][k],
                        rows[(j + 1) % n][k],
                        rows[(j + 1) % n][(k + 1) % 4],
                        rows[j][(k + 1) % 4],
                    ],
                    key,
                )
        q = Mesh()
        q.faces = m.faces[start:]
        q.smooth({PREFIX + key})
        m.face_normals.update({start + i: v for i, v in q.face_normals.items()})

    def loft(levels, key, n=12, mapper=point):
        rows = [
            [
                (
                    mapper(
                        rr * math.cos(j * math.tau / n),
                        ff * math.sin(j * math.tau / n),
                        z,
                    )
                )
                for j in range(n)
            ]
            for z, rr, ff in levels
        ]
        face(rows[0][::-1], key)
        face(rows[-1], key)
        for a, b in zip(rows, rows[1:]):
            for j in range(n):
                k = (j + 1) % n
                face([a[j], a[k], b[k], b[j]], key)

    def armor(levels, palette, mapper=point, sides=12):
        rings = []
        for z, width, depth, offset in levels:
            rings.append([
                mapper(width * math.cos(j * math.tau / sides),
                       offset + depth * math.sin(j * math.tau / sides), z)
                for j in range(sides)
            ])
        face(rings[0][::-1], palette[0])
        face(rings[-1], palette[-1])
        for lower, upper in zip(rings, rings[1:]):
            for j in range(sides):
                k = (j + 1) % sides
                # A brushed ridge catches the light on the side of each stamped plate.
                tone = palette[j * len(palette) // sides]
                face([lower[j], lower[k], upper[k], upper[j]], tone)

    brass = ("bronze", "gold", "goldlight", "gold", "bronze", "gold")
    iron = ("darksteel", "black", "darksteel", "steel", "darksteel", "black")
    armor([(1.012, .101, .084, 0), (1.075, .131, .112, -.008),
           (1.178, .174, .130, -.007), (1.242, .175, .109, 0),
           (1.296, .080, .070, 0)], iron)
    for side in (-1, 1):
        def shoulder_blade(r, f, z):
            return point(r + side * .084, f - .074, z)
        armor([(1.077, .014, .024, -.012), (1.142, .058, .048, -.016),
               (1.214, .079, .063, 0), (1.254, .054, .044, .007),
               (1.266, .027, .019, .016)], brass, shoulder_blade)
        poly = [
            (side * 0.025, 1.055),
            (side * 0.14, 1.08),
            (side * 0.155, 1.245),
            (side * 0.09, 1.265),
            (side * 0.025, 1.195),
        ]
        if side < 0:
            poly.reverse()
        front = [point(r, 0.145, z) for r, z in poly]
        back = [point(r, 0.082, z) for r, z in poly]
        face(front[::-1], "gold")
        face(back, "bronze")
        for j in range(len(poly)):
            k = (j + 1) % len(poly)
            face([back[k], back[j], front[j], front[k]], "bronze")
        local_bone(
            (-0.11, 0.08, 1.36) if side < 0 else (0.08, 0.065, 1.35),
            (-0.12, 0.13, 1.18) if side < 0 else (0.03, 0.20, 1.16),
            0.028 if side < 0 else 0.025,
            "goldlight",
        )
        if side > 0:
            local_bone((0.03, 0.20, 1.16), (0.025, 0.135, 1.12), 0.012, "gold")
        upper = (-0.13, 0.06, 1.33) if side < 0 else (0.08, 0.06, 1.36)
        lower = (-0.12, 0.12, 1.07) if side < 0 else (0.065, 0.18, 1.08)
        local_bone(upper, lower, 0.010, "silver")
        local_bone(lower, (side * 0.065, 0.185, 0.985), 0.009, "steel")
        local_bone(
            (-0.15, 0, 1.36) if side < 0 else (0.06, 0, 1.31), upper, 0.015, "goldlight"
        )
    loft([(0.94, 0.115, 0.105), (0.99, 0.115, 0.105), (1.055, 0.14, 0.105)], "bronze")
    local_box(-0.065, 0.065, 0.093, 0.112, 1.00, 1.07, "black")
    ellipse_ring(0.145, 0.115, 1.015, 0.014, "black")
    ellipse_ring(0.145, 0.115, 1.045, 0.009, "bronze")
    for r in (-0.06, 0, 0.06):
        local_box(r - 0.014, r + 0.014, 0.114, 0.126, 1.015, 1.04, "gold")
    # Neck and angular head are distinct from the torso, with a front slot and red side sensor.
    local_bone((0, 0, 1.245), (0, 0, 1.365), 0.036, "black")
    local_bone((0, 0, 1.285), (0, 0, 1.325), 0.040, "bronze")
    bone(point(-0.035, 0.09, 1.22), headpoint(0, 0.065, 1.35), 0.025, "goldlight", 8)
    loft([(1.235, 0.06, 0.06), (1.27, 0.085, 0.075), (1.32, 0.045, 0.045)], "bronze")
    local_bone((0, 0.102, 1.175), (0, 0.102, 1.265), 0.040, "bronze")
    armor([(1.353, .042, .043, -.018), (1.401, .068, .071, -.018),
           (1.481, .072, .085, -.008), (1.535, .052, .061, -.006),
           (1.553, .033, .039, -.002)], brass, headpoint)
    hp = [(-0.06, 1.34), (0.085, 1.34), (0.10, 1.465), (0.035, 1.57), (-0.06, 1.57)]
    for r, rev in [(-0.055, True), (0.055, False)]:
        face([headpoint(r, f, z) for f, z in (hp[::-1] if rev else hp)], "gold")
    for a, b in zip(hp, hp[1:] + hp[:1]):
        face(
            [
                headpoint(-0.055, *a),
                headpoint(-0.055, *b),
                headpoint(0.055, *b),
                headpoint(0.055, *a),
            ],
            "gold",
        )

    # A finite inset black visor lies on the sloping face, inside its gold perimeter.
    def vf(z):
        return 0.10 + (0.035 - 0.10) * (z - 1.465) / 0.105

    for r0, r1, f0, f1, z0, z1, key in [
        (-0.034, 0.034, 0.0, 0.0, 1.479, 1.555, "visor")
    ]:
        front = [
            headpoint(r0, vf(z0) + 0.002, z0),
            headpoint(r1, vf(z0) + 0.002, z0),
            headpoint(r1, vf(z1) + 0.002, z1),
            headpoint(r0, vf(z1) + 0.002, z1),
        ]
        back = [
            headpoint(r0, vf(z0) - 0.003, z0),
            headpoint(r1, vf(z0) - 0.003, z0),
            headpoint(r1, vf(z1) - 0.003, z1),
            headpoint(r0, vf(z1) - 0.003, z1),
        ]
        face(front, key)
        face(back[::-1], key)
        for j in range(4):
            k = (j + 1) % 4
            face([front[j], back[j], back[k], front[k]], key)
    local_box(-0.035, 0.035, 0.070, 0.12, 1.365, 1.425, "bronze", headpoint)
    local_box(-0.04, 0.075, -0.09, -0.04, 1.31, 1.405, "black", headpoint)
    ell(headpoint(0, 0.122, 1.39), 0.009, 0.009, 0.009, "pink", 8, 4)
    # The side sensor is a connected concentric metal/red assembly rather than painted machinery.
    center = headpoint(0.057, -0.008, 1.435)
    axis = (HR[0], HR[1], 0)
    base = tuple(center[j] - 0.006 * axis[j] for j in range(3))
    end = tuple(center[j] + 0.016 * axis[j] for j in range(3))
    bone(base, end, 0.037, "black", 12)
    bone(center, end, 0.030, "goldlight", 12)
    bone(
        tuple(center[j] + 0.014 * axis[j] for j in range(3)),
        tuple(center[j] + 0.018 * axis[j] for j in range(3)),
        0.022,
        "red",
        12,
    )
    ell(
        tuple(center[j] + 0.019 * axis[j] for j in range(3)),
        0.007,
        0.007,
        0.007,
        "black",
        8,
        4,
    )
    # Shoulder housings and two differently posed articulated arms.
    for side in (-1, 1):
        p = point(-0.15, 0, 1.37) if side < 0 else point(0.20, 0, 1.27)
        ell(p, 0.053, 0.053, 0.052, "gold", 10, 4)
        if side < 0:
            local_bone((-0.10, 0, 1.27), (-0.15, 0, 1.37), 0.038, "bronze")
        else:
            local_bone((0.14, 0, 1.26), (0.215, 0, 1.26), 0.042, "bronze")
    sleeve((-0.15, 0, 1.37), (-0.31, -0.005, 1.13), 0.040, "black")
    ell(point(-0.31, -0.005, 1.13), 0.043, 0.043, 0.043, "steel", 8, 4)
    sleeve((-0.31, -0.005, 1.13), (-0.50, -0.005, 0.99), 0.035, "gold")
    ell(point(-0.50, -0.005, 0.99), 0.027, 0.027, 0.027, "goldlight", 8, 4)
    local_bone((0.15, 0.03, 1.27), (0.12, 0.10, 1.29), 0.025, "bronze")
    local_bone((0.12, 0.09, 1.29), (0.12, 0.125, 1.29), 0.052, "bronze", 12)
    local_bone((0.12, 0.122, 1.29), (0.12, 0.132, 1.29), 0.039, "orange", 12)
    local_bone((0.12, 0.130, 1.29), (0.12, 0.136, 1.29), 0.018, "black", 12)
    sleeve((0.20, 0, 1.27), (0.21, 0.08, 1.00), 0.030, "gold")
    ell(point(0.21, 0.08, 1.00), 0.035, 0.035, 0.035, "steel", 8, 4)
    sleeve((0.21, 0.08, 1.00), (0.05, 0.255, 0.89), 0.030, "gold")
    ell(point(0.05, 0.255, 0.89), 0.029, 0.029, 0.026, "goldlight", 8, 4)
    # Open left pincer and bottle-gripping right fingers have connected knuckles and tips.
    local_box(-0.59, -0.51, -0.030, 0.030, 0.965, 1.005, "bronze")
    for f in (-0.026, 0.026):
        local_bone((-0.575, f, 0.992), (-0.600, f, 0.985), 0.009, "gold")
        local_bone((-0.600, f, 0.985), (-0.612, f, 0.974), 0.007, "gold")
    local_bone((-0.565, 0, 0.969), (-0.600, 0, 0.939), 0.009, "gold")
    local_bone((-0.600, 0, 0.939), (-0.613, 0, 0.944), 0.007, "gold")
    for side in (-1, 1):
        local_bone(
            (0.05, 0.255, 0.89), (0.015 + side * 0.035, 0.28, 0.89), 0.010, "gold"
        )
        local_bone(
            (0.015 + side * 0.035, 0.28, 0.89),
            (0.015 + side * 0.021, 0.296, 0.875),
            0.008,
            "gold",
        )
    # Pelvis, waistband, and a finite open-backed flared apron keep the legs genuinely separate.
    armor([(.645, .073, .067, -.006), (.723, .137, .100, -.021),
           (.790, .150, .109, -.012), (.855, .132, .084, 0),
           (.930, .110, .078, 0), (.965, .120, .092, 0)], iron)
    for height, width in ((.84, .130), (.89, .120), (.935, .116)):
        armor([(height, width * .87, .080, 0),
               (height + .016, width, .093, 0),
               (height + .031, width * .95, .085, 0)], brass)
    loft([(0.92, 0.13, 0.16), (0.97, 0.155, 0.20), (1.02, 0.14, 0.17)], "black")
    loft(
        [(0.945, 0.146, 0.175), (0.965, 0.173, 0.211), (0.997, 0.160, 0.197)],
        "black",
        16,
    )
    loft(
        [(0.980, 0.166, 0.205), (0.984, 0.171, 0.211), (0.989, 0.165, 0.204)],
        "silver",
        16,
    )
    rows = []
    for z in (0.95, 0.775, 0.60):
        rows.append([apron_point(-1 + j / 4, z) for j in range(9)])
    rear = [
        [apron_point(-1 + j / 4, z, True) for j in range(9)]
        for z in (0.95, 0.775, 0.60)
    ]
    for k in range(2):
        for j in range(8):
            # Front order faces toward positive local F; reverse layer supplies real cloth thickness.
            ids = [(k, j), (k + 1, j), (k + 1, j + 1), (k, j + 1)]
            ps = [rows[a][b] for a, b in ids]
            uv = [(b / 8, a / 2) for a, b in ids]
            face(ps, "apron", uv)
            face([rear[a][b] for a, b in ids[::-1]], "clothback")
    for row, rev in [(0, False), (2, True)]:
        for j in range(8):
            ps = [rows[row][j], rows[row][j + 1], rear[row][j + 1], rear[row][j]]
            face(ps[::-1] if rev else ps, "clothback")
    for j, rev in [(0, True), (8, False)]:
        for k in range(2):
            ps = [rows[k][j], rows[k + 1][j], rear[k + 1][j], rear[k][j]]
            face(ps[::-1] if rev else ps, "clothback")
    # Source-grounded black plate soles, separate piston shins and gold knee/toe armor.
    soles = [
        [(45, 223), (48, 225), (53, 224), (62, 219), (59, 217), (55, 217)],
        [(67, 233), (69, 235), (73, 236), (77, 232), (82, 228), (81, 225), (76, 225)],
    ]
    ankles = [
        (p[0], p[1], z)
        for p, z in [(unproject(57, 222, 0), 0.10), (unproject(78, 230, 0), 0.12)]
    ]
    knees = [unproject(58, 201, 0.31), unproject(75, 203, 0.38)]
    hips = [point(-0.08, 0, 0.65), point(0.11, 0, 0.65)]
    for index, (poly, ankle, knee, hip) in enumerate(zip(soles, ankles, knees, hips)):
        pp = sorted(set(unproject(x, y, 0) for x, y in poly))
        hull = []
        for seq in (pp, pp[::-1]):
            part = []
            for q in seq:
                while (
                    len(part) > 1
                    and (part[-1][0] - part[-2][0]) * (q[1] - part[-2][1])
                    - (part[-1][1] - part[-2][1]) * (q[0] - part[-2][0])
                    <= 0
                ):
                    part.pop()
                part.append(q)
            hull.extend(part[:-1])
        pp = hull
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pp, pp[1:] + pp[:1]))
        if area < 0:
            pp.reverse()
        cx = sum(p[0] for p in pp) / len(pp)
        cy = sum(p[1] for p in pp) / len(pp)
        upper = [
            (
                cx + 0.87 * (p[0] - cx),
                cy + 0.87 * (p[1] - cy),
                0.018
                + 0.045
                * max(0, min(1, (project(p)[0] - (48 if index == 0 else 70)) / 12)),
            )
            for p in pp
        ]
        face(pp[::-1], "black")
        for j in range(1, len(upper) - 1):
            face([upper[0], upper[j], upper[j + 1]], "dark")
        for a, b, c, d in zip(pp, pp[1:] + pp[:1], upper[1:] + upper[:1], upper):
            face([a, b, c, d], "black")
        ell((ankle[0], ankle[1], 0.040), 0.043, 0.043, 0.025, "black", 8, 4)
        solepoint = (ankle[0], ankle[1], 0.038)
        bone(solepoint, ankle, 0.032, "black", 8)
        bone(ankle, knee, 0.025, "darksteel", 8)
        shaft = tuple(ankle[j] + 0.47 * (knee[j] - ankle[j]) for j in range(3))
        bone(ankle, shaft, 0.037, "black", 8)
        bone(knee, hip, 0.033, "black", 8)
        def along_leg(r, f, z):
            t = (z - knee[2]) / (hip[2] - knee[2])
            return (knee[0] + t * (hip[0] - knee[0]) + r * R[0] + f * F[0],
                    knee[1] + t * (hip[1] - knee[1]) + r * R[1] + f * F[1], z)
        armor([(knee[2]+.044, .037, .039, 0), (knee[2]+.095, .050, .061, .008),
               (hip[2]-.054, .058, .062, 0), (hip[2]-.009, .043, .048, 0)],
              iron, along_leg, 8)
        ell(hip, .051, .050, .051, "bronze", 8, 4)
        ell(knee, 0.047, 0.047, 0.047, "dark", 8, 4)
        for t in (0.23, 0.72):
            p = tuple(ankle[j] + t * (knee[j] - ankle[j]) for j in range(3))
            ell(p, 0.037, 0.037, 0.028, "darksteel", 8, 4)
        t = 0.40 if index == 0 else 0.30
        guard = tuple(knee[j] + t * (hip[j] - knee[j]) for j in range(3))
        guard = (guard[0] + F[0] * 0.043, guard[1] + F[1] * 0.043, guard[2])
        ell(guard, 0.043, 0.037, 0.055, "gold", 8, 4)
        ell(
            (guard[0] + 0.01, guard[1] + 0.02, guard[2] - 0.04),
            0.018,
            0.014,
            0.020,
            "patina",
            8,
            4,
        )
        pixels = (
            [(48, 220, 0.045), (50, 216, 0.09), (54, 217, 0.09), (52, 221, 0.045)]
            if index == 0
            else [(71, 232, 0.04), (73, 227, 0.08), (77, 228, 0.08), (75, 233, 0.04)]
        )
        tp = [unproject(x, y, z) for x, y, z in pixels]
        ta = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(tp, tp[1:] + tp[:1]))
        if ta < 0:
            tp.reverse()
        bp = [(x, y, z - 0.013) for x, y, z in tp]
        bottom = [(x, y, 0.012) for x, y, z in bp]
        face(bottom[::-1], "black")
        for j in range(4):
            k = (j + 1) % 4
            face([bottom[j], bottom[k], bp[k], bp[j]], "black")
        for ids in ((0, 1, 2), (0, 2, 3)):
            face([tp[j] for j in ids], "goldlight")
        for j in range(4):
            k = (j + 1) % 4
            face([bp[j], bp[k], tp[k], tp[j]], "gold")
    # Finite bottle rests inside the closed mechanical grip, with no hand pixels in its finish.
    levels = [
        (0.83, 0.028),
        (0.85, 0.032),
        (0.985, 0.031),
        (1.012, 0.013),
        (1.075, 0.013),
        (1.08, 0.015),
    ]
    rows = []
    sides = 12
    for z, rad in levels:
        rows.append(
            [
                point(
                    0.015
                    + 0.025 * (z - 0.83) / 0.25
                    + rad * math.cos(j * math.tau / sides),
                    0.27 + rad * math.sin(j * math.tau / sides),
                    z,
                )
                for j in range(sides)
            ]
        )
    face(rows[0][::-1], "green")
    face(rows[-1], "black")
    for k, (aa, bb) in enumerate(zip(rows, rows[1:])):
        for j in range(sides):
            n = (j + 1) % sides
            face(
                [aa[j], aa[n], bb[n], bb[j]],
                "bottle",
                [
                    (j / sides, 1 - (levels[k][0] - 0.83) / 0.25),
                    (n / sides if n else 1, 1 - (levels[k][0] - 0.83) / 0.25),
                    (n / sides if n else 1, 1 - (levels[k + 1][0] - 0.83) / 0.25),
                    (j / sides, 1 - (levels[k + 1][0] - 0.83) / 0.25),
                ],
            )
    m.smooth({PREFIX + k for k in ("steel", "silver", "green", "bottle")})
    return m


def coat(m, images, art):
    """Share source-finished gold fields while restricting seeds to their actual visible facets."""
    eligible = {PREFIX + k for k in ("gold", "goldlight", "bronze", "black", "darksteel", "steel", "dark")}
    groups = {}
    for i, (ps, ma, uv) in enumerate(m.faces):
        if ma not in eligible:
            continue
        normal = normalized(
            cross(
                tuple(ps[1][j] - ps[0][j] for j in range(3)),
                tuple(ps[2][j] - ps[0][j] for j in range(3)),
            )
        )
        if dot(normal, (0.612372, 0.612372, 0.5)) >= 0.12:
            groups.setdefault(ma, []).append((i, [project(p) for p in ps]))
    v, im = art["shisan_bar_7"]
    source = Image.new("RGBA", (128, 256))
    source.alpha_composite(im, (v[4], v[5]))
    for ma, faces in groups.items():
        key = ma + "_finish"
        pp = [p for i, poly in faces for p in poly]
        x0 = math.floor(min(p[0] for p in pp))
        y0 = math.floor(min(p[1] for p in pp))
        w = max(2, math.ceil(max(p[0] for p in pp)) - x0 + 1)
        h = max(2, math.ceil(max(p[1] for p in pp)) - y0 + 1)
        if key not in images:
            tex = Image.new("RGBA", (w, h), images[ma].getpixel((0, 0)))
            seeds = set()
            for i, poly in faces:
                for py in range(
                    max(y0, math.floor(min(p[1] for p in poly))),
                    min(y0 + h, math.ceil(max(p[1] for p in poly)) + 1),
                ):
                    for px in range(
                        max(x0, math.floor(min(p[0] for p in poly))),
                        min(x0 + w, math.ceil(max(p[0] for p in poly)) + 1),
                    ):
                        if not (
                            0 <= px < 128
                            and 0 <= py < 256
                            and inside((px + 0.2, py + 0.2), poly)
                        ):
                            continue
                        c = source.getpixel((px, py))
                        gold = (
                            c[0] > c[1] * 1.08
                            and c[0] < c[1] * 1.85
                            and c[1] > c[2] * 1.35
                            and c[1] > 45
                        )
                        light = (
                            ma == PREFIX + "goldlight"
                            and c[0] > 140
                            and c[0] > c[1] * 0.98
                            and c[1] > c[2] * 1.07
                        )
                        neutral = max(c[:3]) - min(c[:3]) < 32 and 12 < max(c[:3]) < 155
                        metal = ma in {PREFIX + k for k in ("gold", "goldlight", "bronze")}
                        if c[3] > 220 and ((metal and (gold or light)) or (not metal and neutral)):
                            tex.putpixel((px - x0, py - y0), c[:3] + (255,))
                            seeds.add((px, py))
            tex.info.update(
                seed_count=len(seeds),
                physical_facet_count=len(faces),
                domain="visible metal facets, with brass and neutral-metal samples separated",
            )
            images[key] = tex
        for i, poly in faces:
            ps, material, uv = m.faces[i]
            m.faces[i] = (
                ps,
                key,
                [((x - x0) / (w - 1), (y - y0) / (h - 1)) for x, y in poly],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    art = source_art or {name: (values, image)}
    materials(images, art)
    m = whole_mesh(images)
    coat(m, images, art)
    return (
        m,
        "Articulated gold-and-black bartender robot, angular visor and red side sensor, open serving pincer, held green bottle, checkered apron and separate mechanical feet",
    )
