"""Fanta glass-door drinks refrigerator, retaining original side/header graphics."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv
from raccoon_the_ring import fit_reference

NAMES = {"shisan_furniture_5_4", "shisan_furniture_5_5"}
X0, X1, Y0, Y1 = -0.425, 0.445, -0.450, 0.420


def project(p, degrees):
    x, y, z = p
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    x, y = x * c - y * s, x * s + y * c
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z


def rectify(canvas, size, point):
    a = point(0, 0)
    b = point(1, 0)
    d = point(0, 1)
    w, h = size
    tex = canvas.transform(
        size,
        Image.Transform.AFFINE,
        (
            (b[0] - a[0]) / (w - 1),
            (d[0] - a[0]) / (h - 1),
            a[0],
            (b[1] - a[1]) / (w - 1),
            (d[1] - a[1]) / (h - 1),
            a[1],
        ),
        Image.Resampling.BICUBIC,
    )
    assert (
        min(tex.getchannel("A").getdata()) >= 240
    ), "graphic crop reaches source alpha"
    tex.putalpha(255)
    return tex


def graphics(images, name, values, image, source_art):
    prefix = "vending_machine7_" + name
    if prefix + "_header" in images:
        return prefix

    def load(v, im):
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        return c

    caller = load(values, image)
    degrees = 0 if name.endswith("_4") else 270
    header_x = -0.365 if degrees == 0 else -0.375
    header_y = Y1 if degrees == 0 else 0.390
    images[prefix + "_header"] = rectify(
        caller,
        (128, 32),
        lambda u, v: project(
            (header_x + 0.75 * u, header_y, 2.140 - 0.155 * v), degrees
        ),
    )
    color = images[prefix + "_header"].getpixel((8, 16))
    images[prefix + "_header_base"] = Image.new("RGBA", (8, 8), color)
    patch = caller.crop((61, 39, 68, 46))
    assert min(patch.getchannel("A").getdata()) > 240
    patch.putalpha(255)
    images[prefix + "_roof"] = patch.resize((32, 32))
    for suffix, n, angle, x in (
        ("right", "shisan_furniture_5_4", 0, X1),
        ("left", "shisan_furniture_5_5", 270, X0),
    ):
        key = "vending_machine7_" + suffix + "_source_graphic"
        if key in images:
            continue
        sv, si = source_art[n]
        src = load(sv, si)
        images[key] = rectify(
            src,
            (96, 176),
            lambda u, v: project(
                (x, Y1 - 0.040 - (Y1 - Y0 - 0.080) * u, 2.175 - 2.110 * v), angle
            ),
        )
    if "vending_machine7_label_green" not in images:
        sv, si = source_art["shisan_furniture_5_4"]
        src = load(sv, si)
        display = rectify(
            src,
            (256, 512),
            lambda u, v: project((-0.35 + 0.70 * u, Y1, 1.935 - 1.50 * v), 0),
        )
        for color, rect in {
            "green": (189, 66, 217, 100),
            "brown": (65, 65, 97, 100),
            "orange": (89, 155, 117, 196),
            "white": (94, 260, 122, 300),
            "blue": (210, 164, 238, 202),
            "yellow": (80, 365, 108, 405),
        }.items():
            images["vending_machine7_label_" + color] = display.crop(rect).resize(
                (32, 32), Image.Resampling.BICUBIC
            )
    return prefix


def bottle(m, x, y, z, body, label, cap, can=False, detailed=True):
    sides = 8 if detailed else 6
    if detailed:
        profile = (
            (
                (0.035, 0),
                (0.039, 0.017),
                (0.039, 0.065),
                (0.039, 0.140),
                (0.039, 0.178),
                (0.025, 0.207),
                (0.018, 0.248),
            )
            if not can
            else ((0.039, 0), (0.041, 0.014), (0.041, 0.199), (0.039, 0.211))
        )
        colors = [body] * (len(profile) - 1)
        points = list(profile)
        i = 1
        while i < len(points) - 1:
            if (
                points[i - 1][0] == points[i][0] == points[i + 1][0]
                and colors[i - 1] == colors[i]
            ):
                points.pop(i)
                colors.pop(i)
            else:
                i += 1
    else:
        points = (
            [(0.039, 0), (0.039, 0.211)]
            if can
            else [
                (0.039, 0),
                (0.039, 0.178),
                (0.018, 0.226),
                (0.018, 0.246),
                (0.020, 0.268),
            ]
        )
        colors = [body] * (len(points) - 1)
        if not can:
            colors[-1] = cap
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z + zz,
            )
            for i in range(sides)
        ]
        for r, zz in points
    ]
    m.face(rings[0][::-1], body)
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], colors[k])
    m.face(rings[-1], cap)
    if detailed and not can:
        m.frustum(x, y, z + 0.246, 0.020, 0.020, 0.022, cap, 8)
    if detailed:
        radius = 0.0415 if can else 0.0395
        lo, hi = (0.040, 0.170) if can else (0.065, 0.140)
        for a, b in ((math.pi / 4, math.pi / 2), (math.pi / 2, 3 * math.pi / 4)):
            u = 1 - (a - math.pi / 4) / (math.pi / 2)
            v = 1 - (b - math.pi / 4) / (math.pi / 2)
            m.face(
                [
                    (x + radius * math.cos(a), y + radius * math.sin(a), z + lo),
                    (x + radius * math.cos(b), y + radius * math.sin(b), z + lo),
                    (x + radius * math.cos(b), y + radius * math.sin(b), z + hi),
                    (x + radius * math.cos(a), y + radius * math.sin(a), z + hi),
                ],
                label,
                [(u, 1), (v, 1), (v, 0), (u, 0)],
            )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Fanta refrigerator requires both original side graphics")
    prefix = graphics(images, name, values, image, source_art)
    rgb = {
        "frame": (35, 40, 43),
        "dark": (16, 20, 20),
        "back": (48, 55, 48),
        "shelf": (158, 165, 155),
        "light": (208, 205, 171),
        "green": (54, 106, 68),
        "orange": (164, 65, 18),
        "brown": (54, 44, 21),
        "white": (192, 191, 163),
        "blue": (43, 74, 111),
        "yellow": (186, 157, 43),
        "silver": (152, 161, 156),
        "amber": (189, 110, 9),
    }
    c = {k: material(images, "vending_machine7_" + k, v) for k, v in rgb.items()}
    glass = material(images, "vending_machine7_glass", (157, 180, 178))
    images[glass].putalpha(36)
    for key in list(c.values()) + [glass]:
        if images[key].size == (16, 16):
            images[key] = images[key].resize((8, 8))
    m = Mesh()
    for x in (X0, X1 - 0.032):
        m.box(x, x + 0.032, Y0, Y1, 0.025, 2.22, prefix + "_roof")
    m.box(X0 + 0.032, X1 - 0.032, Y0, Y0 + 0.038, 0.025, 2.22, c["back"])
    m.box(X0, X1, Y0, Y1, 2.18, 2.22, prefix + "_roof")
    m.box(X0, X1, Y0, Y1, 0.025, 0.060, c["frame"])
    for x in (X0 + 0.045, X1 - 0.045):
        for y in (Y0 + 0.045, Y1 - 0.045):
            m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0, 0.027, c["dark"])
    # Source side artwork belongs only to the broad enamel panels, without fixtures.
    for x, key, right in (
        (X1 + 0.0005, "vending_machine7_right_source_graphic", True),
        (X0 - 0.0005, "vending_machine7_left_source_graphic", False),
    ):
        ps = [
            (x, Y1 - 0.028, 0.050),
            (x, Y0 + 0.027, 0.050),
            (x, Y0 + 0.027, 2.185),
            (x, Y1 - 0.028, 2.185),
        ]
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        m.face(ps[::-1] if right else ps, key, uv[::-1] if right else uv)
    m.box(
        X0 + 0.025,
        X1 - 0.025,
        Y1 - 0.025,
        Y1 + 0.008,
        1.94,
        2.18,
        prefix + "_header_base",
    )
    m.face(
        [
            (-0.365, Y1 + 0.009, 1.985),
            (-0.365, Y1 + 0.009, 2.140),
            (0.385, Y1 + 0.009, 2.140),
            (0.385, Y1 + 0.009, 1.985),
        ],
        prefix + "_header",
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    # Four observed tiers carry detailed front stock and a cheaper rear row.
    m.box(X0 + 0.032, X1 - 0.032, Y0 + 0.038, Y1 - 0.028, 0.060, 0.40, c["shelf"])
    for x in (X0 + 0.032, X1 - 0.047):
        m.box(x, x + 0.015, Y0 + 0.04, Y1 - 0.03, 0.4, 1.94, c["light"])
    palette = (
        ("yellow", "yellow", "yellow", "green", "green", "green", "green"),
        ("white", "white", "white", "green", "green", "orange", "green"),
        ("orange", "orange", "orange", "blue", "blue", "green", "green"),
        ("green", "green", "green", "brown", "brown", "brown", "blue"),
    )
    for row, z in enumerate((0.47, 0.81, 1.15, 1.49)):
        m.box(X0 + 0.035, X1 - 0.035, Y0 + 0.045, Y1 - 0.035, z - 0.02, z, c["shelf"])
        for j, color in enumerate(palette[row]):
            can = row == 0 and j < 3
            label = "vending_machine7_label_" + color
            bottle(
                m,
                -0.31 + j * 0.104,
                Y1 - 0.066,
                z,
                c[color],
                label,
                c["silver"] if can else c["yellow"],
                can,
            )
            bottle(
                m,
                -0.31 + j * 0.104,
                Y0 + 0.10,
                z,
                c[color],
                label,
                c["silver"] if can else c["yellow"],
                can,
                False,
            )
    # Finite door glazing, actual frame and separate pull handle.
    m.box(X0 + 0.038, X1 - 0.038, Y1 + 0.002, Y1 + 0.007, 0.410, 1.935, glass)
    for x in (X0 + 0.025, X1 - 0.045):
        m.box(x, x + 0.020, Y1 - 0.005, Y1 + 0.014, 0.390, 1.955, c["frame"])
    for z in (0.390, 1.935):
        m.box(X0 + 0.025, X1 - 0.025, Y1 - 0.005, Y1 + 0.014, z, z + 0.020, c["frame"])
    for z in (0.96, 1.31):
        m.box(
            X0 + 0.047,
            X0 + 0.069,
            Y1 + 0.014,
            Y1 + 0.046,
            z - 0.010,
            z + 0.010,
            c["dark"],
        )
    m.segment(
        (X0 + 0.058, Y1 + 0.045, 0.96),
        (X0 + 0.058, Y1 + 0.045, 1.31),
        0.010,
        c["dark"],
        6,
    )
    # Ventilation opening is recessed behind individually modeled louvers.
    m.box(X0 + 0.025, X1 - 0.025, Y1 - 0.025, Y1 + 0.002, 0.035, 0.385, c["dark"])
    for j in range(8):
        z = 0.052 + j * 0.035
        m.box(X0 + 0.035, X1 - 0.035, Y1 + 0.003, Y1 + 0.014, z, z + 0.012, c["frame"])
    for x in (0.285, 0.325, 0.365):
        m.box(x, x + 0.016, Y1 + 0.004, Y1 + 0.016, 0.335, 0.350, c["amber"])
    for key in set(k for ps, k, uv in m.faces):
        if not key.startswith("vending_machine7_label_") and key not in (
            "vending_machine7_left_source_graphic",
            "vending_machine7_right_source_graphic",
            prefix + "_header",
        ):
            planar_uv(m, key, 0.2)
    return (
        fit_reference(
            m.transformed(0 if props["Facing"] == "S" else 270), values, image
        ),
        "Source-branded Fanta glass-door drink refrigerator: real shelves/bottles, pull handle, lit header and lower louvers",
    )
