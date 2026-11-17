"""Empty padded folding fishing recliner with side pouch and two bottles."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_4_" + str(i) for i in range(98, 102)}
PREFIX = "fishing_chair_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def by(z):
    return -0.18 - (z - 0.58) * 0.345


def back_panel(m, outline, thickness, key, frontkey=None):
    # Outline is CCW in X/Z; its front therefore needs reversed winding.
    front = [(x, by(z) + 0.015, z) for x, z in outline]
    back = [(x, y - thickness, z) for x, y, z in front]
    uv = [((x + 0.34) / 0.68, 1 - (z - 0.58) / 0.86) for x, y, z in front]
    m.face(front[::-1], frontkey or key, uv[::-1])
    m.face(back, key, uv)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        m.face([front[i], front[j], back[j], back[i]], key, UV)


def box(m, x0, x1, y0, y1, z0, z1, key):
    i = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    m.faces[i:] = [(ps, mat, UV) for ps, mat, _ in m.faces[i:]]


def cup(m, x, y, z, key):
    sides = 12
    for r0, r1, z0, z1, reverse in (
        (0.043, 0.043, z, z + 0.16, False),
        (0.036, 0.036, z + 0.005, z + 0.16, True),
    ):
        for i in range(sides):
            a = i * math.tau / sides
            b = (i + 1) * math.tau / sides
            ps = [
                (x + r0 * math.cos(a), y + r0 * math.sin(a), z0),
                (x + r0 * math.cos(b), y + r0 * math.sin(b), z0),
                (x + r1 * math.cos(b), y + r1 * math.sin(b), z1),
                (x + r1 * math.cos(a), y + r1 * math.sin(a), z1),
            ]
            m.face(ps[::-1] if reverse else ps, key, UV)
    for i in range(sides):
        a = i * math.tau / sides
        b = (i + 1) * math.tau / sides
        m.face(
            [
                (x + 0.043 * math.cos(a), y + 0.043 * math.sin(a), z + 0.16),
                (x + 0.043 * math.cos(b), y + 0.043 * math.sin(b), z + 0.16),
                (x + 0.036 * math.cos(b), y + 0.036 * math.sin(b), z + 0.16),
                (x + 0.036 * math.cos(a), y + 0.036 * math.sin(a), z + 0.16),
            ],
            key,
            UV,
        )
    m.frustum(x, y, z - 0.004, 0.043, 0.043, 0.009, key, 12)


def quilt_pad(m, z0, z1, key):
    nx, nz = 6, 2

    def point(i, j, front):
        u, v = i / nx, j / nz
        x = -0.205 + 0.410 * u
        z = z0 + (z1 - z0) * v
        y = by(z) + (
            0.038 + 0.016 * math.sin(math.pi * u) * math.sin(math.pi * v)
            if front
            else 0.017
        )
        return x, y, z

    def emit(points, key):
        m.face(
            points,
            key,
            [((x + 0.34) / 0.68, 1 - (z - 0.58) / 0.86) for x, y, z in points],
        )

    for j in range(nz):
        for i in range(nx):
            emit(
                [
                    point(i, j, True),
                    point(i, j + 1, True),
                    point(i + 1, j + 1, True),
                    point(i + 1, j, True),
                ],
                key,
            )
            emit(
                [
                    point(i, j, False),
                    point(i + 1, j, False),
                    point(i + 1, j + 1, False),
                    point(i, j + 1, False),
                ],
                key,
            )
    boundary = (
        [(i, 0) for i in range(nx + 1)]
        + [(nx, j) for j in range(1, nz + 1)]
        + [(i, nz) for i in range(nx - 1, -1, -1)]
        + [(0, j) for j in range(nz - 1, 0, -1)]
    )
    for i, (a, b) in enumerate(boundary):
        c, d = boundary[(i + 1) % len(boundary)]
        emit(
            [
                point(a, b, False),
                point(a, b, True),
                point(c, d, True),
                point(c, d, False),
            ],
            key,
        )


def seat_pad(m, key):
    rows = []
    for z, scale in ((0.555, 0.94), (0.581, 1), (0.603, 0.94)):
        row = []
        for cx, cy, start in (
            (0.175, -0.153, -90),
            (0.175, 0.327, 0),
            (-0.175, 0.327, 90),
            (-0.175, -0.153, 180),
        ):
            for j in range(5):
                a = math.radians(start + j * 22.5)
                row.append(
                    (
                        (cx + 0.04 * math.cos(a)) * scale,
                        0.087 + (cy + 0.04 * math.sin(a) - 0.087) * scale,
                        z,
                    )
                )
        rows.append(row)

    def emit(ps):
        m.face(ps, key, [((x + 0.215) / 0.43, (y + 0.193) / 0.56) for x, y, z in ps])

    emit(rows[0][::-1])
    emit(rows[-1])
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            emit([a[i], a[j], b[j], b[i]])


def fit_reference(mesh, values, image):
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    x0, y0, x1, y1 = (bounds[i] + values[4 + i % 2] for i in range(4))

    def projected(m):
        points = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, k, u in m.faces
            for x, y, z in ps
        ]
        return (
            min(p[0] for p in points),
            min(p[1] for p in points),
            max(p[0] for p in points),
            max(p[1] for p in points),
        )

    a, b, c, d = projected(mesh)
    xy = (x1 - x0) / (c - a)
    mesh.faces = [
        ([(x * xy, y * xy, z) for x, y, z in ps], k, u) for ps, k, u in mesh.faces
    ]
    original = mesh
    lo, hi = 0.4, 1.4
    for _ in range(40):
        factor = (lo + hi) / 2
        trial = Mesh()
        trial.faces = [
            ([(x, y, z * factor) for x, y, z in ps], k, u)
            for ps, k, u in original.faces
        ]
        a, b, c, d = projected(trial)
        if d - b < y1 - y0:
            lo = factor
        else:
            hi = factor
    a, b, c, d = projected(trial)
    screen_x = ((x0 + x1 - a - c) / 2) / 64
    screen_y = ((y0 + y1 - b - d) / 2) / 32
    return trial.transformed(dx=(screen_x + screen_y) / 2, dy=(screen_y - screen_x) / 2)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Fishing chair requires original upholstery and rear artwork")
    green = PREFIX + "green"
    grey = PREFIX + "grey"
    logo = PREFIX + "head_logo"
    if green not in images:
        finish_source = source_art["shisan_furniture_4_98"][1]
        for key, rect in ((green, (61, 38, 75, 48)), (grey, (50, 45, 54, 53))):
            crop = finish_source.crop(rect).convert("RGBA")
            if crop.getchannel("A").getextrema()[0] < 240:
                raise ValueError("finish sample crossed source silhouette " + key)
            crop.putalpha(255)
            images[key] = crop.resize((48, 64), Image.Resampling.BILINEAR)
        quad = [(66, 8), (65, 20), (88, 31), (94, 19)]
        crop = finish_source.transform(
            (128, 64),
            Image.Transform.QUAD,
            tuple(v for p in quad for v in p),
            Image.Resampling.BICUBIC,
        ).convert("RGBA")
        if crop.getchannel("A").getextrema()[0] < 240:
            raise ValueError("logo sample crossed silhouette")
        crop.putalpha(255)
        images[logo] = crop
    backgreen = material(images, "rear_fabric", (52, 77, 38))
    metal = material(images, "frame", (149, 155, 149))
    dark = material(images, "hinges", (47, 51, 45))
    bronze = material(images, "rear_frame", (105, 97, 61))
    black = material(images, "feet", (16, 21, 17))
    arm = material(images, "arm_pads", (158, 124, 70))
    purple = material(images, "pouch", (95, 50, 78))
    white = material(images, "bottles", (195, 197, 185))
    blue = material(images, "caps", (56, 62, 122))
    rear = source_art["shisan_furniture_4_100"][1].crop((15, 22, 30, 40))
    if rear.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Rear fabric crosses alpha")
    images[backgreen] = (
        rear.convert("RGB")
        .point(lambda v: min(255, round(v * 1.2)))
        .convert("RGBA")
        .resize((48, 64), Image.Resampling.BILINEAR)
    )
    sample = source_art["shisan_furniture_4_98"][1].crop((24, 57, 29, 60))
    if sample.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Arm fabric crosses alpha")
    rgb = tuple(
        sorted(sample.getdata(), key=lambda p: p[j])[sample.width * sample.height // 2][
            j
        ]
        for j in range(3)
    )
    images[arm] = Image.new(
        "RGBA", (8, 8), tuple(min(255, round(v * 1.1)) for v in rgb) + (255,)
    )
    m = Mesh()
    # Actual tubular crossed side frames with an open under-seat space.
    for x in (-0.29, 0.29):
        m.segment((x, 0.43, 0.025), (x, -0.19, 0.585), 0.010, metal, 8)
        m.segment((x, -0.46, 0.010), (x, 0.365, 0.565), 0.010, bronze, 8)
        m.segment((x, -0.19, 0.585), (x, -0.477, 1.331), 0.010, bronze, 8)
        m.frustum(x, 0.43, 0, 0.043, 0.029, 0.020, black, 12)
        m.ellipsoid(x, 0.425, 0.039, 0.018, 0.027, 0.035, black, 8, 4)
        m.ellipsoid(x, 0.05962, 0.3595, 0.018, 0.018, 0.018, dark, 8, 4)
    m.segment((-0.29, -0.46, 0.010), (0.29, -0.46, 0.010), 0.010, metal, 8)
    m.segment((-0.29, 0.37, 0.542), (0.29, 0.37, 0.542), 0.010, metal, 8)
    m.segment((-0.29, -0.19, 0.552), (0.29, -0.19, 0.552), 0.010, metal, 8)
    m.segment((-0.29, 0.23625, 0.20), (0.29, 0.23625, 0.20), 0.009, metal, 8)
    # Finite grey seat edge, olive padded inset and leaned upholstered back.
    box(m, -0.315, 0.315, -0.202, 0.395, 0.546, 0.578, grey)
    seat_pad(m, green)
    back_start = len(m.faces)
    outline = [
        (-0.306, 0.58),
        (0.306, 0.58),
        (0.325, 1.30),
        (0.285, 1.405),
        (0.17, 1.438),
        (-0.17, 1.438),
        (-0.285, 1.405),
        (-0.325, 1.30),
    ]
    back_panel(m, outline, 0.038, backgreen)
    # Side bolsters wrap the central stitched padded strips.
    for side in (-1, 1):
        pts = [
            (side * 0.205, 0.61),
            (side * 0.31, 0.61),
            (side * 0.32, 1.19),
            (side * 0.25, 1.21),
        ]
        if side == -1:
            pts = pts[::-1]
        bolster = Mesh()
        back_panel(bolster, pts, 0.045, grey)
        m.add(bolster.transformed(dy=0.023))
    upper = Mesh()
    back_panel(
        upper,
        [
            (-0.25, 1.14),
            (0.25, 1.14),
            (0.285, 1.39),
            (0.16, 1.43),
            (-0.16, 1.43),
            (-0.285, 1.39),
        ],
        0.045,
        green,
    )
    m.add(upper.transformed(dy=0.015))
    for z in (0.67, 0.77, 0.87, 0.97, 1.07):
        quilt_pad(m, z, z + 0.093, green)
    # Head pad has the original black/yellow motif on its attached front surface.
    pts = [
        (-0.21, 1.31),
        (-0.17, 1.25),
        (0.17, 1.25),
        (0.21, 1.31),
        (0.19, 1.405),
        (-0.19, 1.405),
    ]
    pad = Mesh()
    back_panel(pad, pts, 0.012, green)
    front = [(x, by(z) + 0.0155, z) for x, z in pts]
    uv = [((x + 0.21) / 0.42, 1 - (z - 1.235) / 0.18) for x, z in pts]
    pad.face(front[::-1], logo, uv[::-1])
    m.add(pad.transformed(dy=0.025))
    m.faces[back_start:] = [
        ([(x, y, 0.58 + (z - 0.58) * 0.90) for x, y, z in ps], key, uv)
        for ps, key, uv in m.faces[back_start:]
    ]
    # Rounded tan arm pads sit on folding metal supports.
    for x in (-0.37, 0.37):
        m.segment((x, -0.15, 0.780), (x, 0.31, 0.780), 0.009, dark, 6)
        m.ellipsoid(x, 0.075, 0.810, 0.064, 0.255, 0.045, arm, 16, 6)
        m.segment((x, 0.255, 0.775), (x * 0.81, 0.19, 0.575), 0.008, metal, 6)
        m.segment((x, -0.13, 0.775), (x * 0.81, -0.2612, 0.77), 0.008, dark, 6)
    # Purple two-pocket side organizer, supported from the left arm.
    for y in (-0.07, 0.065):
        cup(m, -0.383, y, 0.39, purple)
        m.frustum(-0.383, y, 0.395, 0.028, 0.028, 0.220, white, 12)
        m.frustum(-0.383, y, 0.615, 0.015, 0.015, 0.025, white, 10)
        m.frustum(-0.383, y, 0.640, 0.018, 0.018, 0.013, blue, 10)
    box(m, -0.395, -0.387, -0.13, 0.13, 0.40, 0.60, purple)
    for y in (-0.125, 0.13):
        m.segment((-0.39, y, 0.59), (-0.37, y, 0.79), 0.006, purple, 5)
    turn = {"S": 0, "E": 270, "N": 180, "W": 90}[props["Facing"]]
    return (
        fit_reference(m.transformed(turn), values, image),
        "Empty olive and charcoal padded fishing recliner with tubular folding frame, tan arms and purple two-bottle side organizer",
    )
