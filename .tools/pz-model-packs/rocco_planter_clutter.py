"""Source-specific rubbish, wrappers and trailing ivy inside the wooden planters."""

import math
import random
from model_geometry import Mesh
from begonia_furniture import material


def leaf_bed(mesh, images, kind):
    rgb = (
        (123, 128, 76)
        if kind == "Grass"
        else (119, 139, 85) if kind == "Tainted Water" else (76, 105, 63)
    )
    leaf = material(images, "metal_tub_leaf_bed_" + kind.replace(" ", "_"), rgb)
    rng = random.Random(116)
    for j in range(70):
        x, y = rng.uniform(-0.41, 0.41), rng.uniform(-0.20, 0.20)
        if kind == "Tainted Water" and x > 0.25:
            continue
        angle = rng.random() * math.tau
        dx, dy = math.cos(angle), math.sin(angle)
        w, h = 0.025, 0.040
        tips = [
            (x - dx * h, y - dy * h, 0.565),
            (x - dy * w, y + dx * w, 0.565),
            (x + dx * h, y + dy * h, 0.565),
            (x + dy * w, y - dx * w, 0.565),
        ]
        center = (x, y, 0.585 + rng.random() * 0.012)
        for side in range(4):
            ps = [tips[side], tips[(side + 1) % 4], center]
            mesh.face(ps, leaf)
            mesh.face(ps[::-1], leaf)


def make(mesh, images, kind):
    paper = material(images, "planter_waste_paper", (178, 173, 150))
    carton = material(images, "planter_waste_cardboard", (135, 112, 78))
    sack = material(images, "planter_garbage_sack", (146, 147, 132))
    if kind == "Tainted Water":
        fill = material(images, "planter_waste_fill", (133, 129, 105))
        mesh.box(-0.37, 0.37, -0.37, 0.37, 0.68, 0.72, fill)
        rng = random.Random(102)
        for j in range(12):
            x, y = rng.uniform(-0.32, 0.32), rng.uniform(-0.30, 0.30)
            mesh.ellipsoid(
                x,
                y,
                0.75 + rng.random() * 0.05,
                0.04 + rng.random() * 0.035,
                0.045 + rng.random() * 0.04,
                0.03 + rng.random() * 0.03,
                paper if j % 3 else carton,
                7,
                3,
            )
        for x, y in ((-0.22, -0.12), (0.02, 0.20), (0.28, -0.16)):
            points = [
                (x - 0.06, y - 0.07, 0.78),
                (x + 0.05, y - 0.05, 0.81),
                (x + 0.07, y + 0.05, 0.77),
                (x - 0.04, y + 0.06, 0.82),
            ]
            for tri in (
                (points[0], points[1], points[2]),
                (points[0], points[2], points[3]),
            ):
                mesh.face(tri, carton)
                mesh.face(tri[::-1], carton)
        for x, y in ((0.23, 0.23), (-0.14, 0.23)):
            mesh.box(x - 0.025, x + 0.025, y - 0.04, y + 0.04, 0.73, 0.84, paper)
            mesh.box(x - 0.018, x + 0.018, y + 0.041, y + 0.044, 0.76, 0.82, "potgreen")
        for x, w, z in ((-0.27, 0.09, 0.49), (0.03, 0.08, 0.38), (0.22, 0.10, 0.51)):
            mesh.box(x - w / 2, x + w / 2, 0.447, 0.450, z, z + 0.15, paper)
            for line in range(4):
                mesh.box(
                    x - w * 0.35,
                    x + w * 0.31,
                    0.451,
                    0.452,
                    z + 0.025 + line * 0.025,
                    z + 0.028 + line * 0.025,
                    "darkmetal",
                )
        ochre = material(images, "planter_discarded_cloth", (169, 127, 58))
        for j in range(6):
            y = -0.25 + j * 0.07
            points = [
                (-0.461, y, 0.76),
                (-0.461, y + 0.07, 0.76),
                (-0.477, y + 0.07, 0.46 + 0.04 * math.sin(j)),
                (-0.477, y, 0.46 + 0.04 * math.sin(j + 1)),
            ]
            for tri in (
                (points[0], points[1], points[2]),
                (points[0], points[2], points[3]),
            ):
                mesh.face(tri, ochre)
                mesh.face(tri[::-1], ochre)
        return
    mesh.ellipsoid(-0.27, -0.06, 0.90, 0.11, 0.14, 0.13, sack, 10, 4)
    mesh.frustum(-0.27, -0.06, 1.01, 0.018, 0.027, 0.045, sack, 7)
    for end in ((-0.14, -0.08, 1.44), (-0.25, -0.04, 1.28), (0.02, -0.06, 1.31)):
        mesh.segment((-0.12, -0.08, 0.80), end, 0.009, "darkwood", 6)
        for j in range(3):
            z = 1.04 + j * 0.09
            mesh.segment(
                (end[0] * 0.7, -0.08, z),
                (end[0] * 0.7 + 0.055, -0.06, z + 0.07),
                0.004,
                "darkwood",
                4,
            )
    ivy = material(images, "planter_trailing_dead_ivy", (114, 113, 74))
    for strand, x in enumerate((0.12, 0.25, 0.35)):
        for j in range(8):
            z = 0.91 - j * 0.085
            y = 0.47 + 0.012 * math.sin(j + strand)
            mesh.segment((x, y, z), (x, y, z - 0.085), 0.0025, "darkwood", 4)
            for side in (-1, 1):
                center = x + side * 0.025
                points = [
                    (center - 0.035, y, z - 0.025),
                    (center, y - 0.012, z + 0.01),
                    (center + 0.035, y, z - 0.025),
                    (center, y + 0.012, z - 0.065),
                ]
                for tri in (
                    (points[0], points[1], points[2]),
                    (points[0], points[2], points[3]),
                ):
                    mesh.face(tri, ivy)
                    mesh.face(tri[::-1], ivy)
    mesh.frustum(0.30, 0.24, 0.79, 0.035, 0.035, 0.09, "orange", 10)
    mesh.frustum(0.30, 0.24, 0.88, 0.031, 0.031, 0.008, "metal", 10)
