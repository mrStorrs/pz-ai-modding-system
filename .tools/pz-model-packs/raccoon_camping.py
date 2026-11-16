"""Whole outdoor cooking station with a raised hood, stocked shelves and side tables."""

import math
import random
from PIL import Image, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import planar_uv
from raccoon_place_settings import vessel
from raccoon_ranges import handle, disc, pot
from rocco_bathroom import connect


def palette(images, art):
    c = {
        key: material(images, "raccoon_camping_" + key, rgb)
        for key, rgb in {
            "steel": (172, 176, 163),
            "chrome": (205, 209, 192),
            "dark": (49, 52, 43),
            "black": (28, 30, 25),
            "inside": (139, 136, 119),
            "warm": (156, 139, 121),
            "cream": (223, 216, 175),
            "white": (228, 225, 204),
            "wood": (150, 103, 48),
            "crate": (196, 161, 41),
            "orange": (169, 112, 47),
            "brown": (137, 69, 24),
            "steak": (170, 110, 43),
            "grillmark": (75, 46, 24),
            "pink": (207, 141, 121),
            "sausage": (183, 115, 56),
            "red": (201, 48, 19),
            "ember": (236, 117, 13),
            "yellow": (223, 182, 19),
            "green": (95, 139, 30),
            "lime": (162, 180, 54),
            "purple": (61, 46, 121),
            "glassgreen": (36, 101, 53),
            "label": (215, 209, 172),
            "glass": (153, 165, 155),
        }.items()
    }
    images[c["glass"]].putalpha(150)
    key = "raccoon_camping_source_steel"
    if key not in images:
        images[key] = (
            ImageEnhance.Brightness(
                art["shisan_furnace_89"][1].crop((79, 120, 89, 144))
            )
            .enhance(1.1)
            .resize((24, 48), Image.Resampling.BICUBIC)
        )
    c["finish"] = key
    key = "raccoon_camping_source_steak"
    if key not in images:
        images[key] = (
            art["shisan_furnace_89"][1]
            .crop((25, 76, 30, 80))
            .resize((20, 16), Image.Resampling.BICUBIC)
        )
    c["steak"] = key
    return c


def crate(mesh, x0, x1, y0, y1, z, c, color):
    mesh.box(x0, x1, y0, y1, z, z + 0.015, color)
    for y in (y0, y1 - 0.015):
        mesh.box(x0, x1, y, y + 0.015, z + 0.015, z + 0.17, color)
        for i in range(8):
            x = x0 + 0.025 + i * (x1 - x0 - 0.05) / 7
            mesh.box(
                x,
                x + 0.009,
                y - 0.003,
                y + 0.018,
                z + 0.02,
                z + 0.17,
                c["chrome"] if color == c["crate"] else c["orange"],
            )
    for x in (x0, x1 - 0.015):
        mesh.box(x, x + 0.015, y0, y1, z + 0.015, z + 0.17, color)
    for i in range(10):
        x = x0 + 0.04 + (i % 5) * (x1 - x0 - 0.08) / 4
        y = y0 + 0.07 + (i // 5) * 0.14
        mesh.ellipsoid(x, y, z + 0.17, 0.05, 0.037, 0.032, c["cream"], 6, 3)


def tray_frame(mesh, x0, x1, y0, y1, z, c):
    for x in (x0, x1):
        mesh.box(x - 0.010, x + 0.010, y0, y1, z - 0.010, z + 0.010, c["chrome"])
    for y in (y0, y1):
        mesh.box(x0, x1, y - 0.010, y + 0.010, z - 0.010, z + 0.010, c["chrome"])


def cabinet(mesh, c):
    mesh.box(-0.43, 1.43, -0.39, 0.36, 0.12, 0.15, c["steel"])
    mesh.box(-0.43, 1.43, -0.39, -0.37, 0.15, 1.10, c["finish"])
    for x in (-0.43, 0.91, 1.41):
        mesh.box(x, x + 0.02, -0.37, 0.36, 0.15, 1.10, c["finish"])
    for x in (-0.39, 1.37):
        for y in (-0.34, 0.31):
            mesh.segment(
                (x - 0.015, y, 0.05), (x + 0.015, y, 0.05), 0.05, c["black"], 10
            )
            mesh.box(x - 0.023, x + 0.023, y - 0.023, y + 0.023, 0.08, 0.14, c["steel"])
    mesh.box(-0.43, 1.43, -0.39, 0.36, 1.075, 1.10, c["chrome"])
    mesh.box(-0.43, 1.43, 0.33, 0.38, 0.91, 1.075, c["steel"])
    for x in (-0.30, 0.08, 0.46, 0.84, 1.22):
        mesh.segment((x, 0.381, 1.005), (x, 0.398, 1.005), 0.025, c["white"], 8)
        mesh.box(x - 0.002, x + 0.002, 0.399, 0.401, 0.996, 1.015, c["dark"])
    mesh.box(-0.41, 1.41, -0.37, 0.35, 0.64, 0.66, c["steel"])
    crate(mesh, -0.36, 0.30, -0.28, 0.24, 0.665, c, c["crate"])
    crate(mesh, 0.34, 0.86, -0.28, 0.24, 0.665, c, c["orange"])
    for x0, x1 in ((-0.35, 0.19), (0.26, 0.82)):
        panel = Mesh()
        panel.box(x0, x1, 0, 0.20, 0, 0.016, c["inside"])
        for points, color, uv in panel.faces:
            mesh.face(
                [(x, 0.36 + y * 0.5, 0.67 - y * 0.866 + z) for x, y, z in points],
                color,
                uv,
            )
        tray_frame(mesh, x0 + 0.025, x1 - 0.025, 0.46, 0.66, 0.48, c)
    for x0, x1 in ((-0.34, 0.16), (0.24, 0.83)):
        tray_frame(mesh, x0, x1, -0.24, 0.28, 0.18, c)
    pot(mesh, 1.17, -0.01, 0.665, 0.14, 0.24, c, False)
    mesh.box(0.95, 1.025, -0.15, 0.10, 0.665, 0.96, c["steel"])
    for x, y, stack in ((1.08, 0.03, 6), (1.31, 0.03, 4)):
        for i in range(stack):
            vessel(
                mesh,
                x,
                y,
                (
                    (0.07, 0.155 + i * 0.027),
                    (0.11, 0.174 + i * 0.027),
                    (0.11, 0.182 + i * 0.027),
                    (0.065, 0.171 + i * 0.027),
                    (0, 0.171 + i * 0.027),
                ),
                c["white"],
                8,
            )
    planar_uv(mesh, c["finish"], 0.5)


def hood(mesh, c):
    mesh.box(-0.42, 1.42, -0.405, -0.38, 1.12, 1.80, c["warm"])
    mesh.box(-0.42, 1.42, -0.44, -0.405, 1.12, 1.80, c["finish"])
    profile = [
        (-0.44, 1.13),
        (-0.44, 1.79),
        (-0.39, 1.85),
        (-0.25, 1.85),
        (-0.16, 1.82),
        (-0.105, 1.75),
        (-0.09, 1.13),
    ]
    for x in (-0.43, 1.42):
        points = [(x, y, z) for y, z in profile]
        other = [(x + 0.014, y, z) for y, z in profile]
        mesh.face(points, c["steel"])
        mesh.face(other[::-1], c["steel"])
        connect(mesh, points, other, c["steel"], False)
    mesh.box(-0.41, 1.42, -0.44, -0.16, 1.80, 1.83, c["chrome"])
    for x in (-0.27, 1.21):
        mesh.segment((x, -0.30, 1.83), (x, -0.30, 1.90), 0.012, c["dark"], 6)
    mesh.segment((-0.27, -0.30, 1.90), (1.21, -0.30, 1.90), 0.016, c["chrome"], 8)
    for x in (-0.42, 1.40):
        mesh.segment((x, -0.39, 1.105), (x + 0.02, -0.39, 1.105), 0.025, c["dark"], 10)
    for i in range(28):
        x = -0.38 + i * 0.064
        mesh.box(x - 0.005, x + 0.005, -0.37, -0.07, 1.285, 1.295, c["chrome"])
    for y in (-0.35, -0.08):
        mesh.segment((-0.40, y, 1.29), (1.40, y, 1.29), 0.008, c["chrome"], 6)
    disc(mesh, -0.20, -0.21, 1.298, 0.085, c["brown"], c, True)
    disc(mesh, -0.20, -0.21, 1.322, 0.085, c["brown"], c, True)
    for x in (1.00, 1.24):
        disc(mesh, x, -0.21, 1.298, 0.075, c["cream"], c)
    planar_uv(mesh, c["finish"], 0.5)


def hotplate(mesh, c):
    mesh.box(-0.40, 1.39, -0.32, 0.31, 1.10, 1.115, c["black"])
    rng = random.Random(77)
    for i in range(70):
        x = rng.uniform(-0.37, 1.36)
        y = rng.uniform(-0.29, 0.29)
        mesh.face(
            [
                (x - 0.065, y - 0.045, 1.122),
                (x + 0.065, y - 0.045, 1.122),
                (x + 0.065, y + 0.045, 1.122),
                (x - 0.065, y + 0.045, 1.122),
            ],
            c["red"] if i % 3 else c["ember"],
        )
    for i in range(36):
        x = -0.39 + i * 0.050
        mesh.box(x - 0.006, x + 0.006, -0.32, 0.31, 1.124, 1.136, c["dark"])
    for i in range(4):
        x = -0.32 + i * 0.125
        mesh.segment((x, -0.24, 1.17), (x, 0.24, 1.17), 0.030, c["sausage"], 10)
        for y in (-0.15, 0.02, 0.18):
            mesh.segment(
                (x - 0.025, y, 1.18), (x + 0.025, y, 1.18), 0.005, c["grillmark"], 4
            )
    for x, y in ((0.26, -0.18), (0.49, -0.18), (0.26, 0.15), (0.49, 0.15)):
        disc(mesh, x, y, 1.135, 0.090, c["pink"], c)
    for x, y in ((0.70, -0.18), (0.73, 0.17), (1.00, -0.18), (1.05, 0.17)):
        disc(mesh, x, y, 1.135, 0.085, c["steak"], c, True)
    for i in range(12):
        x = rng.uniform(-0.28, 0.85)
        y = rng.uniform(-0.27, 0.27)
        vessel(
            mesh,
            x,
            y,
            ((0.040, 1.135), (0.040, 1.144), (0.027, 1.144), (0.027, 1.135)),
            c[("red", "green", "yellow")[i % 3]],
            8,
        )


def cutting_board(mesh, c):
    mesh.box(0.89, 1.40, -0.08, 0.31, 1.145, 1.17, c["cream"])
    mesh.segment((1.05, -0.035, 1.22), (1.28, -0.035, 1.22), 0.050, c["lime"], 12)
    mesh.segment((1.04, -0.035, 1.22), (1.045, -0.035, 1.22), 0.041, c["cream"], 12)
    for x, y in ((1.12, 0.10), (1.27, 0.14)):
        disc(mesh, x, y, 1.171, 0.038, c["red"], c)
        disc(mesh, x, y, 1.194, 0.027, c["pink"], c)
    for i in range(3):
        disc(mesh, 1.03 + i * 0.08, 0.22, 1.171, 0.030, c["pink"], c)
    for i in range(4):
        mesh.segment(
            (0.99 + i * 0.025, 0.28, 1.18),
            (1.24 + i * 0.025, 0.24, 1.18),
            0.005,
            c["green"],
            6,
        )
    mesh.box(0.94, 1.08, 0.08, 0.10, 1.172, 1.178, c["black"])
    mesh.box(1.08, 1.22, 0.07, 0.11, 1.172, 1.178, c["chrome"])
    mesh.box(1.28, 1.40, -0.24, -0.10, 1.105, 1.30, c["cream"])
    for i in range(5):
        x = 1.29 + i * 0.023
        mesh.box(x, x + 0.010, -0.20, -0.18, 1.28, 1.38, c["chrome"])
        mesh.box(x - 0.002, x + 0.012, -0.202, -0.178, 1.38, 1.45, c["black"])


def bottle(mesh, x, y, z, c, purple=False):
    vessel(
        mesh,
        x,
        y,
        (
            (0.035, z),
            (0.040, z + 0.015),
            (0.040, z + 0.20),
            (0.017, z + 0.24),
            (0.017, z + 0.32),
            (0, z + 0.32),
        ),
        c["purple" if purple else "glassgreen"],
        8,
    )
    mesh.frustum(x, y, z + 0.32, 0.018, 0.018, 0.025, c["cream"], 10)
    mesh.frustum(x, y, z + 0.095, 0.0405, 0.0405, 0.10, c["label"], 8)


def side_tables(mesh, c):
    mesh.box(-0.87, -0.43, -0.33, 0.28, 1.09, 1.115, c["steel"])
    mesh.box(1.43, 1.85, -0.33, 0.28, 1.09, 1.115, c["steel"])
    for x0, x1 in ((-0.85, -0.45), (1.45, 1.83)):
        for i in range(6):
            y = -0.28 + i * 0.10
            mesh.box(x0, x1, y, y + 0.018, 1.115, 1.123, c["dark"])
    pot(mesh, -0.65, -0.03, 1.125, 0.18, 0.07, c, False)
    mesh.frustum(-0.65, -0.03, 1.195, 0.185, 0.175, 0.018, c["chrome"], 16)
    mesh.segment((-0.71, -0.03, 1.22), (-0.59, -0.03, 1.22), 0.014, c["dark"], 8)
    for x in (-0.81, -0.48, 1.48, 1.80):
        mesh.segment((x, -0.25, 0.94), (x, -0.25, 1.09), 0.012, c["chrome"], 6)
    bottle(mesh, 1.53, -0.21, 1.123, c)
    bottle(mesh, 1.75, -0.14, 1.123, c, True)
    mesh.frustum(1.64, -0.25, 1.123, 0.040, 0.040, 0.007, c["glass"], 8)
    mesh.segment((1.64, -0.25, 1.13), (1.64, -0.25, 1.235), 0.005, c["glass"], 6)
    vessel(
        mesh,
        1.64,
        -0.25,
        (
            (0, 1.23),
            (0.020, 1.23),
            (0.045, 1.29),
            (0.040, 1.35),
            (0.032, 1.35),
            (0.035, 1.29),
            (0.012, 1.24),
            (0, 1.24),
        ),
        c["glass"],
        8,
    )
    vessel(
        mesh,
        1.62,
        0.13,
        (
            (0, 1.123),
            (0.12, 1.128),
            (0.15, 1.15),
            (0.15, 1.16),
            (0.10, 1.14),
            (0, 1.14),
        ),
        c["white"],
        12,
    )
    for i in range(3):
        disc(mesh, 1.62, 0.13, 1.145 + i * 0.022, 0.077, c["brown"], c, True)
    for i in range(3):
        x = 1.50 + i * 0.12
        mesh.frustum(x, 0.24, 1.123, 0.026, 0.026, 0.035, c["glassgreen"], 10)
        mesh.frustum(
            x,
            0.24,
            1.158,
            0.027,
            0.027,
            0.008,
            c["yellow"] if i == 1 else c["white"],
            8,
        )
    for i in range(3):
        y = -0.20 + i * 0.18
        x = 1.86
        mesh.segment((x, y, 1.10), (x, y, 0.81), 0.008, c["steel"], 6)
        if i == 1:
            mesh.ellipsoid(x, y, 0.76, 0.011, 0.038, 0.047, c["steel"], 8, 4)
        else:
            mesh.box(x - 0.009, x + 0.009, y - 0.032, y + 0.032, 0.72, 0.81, c["steel"])
    # A folded towel hangs from the pot table's front rail.
    for i in range(5):
        x0 = -0.77 + i * 0.038
        x1 = x0 + 0.038
        y0 = 0.29 + (0.01 if i % 2 else -0.01)
        y1 = 0.29 + (-0.01 if i % 2 else 0.01)
        mesh.face(
            [(x0, y0, 1.10), (x0, y0, 0.73), (x1, y1, 0.72), (x1, y1, 1.10)], c["cream"]
        )
        mesh.face(
            [(x1, y1, 1.10), (x1, y1, 0.72), (x0, y0, 0.73), (x0, y0, 1.10)], c["cream"]
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_furnace_{i}" for i in (88, 89, 90, 91)
    }:
        return None
    if source_art is None:
        raise ValueError("Camping station requires its verified source finishes")
    mesh = Mesh()
    c = palette(images, source_art)
    cabinet(mesh, c)
    hood(mesh, c)
    hotplate(mesh, c)
    cutting_board(mesh, c)
    side_tables(mesh, c)
    return (
        orient(mesh, props),
        "Raccoon reference whole camping grill with raised hood cookware stocked shelves and side tables",
    )
