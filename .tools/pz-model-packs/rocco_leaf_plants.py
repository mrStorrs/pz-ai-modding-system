"""Continuous folded blades for the snake plant, aloe and grass references."""

import math
import random
from PIL import Image
from model_geometry import Mesh


def blade(
    mesh, angle, base, height, lean, width, texture, root_radius=0.025, droop=False
):
    dx, dy = math.cos(angle), math.sin(angle)
    rows = []
    for t, scale in ((0, 0.30), (0.25, 1), (0.70, 0.65)):
        radius = root_radius + lean * t**1.35
        x, y = radius * dx, radius * dy
        z = base + height * (0.8 * math.sin(math.pi * t) + 0.4 * t if droop else t)
        rows.append(
            [
                (x - dy * width * scale, y + dx * width * scale, z),
                (x + dx * 0.014 * (1 - t), y + dy * 0.014 * (1 - t), z),
                (x + dy * width * scale, y - dx * width * scale, z),
            ]
        )
    times = (0, 0.25, 0.70)
    for j in range(2):
        for wing in (0, 1):
            points = [
                rows[j][wing],
                rows[j + 1][wing],
                rows[j + 1][wing + 1],
                rows[j][wing + 1],
            ]
            uv = [
                (wing / 2, 1 - times[j]),
                (wing / 2, 1 - times[j + 1]),
                ((wing + 1) / 2, 1 - times[j + 1]),
                ((wing + 1) / 2, 1 - times[j]),
            ]
            for ids in ((0, 1, 2), (0, 2, 3)):
                ps = [points[i] for i in ids]
                tex = [uv[i] for i in ids]
                mesh.face(ps, texture, tex)
                mesh.face(ps[::-1], texture, tex[::-1])
    tip = (
        (root_radius + lean) * dx,
        (root_radius + lean) * dy,
        base + height * (0.4 if droop else 1),
    )
    for wing in (0, 1):
        ps = [rows[-1][wing], tip, rows[-1][wing + 1]]
        uv = [(wing / 2, 0.30), (0.5, 0), ((wing + 1) / 2, 0.30)]
        mesh.face(ps, texture, uv)
        mesh.face(ps[::-1], texture, uv[::-1])


def make(index, height, images):
    dry = index == 35
    key = "rocco_continuous_leaf_" + str(index)
    image = Image.new("RGBA", (32, 128))
    for y in range(128):
        for x in range(32):
            if dry:
                rgb = (128, 113, 73)
            elif index == 24:
                rgb = (145, 157, 80) if x < 3 or x > 28 else (77, 103, 46)
            else:
                rgb = (87, 115, 44)
            band = 0.92 + 0.08 * math.sin(y * 0.35 + math.sin(x * 0.35) * 1.5)
            ridge = 1.08 if 14 < x < 18 else 1
            image.putpixel((x, y), tuple(round(c * band * ridge) for c in rgb) + (255,))
    images[key] = image
    mesh = Mesh()
    rng = random.Random(index)
    if index == 34:
        for j in range(65):
            blade(
                mesh,
                j * 2.39996,
                height - 0.035,
                rng.uniform(0.11, 0.32),
                rng.uniform(0.04, 0.16),
                0.005,
                key,
                rng.uniform(0.01, 0.14),
            )
    else:
        count = 9 if index == 24 else 11 if index == 32 else 8
        for j in range(count):
            a = j * 2.39996
            if index == 24:
                length, lean, width = (
                    rng.uniform(0.46, 0.86),
                    rng.uniform(0.10, 0.28),
                    0.060,
                )
            elif index == 32:
                length, lean, width = (
                    rng.uniform(0.33, 0.62),
                    0.30 if j < 7 else 0.12,
                    0.045,
                )
            else:
                length, lean, width = (
                    rng.uniform(0.13, 0.28),
                    rng.uniform(0.10, 0.24),
                    0.075,
                )
            blade(mesh, a, height - 0.035, length, lean, width, key, droop=dry)
    return mesh
