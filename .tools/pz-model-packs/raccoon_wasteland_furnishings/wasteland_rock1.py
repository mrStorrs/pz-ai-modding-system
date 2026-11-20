"""Irregular low-poly rubble mound with a finite floor cap."""

import math
from statistics import median
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAME = "shisan_wasteland_64"
PREFIX = "wasteland_rock1_"
VALUES = (363, 396, 93, 89, 17, 156, 128, 256)
PROPS = {
    "BlocksPlacement": "",
    "CustomName": "Rock1",
    "IsMoveAble": "",
    "PickUpWeight": "10",
    "solidtrans": "",
}
K = 78.383666


def point(u, v, z):
    return ((u + v) * 0.5, (v - u) * 0.5, z)


def source_uv(p, values, size):
    x, y, z = p
    sx = (64 + 64 * (x - y) - values[4]) / size[0]
    sy = (224 + 32 * (x + y) - K * z - values[5]) / size[1]
    return (max(0.0, min(1.0, sx)), max(0.0, min(1.0, sy)))


def add_rock(mesh, cu, cv, ru, rv, height, finish, base, values, size, phase):
    height *= 0.76
    sides = 9
    angles = [math.tau * i / sides + phase for i in range(sides)]
    wobble = [
        1 + 0.09 * math.sin(3 * a + phase) + 0.045 * math.cos(5 * a - phase)
        for a in angles
    ]
    rings = []
    for scale, z in (
        (0.78, 0.0),
        (1.0, 0.035),
        (0.93, height * 0.52),
        (0.70, height * 0.82),
        (0.48, height),
    ):
        ring = []
        for i, a in enumerate(angles):
            u = cu + ru * scale * wobble[i] * math.cos(a)
            v = cv + rv * scale * wobble[i] * math.sin(a)
            ring.append(point(u, v, z))
        rings.append(ring)
    bottom = rings[0]
    cap_center = point(cu, cv, 0.0)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            (cap_center, bottom[j], bottom[i]),
            base,
            ((0.5, 0.5), (j / sides, 0.0), (i / sides, 0.0)),
        )
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            quad = (lower[i], lower[j], upper[j], upper[i])
            mesh.face(quad, finish, [source_uv(p, values, size) for p in quad])
    center = point(cu, cv, height)
    for i in range(sides):
        j = (i + 1) % sides
        tri = (rings[-1][i], rings[-1][j], center)
        mesh.face(tri, finish, [source_uv(p, values, size) for p in tri])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if tuple(values) != VALUES or props != PROPS:
        raise ValueError("Rock source identity or properties changed")
    if source_art is None or source_art.get(NAME, (None,))[0] != values:
        raise ValueError("Exact audited rock artwork is required")
    finish = PREFIX + "source_sampled_opaque_stone"
    base = PREFIX + "finite_cap_stone"
    if finish not in images:
        rgba = source_art[NAME][1].convert("RGBA")
        opaque_pixels = [p[:3] for p in rgba.getdata() if p[3] > 160]
        stone = tuple(round(median(p[i] for p in opaque_pixels)) for i in range(3))
        tex = Image.new("RGBA", rgba.size, stone + (255,))
        tex.alpha_composite(rgba)
        tex.putalpha(Image.new("L", tex.size, 255))
        images[finish] = tex
        images[base] = Image.new(
            "RGBA", (8, 8), tuple(round(c * 0.64) for c in stone) + (255,)
        )

    mesh = Mesh()
    # Separated floor footprints avoid duplicate coplanar caps while keeping the source's clustered stones.
    main = [
        (-0.60, 0.405, 0.15, 0.10, 0.25),
        (-0.36, 0.405, 0.15, 0.10, 0.32),
        (-0.12, 0.405, 0.15, 0.10, 0.42),
        (0.12, 0.405, 0.15, 0.10, 0.35),
        (0.36, 0.405, 0.15, 0.10, 0.30),
        (0.60, 0.405, 0.15, 0.10, 0.26),
    ]
    front = [(-0.23, 0.562, 0.10, 0.07, 0.155), (0.26, 0.562, 0.10, 0.07, 0.17)]
    for i, (u, v, ru, rv, height) in enumerate(main + front):
        add_rock(mesh, u, v, ru, rv, height, finish, base, values, image.size, i * 0.51)
    return (
        mesh,
        "eight closed faceted boulders with non-overlapping finite Z=0 caps and source-sampled opaque stone finish",
    )
