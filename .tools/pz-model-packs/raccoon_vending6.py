"""Pepsi glass-door beverage merchandiser, with original ads and bounded visible stock."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_the_ring import fit_reference

NAMES = {"shisan_furniture_5_2", "shisan_furniture_5_3"}


def mat(images, name, rgb, alpha=255):
    key = "vending_machine6_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (alpha,))
    return key


def box(m, *args):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        p, k, u = m.faces[i]
        m.faces[i] = (p, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def rectify(canvas, width, height, fn):
    p = Image.new("RGBA", (width, height))
    for j in range(height):
        for i in range(width):
            x, y, z = fn(i / (width - 1), j / (height - 1))
            xx = round(64 * (x - y) + 64)
            yy = round(224 + 32 * (x + y) - 78.383666 * z)
            q = canvas.getpixel((xx, yy))
            if q[3] < 240:
                raise ValueError(
                    "Merchandiser finish rectification crosses source margin"
                )
            p.putpixel((i, j), q[:3] + (255,))
    return p


def textures(images, art):
    if "vending_machine6_side_right" in images:
        return
    canvases = {}
    for n in (2, 3):
        values, pixels = art[f"shisan_furniture_5_{n}"]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(pixels, (values[4], values[5]))
        canvases[n] = c
    images["vending_machine6_side_right"] = rectify(
        canvases[2], 128, 256, lambda u, v: (0.42, -0.44 + 0.73 * u, 2.20 - 2.14 * v)
    )
    images["vending_machine6_side_left"] = rectify(
        canvases[3], 128, 256, lambda u, v: (-0.44 + 0.73 * u, 0.42, 2.20 - 2.14 * v)
    )
    images["vending_machine6_header"] = rectify(
        canvases[2], 128, 40, lambda u, v: (-0.39 + 0.78 * u, 0.315, 2.20 - 0.24 * v)
    )
    sample = canvases[2].crop((78, 160, 86, 172))
    if sample.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Cyan paint sample crosses alpha")
    color = sample.resize((1, 1)).getpixel((0, 0))
    images["vending_machine6_paint"] = Image.new(
        "RGBA", (8, 8), tuple(min(255, round(v * 1.20)) for v in color[:3]) + (255,)
    )
    display = rectify(
        canvases[2], 256, 512, lambda u, v: (-0.35 + 0.70 * u, 0.315, 1.95 - 1.50 * v)
    )
    palettes = {"green": (64, 121, 57), "yellow": (193, 179, 67), "red": (168, 54, 46)}
    for k, rect in {
        "green": (170, 110, 194, 150),
        "yellow": (188, 200, 212, 240),
        "red": (143, 200, 167, 240),
    }.items():
        patch = display.crop(rect).resize((32, 64), Image.Resampling.BICUBIC)
        ink = patch.convert("L").point(lambda v: max(0, min(255, (v - 140) * 3)))
        images["vending_machine6_can_" + k] = Image.composite(
            Image.new("RGBA", (32, 64), (220, 225, 217, 255)),
            Image.new("RGBA", (32, 64), palettes[k] + (255,)),
            ink,
        )
    blue = Image.new("RGBA", (32, 64), (29, 67, 144, 255))
    header = images["vending_machine6_header"]
    blue.paste(
        header.crop((2, 3, 30, 35)).resize((24, 24), Image.Resampling.BICUBIC), (4, 15)
    )
    blue.paste(
        header.crop((31, 6, 105, 27)).resize((28, 9), Image.Resampling.BICUBIC), (2, 41)
    )
    images["vending_machine6_can_blue"] = blue
    label = Image.new("RGBA", (32, 48), (209, 218, 219, 255))
    label.paste(
        header.crop((2, 3, 30, 35)).resize((24, 24), Image.Resampling.BICUBIC), (4, 7)
    )
    images["vending_machine6_bottle_label"] = label


def can(m, x, y, z, key, metal, detailed=True):
    sides = 8 if detailed else 6
    p = Mesh()
    p.frustum(x, y, z, 0.036, 0.036, 0.235, key, sides)
    for i, (ps, k, uv) in enumerate(p.faces):
        if i < 2:
            m.face(ps, metal, uv)
        else:
            j = i - 2
            m.face(
                ps,
                k,
                [
                    (j / sides, 1),
                    ((j + 1) / sides, 1),
                    ((j + 1) / sides, 0),
                    (j / sides, 0),
                ],
            )
    if detailed:
        m.frustum(x, y, z + 0.235, 0.034, 0.034, 0.006, metal, 8)


def bottle(m, x, y, z, key, white, cap):
    rings = [
        [
            (
                x + r * math.cos(i * math.tau / 8),
                y + r * math.sin(i * math.tau / 8),
                z + h,
            )
            for i in range(8)
        ]
        for r, h in (
            (0.047, 0),
            (0.047, 0.205),
            (0.021, 0.265),
            (0.021, 0.320),
            (0.023, 0.320),
            (0.023, 0.338),
        )
    ]
    m.face(rings[0][::-1], key)
    m.face(rings[-1], cap)
    for j, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(8):
            q = (i + 1) % 8
            m.face(
                [a[i], a[q], b[q], b[i]],
                cap if j >= 3 else key,
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )
    for i in range(8):
        a = i * math.tau / 8
        b = (i + 1) * math.tau / 8
        m.face(
            [
                (x + 0.0475 * math.cos(a), y + 0.0475 * math.sin(a), z + 0.075),
                (x + 0.0475 * math.cos(b), y + 0.0475 * math.sin(b), z + 0.075),
                (x + 0.0475 * math.cos(b), y + 0.0475 * math.sin(b), z + 0.160),
                (x + 0.0475 * math.cos(a), y + 0.0475 * math.sin(a), z + 0.160),
            ],
            white,
            [(i / 8, 1), ((i + 1) / 8, 1), ((i + 1) / 8, 0), (i / 8, 0)],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Pepsi merchandiser needs original header/side advertisements")
    textures(images, source_art)
    m = Mesh()
    paint = "vending_machine6_paint"
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "black": (24, 31, 34),
            "grille": (43, 52, 56),
            "dark": (15, 24, 28),
            "inside": (73, 91, 97),
            "white": (181, 202, 208),
            "roof": (146, 191, 210),
            "metal": (155, 177, 181),
            "light": (206, 224, 228),
            "amber": (203, 123, 16),
            "blue": (29, 63, 111),
            "green": (45, 91, 40),
            "brown": (93, 73, 35),
            "cap": (48, 80, 114),
        }.items()
    }
    glass = mat(images, "glass", (146, 177, 190), 28)
    # Finite walls surround the stocked display cavity.
    box(m, -0.42, 0.42, -0.46, 0.31, 0, 0.045, c["black"])
    box(m, -0.42, -0.385, -0.46, 0.31, 0.045, 2.22, paint)
    box(m, 0.385, 0.42, -0.46, 0.31, 0.045, 2.22, paint)
    box(m, -0.385, 0.385, -0.46, -0.425, 0.045, 2.22, paint)
    box(m, -0.424, 0.424, -0.464, 0.314, 2.22, 2.25, c["roof"])
    # Original portrait/straw/can ads remain side graphics on finite metal panels.
    for side, x, reverse in (("right", 0.4205, False), ("left", -0.4205, True)):
        ps = [(x, -0.44, 0.06), (x, 0.29, 0.06), (x, 0.29, 2.20), (x, -0.44, 2.20)]
        uv = [(0, 1), (1, 1), (1, 0), (0, 0)]
        if reverse:
            ps.reverse()
            uv.reverse()
        m.face(ps, "vending_machine6_side_" + side, uv)
    box(m, -0.385, 0.385, -0.425, 0.310, 0.045, 0.410, c["black"])
    box(m, -0.385, 0.385, -0.425, 0.310, 1.965, 2.22, c["black"])
    m.face(
        [
            (0.39, 0.3155, 1.96),
            (-0.39, 0.3155, 1.96),
            (-0.39, 0.3155, 2.20),
            (0.39, 0.3155, 2.20),
        ],
        "vending_machine6_header",
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )
    box(m, -0.384, 0.384, -0.424, -0.414, 0.420, 1.965, c["inside"])
    for z in (0.445, 0.845, 1.125, 1.405, 1.685):
        box(m, -0.386, 0.386, -0.414, 0.255, z, z + 0.022, c["metal"])
        box(m, -0.386, 0.386, 0.252, 0.275, z - 0.005, z + 0.026, c["white"])
    for x in (-0.371, 0.371):
        box(m, x - 0.006, x + 0.006, 0.260, 0.280, 0.440, 1.955, c["light"])
    rows = [
        ("blue", "blue", "green", "green", "blue", "red", "yellow"),
        ("blue", "blue", "green", "red", "red", "yellow", "yellow"),
        ("blue", "blue", "blue", "green", "green", "green", "red"),
        ("blue", "blue", "blue", "blue", "green", "green", "blue"),
    ]
    for z, row in zip((0.867, 1.147, 1.427, 1.707), rows):
        for depth, y in enumerate((0.180, 0.020, -0.140, -0.300)):
            for i, k in enumerate(row):
                can(
                    m,
                    -0.300 + i * 0.100,
                    y,
                    z,
                    "vending_machine6_can_" + k,
                    c["metal"],
                    depth == 0,
                )
    for x, k in (
        (-0.275, "blue"),
        (-0.090, "blue"),
        (0.105, "green"),
        (0.285, "brown"),
    ):
        bottle(
            m,
            x,
            0.168,
            0.467,
            c[k],
            "vending_machine6_bottle_label" if k == "blue" else c["white"],
            c["cap"],
        )
    # Finite glass door, black frame and a mounted left pull.
    box(m, -0.380, 0.380, 0.310, 0.314, 0.425, 1.965, glass)
    for x in (-0.390, 0.390):
        box(m, x - 0.014, x + 0.014, 0.290, 0.334, 0.410, 1.974, c["black"])
    for z in (0.410, 1.955):
        box(m, -0.404, 0.404, 0.290, 0.334, z, z + 0.018, c["black"])
    for z in (0.950, 1.300):
        box(m, -0.365, -0.344, 0.332, 0.365, z, z + 0.027, c["metal"])
    box(m, -0.365, -0.344, 0.355, 0.385, 0.950, 1.327, c["white"])
    # Recessed lower louvres and three small amber source indicators.
    box(m, -0.381, 0.381, 0.311, 0.316, 0.060, 0.395, c["dark"])
    for i in range(9):
        z = 0.070 + i * 0.031
        box(m, -0.378, 0.378, 0.317, 0.329, z, z + 0.010, c["grille"])
    for x in (0.245, 0.292, 0.339):
        box(m, x - 0.011, x + 0.011, 0.330, 0.335, 0.363, 0.377, c["amber"])
    return (
        fit_reference(
            m.transformed({"S": 0, "E": 270}[props["Facing"]]), values, image
        ),
        "Cyan Pepsi glass-door drink merchandiser with original header/side ads, four dense can levels and lower bottles, real shelves, mounted pull and lower louvre grille/amber indicators",
    )
