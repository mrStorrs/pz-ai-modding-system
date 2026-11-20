"""Cluster of individually closed, faceted stones fitted to the restored source canvas."""

import math
from statistics import median
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_wasteland_66"
PREFIX = "wasteland_rock3_"
VALUES = (0, 893, 79, 61, 18, 180, 128, 256)
PROPS = {
    "BlocksPlacement": "",
    "CustomName": "Rock3",
    "IsMoveAble": "",
    "PickUpWeight": "10",
    "solidtrans": "",
}
K = 78.383666


def point(u, v, z):
    return ((u + v) * 0.5, (v - u) * 0.5, z)


def source_uv(p, values, size):
    x, y, z = p
    # Projection coordinates are pixel centers; normalized OBJ UVs sample u*pageWidth directly.
    return (
        max(0.0, min(1.0, (64 + 64 * (x - y) - values[4]) / size[0])),
        max(0.0, min(1.0, (224 + 32 * (x + y) - K * z - values[5]) / size[1])),
    )


def add_stone(mesh, center, radii, height, finish, cap, values, size, phase):
    height *= 0.76
    cu, cv = center
    ru, rv = radii
    sides = 9
    angles = [math.tau * i / sides + phase for i in range(sides)]
    variation = [
        1 + 0.08 * math.sin(3 * a + phase) + 0.045 * math.cos(5 * a - phase)
        for a in angles
    ]
    rings = []
    for scale, z in (
        (0.78, 0.0),
        (1.0, 0.03),
        (0.95, height * 0.52),
        (0.80, height * 0.82),
        (0.62, height),
    ):
        rings.append(
            [
                point(
                    cu + ru * scale * variation[i] * math.cos(a),
                    cv + rv * scale * variation[i] * math.sin(a),
                    z,
                )
                for i, a in enumerate(angles)
            ]
        )
    base_center = point(cu, cv, 0.0)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            (base_center, rings[0][j], rings[0][i]),
            cap,
            ((0.5, 0.5), (j / sides, 0.0), (i / sides, 0.0)),
        )
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            quad = (lower[i], lower[j], upper[j], upper[i])
            mesh.face(quad, finish, [source_uv(p, values, size) for p in quad])
    top_center = point(cu, cv, height)
    for i in range(sides):
        j = (i + 1) % sides
        tri = (rings[-1][i], rings[-1][j], top_center)
        mesh.face(tri, finish, [source_uv(p, values, size) for p in tri])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != VALUES or props != PROPS:
        raise ValueError("Rock source identity or properties changed")
    if source_art is None or source_art.get(NAME, (None,))[0] != values:
        raise ValueError("Exact audited rock artwork is required")
    finish = PREFIX + "source_sampled_opaque_stone"
    cap = PREFIX + "sampled_floor_cap"
    if finish not in images:
        src = source_art[NAME][1].convert("RGBA")
        pixels = [p[:3] for p in src.getdata() if p[3] > 160]
        stone = tuple(round(median(p[i] for p in pixels)) for i in range(3))
        texture = Image.new("RGBA", src.size, stone + (255,))
        texture.alpha_composite(src)
        texture.putalpha(Image.new("L", texture.size, 255))
        images[finish] = texture
        images[cap] = Image.new(
            "RGBA", (8, 8), tuple(round(c * 0.62) for c in stone) + (255,)
        )

    mesh = Mesh()
    # Positions are recovered from the restored canvas; the tan centerpiece rises above its neighbors.
    stones = [
        (-0.56, -0.594, 0.14, 0.10, 0.21),
        (-0.19, -0.344, 0.18, 0.13, 0.28),
        (-0.55, 0.066, 0.15, 0.115, 0.30),
        (0.05, 0.156, 0.23, 0.14, 0.33),
        (0.33, -0.124, 0.14, 0.10, 0.24),
        (0.11, 0.406, 0.105, 0.075, 0.15),
        (0.42, 0.436, 0.085, 0.07, 0.13),
    ]
    for i, (u, v, ru, rv, height) in enumerate(stones):
        add_stone(
            mesh,
            (u, v),
            (ru, rv),
            height * 0.70,
            finish,
            cap,
            values,
            image.size,
            i * 0.53,
        )
    return (
        mesh,
        "seven individually closed faceted stones in a staggered pile, each with a finite planar Z=0 cap and source-sampled opaque finish",
    )
