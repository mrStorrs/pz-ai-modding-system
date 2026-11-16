"""Two source-specific tabletop settings with open glassware and flowering stems."""

import math
import random
from model_geometry import Mesh
from begonia_furniture import material, orient
from rocco_bathroom import connect


def ground(px, py):
    return (px - 64) / 128 + (py - 224) / 64, (py - 224) / 64 - (px - 64) / 128


def vessel(mesh, x, y, profile, color, sides=8):
    rings = [
        [
            (
                x + radius * math.cos(i * math.tau / sides),
                y + radius * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for radius, z in profile
    ]
    mesh.face(rings[0][::-1], color)
    for a, b in zip(rings, rings[1:]):
        connect(mesh, a, b, color)
    mesh.face(rings[-1], color)


def goblet(mesh, x, y, colors):
    vessel(
        mesh,
        x,
        y,
        (
            (0.039, 0.002),
            (0.044, 0.006),
            (0.020, 0.012),
            (0.006, 0.018),
            (0.006, 0.139),
            (0.028, 0.147),
            (0.048, 0.180),
            (0.047, 0.235),
            (0.035, 0.262),
            (0.030, 0.262),
            (0.041, 0.234),
            (0.042, 0.183),
            (0.022, 0.157),
            (0.010, 0.155),
        ),
        colors["glass"],
    )
    mesh.segment((x, y, 0.015), (x, y, 0.141), 0.0035, colors["brass"], 8)


def plate(mesh, x, y, colors):
    vessel(
        mesh,
        x,
        y,
        (
            (0.17, 0.004),
            (0.21, 0.009),
            (0.245, 0.024),
            (0.244, 0.032),
            (0.21, 0.026),
            (0.15, 0.016),
        ),
        colors["white"],
        12,
    )
    vessel(
        mesh,
        x,
        y,
        ((0.096, 0.0165), (0.104, 0.018), (0.102, 0.0195)),
        colors["pink"],
        16,
    )
    mesh.box(x - 0.30, x + 0.30, y - 0.30, y + 0.30, 0, 0.003, colors["mat"])
    for side in (-1, 1):
        xx = x + side * 0.275
        mesh.box(
            xx - 0.007, xx + 0.007, y - 0.275, y + 0.275, 0.003, 0.004, colors["green"]
        )
        yy = y + side * 0.275
        mesh.box(
            x - 0.275, x + 0.275, yy - 0.007, yy + 0.007, 0.003, 0.004, colors["green"]
        )
    for side in (-1, 1):
        for i in range(5):
            xx = x + side * (0.19 + i * 0.017)
            yy = y + side * 0.26
            mesh.ellipsoid(xx, yy, 0.005, 0.014, 0.008, 0.001, colors["green"], 6, 2)


def blossoms(mesh, x, y, colors):
    rng = random.Random(1882)
    for branch in range(5):
        angle = branch * 2.39996
        reach = 0.12 + 0.08 * rng.random()
        top = (
            x + math.cos(angle) * reach,
            y + math.sin(angle) * reach,
            0.65 + 0.19 * rng.random(),
        )
        base = (x, y, 0.32)
        mesh.segment(base, top, 0.003, colors["twig"], 5)
        for j in range(1, 5):
            t = j / 5
            p = tuple(a + (b - a) * t for a, b in zip(base, top))
            end = (
                p[0] + rng.uniform(-0.10, 0.10),
                p[1] + rng.uniform(-0.10, 0.10),
                p[2] + rng.uniform(0.025, 0.095),
            )
            mesh.segment(p, end, 0.0018, colors["twig"], 5)
            for k in range(4):
                t2 = 0.35 + k * 0.20
                center = tuple(a + (b - a) * t2 for a, b in zip(p, end))
                for petal in range(4):
                    theta = petal * math.pi / 2 + branch
                    ux, uy = math.cos(theta), math.sin(theta)
                    vx, vy = -uy, ux
                    cx, cy, cz = center
                    points = [
                        (cx, cy, cz),
                        (
                            cx + 0.032 * ux + 0.018 * vx,
                            cy + 0.032 * uy + 0.018 * vy,
                            cz + 0.004,
                        ),
                        (cx + 0.045 * ux, cy + 0.045 * uy, cz + 0.014),
                        (
                            cx + 0.032 * ux - 0.018 * vx,
                            cy + 0.032 * uy - 0.018 * vy,
                            cz + 0.004,
                        ),
                    ]
                    color = colors[
                        "flower_light" if (j + k + petal) % 3 else "flower_dark"
                    ]
                    mesh.face(points, color)
                    mesh.face(points[::-1], color)


def make(owner, name, props, values, image, images):
    if owner != "RaccoonCityB42" or name not in {
        f"shisan_kitchen_{i}" for i in (2, 3, 6, 7)
    }:
        return None
    index = int(name.rsplit("_", 1)[1])
    flowers = index in (2, 6)
    colors = {
        n: material(images, "raccoon_place_setting_" + n, c)
        for n, c in {
            "white": (233, 231, 219),
            "pink": (200, 132, 149),
            "mat": (210, 208, 187),
            "green": (104, 133, 113),
            "glass": (112, 130, 136),
            "brass": (143, 136, 99),
            "bottle": (34, 41, 33),
            "twig": (103, 78, 65),
            "flower_light": (193, 123, 125),
            "flower_dark": (154, 86, 91),
        }.items()
    }
    mesh = Mesh()
    centers = ((45, 227), (81, 201)) if flowers else ((36, 230), (79, 232), (70, 211))
    for px, py in centers:
        x, y = ground(px, py)
        plate(mesh, x, y, colors)
    for px, py in (
        ((63, 228), (62, 209)) if flowers else ((53, 216), (59, 231), (80, 224))
    ):
        x, y = ground(px, py)
        for dx, dy in ((-0.022, -0.025), (0.034, 0.026)):
            goblet(mesh, x + dx, y + dy, colors)
    if flowers:
        x, y = ground(88, 230)
        vessel(
            mesh,
            x,
            y,
            (
                (0.080, 0.0),
                (0.102, 0.035),
                (0.102, 0.325),
                (0.088, 0.365),
                (0.076, 0.365),
                (0.088, 0.326),
                (0.080, 0.018),
            ),
            colors["white"],
            12,
        )
        blossoms(mesh, x, y, colors)
    else:
        for px, py in ((48, 220), (54, 215)):
            x, y = ground(px, py)
            vessel(
                mesh,
                x,
                y,
                (
                    (0.037, 0.0),
                    (0.045, 0.012),
                    (0.045, 0.225),
                    (0.018, 0.266),
                    (0.017, 0.348),
                    (0.021, 0.352),
                    (0.021, 0.363),
                ),
                colors["bottle"],
                8,
            )
    return orient(
        mesh, props
    ), "Raccoon reference tabletop place settings with plates paired goblets and " + (
        "flowering vase" if flowers else "wine bottles"
    )
