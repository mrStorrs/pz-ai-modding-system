"""Open Raccoon City military chest with divided pale cargo and raised lid."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_furniture_2_88", "shisan_furniture_2_89"}
PREFIX = "raccoon_military_crate1_"
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def color(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    m.faces[start:] = [(ps, mat, UV) for ps, mat, _ in m.faces[start:]]


def quad_texture(image, points, size):
    # Pillow QUAD order is upper-left, lower-left, lower-right, upper-right.
    out = image.transform(
        size,
        Image.Transform.QUAD,
        tuple(v for p in points for v in p),
        Image.Resampling.BICUBIC,
    ).convert("RGBA")
    out.putalpha(255)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    wood = PREFIX + "olive"
    lidart = PREFIX + "lid_markings"
    inside = PREFIX + "inside"
    if wood not in images:
        if source_art and "shisan_furniture_2_88" in source_art:
            image = source_art["shisan_furniture_2_88"][1]
        elif name.endswith("_89"):
            image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        images[wood] = quad_texture(
            image, [(12, 53), (12, 64), (25, 70), (25, 59)], (32, 32)
        )
        images[lidart] = quad_texture(
            image, [(36, 8), (31, 31), (86, 56), (89, 33)], (256, 128)
        )
        images[inside] = quad_texture(
            image, [(80, 66), (80, 69), (90, 64), (90, 61)], (32, 16)
        )
    trim = color(images, "trim", (130, 111, 49))
    darktrim = color(images, "dark_trim", (86, 78, 37))
    tan = color(images, "lid_timber", (152, 111, 47))
    rust = color(images, "lid_frame", (126, 77, 31))
    shadow = color(images, "interior_shadow", (49, 41, 22))
    metal = color(images, "metal", (57, 61, 46))
    silver = color(images, "strap", (139, 144, 119))
    white = color(images, "bundle", (185, 190, 187))
    shade = color(images, "bundle_shade", (151, 159, 157))
    grey = color(images, "pale_component", (162, 170, 170))
    m = Mesh()
    # Hollow chest has solid floor and four separate walls, not a capped box.
    box(m, -0.53, 0.53, -0.24, 0.24, 0, 0.045, wood)
    box(m, -0.53, 0.53, -0.24, -0.208, 0.045, 0.315, wood)
    box(m, -0.53, 0.53, 0.208, 0.24, 0.045, 0.315, wood)
    for x0, x1 in ((-0.53, -0.495), (0.495, 0.53)):
        for z0, z1 in ((0.045, 0.126), (0.219, 0.315)):
            box(m, x0, x1, -0.208, 0.208, z0, z1, wood)
        for y0, y1 in ((-0.208, -0.15), (0.15, 0.208)):
            box(m, x0, x1, y0, y1, 0.126, 0.219, wood)
    box(m, -0.495, 0.495, -0.208, 0.208, 0.045, 0.058, shadow)
    # Rims and corner stiles attach to the structural walls.
    for y in (-0.244, 0.225):
        box(m, -0.537, 0.537, y, y + 0.019, 0.292, 0.325, trim)
        box(m, -0.537, 0.537, y, y + 0.019, 0.024, 0.053, darktrim)
    for x in (-0.537, 0.518):
        box(m, x, x + 0.019, -0.225, 0.225, 0.292, 0.325, trim)
    for x in (-0.525, 0.525):
        for y in (-0.229, 0.229):
            box(m, x - 0.017, x + 0.017, y - 0.018, y + 0.018, 0.012, 0.326, trim)
    # Three compartments, matching the narrower end bays in the source.
    for x in (-0.255, 0.255):
        box(m, x - 0.014, x + 0.014, -0.208, 0.208, 0.058, 0.310, tan)
        box(m, x - 0.020, x + 0.020, -0.208, 0.208, 0.310, 0.327, rust)
    for x in (-0.285, 0.285):
        box(m, x - 0.016, x + 0.016, 0.241, 0.258, 0.016, 0.316, trim)
        box(m, x - 0.005, x + 0.005, 0.258, 0.264, 0.034, 0.298, metal)
    # Shallow real handgrip recesses on both ends, framed by solid rails.
    for side in (-1, 1):
        x0, x1 = sorted((side * 0.531, side * 0.540))
        bx0, bx1 = sorted((side * 0.511, side * 0.516))
        box(m, bx0, bx1, -0.15, 0.15, 0.126, 0.219, shadow)
        for z in (0.126, 0.205):
            box(m, x0, x1, -0.15, 0.15, z, z + 0.014, trim)
        for y in (-0.15, 0.137):
            box(m, x0, x1, y, y + 0.013, 0.13, 0.219, trim)
        for y in (-0.201, 0.201):
            box(m, x0, x1, y - 0.008, y + 0.008, 0.01, 0.29, silver)
    # Raised lid is closed thickness with an outward front face and source art.
    lid = Mesh()
    box(lid, -0.53, 0.53, -0.024, 0.0, 0, 0.61, tan)
    lid.face(
        [
            (-0.482, 0.001, 0.045),
            (-0.482, 0.001, 0.565),
            (0.482, 0.001, 0.565),
            (0.482, 0.001, 0.045),
        ],
        lidart,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    for x in (-0.53, 0.498):
        box(lid, x, x + 0.032, -0.028, 0.012, 0, 0.61, rust)
    for z in (0, 0.58):
        box(lid, -0.53, 0.53, -0.028, 0.012, z, z + 0.03, rust)
    for x in (-0.39, 0.39):
        box(lid, x - 0.011, x + 0.011, -0.031, 0.009, 0.026, 0.586, tan)
    # A small backward lean preserves the source's near-upright open lid.
    lid.faces = [
        ([(x, y - 0.10 * z, z) for x, y, z in ps], mat, uv) for ps, mat, uv in lid.faces
    ]
    m.add(lid.transformed(dy=-0.221, dz=0.31))
    for x in (-0.36, 0.36):
        box(m, x - 0.035, x + 0.035, -0.25, -0.196, 0.294, 0.335, metal)
        m.segment(
            (x - 0.034, -0.231, 0.325), (x + 0.034, -0.231, 0.325), 0.014, metal, 8
        )
    # Central bay contains two wrapped oblong bundles with volumetric creases.
    for y in (-0.095, 0.095):
        m.ellipsoid(0, y, 0.199, 0.226, 0.086, 0.141, white, 12, 6)
        for x in (-0.13, 0.14):
            extent = 0.086 * math.sqrt(
                1 - (max(abs(x - 0.012), abs(x + 0.012)) / 0.226) ** 2
            )

            def band_point(xx, yy, offset):
                return (
                    xx,
                    y + yy,
                    0.199
                    + 0.141
                    * math.sqrt(max(0, 1 - (xx / 0.226) ** 2 - (yy / 0.086) ** 2))
                    + offset,
                )

            for i in range(12):
                a = -extent + 2 * extent * i / 12
                b = -extent + 2 * extent * (i + 1) / 12
                top = [
                    band_point(x - 0.012, a, 0.002),
                    band_point(x + 0.012, a, 0.002),
                    band_point(x + 0.012, b, 0.002),
                    band_point(x - 0.012, b, 0.002),
                ]
                bottom = [(xx, yy, zz - 0.003) for xx, yy, zz in top]
                m.face(top, shade, UV)
                m.face(bottom[::-1], shade, UV)
                for j in (1, 3):
                    k = (j + 1) % 4
                    m.face([top[j], bottom[j], bottom[k], top[k]], shade, UV)
                if i == 0:
                    m.face([top[0], bottom[0], bottom[1], top[1]], shade, UV)
                if i == 11:
                    m.face([top[2], bottom[2], bottom[3], top[3]], shade, UV)
    # Narrow end cargo is pale irregular wrapped/metal equipment in the art.
    for side in (-1, 1):
        x = side * 0.38
        m.ellipsoid(x, -0.035, 0.184, 0.065, 0.145, 0.126, grey, 8, 4)
        box(m, x - 0.042, x + 0.042, -0.173, -0.055, 0.225, 0.31, white)
        box(m, x - 0.026, x + 0.026, -0.199, 0.115, 0.197, 0.225, grey)
        part = Mesh()
        box(part, x - 0.04, x + 0.04, 0.034, 0.16, 0.285, 0.333, white)
        m.add(part.transformed(degrees=side * 7))
        m.segment((x - 0.023, 0.112, 0.29), (x + 0.034, 0.162, 0.333), 0.025, shade, 5)
    return (
        m.transformed(dx=0.016, dy=-0.204).transformed(
            {"S": 0, "E": 270}[props["Facing"]]
        ),
        "Open olive military chest, raised marked timber lid, three divided compartments and pale wrapped cargo",
    )
