"""Twin seated arcade, built once and partitioned into its four source cells."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient, chamfer
from raccoon_bedroom import planar_uv

NAMES = {f"shisan_furniture_5_{i}" for i in range(80, 88)}
GRIDS = {
    80: (0, 1),
    81: (1, 1),
    82: (0, 0),
    83: (1, 0),
    84: (1, 0),
    85: (1, 1),
    86: (0, 0),
    87: (0, 1),
}


def quad(canvas, points, size):
    a, b, c, d = points
    return canvas.transform(
        size,
        Image.Transform.QUAD,
        tuple(v for p in (a, d, c, b) for v in (p[0] + 160, p[1])),
        Image.Resampling.BICUBIC,
    )


def textures(images, name, values, image, source_art):
    prefix = "arcade_machine1_source_"
    if prefix + "screen0" in images:
        return prefix
    canvas = Image.new("RGBA", (512, 400))
    entries = (
        {
            n: source_art[n]
            for n in source_art
            if n in NAMES and int(n.rsplit("_", 1)[1]) < 84
        }
        if source_art
        else {name: (values, image)}
    )
    for n, (v, im) in sorted(
        entries.items(), key=lambda item: sum(GRIDS[int(item[0].rsplit("_", 1)[1])])
    ):
        gx, gy = GRIDS[int(n.rsplit("_", 1)[1])]
        canvas.alpha_composite(im, (160 + 64 * (gx - gy) + v[4], 32 * (gx + gy) + v[5]))
    specs = {
        "screen0": (((46, 100), (75, 114), (75, 151), (46, 137)), (48, 64)),
        "header0": (((46, 86), (74, 100), (74, 105), (46, 91)), (40, 10)),
        "header1": (((110, 115), (138, 129), (138, 134), (110, 120)), (40, 10)),
        "screen1": (((110, 128), (138, 142), (138, 180), (110, 166)), (48, 64)),
        "marquee": (((72, 40), (170, 83), (174, 111), (76, 68)), (128, 40)),
        "seat0": (((-4, 207), (13, 217), (13, 231), (-4, 221)), (32, 24)),
        "seat1": (((55, 239), (76, 251), (76, 263), (55, 251)), (32, 24)),
        "notice0": (((33, 76), (45, 82), (45, 99), (33, 94)), (16, 24)),
        "notice1": (((137, 139), (149, 146), (149, 159), (137, 153)), (16, 24)),
        "dashboard0": (((36, 150), (76, 168), (70, 176), (31, 158)), (48, 20)),
        "dashboard1": (((98, 179), (137, 196), (131, 205), (94, 188)), (48, 20)),
    }
    for suffix, (points, size) in specs.items():
        images[prefix + suffix] = quad(canvas, points, size)
    # Printed wheel photographs are removed where real steering geometry replaces them.
    for suffix in ("dashboard0", "dashboard1"):
        tex = images[prefix + suffix]
        for y in range(tex.height):
            for x in range(tex.width):
                if ((x / tex.width - 0.46) / 0.22) ** 2 + (
                    (y / tex.height - 0.52) / 0.55
                ) ** 2 < 1:
                    tex.putpixel((x, y), (0, 0, 0, 0))
    return prefix


def plane(m, ps, key, reverse=False):
    uv = [(0, 1), (0, 0), (1, 0), (1, 1)]
    m.face(ps[::-1] if reverse else ps, key, uv[::-1] if reverse else uv)


def ear_tri(points):
    ids = list(range(len(points)))
    out = []
    area = sum(
        points[i][0] * points[(i + 1) % len(points)][1]
        - points[(i + 1) % len(points)][0] * points[i][1]
        for i in ids
    )
    if area < 0:
        ids.reverse()

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    while len(ids) > 3:
        for k, j in enumerate(ids):
            i, l = ids[k - 1], ids[(k + 1) % len(ids)]
            if cross(points[i], points[j], points[l]) <= 1e-12:
                continue
            if any(
                cross(points[i], points[j], points[t]) >= 0
                and cross(points[j], points[l], points[t]) >= 0
                and cross(points[l], points[i], points[t]) >= 0
                for t in ids
                if t not in (i, j, l)
            ):
                continue
            out.append((i, j, l))
            ids.pop(k)
            break
        else:
            raise ValueError("non-simple seat outline")
    out.append(tuple(ids))
    return out


def monitor_pod(m, cx, paint):
    outline = [
        (-0.33, 0.88),
        (0.33, 0.88),
        (0.39, 0.94),
        (0.39, 1.08),
        (0.37, 1.10),
        (0.37, 1.63),
        (0.32, 1.68),
        (-0.32, 1.68),
        (-0.37, 1.63),
        (-0.37, 1.10),
        (-0.39, 1.08),
        (-0.39, 0.94),
    ]
    back = [(cx + x, -0.20, z) for x, z in outline]
    front = [(cx + x, 0.005, z) for x, z in outline]
    for tri in ear_tri(outline):
        m.face([back[i] for i in tri], paint)
        m.face([front[i] for i in tri[::-1]], paint)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        m.face([back[i], front[i], front[j], back[j]], paint)


def seat(m, cx, paint, black, art):
    chamfer(m, cx - 0.31, cx + 0.31, 0.52, 0.91, 0.37, 0.56, 0.055, paint)
    m.box(cx - 0.26, cx + 0.26, 0.63, 0.91, 0.14, 0.37, black)
    outline = [
        (-0.27, 0.35),
        (0.27, 0.35),
        (0.27, 0.78),
        (0.23, 1.055),
        (0.10, 1.08),
        (0, 1.02),
        (-0.10, 1.08),
        (-0.23, 1.055),
    ]
    front = [(cx + x, 0.88 + 0.08 * (z - 0.35), z) for x, z in outline]
    back = [(cx + x, 0.96 + 0.08 * (z - 0.35), z) for x, z in outline]
    for tri in ear_tri(outline):
        m.face([front[i] for i in tri], paint)
        m.face([back[i] for i in tri[::-1]], paint)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        m.face([front[i], back[i], back[j], front[j]], paint)
    # Print lies directly on the sloped rear shell, not a floating tangent plane.
    z0, z1 = 0.36, 0.52
    plane(
        m,
        [
            (cx - 0.15, 0.9605 + 0.08 * (z0 - 0.35), z0),
            (cx - 0.15, 0.9605 + 0.08 * (z1 - 0.35), z1),
            (cx + 0.15, 0.9605 + 0.08 * (z1 - 0.35), z1),
            (cx + 0.15, 0.9605 + 0.08 * (z0 - 0.35), z0),
        ],
        art,
    )
    for sign in (-1, 1):
        m.box(
            cx + sign * 0.18 - 0.025,
            cx + sign * 0.18 + 0.025,
            0.89,
            0.965,
            0.79,
            1.00,
            paint,
        )
    for z0 in (0.64, 0.86):
        rib = Mesh()
        rib.box(cx - 0.14, cx + 0.14, 0.958, 0.979, z0, z0 + 0.022, paint)
        for ps, key, uv in rib.faces:
            m.face([(x, y + 0.08 * (z - 0.35), z) for x, y, z in ps], key, uv)


def wheel(m, cx, key, metal, red):
    p = Mesh()
    p.torus(0, 0, 0, 0.082, 0.012, key, 24, 4)
    for i in range(3):
        a = i * math.tau / 3
        p.segment(
            (0, 0, 0), (0.070 * math.cos(a), 0.070 * math.sin(a), 0), 0.007, metal, 5
        )
    p.frustum(0, 0, -0.010, 0.025, 0.025, 0.025, metal, 8)
    theta = math.radians(-65)
    c, s = math.cos(theta), math.sin(theta)
    for ps, k, uv in p.faces:
        m.face(
            [(cx + x, 0.30 + c * y - s * z, 0.94 + s * y + c * z) for x, y, z in ps],
            k,
            uv,
        )
    m.segment(
        (cx, 0.30 + s * 0.105, 0.94 - c * 0.105), (cx, 0.30, 0.94), 0.018, metal, 12
    )
    for dx in (-0.17, 0.17):
        m.ellipsoid(cx + dx, 0.30, 0.89, 0.018, 0.015, 0.012, red, 6, 4)


def whole(images, prefix):
    rgb = {
        "black": (22, 25, 28),
        "edge": (49, 53, 58),
        "yellow": (255, 214, 18),
        "orange": (227, 135, 25),
        "seat": (196, 178, 49),
        "seat_edge": (128, 116, 37),
        "silver": (164, 168, 161),
        "red": (138, 27, 17),
        "blue": (33, 68, 106),
        "green": (34, 96, 40),
        "white": (190, 191, 180),
        "coin_face": (109, 111, 98),
    }
    c = {k: material(images, "arcade_machine1_" + k, v) for k, v in rgb.items()}
    m = Mesh()
    m.box(-0.42, 1.42, -0.48, -0.18, 0, 1.77, c["black"])
    m.box(-0.40, 1.40, -0.48, -0.17, 1.71, 1.79, c["white"])
    for station, cx in enumerate((0.02, 1.00)):
        # Separate black platforms have a sloped front ramp and no duplicated assembly.
        ring = [(-0.07, 0), (1.18, 0), (1.04, 0.17), (-0.07, 0.17)]
        for x, ps in ((cx - 0.43, ring[::-1]), (cx + 0.43, ring)):
            m.face([(x, y, z) for y, z in ps], c["edge"])
        for j, (y, z) in enumerate(ring):
            yy, zz = ring[(j + 1) % 4]
            m.face(
                [
                    (cx - 0.43, y, z),
                    (cx - 0.43, yy, zz),
                    (cx + 0.43, yy, zz),
                    (cx + 0.43, y, z),
                ],
                c["edge"],
            )
        m.box(cx - 0.35, cx + 0.35, -0.18, 0.28, 0.17, 0.89, c["black"])
        monitor_pod(m, cx, c["yellow"])
        m.box(cx - 0.286, cx + 0.286, 0.005, 0.017, 0.913, 1.565, c["orange"])
        m.box(cx - 0.265, cx + 0.265, 0.017, 0.022, 0.930, 1.545, c["black"])
        plane(
            m,
            [
                (cx - 0.248, 0.0225, 0.943),
                (cx - 0.248, 0.0225, 1.530),
                (cx + 0.248, 0.0225, 1.530),
                (cx + 0.248, 0.0225, 0.943),
            ],
            prefix + "screen" + str(station),
        )
        plane(
            m,
            [
                (cx - 0.248, 0.006, 1.574),
                (cx - 0.248, 0.006, 1.654),
                (cx + 0.248, 0.006, 1.654),
                (cx + 0.248, 0.006, 1.574),
            ],
            prefix + "header" + str(station),
        )
        for dx in (-0.335, 0.335):
            m.ellipsoid(cx + dx, 0.028, 1.10, 0.045, 0.025, 0.100, c["silver"], 12, 6)
            m.ellipsoid(cx + dx, 0.055, 1.10, 0.028, 0.008, 0.076, c["black"], 10, 5)
        # Sloping control console with source print around the geometric steering wheel.
        console = [(0.06, 0.72), (0.37, 0.72), (0.37, 0.821), (0.07, 0.971)]
        m.face([(cx - 0.35, y, z) for y, z in console[::-1]], c["black"])
        m.face([(cx + 0.35, y, z) for y, z in console], c["black"])
        for ii, (y, z) in enumerate(console):
            yy, zz = console[(ii + 1) % 4]
            m.face(
                [
                    (cx - 0.35, y, z),
                    (cx - 0.35, yy, zz),
                    (cx + 0.35, yy, zz),
                    (cx + 0.35, y, z),
                ],
                c["black"],
            )
        ps = [
            (cx - 0.35, 0.37, 0.8215),
            (cx - 0.35, 0.07, 0.9715),
            (cx + 0.35, 0.07, 0.9715),
            (cx + 0.35, 0.37, 0.8215),
        ]
        plane(m, ps, prefix + "dashboard" + str(station))
        wheel(m, cx, c["black"], c["silver"], c["red"])
        for dx in (-0.10, 0.10):
            m.box(
                cx + dx - 0.014, cx + dx + 0.014, 0.279, 0.287, 0.31, 0.40, c["silver"]
            )
        seat(m, cx - 0.02, c["seat"], c["black"], prefix + "seat" + str(station))
        for j in range(3):
            xx = cx - 0.19 + j * 0.13
            m.box(
                xx - 0.035,
                xx + 0.035,
                -0.28,
                -0.19,
                1.79,
                1.81,
                c["green"] if station == 0 else c["blue"],
            )
            m.frustum(
                xx,
                -0.235,
                1.81,
                0.014,
                0.021,
                0.075,
                c["red"] if station == 0 else c["orange"],
                6,
            )
            m.ellipsoid(xx, -0.235, 1.898, 0.017, 0.016, 0.020, c["silver"], 8, 5)
            for sign in (-1, 1):
                m.segment(
                    (xx + sign * 0.018, -0.235, 1.858),
                    (xx + sign * 0.029, -0.221, 1.831),
                    0.005,
                    c["silver"],
                    6,
                )
                m.box(
                    xx + sign * 0.010 - 0.004,
                    xx + sign * 0.010 + 0.004,
                    -0.241,
                    -0.229,
                    1.806,
                    1.823,
                    c["black"],
                )
        # The observed attached notice cards retain their own original artwork.
        nx = cx - 0.34 if station == 0 else cx + 0.28
        m.box(nx - 0.07, nx + 0.07, 0.01, 0.019, 1.47, 1.69, c["white"])
        plane(
            m,
            [
                (nx - 0.065, 0.0195, 1.48),
                (nx - 0.065, 0.0195, 1.68),
                (nx + 0.065, 0.0195, 1.68),
                (nx + 0.065, 0.0195, 1.48),
            ],
            prefix + "notice" + str(station),
        )
    # Central service/coin tower with finite slots, between the two consoles.
    m.box(0.42, 0.60, 0.11, 0.39, 0.17, 0.87, c["edge"])
    m.box(0.43, 0.59, 0.389, 0.398, 0.20, 0.84, c["coin_face"])
    for x in (0.46, 0.53):
        m.box(x - 0.017, x + 0.017, 0.3905, 0.399, 0.24, 0.285, c["black"])
    for x in (0.46, 0.53):
        m.box(x - 0.008, x + 0.008, 0.391, 0.401, 0.72, 0.76, c["silver"])
    # Wide illustrated tilted marquee across both stations.
    m.box(-0.42, 1.42, -0.475, -0.455, 1.80, 2.15, c["edge"])
    plane(
        m,
        [
            (-0.40, -0.4545, 1.83),
            (-0.40, -0.4545, 2.13),
            (1.40, -0.4545, 2.13),
            (1.40, -0.4545, 1.83),
        ],
        prefix + "marquee",
    )
    for x in (-0.42, 1.40):
        m.box(x, x + 0.02, -0.48, -0.45, 1.80, 2.16, c["silver"])
    m.box(-0.42, 1.42, -0.48, -0.45, 2.14, 2.16, c["silver"])
    for key in set(k for ps, k, uv in m.faces):
        if not key.startswith(prefix):
            planar_uv(m, key, 0.2)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not all(n in source_art for n in NAMES):
        raise ValueError("Twin arcade requires all eight original source parts")
    prefix = textures(images, name, values, image, source_art)
    local = dict(props)
    local["_GridCells"] = ((0, 0), (1, 0), (0, 1), (1, 1))
    m = orient(whole(images, prefix), local)
    m.smooth(("begonia_arcade_machine1_seat", "begonia_arcade_machine1_silver"))
    return (
        m,
        "Twin seated arcade assembly, original two screens/marquee/seat prints, yellow monitor pods, controls, speakers and sculpted seats",
    )
