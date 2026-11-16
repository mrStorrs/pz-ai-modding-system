"""Rooted flower stalks and bare twigs for the small wooden-pot references."""

import math
from model_geometry import Mesh
from begonia_furniture import material


def make(index, height, images):
    mesh = Mesh()
    stem = material(images, "small_flower_stem", (83, 103, 48))
    wood = material(images, "bare_pot_twigs", (101, 76, 50))
    if index == 17:
        for x, y, top in ((-0.035, 0.02, 0.48), (0.035, -0.015, 0.60)):
            end = (x * 2, y * 2, height + top)
            mesh.segment((x, y, height - 0.04), end, 0.006, wood, 5)
            for j in range(3):
                z = height + 0.14 + j * 0.12
                sign = -1 if j % 2 else 1
                fork = (x + sign * (0.10 + j * 0.015), y + 0.04 * sign, z + 0.11)
                mesh.segment((x, y, z), fork, 0.0035, wood, 5)
                mesh.segment(
                    fork,
                    (fork[0] + sign * 0.025, fork[1], fork[2] + 0.07),
                    0.002,
                    wood,
                    4,
                )
        return mesh
    if index == 13:
        pink = material(images, "pink_flower_spires", (167, 102, 135))
        for j, (x, y, top) in enumerate(
            ((-0.08, 0.025, 0.60), (0.07, 0.04, 0.48), (0.025, -0.07, 0.33))
        ):
            mesh.segment((x, y, height - 0.04), (x, y, height + top), 0.004, stem, 5)
            for k in range(8):
                z = height + top * 0.38 + k * top * 0.075
                radius = 0.024 * (1 - k / 12)
                angle = k * 2.4 + j
                for side in (0, math.pi):
                    mesh.ellipsoid(
                        x + radius * math.cos(angle + side),
                        y + radius * math.sin(angle + side),
                        z,
                        0.018,
                        0.014,
                        0.017,
                        pink,
                        6,
                        3,
                    )
            for k in range(3):
                angle = k * 2.4 + j
                mesh.ellipsoid(
                    x + 0.035 * math.cos(angle),
                    y + 0.035 * math.sin(angle),
                    height + 0.03 + k * 0.04,
                    0.045,
                    0.014,
                    0.009,
                    stem,
                    6,
                    3,
                )
        return mesh
    petals = material(images, "cream_gold_flower_petals", (198, 173, 110))
    center = material(images, "gold_flower_centers", (152, 104, 57))
    for j in range(6):
        a = j * 2.4
        x, y = 0.105 * math.cos(a), 0.105 * math.sin(a)
        z = height + 0.14 + (j % 3) * 0.035
        mesh.segment((x * 0.4, y * 0.4, height - 0.035), (x, y, z), 0.0035, stem, 5)
        mesh.ellipsoid(x, y, z, 0.014, 0.014, 0.012, center, 6, 3)
        for k in range(5):
            angle = k * math.tau / 5
            mesh.ellipsoid(
                x + 0.025 * math.cos(angle),
                y + 0.025 * math.sin(angle),
                z,
                0.021,
                0.017,
                0.008,
                petals,
                6,
                3,
            )
    return mesh
