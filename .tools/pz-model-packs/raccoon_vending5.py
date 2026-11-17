"""Coca-Cola glass-door stocked drinks refrigerator from inspected Machine5 art."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_the_ring import fit_reference

NAMES = {"shisan_furniture_5_0", "shisan_furniture_5_1"}
PREFIX = "vending_machine5_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def material(images, name, rgb, alpha=255):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (alpha,))
    return key


def box(m, x0, x1, y0, y1, z0, z1, key):
    i = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    m.faces[i:] = [(ps, mat, UV) for ps, mat, _ in m.faces[i:]]


def project(p, values, turn=0):
    x, y, z = p
    y -= 0.06
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    x, y = x * c - y * s, x * s + y * c
    return 64 * (x - y) + 64 - values[4], 224 + 32 * (x + y) - 78.383666 * z - values[5]


def graphic(images, key, art, points, turn=0, size=(128, 256)):
    key = PREFIX + key
    if key not in images:
        values, pixels = art
        ul, ll, lr, ur = [project(points[i], values, turn) for i in (1, 0, 3, 2)]
        patch = pixels.transform(
            size,
            Image.Transform.QUAD,
            tuple(v for p in (ul, ll, lr, ur) for v in p),
            Image.Resampling.BICUBIC,
        ).convert("RGBA")
        if patch.getchannel("A").getextrema()[0] < 235:
            raise ValueError("graphic crop crossed source silhouette " + key)
        patch.putalpha(255)
        images[key] = patch
    return key


def bottle(m, x, y, z, body, label, cap):
    # Closed eight-sided shoulder/neck profile, with a small opaque paper label.
    rings = []
    for r, h in (
        (0.035, 0),
        (0.037, 0.035),
        (0.037, 0.170),
        (0.019, 0.220),
        (0.019, 0.245),
    ):
        rings.append(
            [
                (
                    x + r * math.cos(i * math.tau / 8),
                    y + r * math.sin(i * math.tau / 8),
                    z + h,
                )
                for i in range(8)
            ]
        )
    m.face(rings[0][::-1], body)
    m.face(rings[-1], body)
    for a, b in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            m.face([a[i], a[j], b[j], b[i]], body, UV)
    m.frustum(x, y, z + 0.245, 0.021, 0.021, 0.017, cap, 8)
    for i in range(8):
        a = i * math.tau / 8
        b = (i + 1) * math.tau / 8
        m.face(
            [
                (x + 0.0375 * math.cos(a), y + 0.0375 * math.sin(a), z + 0.065),
                (x + 0.0375 * math.cos(b), y + 0.0375 * math.sin(b), z + 0.065),
                (x + 0.0375 * math.cos(b), y + 0.0375 * math.sin(b), z + 0.130),
                (x + 0.0375 * math.cos(a), y + 0.0375 * math.sin(a), z + 0.130),
            ],
            label,
            [(i / 8, 1), ((i + 1) / 8, 1), ((i + 1) / 8, 0), (i / 8, 0)],
        )


def carton(m, x, y, z, key, label):
    box(m, x - 0.043, x + 0.043, y - 0.035, y + 0.035, z, z + 0.247, key)
    box(m, x - 0.030, x + 0.030, y - 0.025, y + 0.025, z + 0.247, z + 0.265, key)
    m.face(
        [
            (x - 0.041, y + 0.0355, z + 0.015),
            (x - 0.041, y + 0.0355, z + 0.230),
            (x + 0.041, y + 0.0355, z + 0.230),
            (x + 0.041, y + 0.0355, z + 0.015),
        ],
        label,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )


def profile_prism(m, profile, y0, y1, key):
    m.face([(x, y0, z) for x, z in profile], key)
    m.face([(x, y1, z) for x, z in profile[::-1]], key)
    for a, b in zip(profile, profile[1:] + profile[:1]):
        m.face(
            [(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])],
            key,
            UV,
        )


def left_wall_profile():
    return [(-0.45, 0.035), (-0.405, 0.035), (-0.405, 2.22), (-0.41, 2.22)] + [
        (
            -0.41 + 0.04 * math.cos(math.pi / 2 + i * math.pi / 12),
            2.18 + 0.04 * math.sin(math.pi / 2 + i * math.pi / 12),
        )
        for i in range(1, 7)
    ]


def header_profile():
    return (
        [(-0.448, 1.996), (0.448, 1.996), (0.448, 2.170)]
        + [
            (
                0.413 + 0.035 * math.cos(i * math.pi / 12),
                2.170 + 0.035 * math.sin(i * math.pi / 12),
            )
            for i in range(1, 7)
        ]
        + [(-0.413, 2.205)]
        + [
            (
                -0.413 + 0.035 * math.cos(math.pi / 2 + i * math.pi / 12),
                2.170 + 0.035 * math.sin(math.pi / 2 + i * math.pi / 12),
            )
            for i in range(1, 7)
        ]
    )


def product(m, kind, x, y, z, detailed, t, labels):
    begin = len(m.faces)
    if kind == "can":
        cap_start = len(m.faces)
        m.frustum(x, y, z, 0.035, 0.035, 0.250, t["red_can"], 10 if detailed else 6)
        for i in (cap_start, cap_start + 1):
            ps, key, uv = m.faces[i]
            m.faces[i] = (ps, t["can_metal"], uv)
        if detailed:
            for j in range(3):
                a = (j + 1) * math.tau / 10
                b = (j + 2) * math.tau / 10
                u = 1 - j / 3
                v = 1 - (j + 1) / 3
                m.face(
                    [
                        (x + 0.0355 * math.cos(a), y + 0.0355 * math.sin(a), z + 0.025),
                        (x + 0.0355 * math.cos(b), y + 0.0355 * math.sin(b), z + 0.025),
                        (x + 0.0355 * math.cos(b), y + 0.0355 * math.sin(b), z + 0.225),
                        (x + 0.0355 * math.cos(a), y + 0.0355 * math.sin(a), z + 0.225),
                    ],
                    labels["can"],
                    [(u, 1), (v, 1), (v, 0), (u, 0)],
                )
    elif kind in ("milk", "cartgreen"):
        body = t["carton_white" if kind == "milk" else "carton_green"]
        label = labels["milk" if kind == "milk" else "green"]
        if detailed:
            carton(m, x, y, z, body, label)
        else:
            box(m, x - 0.043, x + 0.043, y - 0.035, y + 0.035, z, z + 0.265, body)
            m.face(
                [
                    (x - 0.041, y + 0.0355, z + 0.015),
                    (x - 0.041, y + 0.0355, z + 0.230),
                    (x + 0.041, y + 0.0355, z + 0.230),
                    (x + 0.041, y + 0.0355, z + 0.015),
                ],
                label,
                [(0, 1), (0, 0), (1, 0), (1, 1)],
            )
    else:
        body, cap, label = {
            "cola": (t["cola"], t["red_cap"], labels["cola"]),
            "green": (t["green_bottle"], t["green_cap"], labels["green"]),
            "brown": (t["brown_bottle"], t["gold_cap"], labels["gold"]),
        }[kind]
        if detailed:
            bottle(m, x, y, z, body, label, cap)
        else:
            rings = [
                [
                    (
                        x + r * math.cos(i * math.tau / 6),
                        y + r * math.sin(i * math.tau / 6),
                        z + h,
                    )
                    for i in range(6)
                ]
                for r, h in (
                    (0.037, 0),
                    (0.037, 0.170),
                    (0.019, 0.220),
                    (0.019, 0.245),
                    (0.021, 0.262),
                )
            ]
            m.face(rings[0][::-1], body)
            m.face(rings[-1], cap)
            for j, (a, b) in enumerate(zip(rings, rings[1:])):
                for i in range(6):
                    q = (i + 1) % 6
                    m.face([a[i], a[q], b[q], b[i]], cap if j == 3 else body, UV)
    m.faces[begin:] = [
        (
            [
                (x + (px - x) * 1.10, y + (py - y) * 1.10, z + (pz - z) * 1.25)
                for px, py, pz in ps
            ],
            key,
            uv,
        )
        for ps, key, uv in m.faces[begin:]
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    # Keep caller image/trim identity intact while obtaining shared references.
    if source_art is None:
        raise ValueError("Drinks refrigerator requires both original graphics")
    a = source_art["shisan_furniture_5_0"]
    b = source_art["shisan_furniture_5_1"]
    red = material(images, "red", (176, 13, 27))
    black = material(images, "door", (25, 31, 31))
    white = material(images, "inside", (187, 184, 169))
    metal = material(images, "shelves", (145, 151, 143))
    rubber = material(images, "feet", (18, 22, 21))
    glass = material(images, "glass", (211, 229, 226), 40)
    amber = material(images, "status", (200, 121, 17))
    steel = material(images, "edge", (170, 176, 166))
    cola = material(images, "cola", (35, 27, 23))
    green = material(images, "green_bottle", (33, 110, 75))
    brown = material(images, "brown_bottle", (98, 70, 33))
    gold = material(images, "gold_cap", (162, 142, 77))
    capred = material(images, "red_cap", (169, 26, 24))
    capgreen = material(images, "green_cap", (54, 118, 57))
    cartwhite = material(images, "carton_white", (204, 204, 181))
    cartgreen = material(images, "carton_green", (92, 131, 38))
    canred = material(images, "red_can", (177, 28, 25))
    m = Mesh()
    # Enclosing cabinet leaves a true recessed front display cavity.
    profile = left_wall_profile()
    profile_prism(m, profile, -0.43, 0.43, red)
    profile_prism(m, [(-x, z) for x, z in profile[::-1]], -0.43, 0.43, red)
    box(m, -0.405, 0.405, -0.43, -0.385, 0.035, 2.22, red)
    box(m, -0.405, 0.405, -0.385, 0.43, 2.175, 2.22, red)
    box(m, -0.405, 0.405, -0.385, 0.43, 0.035, 0.345, black)
    box(
        m,
        -0.402,
        0.402,
        -0.382,
        -0.365,
        0.345,
        2.06,
        material(images, "interior_back", (65, 70, 64)),
    )
    for x0, x1 in ((-0.405, -0.393), (0.393, 0.405)):
        box(m, x0, x1, -0.365, 0.43, 0.345, 2.06, white)
    for x in (-0.35, 0.35):
        for y in (-0.34, 0.34):
            box(m, x - 0.045, x + 0.045, y - 0.045, y + 0.045, 0, 0.037, rubber)
    # Side wordmarks retain both source-facing graphics independently.
    if a:
        ps = [
            (0.451, 0.395, 0.07),
            (0.451, 0.395, 2.175),
            (0.451, -0.395, 2.175),
            (0.451, -0.395, 0.07),
        ]
        k = graphic(
            images, "side_positive", a, [(0.430, y * 0.94, z - 0.01) for x, y, z in ps]
        )
        m.face(ps, k, [(0, 1), (0, 0), (1, 0), (1, 1)])
    if b:
        ps = [
            (-0.451, -0.395, 0.07),
            (-0.451, -0.395, 2.175),
            (-0.451, 0.395, 2.175),
            (-0.451, 0.395, 0.07),
        ]
        k = graphic(
            images,
            "side_negative",
            b,
            [(-0.430, y * 0.94, z - 0.01) for x, y, z in ps],
            270,
        )
        m.face(ps, k, [(0, 1), (0, 0), (1, 0), (1, 1)])
    # Black door perimeter, red curved-brand header and bright gasket/light strips.
    for x0, x1 in ((-0.448, -0.393), (0.393, 0.448)):
        box(m, x0, x1, 0.430, 0.465, 0.318, 2.20, black)
    box(m, -0.393, 0.393, 0.430, 0.465, 0.318, 0.374, black)
    profile_prism(m, header_profile(), 0.430, 0.466, black)
    box(m, -0.422, 0.422, 0.466, 0.474, 2.020, 2.183, red)
    for x0, x1 in ((-0.392, -0.376), (0.376, 0.392)):
        box(m, x0, x1, 0.418, 0.435, 0.373, 1.994, steel)
    box(m, -0.376, 0.376, 0.418, 0.435, 0.365, 0.381, steel)
    if a:
        ps = [
            (-0.413, 0.475, 2.032),
            (-0.413, 0.475, 2.170),
            (0.413, 0.475, 2.170),
            (0.413, 0.475, 2.032),
        ]
        k = graphic(
            images,
            "header",
            a,
            [(x * 0.93, 0.430, z) for x, y, z in ps],
            size=(256, 64),
        )
        m.face(ps, k, [(0, 1), (0, 0), (1, 0), (1, 1)])
    box(m, -0.371, 0.371, 0.445, 0.451, 0.385, 1.990, glass)
    # Shelves and real product volumes fill the four observed display levels.
    for z in (0.390, 0.790, 1.190, 1.590):
        box(m, -0.384, 0.384, -0.355, 0.393, z, z + 0.016, metal)
        box(m, -0.384, 0.384, 0.377, 0.395, z + 0.016, z + 0.037, white)
    labels = {}
    if a:
        label_rects = (
            ("green", (51, 145, 100, 220)),
            ("can", (56, 24, 76, 96)),
            ("milk", (45, 365, 113, 450)),
            ("gold", (171, 280, 230, 335)),
        )
        if PREFIX + "label_milk" not in images:
            ps = [
                (-0.36, 0.415, 0.414),
                (-0.36, 0.415, 1.975),
                (0.36, 0.415, 1.975),
                (0.36, 0.415, 0.414),
            ]
            key = graphic(images, "product_reference", a, ps, size=(256, 512))
            ref = images[key]
            for label, rect in label_rects:
                images[PREFIX + "label_" + label] = ref.crop(rect).resize(
                    (32, 128) if label == "can" else (64, 48), Image.Resampling.BICUBIC
                )
            del images[key]
            label = Image.new("RGBA", (96, 32), (176, 13, 27, 255))
            label.paste(
                images[PREFIX + "header"]
                .crop((4, 9, 252, 55))
                .resize((96, 20), Image.Resampling.BICUBIC),
                (0, 6),
            )
            images[PREFIX + "label_cola"] = label
        labels = {label: PREFIX + "label_" + label for label, rect in label_rects}
        labels.update(cola=PREFIX + "label_cola", can=PREFIX + "label_can")
    else:
        labels = {
            "cola": red,
            "can": canred,
            "green": cartgreen,
            "milk": cartwhite,
            "gold": gold,
        }
    positions = [-0.302, -0.181, -0.060, 0.061, 0.182, 0.303]
    types = (
        ("can", "can", "cola", "cola", "cola", "cola"),
        ("cartgreen", "cartgreen", "cola", "cola", "cola", "cola"),
        ("milk", "milk", "cola", "brown", "brown", "brown"),
        ("milk", "milk", "milk", "green", "green", "cola"),
    )
    product_materials = {
        "can_metal": steel,
        "red_can": canred,
        "carton_white": cartwhite,
        "carton_green": cartgreen,
        "cola": cola,
        "red_cap": capred,
        "green_bottle": green,
        "green_cap": capgreen,
        "brown_bottle": brown,
        "gold_cap": gold,
    }
    for level, shelf in enumerate((1.590, 1.190, 0.790, 0.390)):
        for depth, y in enumerate((0.285, 0.035, -0.215)):
            for x, kind in zip(positions, types[level]):
                product(
                    m, kind, x, y, shelf + 0.016, depth == 0, product_materials, labels
                )
    # Long left-side pull handle and low louver grille are physical fixtures.
    for z in (1.02, 1.47):
        box(m, -0.444, -0.422, 0.461, 0.501, z, z + 0.022, black)
    box(m, -0.448, -0.421, 0.489, 0.513, 1.020, 1.492, black)
    box(m, -0.435, 0.435, 0.431, 0.456, 0.045, 0.316, black)
    for i in range(10):
        box(
            m,
            -0.422,
            0.422,
            0.456,
            0.467,
            0.060 + i * 0.023,
            0.068 + i * 0.023,
            material(images, "louvers", (53, 61, 60)),
        )
    for x in (0.280, 0.314, 0.344):
        box(m, x, x + 0.012, 0.467, 0.470, 0.286, 0.298, amber)
    return (
        fit_reference(
            m.transformed(dy=-0.06).transformed({"S": 0, "E": 270}[props["Facing"]]),
            values,
            image,
        ),
        "Red Coca-Cola glass-door stocked refrigerator with four product levels, lower louvers and source-facing side/banner graphics",
    )
