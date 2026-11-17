"""Two overlapping agricultural wheels, one flat and one obliquely leaning."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh
from raccoon_offroad_tire5 import lug as rounded_lug, project_observed_rubber

NAME = "shisan_furniture_4_23"
PREFIX = "tire8_"


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def lathe(m, profile, key, sides=20):
    for j, (r, z) in enumerate(profile):
        rn, zn = profile[(j + 1) % len(profile)]
        for i in range(sides):
            t = i * math.tau / sides
            tn = (i + 1) * math.tau / sides
            ps = [
                (r * math.cos(t), r * math.sin(t), z),
                (r * math.cos(tn), r * math.sin(tn), z),
                (rn * math.cos(tn), rn * math.sin(tn), zn),
                (rn * math.cos(t), rn * math.sin(t), zn),
            ]
            m.face(
                ps,
                key,
                [
                    (i / sides, j / len(profile)),
                    ((i + 1) / sides, j / len(profile)),
                    ((i + 1) / sides, (j + 1) / len(profile)),
                    (i / sides, (j + 1) / len(profile)),
                ],
            )


def wheel(images):
    rubber = material(images, "rubber", (45, 47, 44))
    tread = material(images, "tread", (64, 66, 61))
    sidewall = material(images, "sidewall", (40, 42, 39))
    rust = material(images, "rust", (126, 69, 44))
    rimedge = material(images, "rim_edge", (184, 177, 163))
    darkrust = material(images, "dark_rust", (82, 44, 29))
    hub = material(images, "hub", (148, 79, 50))
    bolt = material(images, "bolts", (62, 58, 50))
    m = Mesh()
    # Closed hollow rubber cross-section with finite inner barrel and bead.
    profile = [
        (0.221, -0.103),
        (0.335, -0.136),
        (0.416, -0.105),
        (0.447, -0.060),
        (0.447, 0.060),
        (0.416, 0.105),
        (0.335, 0.136),
        (0.221, 0.103),
        (0.207, 0.072),
        (0.207, -0.072),
    ]
    lathe(m, profile, rubber)
    for z in (-0.105, 0.105):
        lathe(
            m,
            [
                (0.221, z - 0.006),
                (0.244, z - 0.006),
                (0.244, z + 0.006),
                (0.221, z + 0.006),
            ],
            sidewall,
            16,
        )
    for i in range(8):
        for lo, hi, shift, shear in (
            (0.015, 0.140, 0, 2.1),
            (0.145, 0.263, 0.020, -2.1),
        ):
            part = Mesh()
            rounded_lug(part, i * math.tau / 8, lo, hi, shift, tread, shear)
            for ps, k, u in part.faces:
                m.face(
                    [
                        (x * 0.43 / 0.465, y * 0.43 / 0.465, z * 0.272 / 0.27 - 0.136)
                        for x, y, z in ps
                    ],
                    k,
                    u,
                )
    metal_start = len(m.faces)
    # Recessed steel wheel dish, bead lip and central open axle bore.
    lathe(
        m,
        [
            (0.205, -0.086),
            (0.216, -0.086),
            (0.216, 0.096),
            (0.194, 0.096),
            (0.178, 0.050),
            (0.147, 0.040),
            (0.034, 0.040),
            (0.034, 0.015),
            (0.153, 0.015),
            (0.205, 0.038),
        ],
        rust,
    )
    lathe(m, [(0.204, 0.093), (0.218, 0.093), (0.218, 0.105), (0.204, 0.105)], rimedge)
    lathe(m, [(0.034, 0.039), (0.145, 0.039), (0.145, 0.054), (0.034, 0.054)], hub, 12)
    lathe(
        m,
        [(0.031, 0.015), (0.039, 0.015), (0.039, 0.070), (0.031, 0.070)],
        darkrust,
        12,
    )
    for i in range(5):
        t = i * math.tau / 5
        x = 0.101 * math.cos(t)
        y = 0.101 * math.sin(t)
        m.frustum(x, y, 0.054, 0.014, 0.014, 0.009, bolt, 6)
    m.faces[metal_start:] = [
        ([(x, y, z - 0.037) for x, y, z in ps], k, u)
        for ps, k, u in m.faces[metal_start:]
    ]
    return m


def pair(images):
    base = wheel(images)
    lower = base.transformed(dx=-0.025, dy=0.025, dz=0.136)
    angle = math.radians(30)
    u = (1, 0, 0)
    v = (0, math.cos(angle), math.sin(angle))
    n = (0, -math.sin(angle), math.cos(angle))
    upper = Mesh()
    for ps, key, uv in base.faces:
        upper.face(
            [
                (
                    0.12 + x * u[0] + y * v[0] + z * n[0],
                    -0.20 + x * u[1] + y * v[1] + z * n[1],
                    0.5015 + x * u[2] + y * v[2] + z * n[2],
                )
                for x, y, z in ps
            ],
            key,
            uv,
        )
    return lower, upper


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    lower, upper = pair(images)
    m = Mesh()
    m.add(lower)
    m.add(upper)
    rust = PREFIX + "rust"
    if images[rust].size == (8, 8):
        patch = image.crop((30, 45, 35, 48)).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Tire8 rust field crosses source alpha")
        images[rust] = patch.resize((64, 24), Image.Resampling.BICUBIC)
    paint = image.copy()
    mask = Image.new("1", image.size)
    draw = ImageDraw.Draw(mask)
    draw.polygon([(34, 5), (92, 24), (94, 29), (35, 13)], fill=1)
    for y in range(image.height):
        for x in range(image.width):
            if mask.getpixel((x, y)):
                paint.putpixel((x, y), (45, 47, 44, 255))
    project_observed_rubber(
        m,
        images,
        PREFIX + "observed_rubber",
        values,
        paint,
        (60, 208, 23, 15),
        {PREFIX + "rubber", PREFIX + "tread", PREFIX + "sidewall"},
        0.75,
        (45, 47, 44),
    )
    return (
        m,
        "Two deep-chevron agricultural tires with recessed rusty steel wheels; lower flat and upper leaning obliquely across it",
    )
