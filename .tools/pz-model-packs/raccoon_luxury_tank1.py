"""Two-cell planted aquarium with real contents, glass and an arched lamp hood."""

import math, random
from PIL import Image, ImageFilter
from model_geometry import Mesh
from begonia_furniture import material, orient, chamfer
from raccoon_bedroom import planar_uv
from rocco_bathroom import superellipse, connect

NAMES = {f"shisan_furniture_4_{i}" for i in range(56, 60)}


def ring(rx, ry, z, x=0.5, y=-0.085):
    return superellipse(rx, ry, z, cx=x, cy=y, power=0.20, count=24)


def sleeve(m, outer0, outer1, inner0, inner1, key):
    connect(m, outer0, outer1, key)
    connect(m, inner0, inner1, key, False)
    connect(m, outer1, inner1, key)
    connect(m, inner0, outer0, key)


def finish(images, values, image, source_art):
    key = "luxury_fish_tank1_sand"
    if key in images:
        return key
    if source_art:
        values, image = source_art["shisan_furniture_4_56"]
    # Preserve pale source substrate colors without baking foreground contents in.
    colors = [
        c[:3]
        for c in image.getdata()
        if c[3] > 240
        and min(c[:3]) > 145
        and c[0] > c[2] * 1.04
        and abs(c[0] - c[1]) < 35
    ]
    if not colors:
        raise ValueError("Aquarium source has no opaque substrate palette")
    rng = random.Random(361)
    tex = Image.new("RGBA", (96, 96))
    tex.putdata([colors[rng.randrange(len(colors))] + (255,) for _ in range(96 * 96)])
    images[key] = tex
    return key


def leaf(m, a, b, width, key):
    # A thin closed lens retains finite leaf edges without becoming a painted card.
    ax, ay, az = a
    bx, by, bz = b
    if bx < -0.40:
        bx = ax + abs(bx - ax)
    if bx > 1.40:
        bx = ax - abs(bx - ax)
    b = (bx, by, bz)
    mx, my, mz = (ax + bx) / 2, (ay + by) / 2, (az + bz) / 2
    ps = [a, (mx - width, my, mz), b, (mx + width, my, mz)]
    front = [(x, y + 0.003, z) for x, y, z in ps]
    back = [(x, y - 0.003, z) for x, y, z in ps]
    m.face(front, key)
    m.face(back[::-1], key)
    for i in range(4):
        j = (i + 1) % 4
        m.face([front[i], back[i], back[j], front[j]], key)


def ribbon(m, x, y, height, index, key):
    rows = []
    for j in range(5):
        t = j / 4
        xx = x + 0.045 * math.sin(index + t * 1.9) * t
        yy = y + 0.05 * math.sin(t * math.pi)
        z = 0.125 + height * t
        width = 0.012 * math.sin(math.pi * (0.10 + 0.90 * t)) + 0.001
        rows.append(
            [
                (xx - width, yy - 0.002, z),
                (xx + width, yy - 0.002, z),
                (xx + width, yy + 0.002, z),
                (xx - width, yy + 0.002, z),
            ]
        )
    # Cross-sections run counterclockwise in XY; both leaf skins and finite edges remain closed.
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for j in range(4):
            k = (j + 1) % 4
            m.face([a[j], a[k], b[k], b[j]], key)


def source_canvas(art, facing="S"):
    canvas = Image.new("RGBA", (320, 384))
    for index, gx, gy in (
        ((56, 0, 0), (57, 1, 0)) if facing == "S" else ((59, 0, 0), (58, 0, 1))
    ):
        values, image = art[f"shisan_furniture_4_{index}"]
        canvas.alpha_composite(
            image, (64 + values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy))
        )
    return canvas


def backing_finish(images, art, wood, rock):
    key = "luxury_fish_tank1_observed_backing"
    if key in images:
        return key
    canvas = source_canvas(art)
    patch = canvas.crop((156, 181, 164, 194))
    if patch.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Aquarium gray finish crosses alpha")
    colors = [
        tuple(min(255, round(v * 1.16)) for v in pixel[:3])
        for pixel in patch.getdata()
        if 80 < sum(pixel[:3]) / 3 < 190 and max(pixel[:3]) - min(pixel[:3]) < 35
    ]
    if not colors:
        raise ValueError("Aquarium source has no clean gray coverage")
    rng = random.Random(198)
    finish = Image.new("RGBA", (96, 64))
    finish.putdata(
        [colors[rng.randrange(len(colors))] + (255,) for _ in range(96 * 64)]
    )
    finish = finish.filter(ImageFilter.GaussianBlur(1.0))
    for _ in range(40):
        finish.putpixel((rng.randrange(96), rng.randrange(64)), (68, 91, 72, 255))
    images[key] = finish
    images[rock] = (
        finish.convert("RGB").point(lambda v: round(v * 0.82)).convert("RGBA")
    )
    branch = canvas.crop((120, 201, 127, 204))
    if branch.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Driftwood finish crosses alpha")
    images[wood] = (
        branch.convert("RGB")
        .point(lambda v: min(255, round(v * 1.2)))
        .convert("RGBA")
        .resize((56, 24), Image.Resampling.BILINEAR)
    )
    return key


def driftwood(m, path, radius, key):
    points = []
    for i in range(len(path) - 1):
        a, b, c, d = (
            path[max(0, i - 1)],
            path[i],
            path[i + 1],
            path[min(len(path) - 1, i + 2)],
        )
        for j in range(3):
            t = j / 3
            points.append(
                tuple(
                    0.5
                    * (
                        (2 * b[k])
                        + (-a[k] + c[k]) * t
                        + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                        + (-a[k] + 3 * b[k] - 3 * c[k] + d[k]) * t * t * t
                    )
                    for k in range(3)
                )
            )
    points.append(path[-1])
    rows = []
    for i, center in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        tangent = [b[k] - a[k] for k in range(3)]
        length = math.sqrt(sum(v * v for v in tangent))
        tx, ty, tz = (v / length for v in tangent)
        n = (-tz, 0, tx)
        length = math.sqrt(sum(v * v for v in n))
        n = tuple(v / length for v in n)
        q = (ty * n[2] - tz * n[1], tz * n[0] - tx * n[2], tx * n[1] - ty * n[0])
        u = i / (len(points) - 1)
        r = radius * (1.20 - 0.45 * u + 0.08 * math.sin(u * 17))
        rows.append(
            [
                tuple(
                    center[k]
                    + r
                    * (
                        math.cos(j * math.tau / 10) * n[k]
                        + math.sin(j * math.tau / 10) * q[k]
                    )
                    for k in range(3)
                )
                for j in range(10)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(10):
            j = (i + 1) % 10
            m.face([a[i], a[j], b[j], b[i]], key)


def fish(m, x, y, z, size, silver, yellow, dark, angel=False):
    body_start = len(m.faces)
    m.ellipsoid(
        x,
        y,
        z,
        0.065 * size,
        0.024 * size,
        0.067 * size if angel else 0.030 * size,
        silver,
        10,
        4,
    )
    if angel:
        for i in range(body_start, len(m.faces)):
            ps, key, uv = m.faces[i]
            cx = sum(p[0] for p in ps) / len(ps)
            cz = sum(p[2] for p in ps) / len(ps)
            if any(
                abs(cx - (x + offset * size)) < 0.010 * size
                for offset in (-0.037, 0.018)
            ):
                key = dark
            elif cx < x - 0.025 * size and cz > z + 0.015 * size:
                key = yellow
            m.faces[i] = (ps, key, uv)

    def fin(points, key):
        area = sum(
            points[i][0] * points[(i + 1) % 3][1]
            - points[(i + 1) % 3][0] * points[i][1]
            for i in range(3)
        )
        if area > 0:
            points = points[::-1]
        front = [(a, y + 0.004 * size, c) for a, c in points]
        back = [(a, y - 0.004 * size, c) for a, c in points]
        m.face(front, key)
        m.face(back[::-1], key)
        for i in range(3):
            j = (i + 1) % 3
            m.face([front[i], back[i], back[j], front[j]], key)

    fin(
        [
            (x + 0.045 * size, z),
            (x + 0.115 * size, z + 0.05 * size),
            (x + 0.115 * size, z - 0.05 * size),
        ],
        silver,
    )
    if angel:
        fin(
            [
                (x - 0.045 * size, z + 0.02 * size),
                (x + 0.04 * size, z + 0.035 * size),
                (x - 0.01 * size, z + 0.18 * size),
            ],
            yellow,
        )
        fin(
            [
                (x - 0.04 * size, z - 0.025 * size),
                (x + 0.04 * size, z - 0.025 * size),
                (x + 0.025 * size, z - 0.17 * size),
            ],
            silver,
        )
        m.segment(
            (x - 0.015 * size, y + 0.025 * size, z - 0.06 * size),
            (x + 0.02 * size, y + 0.025 * size, z - 0.26 * size),
            0.002,
            silver,
            5,
        )
    m.ellipsoid(
        x - 0.046 * size,
        y + 0.021 * size,
        z + 0.012 * size,
        0.008 * size,
        0.004 * size,
        0.008 * size,
        dark,
        6,
        4,
    )


def whole(images, values, image, source_art):
    m = Mesh()
    sand = finish(images, values, image, source_art)
    colors = {
        "frame": (48, 52, 49),
        "hood": (49, 54, 62),
        "groove": (12, 15, 17),
        "wood": (194, 180, 147),
        "rock": (102, 105, 88),
        "green": (98, 144, 55),
        "palegreen": (156, 189, 75),
        "leaf": (112, 166, 61),
        "terra": (165, 88, 34),
        "terra_inner": (65, 35, 16),
        "cream": (197, 187, 150),
        "red": (145, 57, 43),
        "silver": (202, 210, 198),
        "yellow": (207, 203, 72),
        "black": (24, 28, 25),
        "led": (183, 11, 6),
        "white": (186, 193, 185),
    }
    c = {k: material(images, "luxury_fish_tank1_" + k, v) for k, v in colors.items()}
    back = backing_finish(images, source_art, c["wood"], c["rock"])
    glass = material(images, "luxury_fish_tank1_glass", (133, 170, 171))
    images[glass].putalpha(42)
    water = material(images, "luxury_fish_tank1_water", (140, 172, 163))
    images[water].putalpha(14)
    chamfer(m, -0.45, 1.45, -0.50, 0.33, 0, 0.075, 0.08, c["frame"])
    sleeve(
        m,
        ring(0.95, 0.415, 1.145),
        ring(0.95, 0.415, 1.19),
        ring(0.915, 0.380, 1.145),
        ring(0.915, 0.380, 1.19),
        c["frame"],
    )
    sleeve(
        m,
        ring(0.938, 0.403, 0.075),
        ring(0.938, 0.403, 1.155),
        ring(0.931, 0.396, 0.075),
        ring(0.931, 0.396, 1.155),
        glass,
    )
    chamfer(m, -0.42, 1.42, -0.47, 0.30, 0.075, 1.135, 0.07, water)
    chamfer(m, -0.416, 1.416, -0.466, 0.296, 0.075, 0.125, 0.07, sand)
    # The source has broad gray speckled rear coverage; its exact backing material is inferred.
    m.box(-0.414, 1.414, -0.465, -0.452, 0.125, 1.13, back)
    for x, y, rx, ry, rz in (
        (-0.26, -0.21, 0.16, 0.12, 0.17),
        (0.46, -0.10, 0.15, 0.11, 0.18),
        (0.88, -0.25, 0.20, 0.11, 0.20),
        (1.22, 0.03, 0.14, 0.12, 0.11),
    ):
        m.ellipsoid(x, y, 0.125 + rz, rx, ry, rz, c["rock"], 10, 4)
    # Branching pale driftwood crosses the front substrate with two rising roots.
    for path, radius in (
        (
            [
                (-0.35, 0.18, 0.165),
                (-0.04, 0.19, 0.22),
                (0.25, 0.20, 0.33),
                (0.51, 0.19, 0.29),
                (0.80, 0.14, 0.22),
                (1.11, 0.11, 0.25),
            ],
            0.035,
        ),
        (
            [
                (0.43, 0.19, 0.27),
                (0.68, 0.13, 0.48),
                (0.95, 0.05, 0.56),
                (1.21, 0.05, 0.64),
            ],
            0.027,
        ),
        ([(0.05, 0.20, 0.22), (0.02, 0.08, 0.37), (-0.18, 0.02, 0.49)], 0.020),
    ):
        driftwood(m, path, radius, c["wood"])
    driftwood(
        m,
        [(0.05, 0.20, 0.25), (0.11, 0.225, 0.18), (0.17, 0.24, 0.14)],
        0.020,
        c["wood"],
    )
    driftwood(
        m,
        [(0.65, 0.16, 0.25), (0.72, 0.20, 0.19), (0.76, 0.22, 0.137)],
        0.018,
        c["wood"],
    )
    # Fine upright stems and broader arched leaves reproduce the planted background.
    for cluster, x in enumerate((-0.30, -0.10, 0.80, 1.12, 1.28)):
        for j in range(7):
            xx = x + (j - 3) * 0.025
            yy = -0.31 + 0.035 * (j % 2)
            height = 0.62 + 0.13 * ((cluster + j) % 4)
            tip = (xx + 0.025 * math.sin(j + cluster), yy, 0.125 + height)
            m.segment((xx, yy, 0.125), tip, 0.004, c["green"], 5)
            ribbon(
                m,
                xx,
                yy,
                height,
                j + cluster,
                c["palegreen"] if j % 3 == 0 else c["leaf"],
            )
            if j % 2 == 0:
                for k in (1, 2):
                    z = 0.125 + height * k / 3
                    leaf(
                        m,
                        (xx, yy, z),
                        (xx + (0.12 if (j + k) % 2 else -0.10), yy + 0.015, z + 0.17),
                        0.025,
                        c["palegreen"],
                    )
    for x, y, sign in ((0.68, 0.02, 1), (1.14, -0.03, -1)):
        for j in range(3):
            leaf(
                m,
                (x, y, 0.14),
                (x + sign * (0.10 + j * 0.025), y + 0.025, 0.52 + j * 0.10),
                0.037,
                c["leaf"],
            )
    for index in range(9):
        x = -0.25 + index * 0.18
        y = -0.24 + 0.055 * (index % 3)
        m.ellipsoid(
            x,
            y,
            1.115,
            0.055,
            0.035,
            0.007,
            c["leaf"] if index % 2 else c["palegreen"],
            8,
            4,
        )
    # Small open terracotta tube, lying with its opening toward the source front.
    rows = []
    for radius, axis in ((0.080, 0), (0.080, 0.15), (0.057, 0.15), (0.057, 0)):
        rows.append(
            [
                (
                    0.12 + radius * math.cos(i * math.tau / 12),
                    0.25 - axis,
                    0.205 + radius * math.sin(i * math.tau / 12),
                )
                for i in range(12)
            ]
        )
    for side, (a, b) in enumerate(zip(rows, rows[1:] + rows[:1])):
        key = c["terra_inner"] if side == 2 else c["terra"]
        for i in range(12):
            j = (i + 1) % 12
            m.face([a[i], a[j], b[j]], key)
            m.face([a[i], b[j], b[i]], key)
    # Curved open red/cream shell ornament, with a pale inner bed.
    outer0 = superellipse(0.09, 0.06, 0.125, cx=1.16, cy=0.18, power=0.7, count=16)
    outer1 = [
        (
            1.16 + 0.19 * math.cos(i * math.tau / 16),
            0.18 + 0.115 * math.sin(i * math.tau / 16),
            0.24 - 0.07 * math.sin(i * math.tau / 16),
        )
        for i in range(16)
    ]
    inner1 = [
        (1.16 + (x - 1.16) * 0.88, 0.18 + (y - 0.18) * 0.84, z - 0.008)
        for x, y, z in outer1
    ]
    inner0 = superellipse(0.075, 0.045, 0.145, cx=1.16, cy=0.18, power=0.7, count=16)
    connect(m, outer0, outer1, c["cream"])
    connect(m, outer1, inner1, c["red"])
    connect(m, inner0, inner1, c["cream"], False)
    m.face(outer0[::-1], c["cream"])
    m.face(inner0, sand)
    fish(m, 0.29, 0.13, 0.82, 1.1, c["silver"], c["yellow"], c["black"], True)
    fish(m, -0.25, 0.13, 0.48, 0.72, c["silver"], c["yellow"], c["black"])
    # Rounded longitudinal hood, overhanging the rear portion of the open tank.
    profile = [
        (
            -0.185 + 0.305 * math.cos(i * math.pi / 12),
            1.205 + 0.27 * math.sin(i * math.pi / 12),
        )
        for i in range(13)
    ]
    m.face([(-0.46, y, z) for y, z in profile[::-1]], c["hood"])
    m.face([(1.46, y, z) for y, z in profile], c["hood"])
    for i, (y, z) in enumerate(profile):
        yy, zz = profile[(i + 1) % len(profile)]
        m.face(
            [(-0.46, y, z), (-0.46, yy, zz), (1.46, yy, zz), (1.46, y, z)], c["hood"]
        )
    for x in (-0.425, 1.425):
        m.box(x - 0.020, x + 0.020, -0.21, -0.16, 1.18, 1.21, c["hood"])
    m.box(-0.45, 1.45, -0.033, -0.025, 1.431, 1.436, c["groove"])
    for y, z, key in (
        (-0.185, 1.295, "led"),
        (-0.25, 1.31, "white"),
        (-0.12, 1.31, "white"),
    ):
        m.ellipsoid(1.465, y, z, 0.004, 0.010, 0.010, c[key], 6, 4)
    for key in set(k for ps, k, uv in m.faces):
        planar_uv(m, key, 0.2)
    return m


def fit_source(mesh, canvas):
    target = canvas.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    target = (target[0] - 64, target[1], target[2] - 64, target[3])

    def bounds(m):
        p = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, k, u in m.faces
            for x, y, z in ps
        ]
        return (
            min(q[0] for q in p),
            min(q[1] for q in p),
            max(q[0] for q in p),
            max(q[1] for q in p),
        )

    a, b, c, d = bounds(mesh)
    scale = (target[2] - target[0]) / (c - a)
    original = Mesh()
    original.faces = [
        ([(x * scale, y * scale, z) for x, y, z in ps], k, u) for ps, k, u in mesh.faces
    ]
    lo, hi = 0.4, 1.6
    for _ in range(40):
        f = (lo + hi) / 2
        trial = Mesh()
        trial.faces = [
            ([(x, y, z * f) for x, y, z in ps], k, u) for ps, k, u in original.faces
        ]
        a, b, c, d = bounds(trial)
        if d - b < target[3] - target[1]:
            lo = f
        else:
            hi = f
    sx = ((target[0] + target[2] - a - c) / 2) / 64
    sy = ((target[1] + target[3] - b - d) / 2) / 32
    return trial.transformed(dx=(sx + sy) / 2, dy=(sy - sx) / 2)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Aquarium requires original complete source art")
    local = dict(props)
    local["_GridCells"] = (
        ((0, 0), (1, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1))
    )
    turn = 0 if props["Facing"] == "S" else 270
    shift = 0 if props["Facing"] == "S" else 1
    world = whole(images, values, image, source_art).transformed(turn, dy=shift)
    fitted = (
        fit_source(world, source_canvas(source_art, props["Facing"]))
        .transformed(dy=-shift)
        .transformed(-turn)
    )
    return (
        orient(fitted, local),
        "Whole planted aquarium partition: arched hood, real glass/water, sand, driftwood, rocks, plants, tube/shell ornaments and two observed fish",
    )
