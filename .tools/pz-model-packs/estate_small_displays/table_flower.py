"""Three source-shaped ceramic vessels and a purple flower arrangement."""

import math
import random

from PIL import Image

from model_geometry import Mesh


NAME = "robin_garden02_52"
K = 78.383666
SURFACE_Z = 34 / 96 * 2.4494896
PALETTE = {
    "table_flower_left_light": (213, 186, 157),
    "table_flower_left_highlight": (241, 206, 170),
    "table_flower_left_mid": (153, 126, 98),
    "table_flower_left_dark": (91, 75, 60),
    "table_flower_right_light": (214, 191, 166),
    "table_flower_right": (166, 141, 118),
    "table_flower_right_dark": (132, 108, 81),
    "table_flower_inside": (55, 44, 32),
    "table_flower_pot_white": (205, 203, 185),
    "table_flower_pot_highlight": (222, 220, 203),
    "table_flower_pot_shadow": (179, 175, 159),
    "table_flower_pot_tan": (170, 140, 111),
    "table_flower_leaf": (139, 122, 92),
    "table_flower_leaf_light": (186, 188, 165),
    "table_flower_sprig": (220, 205, 206),
    "table_flower_stem": (103, 88, 64),
    "table_flower_purple_dark": (89, 38, 126),
    "table_flower_purple": (112, 71, 149),
    "table_flower_purple_mid": (151, 107, 188),
    "table_flower_purple_light": (182, 136, 221),
    "table_flower_purple_pale": (202, 163, 225),
}


def _texture(images, material):
    if material in images:
        return
    rgb = PALETTE[material]
    image = Image.new("RGBA", (16, 16))
    draw = image.load()
    rng = random.Random(sum(map(ord, material)) * 7919)
    for y in range(16):
        for x in range(16):
            if "purple" in material:
                variation = rng.choice((-5, -2, 0, 1, 3, 5))
            elif "leaf" in material:
                variation = rng.choice((-7, -4, -1, 0, 2, 5, 7))
            else:
                variation = rng.choice((-4, -2, -1, 0, 1, 2, 4))
            draw[x, y] = tuple(max(0, min(255, c + variation)) for c in rgb) + (255,)
    images[material] = image


def _world(u, s, z):
    return ((u + s) * 0.5, (s - u) * 0.5, z)


def _screen_anchor(pixel_x, pixel_y, z):
    u = (pixel_x - 64) / 64
    s = (pixel_y - 224 + K * z) / 32
    return _world(u, s, z)


def _lathe(
    mesh,
    center,
    base_z,
    outer,
    inner,
    sides,
    outer_material,
    inner_material,
    radial_flutes=0,
    flute_amplitude=0.0,
    flute_colors=None,
    radial_scale=1.0,
):
    cx, cy = center

    def ring(height, radius, flute_factor=0.0):
        result = []
        for i in range(sides):
            angle = math.tau * i / sides
            r = (
                radius
                + flute_amplitude * flute_factor * math.cos(radial_flutes * angle)
            ) * radial_scale
            result.append(
                (cx + r * math.cos(angle), cy + r * math.sin(angle), base_z + height)
            )
        return result

    outside = []
    for height, radius in outer:
        if radial_flutes:
            span = min(
                1.0,
                max(0.0, (height - 0.045) / 0.06),
                max(0.0, (outer[-1][0] - height - 0.035) / 0.07),
            )
            span = max(0.0, span)
        else:
            span = 0.0
        outside.append(ring(height, radius, span))

    bottom_material = (
        outer_material[0] if isinstance(outer_material, tuple) else outer_material
    )
    mesh.face(outside[0][::-1], bottom_material)
    for row, (lower, upper) in enumerate(zip(outside, outside[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            if flute_colors and radial_flutes:
                material = flute_colors[0] if i % 2 == 0 else flute_colors[1]
            elif isinstance(outer_material, tuple):
                material = outer_material[min(row, len(outer_material) - 1)]
            else:
                material = outer_material
            if bottom_material == "table_flower_left_dark":
                material = "table_flower_band_finish"
                scale = outer[-1][0]
                uv = [
                    (i / sides, outer[row][0] / scale),
                    (j / sides, outer[row][0] / scale),
                    (j / sides, outer[row + 1][0] / scale),
                    (i / sides, outer[row + 1][0] / scale),
                ]
            else:
                uv = None
            mesh.face((lower[i], lower[j], upper[j], upper[i]), material, uv)

    inner_top = ring(inner[0][0], inner[0][1])
    top = outside[-1]
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            (top[i], top[j], inner_top[j], inner_top[i]),
            outer_material[-1] if isinstance(outer_material, tuple) else outer_material,
        )

    inside = [inner_top]
    for height, radius in inner[1:]:
        inside.append(ring(height, radius))
    for upper, lower in zip(inside, inside[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face((upper[i], upper[j], lower[j], lower[i]), inner_material)
    mesh.face(inside[-1], inner_material)


def _lozenge(mesh, start, end, width, depth, material, sides=4):
    axis = tuple(end[i] - start[i] for i in range(3))
    length = math.sqrt(sum(value * value for value in axis))
    if length <= 1e-8:
        return
    axis = tuple(value / length for value in axis)
    ref = (0.0, 1.0, 0.0) if abs(axis[1]) < 0.84 else (1.0, 0.0, 0.0)
    cross = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    norm = math.sqrt(sum(value * value for value in cross))
    u = tuple(value / norm for value in cross)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for t, factor in ((0.04, 0.16), (0.52, 0.95), (0.96, 0.12)):
        c = tuple(start[i] + (end[i] - start[i]) * t for i in range(3))
        rings.append(
            [
                tuple(
                    c[k]
                    + factor
                    * (
                        width * u[k] * math.cos(math.tau * j / sides)
                        + depth * v[k] * math.sin(math.tau * j / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face((a[i], a[j], b[j], b[i]), material)
    mesh.face(rings[-1], material)


def _left_vessel(mesh, center):
    outer = (
        (0.000, 0.124),
        (0.025, 0.151),
        (0.052, 0.163),
        (0.079, 0.180),
        (0.105, 0.193),
        (0.139, 0.207),
        (0.172, 0.219),
        (0.205, 0.223),
        (0.235, 0.217),
        (0.267, 0.202),
        (0.300, 0.177),
        (0.333, 0.143),
        (0.363, 0.106),
        (0.386, 0.081),
        (0.403, 0.078),
    )
    inner = (
        (0.392, 0.057),
        (0.360, 0.067),
        (0.325, 0.094),
        (0.286, 0.129),
        (0.245, 0.158),
        (0.150, 0.143),
        (0.035, 0.095),
    )
    bands = (
        "table_flower_left_dark",
        "table_flower_left_light",
        "table_flower_left_mid",
        "table_flower_left_light",
        "table_flower_left_highlight",
        "table_flower_left_mid",
        "table_flower_left_light",
        "table_flower_left_highlight",
        "table_flower_left_mid",
        "table_flower_left_light",
        "table_flower_left_mid",
        "table_flower_left_light",
        "table_flower_left_highlight",
        "table_flower_left_light",
    )
    knots = (0, 1, 3, 5, 7, 9, 11, 13, 14)
    _lathe(
        mesh,
        center,
        SURFACE_Z,
        tuple(outer[i] for i in knots),
        inner[::3],
        10,
        tuple(bands[i] for i in knots[:-1]),
        "table_flower_inside",
        radial_scale=0.75,
    )


def _center_vessel(mesh, center):
    outer = (
        (0.000, 0.090),
        (0.025, 0.120),
        (0.055, 0.139),
        (0.092, 0.155),
        (0.137, 0.169),
        (0.186, 0.180),
        (0.226, 0.173),
        (0.258, 0.148),
        (0.282, 0.117),
        (0.298, 0.105),
    )
    inner = (
        (0.286, 0.083),
        (0.258, 0.092),
        (0.224, 0.116),
        (0.180, 0.135),
        (0.115, 0.114),
        (0.045, 0.070),
    )
    bands = (
        "table_flower_pot_tan",
        "table_flower_pot_tan",
        "table_flower_pot_shadow",
        "table_flower_pot_white",
        "table_flower_pot_white",
        "table_flower_pot_white",
        "table_flower_pot_white",
        "table_flower_pot_highlight",
        "table_flower_pot_white",
    )
    knots = (0, 1, 3, 5, 9)
    _lathe(
        mesh,
        center,
        SURFACE_Z,
        tuple(outer[i] for i in knots),
        inner[::3],
        8,
        tuple(bands[i] for i in knots[:-1]),
        "table_flower_inside",
        radial_scale=0.80,
    )


def _right_vessel(mesh, center):
    outer = (
        (0.000, 0.118),
        (0.025, 0.148),
        (0.060, 0.170),
        (0.105, 0.196),
        (0.160, 0.216),
        (0.225, 0.228),
        (0.294, 0.225),
        (0.358, 0.212),
        (0.416, 0.190),
        (0.463, 0.158),
        (0.502, 0.117),
        (0.526, 0.077),
        (0.548, 0.060),
        (0.566, 0.072),
        (0.580, 0.078),
    )
    inner = (
        (0.566, 0.056),
        (0.536, 0.048),
        (0.502, 0.082),
        (0.458, 0.122),
        (0.400, 0.155),
        (0.330, 0.182),
        (0.240, 0.184),
        (0.120, 0.132),
        (0.035, 0.090),
    )
    _lathe(
        mesh,
        center,
        SURFACE_Z,
        tuple(outer[i] for i in (0, 2, 4, 5, 7, 10, 12, 14)),
        inner[::4],
        12,
        "table_flower_right",
        "table_flower_inside",
        radial_flutes=6,
        flute_amplitude=0.010,
        flute_colors=("table_flower_right_light", "table_flower_right_dark"),
        radial_scale=0.68,
    )


def _flower(mesh, center, size, flower_index):
    x, y, z = center
    petal_keys = (
        "table_flower_purple",
        "table_flower_purple_mid",
        "table_flower_purple_light",
        "table_flower_purple_pale",
    )
    phase = (flower_index % 3) * 0.19
    petals = 5 if flower_index < 7 else 3
    for i in range(petals):
        angle = math.tau * i / petals + phase
        du = math.cos(angle) * size * 0.63
        dz = -math.sin(angle) * size * 0.48
        turn = math.sin(flower_index * 1.9) * 0.35
        petal_center = (x + du * (0.5 + turn), y - du * (0.5 - turn), z + dz)
        mesh.ellipsoid(
            *petal_center,
            size * 0.60,
            size * 0.54,
            size * 0.46,
            petal_keys[(i + flower_index) % len(petal_keys)],
            5,
            2,
        )
    mesh.ellipsoid(
        x,
        y,
        z + 0.001,
        size * 0.52,
        size * 0.47,
        size * 0.41,
        "table_flower_purple_dark",
        5,
        2,
    )


def _bouquet(mesh, center_u, center_s, source_art):
    px = (60.0, 78.3, 61.0, 48.4, 70.6, 80.3, 48.2, 73.8, 67.3, 58.5)
    py = (108.2, 113.0, 119.9, 121.8, 120.9, 123.8, 114.5, 104.7, 105.1, 126.6)
    roots_u = (
        -0.050,
        0.073,
        -0.035,
        -0.090,
        0.032,
        0.063,
        -0.072,
        0.055,
        0.000,
        -0.018,
    )
    flower_sizes = (
        0.050,
        0.052,
        0.047,
        0.050,
        0.036,
        0.047,
        0.034,
        0.030,
        0.028,
        0.032,
    )
    for index, (xpix, ypix) in enumerate(zip(px, py)):
        u = (xpix - 64) / 64
        s = center_s + ((index * 5) % 7 - 3) * 0.061
        z = (224 + 32 * s - (ypix + 0.4)) / K
        head = _world(u, s, z)
        root_s = center_s + ((index % 3) - 1) * 0.025
        root = _world(center_u + roots_u[index], root_s, SURFACE_Z + 0.040)
        mesh.segment(root, head, 0.0054, "table_flower_stem", 5)
        if index in (7, 8):
            tip_x, tip_y = (71.0, 100.2) if index == 7 else (64.0, 98.0)
            tip_u = (tip_x - 64) / 64
            tip_z = (224 + 32 * s - tip_y) / K
            tip = _world(tip_u, s, tip_z)
            mesh.segment(head, tip, 0.0038, "table_flower_sprig", 4)
        t = 0.42 + 0.08 * (index % 3)
        base = tuple(root[k] + (head[k] - root[k]) * t for k in range(3))
        side = -1 if index % 2 else 1
        tip = (base[0] + side * 0.085, base[1] + side * 0.018, base[2] + 0.018)
        _lozenge(
            mesh,
            base,
            tip,
            0.014,
            0.008,
            "table_flower_leaf" if index % 3 else "table_flower_leaf_light",
            4,
        )
        if index < 4:
            leaf_base = tuple(
                root[k] + (head[k] - root[k]) * (0.67 - t * 0.12) for k in range(3)
            )
            leaf_tip = (
                leaf_base[0] - side * 0.075,
                leaf_base[1] + side * 0.020,
                leaf_base[2] + 0.012,
            )
            _lozenge(
                mesh, leaf_base, leaf_tip, 0.013, 0.008, "table_flower_leaf_light", 4
            )
        _flower(mesh, head, flower_sizes[index] * 1.14, index)
        if index < 6:
            branch = (head[0] + side * 0.049, head[1] - side * 0.047, head[2] - 0.095)
            attach = tuple(root[k] + (head[k] - root[k]) * 0.66 for k in range(3))
            mesh.segment(attach, branch, 0.0042, "table_flower_stem", 5)
            _flower(mesh, branch, flower_sizes[index] * 0.77, index + 10)


def _arrangement():
    mesh = Mesh()
    left = _screen_anchor(36.5, 160.0, SURFACE_Z)
    center = _screen_anchor(66.5, 157.0, SURFACE_Z)
    right = _screen_anchor(89.0, 161.0, SURFACE_Z)
    _left_vessel(mesh, left[:2])
    _center_vessel(mesh, center[:2])
    _right_vessel(mesh, right[:2])
    _bouquet(mesh, (66.5 - 64) / 64, (157 - 224 + K * SURFACE_Z) / 32, None)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != NAME:
        return None
    if tuple(values[-2:]) != (128, 256) or image.size != (values[2], values[3]):
        raise ValueError(f"Unexpected source canvas or crop: {name}")
    if (
        props.get("Surface") != "34"
        or "IsSurfaceOffset" not in props
        or "IsTableTop" not in props
    ):
        raise ValueError(f"Placement properties drifted: {name}")
    for material in PALETTE:
        _texture(images, material)
    band = Image.new("RGBA", (12, 128))
    band.putdata(
        [
            (
                *(
                    (214, 187, 146)
                    if y in range(28, 40) or (y > 40 and y % 18 < 6)
                    else (172, 143, 108)
                    if y > 23
                    else (119, 88, 54)
                ),
                255,
            )
            for y in range(128)
            for x in range(12)
        ]
    )
    images["table_flower_band_finish"] = band
    mesh = _arrangement()
    return (
        mesh,
        "three supported open ceramic vases: low horizontally banded pot, central white flower pot with purple bouquet, and tall fluted bulb vase",
    )
