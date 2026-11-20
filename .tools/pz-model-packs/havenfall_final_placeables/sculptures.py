"""Table ornaments and free-standing carved sculpture from HavenFall's artwork."""

from math import cos, pi, sin

from PIL import Image

from havenfall_storage01_furniture.paint import paint_observed_faces
from model_geometry import Mesh

OWNER = "HavenFall"
SHEET = "HavenFall-decorate-03_"
PREFIX = "havenfall_ornaments_"
K = 78.383666
COLOURS = {
    "jade": (26, 94, 61),
    "jade_detail": (49, 147, 94),
    "jade_dark": (15, 46, 37),
    "porcelain": (214, 212, 195),
    "glaze": (242, 238, 216),
    "water": (56, 73, 86),
    "white": (214, 212, 197),
    "bill": (105, 92, 60),
    "olive": (103, 107, 62),
    "fold": (132, 132, 78),
    "cream": (179, 153, 106),
    "skin": (200, 166, 126),
    "hair": (133, 104, 68),
    "wing": (182, 160, 121),
    "bronze": (115, 82, 45),
    "gold": (171, 128, 52),
    "metal": (190, 145, 58),
    "dark": (73, 51, 32),
    "dial": (185, 158, 105),
}


def lathe(m, levels, role, sides=16, center=(0, 0)):
    x, y = center
    rings = [
        [
            (x + r * cos(i * 2 * pi / sides), y + r * sin(i * 2 * pi / sides), z)
            for i in range(sides)
        ]
        for z, r in levels
    ]
    m.face(rings[0][::-1], PREFIX + role)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], PREFIX + role)
    m.face(rings[-1], PREFIX + role)


def ball(m, xyz, scale, role, radial=10, rings=4):
    m.ellipsoid(*xyz, *scale, PREFIX + role, radial, rings)


def bar(m, a, b, r, role, sides=8):
    m.segment(a, b, r, PREFIX + role, sides)


def jade():
    m = Mesh()
    lathe(
        m,
        (
            (0, 0.115),
            (0.045, 0.178),
            (0.139, 0.212),
            (0.275, 0.211),
            (0.374, 0.164),
            (0.454, 0.096),
            (0.545, 0.067),
            (0.661, 0.048),
            (0.74, 0.041),
            (0.78, 0.032),
            (0.810, 0.016),
        ),
        "jade",
        18,
    )
    for index, (level, radius) in enumerate(
        ((0.181, 0.210), (0.274, 0.207), (0.389, 0.151))
    ):
        for j in range(9):
            t = 2 * pi * (j + 0.5 * (index % 2)) / 9
            x, y = cos(t) * radius, sin(t) * radius
            ball(m, (x, y, level), (0.049, 0.048, 0.052), "jade_detail", 7, 3)
    for z, r in ((0.111, 0.194), (0.346, 0.173), (0.493, 0.074), (0.728, 0.051)):
        m.frustum(0, 0, z, r, r - 0.003, 0.019, PREFIX + "jade_dark", 18)
    return m


def porcelain():
    m = Mesh()
    lathe(
        m,
        (
            (0, 0.134),
            (0.042, 0.156),
            (0.109, 0.151),
            (0.156, 0.164),
            (0.197, 0.197),
            (0.274, 0.216),
            (0.374, 0.237),
            (0.492, 0.218),
            (0.578, 0.183),
            (0.626, 0.127),
            (0.667, 0.070),
            (0.717, 0.064),
            (0.849, 0.066),
            (0.912, 0.098),
            (0.962, 0.112),
            (0.978, 0.122),
            (0.994, 0.116),
            (0.994, 0.092),
            (0.958, 0.077),
            (0.898, 0.055),
            (0.797, 0.046),
        ),
        "porcelain",
        26,
    )
    m.torus(0, 0, 0.989, 0.108, 0.009, PREFIX + "glaze", 20, 5)
    return m


def swan():
    m = Mesh()
    lathe(
        m,
        ((0, 0.095), (0.023, 0.144), (0.056, 0.160), (0.076, 0.147), (0.086, 0.106)),
        "water",
        16,
    )
    ball(m, (-0.024, 0.021, 0.132), (0.129, 0.092, 0.072), "white", 12, 5)
    for x, y, z, w in (
        (0.018, -0.066, 0.160, 0.076),
        (-0.012, 0.063, 0.169, 0.075),
        (-0.097, 0.023, 0.175, 0.075),
        (-0.126, 0.019, 0.211, 0.040),
    ):
        ball(m, (x, y, z), (w, 0.039, 0.053), "white", 10, 4)
    neck = [
        (0.063, 0.022, 0.138),
        (0.102, 0.027, 0.175),
        (0.109, 0.031, 0.217),
        (0.096, 0.035, 0.261),
        (0.073, 0.035, 0.295),
        (0.067, 0.040, 0.327),
        (0.093, 0.040, 0.354),
        (0.126, 0.035, 0.348),
    ]
    for index, (a, b) in enumerate(zip(neck, neck[1:])):
        radius = 0.033 - 0.0024 * index
        start = tuple(x - 0.024 * (y - x) for x, y in zip(a, b))
        end = tuple(y + 0.028 * (y - x) for x, y in zip(a, b))
        bar(m, start, end, radius, "white", 8)
    ball(m, neck[-1], (0.037, 0.027, 0.028), "white")
    bar(m, (0.141, 0.038, 0.346), (0.184, 0.044, 0.335), 0.014, "bill", 7)
    return m


def angel():
    m = Mesh()
    lathe(
        m,
        ((0, 0.193), (0.018, 0.227), (0.052, 0.231), (0.076, 0.204), (0.088, 0.174)),
        "cream",
        20,
    )
    lathe(
        m,
        (
            (0.063, 0.197),
            (0.155, 0.178),
            (0.352, 0.149),
            (0.658, 0.122),
            (0.938, 0.089),
            (1.042, 0.087),
            (1.169, 0.126),
            (1.284, 0.113),
        ),
        "olive",
        18,
    )
    for i in range(8):
        t = i * pi / 4 + 0.17
        x, y = cos(t), sin(t)
        start = (x * 0.177, y * 0.175, 0.095)
        end = (x * 0.089, y * 0.086, 1.117)
        bar(m, start, end, 0.019 if i % 2 else 0.024, "fold", 7)
    ball(m, (0, 0.014, 1.196), (0.124, 0.088, 0.214), "olive", 12, 5)
    ball(m, (-0.014, 0.024, 1.465), (0.096, 0.079, 0.122), "skin", 12, 6)
    ball(m, (-0.018, -0.024, 1.521), (0.117, 0.078, 0.113), "hair", 12, 5)
    ball(m, (-0.021, 0.002, 1.551), (0.106, 0.077, 0.097), "cream", 12, 4)
    ball(m, (-0.027, 0.073, 1.437), (0.077, 0.042, 0.069), "skin", 10, 4)
    for i, x in enumerate((-0.102, 0.103)):
        root = (x, 0.027, 1.295)
        elbow = (x * 1.18, 0.089, 1.156 + i * 0.03)
        palm = (-0.026 + i * 0.047, 0.135, 1.219 - i * 0.02)
        bar(m, root, elbow, 0.040, "olive", 8)
        bar(m, elbow, palm, 0.028, "skin", 8)
        ball(m, palm, (0.036, 0.030, 0.039), "skin", 9, 4)
    ball(m, (0.018, 0.134, 1.186), (0.060, 0.041, 0.071), "cream", 11, 5)
    for hand in (-1, 1):
        root = (hand * 0.080, -0.053, 1.233)
        span = (hand * 0.23, -0.102, 1.417)
        bar(m, root, span, 0.051, "wing", 10)
        ball(m, (hand * 0.176, -0.093, 1.253), (0.090, 0.062, 0.222), "wing", 11, 4)
        for j in range(7):
            x = hand * (0.132 + j * 0.015)
            y = -0.134 + 0.009 * j
            z = 1.572 - 0.083 * j
            ball(m, (x, y, z), (0.043, 0.046, 0.199 - 0.008 * j), "wing", 8, 4)
        bar(m, root, (hand * 0.194, -0.107, 0.744), 0.030, "wing", 8)
        for j in range(5):
            z = 0.756 - j * 0.099
            ball(
                m,
                (hand * (0.210 - 0.012 * j), -0.111 + 0.003 * j, z),
                (0.038, 0.042, 0.213 - 0.019 * j),
                "cream",
                8,
                4,
            )
    return m


def idol():
    m = Mesh()
    lathe(
        m,
        (
            (0, 0.220),
            (0.028, 0.292),
            (0.073, 0.311),
            (0.114, 0.292),
            (0.145, 0.304),
            (0.177, 0.267),
            (0.215, 0.246),
            (0.231, 0.233),
        ),
        "bronze",
        22,
    )
    for z, r in ((0.062, 0.292), (0.114, 0.288), (0.161, 0.287), (0.213, 0.253)):
        m.torus(0, 0, z, r, 0.014, PREFIX + "gold", 18, 5)
    ball(m, (0, 0.040, 0.278), (0.187, 0.137, 0.067), "metal", 12, 5)
    for hand in (-1, 1):
        bar(
            m,
            (hand * 0.159, 0.017, 0.251),
            (hand * 0.023, 0.150, 0.328),
            0.041,
            "gold",
            10,
        )
        ball(m, (hand * 0.134, 0.023, 0.287), (0.070, 0.061, 0.052), "gold", 8, 4)
    ball(m, (0, 0.002, 0.531), (0.122, 0.073, 0.240), "metal", 12, 6)
    ball(m, (0, 0.007, 0.783), (0.081, 0.066, 0.106), "gold", 12, 5)
    ball(m, (0, -0.004, 0.857), (0.078, 0.074, 0.112), "bronze", 12, 5)
    lathe(
        m,
        (
            (0.876, 0.057),
            (0.943, 0.056),
            (0.982, 0.035),
            (1.042, 0.025),
            (1.071, 0.018),
        ),
        "metal",
        12,
    )
    for i in range(9):
        d = i * 2 * pi / 9
        ball(
            m,
            (0.064 * cos(d), 0.059 * sin(d), 0.890),
            (0.029, 0.026, 0.051),
            "gold",
            7,
            3,
        )
    for hand in (-1, 1):
        for i, (a, b, c) in enumerate(
            (
                (0.045, 0.094, 0.139),
                (0.02, 0.172, 0.222),
                (-0.015, 0.227, 0.291),
                (-0.067, 0.256, 0.318),
                (-0.092, 0.201, 0.280),
                (-0.091, 0.158, 0.223),
            )
        ):
            start = (hand * 0.079, a, 0.703 - 0.049 * i)
            elbow = (hand * b, a + 0.025, 0.655 - 0.073 * i)
            tip = (hand * c, a + 0.015, 0.621 - 0.086 * i + (0.045 if i < 2 else 0))
            if i >= 4:
                elbow = (hand * (b + 0.015), a, 0.715 + 0.045 * (i - 4))
                tip = (hand * (c + 0.022), a, 0.830 + 0.07 * (i - 4))
            bar(m, start, elbow, 0.024 - i * 0.0012, "metal", 8)
            bar(m, elbow, tip, 0.020 - i * 0.0008, "gold", 7)
            ball(m, tip, (0.026, 0.023, 0.033), "gold", 7, 4)
        handpos = (hand * 0.244, -0.091, 0.900)
        raised = [
            (hand * 0.313, -0.071, 0.785),
            handpos,
            (hand * 0.143, -0.065, 0.990),
            (0, -0.049, 1.067),
        ]
        for a, b in zip(raised, raised[1:]):
            start = tuple(x - 0.019 * (y - x) for x, y in zip(a, b))
            stop = tuple(y + 0.019 * (y - x) for x, y in zip(a, b))
            bar(m, start, stop, 0.009, "metal", 6)
    return m


def insect():
    m = Mesh()
    lathe(
        m,
        ((0, 0.044), (0.025, 0.078), (0.075, 0.075), (0.105, 0.045)),
        "bronze",
        12,
        (-0.051, 0.066),
    )
    bar(m, (-0.054, 0.067, 0.080), (-0.031, 0.037, 0.222), 0.031, "dark")
    ball(m, (-0.029, 0.005, 0.293), (0.060, 0.047, 0.099), "gold", 10, 5)
    ball(m, (0.014, -0.025, 0.376), (0.059, 0.049, 0.062), "metal", 10, 4)
    for side in (-1, 1):
        root = (0.001, side * 0.026, 0.339)
        elbow = (0.068, side * 0.102, 0.262)
        end = (0.104, side * 0.142, 0.175)
        bar(m, root, elbow, 0.012, "gold", 6)
        bar(m, elbow, end, 0.008, "metal", 6)
        bar(m, (0.007, -0.016, 0.374), (0.002, side * 0.073, 0.373), 0.015, "gold", 7)
        ball(m, (0.002, side * 0.089, 0.373), (0.076, 0.049, 0.021), "metal", 9, 4)
    for p in ((0.190, 0.108, 0.532), (0.046, -0.158, 0.704)):
        arm = (0.029, -0.027, 0.404)
        middle = tuple((a + b) * 0.5 for a, b in zip(arm, p))
        bar(m, arm, middle, 0.010, "gold", 6)
        bar(
            m,
            tuple(0.97 * a + 0.03 * b for a, b in zip(middle, arm)),
            p,
            0.007,
            "metal",
            6,
        )
    return m


def clock():
    m = Mesh()
    lathe(
        m,
        ((0, 0.092), (0.021, 0.143), (0.049, 0.157), (0.081, 0.136), (0.106, 0.094)),
        "bronze",
        18,
    )
    m.frustum(0, 0, 0.082, 0.065, 0.052, 0.207, PREFIX + "gold", 12)
    bar(m, (0, -0.047, 0.430), (0, 0.071, 0.430), 0.161, "bronze", 18)
    bar(m, (0, 0.062, 0.430), (0, 0.085, 0.430), 0.132, "dial", 18)
    for i in range(8):
        a = 2 * pi * i / 8 + 0.17
        x, z = cos(a), sin(a)
        root = (0.149 * x, 0.010, 0.43 + 0.15 * z)
        tip = (0.202 * x, 0.016, 0.43 + 0.204 * z)
        bar(m, root, tip, 0.012, "gold", 7)
        ball(m, tip, (0.021, 0.021, 0.023), "bronze", 8, 3)
    bar(m, (0, 0.084, 0.432), (-0.018, 0.088, 0.527), 0.006, "dark", 7)
    bar(m, (0, 0.087, 0.430), (0.064, 0.091, 0.493), 0.007, "dark", 7)
    ball(m, (0, 0.093, 0.430), (0.012, 0.010, 0.012), "gold", 7, 3)
    return m


def fit(m, values, image):
    alpha = image.getchannel("A").point(lambda p: 255 if p >= 128 else 0)
    l, t, r, b = alpha.getbbox()
    u0 = values[4] + l
    v0 = values[5] + t
    u1 = values[4] + r
    v1 = values[5] + b
    vertices = [(x, y, z) for pts, k, uv in m.faces for x, y, z in pts]
    min_u, max_u = (
        min(x - y for x, y, z in vertices),
        max(x - y for x, y, z in vertices),
    )
    gain = (u1 - u0) / (64 * (max_u - min_u))
    gain = min(1.85, max(0.40, gain))
    height = (v1 - v0) / max(
        6,
        max(32 * (x + y) - K * z for x, y, z in vertices)
        - min(32 * (x + y) - K * z for x, y, z in vertices),
    )

    def vert(x, y, z):
        return x * gain, y * gain, z * height

    transformed = [vert(*p) for p in vertices]
    u = [64 + 64 * (x - y) for x, y, z in transformed]
    v = [224 + 32 * (x + y) - K * z for x, y, z in transformed]
    du = ((u0 + u1) - (min(u) + max(u))) / 2
    dv = ((v0 + v1) - (min(v) + max(v))) / 2
    x0, y0 = (dv / 32 + du / 64) / 2, (dv / 32 - du / 64) / 2
    m.faces = [
        ([(x * gain + x0, y * gain + y0, z * height) for x, y, z in pts], key, uv)
        for pts, key, uv in m.faces
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith(SHEET):
        return None
    number = int(name.rsplit("_", 1)[1])
    if number not in range(41, 53):
        return None
    for key, rgb in COLOURS.items():
        images[PREFIX + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    if number in (44, 45, 46, 47):
        m = angel()
        label = "Feathered angel statue with molded robe, wrapped hands and individual wings"
    elif number in (48, 49):
        m = idol()
        label = "Gold ceremonial statuette with a tiered base, seated figure and separate lifted arms"
    else:
        maker = {41: jade, 42: swan, 43: porcelain, 50: insect, 51: clock, 52: clock}[
            number
        ]
        m = maker()
        label = {
            41: "Emerald sculpted bottle with layered glass ornaments",
            42: "Porcelain swan with a curved neck, individual wings and shallow blue plinth",
            43: "Lathed ceramic vase with a recessed open neck and separate glazed lip",
            50: "Small brass insect ornament with supported wings and antennae",
            51: "Brass ship-wheel clock with a separate dial, hands and rounded pedestal",
            52: "Brass ship-wheel clock with a separate dial, hands and rounded pedestal",
        }[number]
    if number in (45, 47, 48, 52):
        m.faces = [
            ([(y, x, z) for x, y, z in reversed(ps)], key, uv[::-1])
            for ps, key, uv in m.faces
        ]
    fit(m, values, image)
    paint_observed_faces(m, name, values, image, images)
    return m, label
