"""Whole two-cell preparation bench with grinder, stacked trays and potato crate."""

import math
import random
from PIL import Image, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import planar_uv
from raccoon_place_settings import vessel
from rocco_bathroom import connect


def palette(images, source_art):
    c = {
        key: material(images, "raccoon_prep_" + key, color)
        for key, color in {
            "steel": (154, 154, 136),
            "chrome": (202, 203, 187),
            "dark": (66, 68, 60),
            "cap": (131, 132, 120),
            "cream": (218, 210, 177),
            "lid": (231, 223, 193),
            "crate": (188, 143, 25),
            "yellow": (219, 170, 31),
            "potato": (181, 145, 69),
            "potato_light": (204, 169, 85),
            "dough": (229, 220, 190),
            "pink": (199, 126, 102),
            "orange": (212, 123, 84),
            "crust": (128, 67, 41),
            "green": (114, 157, 33),
            "leaf": (68, 107, 28),
            "white": (219, 216, 188),
            "red": (157, 42, 29),
            "meat": (180, 66, 48),
            "fat": (231, 220, 184),
        }.items()
    }
    source = source_art["shisan_furnace_6"][1]
    top = "raccoon_prep_counter_finish"
    if top not in images:
        images[top] = (
            ImageEnhance.Brightness(source.crop((46, 46, 50, 54)))
            .enhance(1.15)
            .resize((32, 32), Image.Resampling.BICUBIC)
        )
    meat = "raccoon_prep_cut_meat"
    if meat not in images:
        images[meat] = source.crop((58, 66, 64, 72)).resize(
            (16, 16), Image.Resampling.BICUBIC
        )
    skin = "raccoon_prep_potato_skin"
    if skin not in images:
        patch = (
            source_art["shisan_furnace_5"][1]
            .crop((41, 53, 47, 58))
            .resize((32, 24), Image.Resampling.BICUBIC)
        )
        images[skin] = ImageEnhance.Brightness(patch).enhance(1.1)
        images[skin + "_light"] = ImageEnhance.Brightness(patch).enhance(1.2)
    c["potato"] = skin
    c["potato_light"] = skin + "_light"
    c["top"] = top
    c["meat_texture"] = meat
    return c


def taper(mesh, x, y, z, lower, upper, height, color):
    rings = [
        [
            (x - rx, y - ry, zz),
            (x + rx, y - ry, zz),
            (x + rx, y + ry, zz),
            (x - rx, y + ry, zz),
        ]
        for (rx, ry), zz in ((lower, z), (upper, z + height))
    ]
    mesh.face(rings[0][::-1], color)
    connect(mesh, *rings, color)
    mesh.face(rings[1], color)


def frame(mesh, c):
    for x in (-0.37, 1.43):
        for y in (-0.51, 0.20):
            mesh.segment(
                (x - 0.012, y, 0.030), (x + 0.012, y, 0.030), 0.030, c["dark"], 10
            )
            mesh.box(
                x - 0.025, x + 0.025, y - 0.026, y + 0.026, 0.047, 0.078, c["chrome"]
            )
            mesh.box(
                x - 0.020, x + 0.020, y - 0.020, y + 0.020, 0.078, 1.095, c["steel"]
            )
    mesh.box(-0.40, 1.46, -0.54, 0.23, 1.075, 1.10, c["top"])
    mesh.box(-0.39, 1.45, -0.53, 0.22, 0.370, 0.388, c["top"])
    for y in (-0.53, 0.21):
        mesh.box(-0.39, 1.45, y, y + 0.010, 0.347, 0.370, c["chrome"])
    planar_uv(mesh, c["top"], 0.5)


def tray_stack(mesh, c):
    for i in range(6):
        z = 0.390 + i * 0.110
        taper(mesh, 1.04, -0.155, z, (0.345, 0.285), (0.365, 0.305), 0.095, c["cream"])
        mesh.box(0.665, 1.415, -0.470, 0.160, z + 0.095, z + 0.105, c["lid"])


def potato_piece(mesh, x, y, z, rx, ry, rz, color):
    part = Mesh()
    part.ellipsoid(x, y, z, rx, ry, rz, color, 8, 4)
    for points, mat, uv in part.faces:
        mesh.face(
            points,
            mat,
            [
                (
                    max(0, min(1, 0.5 + (xx - x) / (2 * rx))),
                    max(0, min(1, 0.5 + (yy - y) / (2 * ry))),
                )
                for xx, yy, zz in points
            ],
        )


def potatoes(mesh, c):
    x0, x1, y0, y1 = -0.33, 0.32, -0.43, 0.12
    mesh.box(x0, x1, y0, y1, 0.390, 0.410, c["crate"])
    for x in (x0, x1 - 0.016):
        mesh.box(x, x + 0.016, y0, y1, 0.410, 0.620, c["crate"])
        mesh.box(x, x + 0.016, y0, y1, 0.674, 0.706, c["yellow"])
    for y in (y0, y1 - 0.016):
        mesh.box(x0, x1, y, y + 0.016, 0.410, 0.680, c["crate"])
        for i in range(8):
            x = x0 + 0.025 + i * 0.081
            mesh.box(x, x + 0.012, y - 0.004, y + 0.022, 0.420, 0.678, c["yellow"])
    for x in (x0 - 0.008, x1 - 0.012):
        mesh.box(x, x + 0.020, y0 - 0.008, y1 + 0.008, 0.700, 0.715, c["yellow"])
    for y in (y0 - 0.008, y1 - 0.012):
        mesh.box(x0 - 0.008, x1 + 0.008, y, y + 0.020, 0.700, 0.715, c["yellow"])
    rng = random.Random(927)
    for row in range(3):
        for col in range(5):
            x = -0.25 + col * 0.118 + rng.uniform(-0.009, 0.009)
            y = -0.34 + row * 0.18 + rng.uniform(-0.012, 0.012)
            potato_piece(mesh, x, y, 0.686, 0.061, 0.055, 0.043, c["potato"])
    for row in range(3):
        for col in range(3):
            x = -0.18 + col * 0.17 + rng.uniform(-0.012, 0.012)
            y = -0.32 + row * 0.18
            potato_piece(mesh, x, y, 0.747, 0.063, 0.049, 0.042, c["potato_light"])


def cube(mesh, x, y, z, size, c, angle=0, fat=False):
    part = Mesh()
    part.box(
        -size / 2,
        size / 2,
        -size * 0.4,
        size * 0.4,
        0,
        size * 0.75,
        c["fat"] if fat else c["meat_texture"],
    )
    mesh.add(part.transformed(angle, dx=x, dy=y, dz=z))


def hopper(mesh, c):
    cx, cy = 0.85, -0.16
    lower = [
        (cx - 0.12, cy - 0.09, 1.530),
        (cx + 0.12, cy - 0.09, 1.530),
        (cx + 0.12, cy + 0.09, 1.530),
        (cx - 0.12, cy + 0.09, 1.530),
    ]
    outer = [
        (cx - 0.23, cy - 0.18, 1.60),
        (cx + 0.23, cy - 0.18, 1.60),
        (cx + 0.23, cy + 0.18, 1.60),
        (cx - 0.23, cy + 0.18, 1.60),
    ]
    inner = [
        (cx - 0.217, cy - 0.167, 1.60),
        (cx + 0.217, cy - 0.167, 1.60),
        (cx + 0.217, cy + 0.167, 1.60),
        (cx - 0.217, cy + 0.167, 1.60),
    ]
    connect(mesh, lower, outer, c["steel"])
    connect(mesh, lower, inner, c["steel"], False)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([outer[i], outer[j], inner[j], inner[i]], c["chrome"])
    outline = [
        (0.12, 0),
        (0.12, 0.09),
        (0, 0.09),
        (-0.12, 0.09),
        (-0.12, 0),
        (-0.12, -0.09),
        (0, -0.09),
        (0.12, -0.09),
    ]
    floor = [(cx + x, cy + y, 1.530) for x, y in outline]
    hole = [
        (
            cx + 0.031 * math.cos(i * math.tau / 8),
            cy + 0.031 * math.sin(i * math.tau / 8),
            1.530,
        )
        for i in range(8)
    ]
    for i in range(8):
        j = (i + 1) % 8
        mesh.face([floor[i], floor[j], hole[j], hole[i]], c["steel"])
    vessel(
        mesh,
        cx,
        cy,
        ((0.038, 1.35), (0.038, 1.53), (0.029, 1.53), (0.029, 1.36)),
        c["steel"],
        12,
    )


def grinder(mesh, c):
    taper(mesh, 1.14, -0.16, 1.105, (0.205, 0.16), (0.13, 0.12), 0.195, c["steel"])
    mesh.box(0.913, 1.367, -0.34, 0.02, 1.103, 1.118, c["dark"])
    mesh.box(0.923, 1.357, -0.33, 0.01, 1.118, 1.131, c["chrome"])
    mesh.segment((0.85, -0.16, 1.38), (1.45, -0.16, 1.38), 0.135, c["steel"], 16)
    for x in (0.87, 1.43):
        mesh.segment((x, -0.16, 1.38), (x + 0.012, -0.16, 1.38), 0.139, c["chrome"], 16)
    mesh.segment((1.451, -0.16, 1.38), (1.456, -0.16, 1.38), 0.112, c["cap"], 16)
    mesh.segment((0.72, -0.16, 1.38), (0.85, -0.16, 1.38), 0.063, c["chrome"], 12)
    mesh.segment((0.59, -0.16, 1.38), (0.73, -0.16, 1.38), 0.039, c["steel"], 12)
    mesh.segment((0.583, -0.16, 1.38), (0.594, -0.16, 1.38), 0.044, c["chrome"], 12)
    for i in range(7):
        angle = i * math.tau / 7
        mesh.segment(
            (0.582, -0.16 + 0.023 * math.cos(angle), 1.38 + 0.023 * math.sin(angle)),
            (0.580, -0.16 + 0.023 * math.cos(angle), 1.38 + 0.023 * math.sin(angle)),
            0.004,
            c["dark"],
            6,
        )
    plate = [
        (1.24, -0.026, 1.235),
        (1.24, -0.037, 1.29),
        (1.31, -0.037, 1.29),
        (1.31, -0.026, 1.235),
    ]
    mesh.face(plate, c["yellow"])
    mesh.segment((1.275, -0.030, 1.262), (1.275, -0.016, 1.265), 0.015, c["red"], 10)
    hopper(mesh, c)


def round_food(mesh, x, y, z, r, c, orange=False):
    mesh.frustum(x, y, z, r, r, 0.018, c["crust"] if orange else c["dough"], 16)
    mesh.frustum(
        x,
        y,
        z + 0.018,
        r * 0.82,
        r * 0.82,
        0.006,
        c["orange"] if orange else c["pink"],
        16,
    )
    for i in range(7):
        a = i * math.tau / 7
        mesh.ellipsoid(
            x + r * 0.48 * math.cos(a),
            y + r * 0.48 * math.sin(a),
            z + 0.025,
            0.007,
            0.005,
            0.0015,
            c["fat"],
            6,
            2,
        )


def food(mesh, c):
    for i, (x, y) in enumerate(
        (
            (0.76, -0.24),
            (0.90, -0.24),
            (0.99, -0.19),
            (0.77, -0.10),
            (0.91, -0.08),
            (0.84, -0.17),
        )
    ):
        cube(mesh, x, y, 1.535, 0.045, c, angle=i * 17, fat=i in (0, 4))

    mesh.box(-0.30, 0.28, -0.47, -0.10, 1.102, 1.113, c["cream"])
    for y in (-0.37, -0.22):
        for x in (-0.015, 0.095, 0.205):
            mesh.ellipsoid(x, y, 1.158, 0.050, 0.052, 0.045, c["dough"], 10, 4)
    for y in (-0.37, -0.20):
        round_food(mesh, -0.225, y, 1.114, 0.062, c)
    round_food(mesh, 0.60, -0.105, 1.103, 0.080, c, True)
    for i in range(5):
        x0 = 0.54 + i * 0.007
        y = 0.145 + i * 0.017
        mesh.segment(
            (x0, y, 1.118), (x0 + 0.20, y - 0.025, 1.128), 0.009, c["green"], 6
        )
        mesh.segment(
            (x0 - 0.025, y, 1.117), (x0 + 0.03, y - 0.004, 1.119), 0.011, c["white"], 6
        )
    mesh.box(0.88, 1.32, 0.025, 0.215, 1.101, 1.112, c["white"])
    for i in range(6):
        cube(
            mesh,
            1.02 + (i % 3) * 0.09,
            0.080 + (i // 3) * 0.080,
            1.113,
            0.055,
            c,
            angle=i * 19,
        )
    mesh.box(0.82, 1.01, 0.185, 0.207, 1.113, 1.119, c["chrome"])
    mesh.box(0.70, 0.82, 0.181, 0.210, 1.114, 1.125, c["cream"])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furnace_{i}" for i in (5, 6, 21, 22)
    }:
        return None
    if source_art is None:
        raise ValueError("The preparation table requires its source finishes")
    mesh = Mesh()
    c = palette(images, source_art)
    frame(mesh, c)
    tray_stack(mesh, c)
    potatoes(mesh, c)
    grinder(mesh, c)
    food(mesh, c)
    return (
        orient(mesh, props),
        "Raccoon reference whole grinder preparation table with six trays potato crate and food boards",
    )
