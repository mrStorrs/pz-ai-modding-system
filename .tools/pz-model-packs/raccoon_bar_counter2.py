"""Purple bar counter with original prints, recessed service face and drinks."""

import math
from PIL import Image, ImageEnhance
from model_geometry import Mesh

PREFIX = "bar_counter2_"
NAMES = {f"shisan_bar_{i}" for i in (2, 10, 18, 26)}
POSES = {2: 0, 10: 270, 18: 180, 26: 90}
ANCHORS = {2: (0, 0), 10: (0, 0), 18: (-0.015625, 0.015625), 26: (0.015625, -0.015625)}
BODY_ROIS = {
    2: (20, 125, 124, 232),
    10: (4, 125, 112, 232),
    18: (3, 128, 111, 256),
    26: (19, 128, 126, 256),
}
TOP = 87 / 78.383666
UNDER = 81 / 78.383666
SHOULDER = 60 / 78.383666
STEP = 20.5 / 78.383666
XB = 0.5
FT = 0.060
FB = -0.250
FLOOR_FRONT = -0.34375
REAR = -0.390625
BACK_TOP = -0.265625
PALETTE = {
    "purple": (79, 32, 101),
    "inside": (48, 18, 67),
    "black": (25, 24, 23),
    "silver": (215, 218, 211),
    "steelbed": (143, 151, 150),
    "steelrib": (179, 187, 186),
    "rim": (202, 204, 190),
    "green": (13, 47, 14),
    "cap": (12, 30, 10),
    "amber": (145, 66, 10),
    "foam": (235, 230, 206),
    "glass": (117, 76, 26),
    "baywall": (86, 32, 112),
}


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


def rotate(p, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    x, y, z = p
    return (x * c - y * s, x * s + y * c, z)


def view_point(p, i):
    x, y, z = rotate(p, POSES[i])
    dx, dy = ANCHORS[i]
    return (x + dx, y + dy, z)


def project(p):
    x, y, z = p
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)


def front_y(z):
    return FB + (FT - FB) * (z - 0.0625) / (UNDER - 0.0625)


def rear_y(z):
    return REAR + (BACK_TOP - REAR) * (z - SHOULDER) / (UNDER - SHOULDER)


def canvas(art, i):
    v, im = art[f"shisan_bar_{i}"]
    a = Image.new("RGBA", (128, 256))
    a.alpha_composite(im, (v[4], v[5]))
    return a


def slab(m, k):
    x0, x1 = -0.515625, 0.515625
    y0, y1 = -0.265625, 0.203125
    b = 0.009
    rows = [
        [
            (x0 + b, y0 + b, UNDER),
            (x1 - b, y0 + b, UNDER),
            (x1 - b, y1 - b, UNDER),
            (x0 + b, y1 - b, UNDER),
        ],
        [
            (x0, y0, UNDER + 0.012),
            (x1, y0, UNDER + 0.012),
            (x1, y1, UNDER + 0.012),
            (x0, y1, UNDER + 0.012),
        ],
        [
            (x0, y0, TOP - 0.007),
            (x1, y0, TOP - 0.007),
            (x1, y1, TOP - 0.007),
            (x0, y1, TOP - 0.007),
        ],
        [
            (x0 + b, y0 + b, TOP),
            (x1 - b, y0 + b, TOP),
            (x1 - b, y1 - b, TOP),
            (x0 + b, y1 - b, TOP),
        ],
    ]
    face(m, rows[0][::-1], k["rim"])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            face(m, [a[i], a[j], b[j], b[i]], k["rim"])
    ps = rows[-1]
    face(m, ps, PREFIX + "top", [(0, 0), (1, 0), (1, 1), (0, 1)])


def recessed_face(
    m, x0, x1, z0, z1, ix0, ix1, iz0, iz1, y_at, depth, key, inner, wall=None
):
    outer = [
        (x0, y_at(z0), z0),
        (x1, y_at(z0), z0),
        (x1, y_at(z1), z1),
        (x0, y_at(z1), z1),
    ]
    hole = [
        (ix0, y_at(iz0), iz0),
        (ix1, y_at(iz0), iz0),
        (ix1, y_at(iz1), iz1),
        (ix0, y_at(iz1), iz1),
    ]
    back = [(x, y + depth, z) for x, y, z in hole]
    for i in range(4):
        j = (i + 1) % 4
        face(m, [outer[i], outer[j], hole[j], hole[i]], key)
        face(m, [hole[i], hole[j], back[j], back[i]], wall or inner)
    face(m, back, inner)


def cabinet(m, k):
    profile = [
        (FT, UNDER),
        (BACK_TOP, UNDER),
        (REAR, SHOULDER),
        (REAR, 0),
        (FLOOR_FRONT, 0),
        (FB, 0.0625),
    ]
    left = [(-XB, y, z) for y, z in profile]
    right = [(XB, y, z) for y, z in profile]
    face(m, left[::-1], k["purple"])
    face(m, right, k["purple"])
    for i in (0, 3, 4, 5):
        j = (i + 1) % len(profile)
        face(m, [left[i], left[j], right[j], right[i]], k["purple"])
    recessed_face(
        m,
        -XB,
        XB,
        SHOULDER,
        UNDER,
        -0.445,
        0.445,
        SHOULDER + 0.045,
        UNDER - 0.045,
        rear_y,
        0.110,
        k["purple"],
        k["inside"],
        k["baywall"],
    )
    recessed_face(
        m,
        -XB,
        XB,
        0,
        SHOULDER,
        -0.452,
        0.452,
        0.070,
        0.700,
        lambda z: REAR,
        0.012,
        k["purple"],
        k["purple"],
    )
    # The closed inset service hatch has real edge clips and bolt heads.
    for x in (-0.458, 0.458):
        for z in (0.145, 0.365, 0.605):
            m.box(
                x - 0.009,
                x + 0.009,
                REAR - 0.010,
                REAR + 0.007,
                z - 0.020,
                z + 0.020,
                k["black"],
            )
            m.box(
                x - 0.016,
                x + 0.016,
                REAR - 0.012,
                REAR - 0.006,
                z + 0.008,
                z + 0.020,
                k["black"],
            )
    for x in (-0.30, 0, 0.30):
        for z in (0.068, 0.702):
            m.box(
                x - 0.022,
                x + 0.022,
                REAR - 0.010,
                REAR + 0.006,
                z - 0.008,
                z + 0.008,
                k["black"],
            )


def step(m, k):
    x0, x1 = -0.515625, 0.515625
    yb, yf = -0.203125, -0.0625
    z = STEP
    outer = [(x0, yb), (x1, yb), (x1, yf), (x0, yf)]
    inner = [
        (x0 + 0.015, yb + 0.012),
        (x1 - 0.015, yb + 0.012),
        (x1 - 0.015, yf - 0.012),
        (x0 + 0.015, yf - 0.012),
    ]
    for i in range(4):
        j = (i + 1) % 4
        a, b = outer[i], outer[j]
        c, d = inner[i], inner[j]
        face(
            m,
            [(a[0], a[1], z), (b[0], b[1], z), (d[0], d[1], z), (c[0], c[1], z)],
            k["silver"],
        )
        face(
            m,
            [
                (b[0], b[1], z - 0.014),
                (a[0], a[1], z - 0.014),
                (c[0], c[1], z - 0.014),
                (d[0], d[1], z - 0.014),
            ],
            k["silver"],
        )
        face(
            m,
            [
                (a[0], a[1], z - 0.014),
                (b[0], b[1], z - 0.014),
                (b[0], b[1], z),
                (a[0], a[1], z),
            ],
            k["silver"],
        )
        face(
            m,
            [
                (d[0], d[1], z - 0.014),
                (c[0], c[1], z - 0.014),
                (c[0], c[1], z),
                (d[0], d[1], z),
            ],
            k["silver"],
        )
    m.box(
        x0 + 0.012,
        x1 - 0.012,
        yb + 0.008,
        yf - 0.008,
        z - 0.024,
        z - 0.004,
        k["steelbed"],
    )
    for i in range(22):
        x = x0 + 0.025 + i * (x1 - x0 - 0.050) / 21
        m.box(
            x - 0.0045,
            x + 0.0045,
            yb + 0.012,
            yf - 0.012,
            z - 0.004,
            z + 0.006,
            k["steelrib"],
        )
    # Original amber/purple paint survives on the exposed end cap.
    cap = Mesh()
    cap.box(x0 - 0.006, x0 + 0.012, yb, yf, z - 0.024, z - 0.002, PREFIX + "step_end")
    for i, (ps, key, uv) in enumerate(cap.faces):
        cap.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.add(cap)
    # Hidden attachment angles intersect both the counter face and the grate frame.
    for x in (-0.39, 0, 0.39):
        y = front_y(z - 0.02)
        m.box(
            x - 0.015,
            x + 0.015,
            y - 0.020,
            yf - 0.012,
            z - 0.045,
            z - 0.017,
            k["black"],
        )
        m.box(
            x - 0.015, x + 0.015, y - 0.022, y + 0.003, z - 0.047, z + 0.002, k["black"]
        )


def decal(m, quad, key, edge):
    n = normal(quad)
    back = [tuple(p[j] - 0.0015 * n[j] for j in range(3)) for p in quad]
    face(m, quad, key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    face(m, back[::-1], edge)
    for i in range(4):
        j = (i + 1) % 4
        face(m, [back[i], back[j], quad[j], quad[i]], edge)


def source_point(px, py, view=2):
    slope = (FT - FB) / (UNDER - 0.0625)
    a = (192 if view == 2 else 256) + 64 * (FB - slope * 0.0625)
    z = (a + (0.5 if view == 2 else -0.5) * px - py) / (78.383666 - 64 * slope)
    y = front_y(z)
    x = y + (px - 64) / 64 if view == 2 else (px - 64) / 64 - y
    return (x, y, z)


def prints(m, k, images, art, view):
    for name, source, quad, size in [
        ("plaque", 2, [(33, 143), (55, 154), (58, 160), (36, 149)], (44, 12)),
        (
            "label",
            10 if view == 10 else 2,
            (
                [(31, 189), (44, 183), (38, 196), (25, 202)]
                if view == 10
                else [(45, 164), (59, 171), (64, 182), (50, 175)]
            ),
            (32, 28),
        ),
    ]:
        key = PREFIX + name + "_" + str(source)
        if key not in images:
            a = canvas(art, source)
            tl, tr, br, bl = quad
            im = a.transform(
                size,
                Image.Transform.QUAD,
                tuple(q for p in (tl, bl, br, tr) for q in p),
                Image.Resampling.BICUBIC,
            )
            im.putalpha(255)
            images[key] = ImageEnhance.Brightness(im).enhance(1.18)
        pts = [source_point(*p, source) for p in quad]
        n = normal(pts)
        if n[1] < 0:
            pts = pts[::-1]
            n = normal(pts)
            # E's source corner order reverses in object space; keep the original UV order.
            uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        else:
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        pts = [tuple(p[j] + 0.001 * n[j] for j in range(3)) for p in pts]
        back = [tuple(p[j] - 0.0015 * n[j] for j in range(3)) for p in pts]
        face(m, pts, key, uv)
        face(m, back[::-1], k["purple"])
        for i in range(4):
            j = (i + 1) % 4
            face(m, [back[i], back[j], pts[j], pts[i]], k["purple"])


def lathe(m, x, y, rows, key, sides=12):
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, r in rows
    ]
    face(m, rings[0][::-1], key)
    face(m, rings[-1], key)
    z0, z1 = rows[0][0], rows[-1][0]
    for ri, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            face(
                m,
                [a[i], a[j], b[j], b[i]],
                key,
                [
                    (i / sides, (rows[ri][0] - z0) / (z1 - z0)),
                    ((i + 1) / sides, (rows[ri][0] - z0) / (z1 - z0)),
                    ((i + 1) / sides, (rows[ri + 1][0] - z0) / (z1 - z0)),
                    (i / sides, (rows[ri + 1][0] - z0) / (z1 - z0)),
                ],
            )


def drinks(m, k, images, art):
    for index, (x, y) in enumerate(((-0.140625, -0.046875), (0.0234375, -0.1796875))):
        key = PREFIX + "bottle_" + str(index)
        if key not in images:
            refs = {i: canvas(art, i) for i in POSES}
            im = Image.new("RGBA", (72, 48), PALETTE["green"] + (255,))
            for yy in range(48):
                h = yy / 47 * 0.278
                r = (
                    0.031
                    if h < 0.17
                    else (0.031 - (h - 0.17) / 0.045 * 0.017 if h < 0.215 else 0.014)
                )
                for xx in range(72):
                    theta = xx / 71 * math.tau
                    n = (math.cos(theta), math.sin(theta), 0)
                    best = max(
                        POSES,
                        key=lambda i: sum(
                            rotate(n, POSES[i])[j] * (0.612372, 0.612372, 0.5)[j]
                            for j in range(3)
                        ),
                    )
                    p = view_point((x + r * n[0], y + r * n[1], TOP + h), best)
                    px, py = project(p)
                    c = refs[best].getpixel(
                        (max(0, min(127, round(px))), max(0, min(255, round(py))))
                    )
                    rr, g, b, alpha = c
                    green = g > rr * 1.1 and g > b * 0.9 and rr < 125
                    paper = (
                        0.035 < h < 0.17
                        and rr > 70
                        and g > 65
                        and b > 25
                        and g > rr * 0.65
                    )
                    if paper:
                        edges = []
                        sy = max(0, min(255, round(py)))
                        sx = max(0, min(127, round(px)))
                        for qx in range(max(0, sx - 4), min(128, sx + 5)):
                            qr, qg, qb, qa = refs[best].getpixel((qx, sy))
                            if (
                                qa > 128
                                and qg > qr * 1.1
                                and qg > qb * 0.9
                                and qr < 125
                            ):
                                edges.append(qx)
                        paper = (bool(edges) and min(edges) <= sx <= max(edges)) or (
                            g > rr * 0.91 and b > 45
                        )

                    if alpha > 128 and (green or paper):
                        im.putpixel((xx, yy), (rr, g, b, 255))
            images[key] = ImageEnhance.Brightness(im).enhance(1.15)
        lathe(
            m,
            x,
            y,
            [
                (TOP, 0.027),
                (TOP + 0.012, 0.031),
                (TOP + 0.155, 0.031),
                (TOP + 0.180, 0.028),
                (TOP + 0.211, 0.014),
                (TOP + 0.263, 0.014),
                (TOP + 0.278, 0.013),
            ],
            key,
            12,
        )
        lathe(m, x, y, [(TOP + 0.278, 0.014), (TOP + 0.285, 0.014)], k["cap"], 12)
    # A filled short glass: finite transparent wall around amber drink and pale top.
    x, y = -0.430, -0.180
    count = 16
    z0, z1 = TOP, TOP + 0.128
    r, ri = 0.040, 0.035
    outer = [
        [
            (
                x + r * math.cos(i * math.tau / count),
                y + r * math.sin(i * math.tau / count),
                z,
            )
            for i in range(count)
        ]
        for z in (z0, z1)
    ]
    inner = [
        [
            (
                x + ri * math.cos(i * math.tau / count),
                y + ri * math.sin(i * math.tau / count),
                z,
            )
            for i in range(count)
        ]
        for z in (z0 + 0.007, z1)
    ]
    for i in range(count):
        j = (i + 1) % count
        face(m, [outer[0][i], outer[0][j], outer[1][j], outer[1][i]], k["glass"])
        face(m, [inner[0][j], inner[0][i], inner[1][i], inner[1][j]], k["glass"])
        face(m, [outer[1][i], outer[1][j], inner[1][j], inner[1][i]], k["glass"])
        face(m, [(x, y, z0), outer[0][j], outer[0][i]], k["glass"])
        face(m, [(x, y, z0 + 0.007), inner[0][i], inner[0][j]], k["glass"])
    rows = [
        [
            (
                x + rr * math.cos(i * math.tau / count),
                y + rr * math.sin(i * math.tau / count),
                zz,
            )
            for i in range(count)
        ]
        for zz, rr in ((z0 + 0.007, 0.034), (z0 + 0.106, 0.0345), (z0 + 0.112, 0.0345))
    ]
    face(m, rows[0][::-1], k["amber"])
    face(m, rows[-1], k["foam"])
    for ri, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(count):
            j = (i + 1) % count
            face(
                m,
                [a[i], a[j], b[j], b[i]],
                k["amber"] if ri == 0 else k["foam"],
                [
                    (i / count, 0),
                    ((i + 1) / count, 0),
                    ((i + 1) / count, 1),
                    (i / count, 1),
                ],
            )


def finish(m, images, art):
    refs = {i: canvas(art, i) for i in POSES}
    if PREFIX + "top" not in images:
        im = Image.new("RGBA", (128, 64), (203, 169, 125, 255))
        for yy in range(64):
            for xx in range(128):
                p = (-0.506625 + xx / 127 * 1.01325, -0.256625 + yy / 63 * 0.45075, TOP)
                samples = []
                chips = []
                for i, a in refs.items():
                    px, py = project(view_point(p, i))
                    x = max(0, min(127, round(px)))
                    y = max(0, min(255, round(py)))
                    r, g, b, alpha = a.getpixel((x, y))
                    if alpha < 128:
                        continue
                    if (
                        r > g + 12
                        and g > b + 12
                        and b > 75
                        and g > 110
                        and r < g * 1.45
                        and g < b * 1.65
                    ):
                        samples.append((r, g, b))
                    elif (
                        (yy < 3 or yy > 60) and b > g * 1.25 and r > g * 1.1 and r > 35
                    ):
                        chips.append((r, g, b))
                if chips:
                    im.putpixel(
                        (xx, yy),
                        tuple(
                            sorted(q[j] for q in chips)[len(chips) // 2]
                            for j in range(3)
                        )
                        + (255,),
                    )
                elif samples:
                    im.putpixel(
                        (xx, yy),
                        tuple(
                            sorted(q[j] for q in samples)[len(samples) // 2]
                            for j in range(3)
                        )
                        + (255,),
                    )
        images[PREFIX + "top"] = im
    if PREFIX + "step_end" not in images:
        a = refs[10]
        quad = [(18, 213), (27, 218), (27, 220), (18, 215)]
        tl, tr, br, bl = quad
        im = a.transform(
            (32, 12),
            Image.Transform.QUAD,
            tuple(v for p in (tl, bl, br, tr) for v in p),
            Image.Resampling.BICUBIC,
        )
        im.putalpha(255)
        images[PREFIX + "step_end"] = im
    for i, a in refs.items():
        key = PREFIX + "finish_" + str(i)
        if key in images:
            continue
        im = a.copy()
        for y in range(256):
            for x in range(128):
                r, g, b, alpha = im.getpixel((x, y))
                purple = b > g * 1.2 and r > g * 1.05 and r > 25
                # The bright tread crosses the lower sampling region in the source.
                wear = (
                    y > 205
                    and r > 20
                    and max(r, g, b) < 105
                    and abs(r - g) < 35
                    and abs(g - b) < 35
                )
                # Labels and black fixtures are separate finite parts, excluded underneath.
                printed = (i == 2 and 30 < x < 67 and 138 < y < 185) or (
                    i == 10 and 24 < x < 60 and 158 < y < 205
                )
                if alpha < 128 or not (purple or wear) or printed:
                    fill = (
                        refs[2].getpixel((75, 184))[:3]
                        if i == 2
                        else (
                            refs[10].getpixel((70, 179))[:3]
                            if i == 10
                            else PALETTE["purple"]
                        )
                    )
                    im.putpixel((x, y), fill + (255,))
                else:
                    im.putpixel((x, y), (r, g, b, 255))
        images[key] = ImageEnhance.Brightness(im.crop(BODY_ROIS[i])).enhance(1.10)
    for fi, (ps, key, uv) in enumerate(m.faces):
        if key not in (PREFIX + "purple", PREFIX + "inside"):
            continue
        if key == PREFIX + "inside":
            continue
        n = normal(ps)
        selected = max(
            POSES,
            key=lambda i: sum(
                rotate(n, POSES[i])[j] * (0.612372, 0.612372, 0.5)[j] for j in range(3)
            ),
        )
        uv = []
        for p in ps:
            px, py = project(view_point(p, selected))
            x0, y0, x1, y1 = BODY_ROIS[selected]
            uv.append(
                (
                    max(0, min(1, (px - x0) / (x1 - x0 - 1))),
                    max(0, min(1, (py - y0) / (y1 - y0 - 1))),
                )
            )
        m.faces[fi] = (ps, PREFIX + "finish_" + str(selected), uv)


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


def build(images, art, view):
    k = {a: PREFIX + a for a in PALETTE}
    for a, rgb in PALETTE.items():
        if k[a] not in images:
            images[k[a]] = Image.new(
                "RGBA", (4, 4), rgb + (90 if a == "glass" else 255,)
            )
    if k["amber"] in images:
        im = Image.new("RGBA", (4, 32))
        for yy in range(32):
            t = yy / 31
            rgb = (round(190 - 97 * t), round(134 - 93 * t), round(35 - 27 * t))
            for xx in range(4):
                im.putpixel((xx, yy), rgb + (255,))
        images[k["amber"]] = im
    m = Mesh()
    slab(m, k)
    cabinet(m, k)
    step(m, k)
    prints(m, k, images, art, view)
    drinks(m, k, images, art)
    outward(m)
    finish(m, images, art)
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]])
    return out


_CACHE = {}


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four exact Counter2 original facings required")
    global _CACHE
    view = int(name.rsplit("_", 1)[1])
    if PREFIX + "finish_26" not in images:
        _CACHE = {}
    if (
        view not in _CACHE
        or PREFIX + "label_" + str(10 if view == 10 else 2) not in images
    ):
        _CACHE[view] = build(images, source_art, view)
    dx, dy = ANCHORS[view]
    return (
        _CACHE[view].transformed(POSES[view], dx=dx, dy=dy),
        "Source-tapered purple bar counter, original labels, real upper bay and lower service hatch, grated cantilevered footrest and original green bottles/filled amber glass",
    )
