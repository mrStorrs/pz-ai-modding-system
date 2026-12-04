"""The two modular striped shop canopy sections placed around Estate 39."""

from math import atan2, cos, pi, sin

from PIL import Image

from estate_furnishings.furniture01_48 import opaque_nearest_fill
from model_geometry import Mesh


# Canonical straight and quarter-circle sections both meet their neighbors at half tiles.
FACINGS = {
    56: (56, 0), 57: (56, 90), 61: (56, 270), 62: (56, 180),
    58: (58, 0), 59: (58, 90), 60: (58, 270), 63: (58, 180),
}
BRACKET_OFFSETS = {59: (-3, -0.375, 0.00625), 61: (-2.5, -1.875, -0.0125),
                   62: (2, -1.5, -0.00625), 63: (1.2, -1.95, 0.025)}
METAL = "estate_awning_bracket"


def make(index, art, images, source_uv):
    source_index, rotation = FACINGS[index]
    key = f"robin_decoration01_{source_index}"
    values, sprite = art[key]
    images[key] = opaque_nearest_fill(sprite)
    hem = key + "_piping"
    bright = sorted((p for p in sprite.getdata() if p[3] >= 240), key=lambda p: sum(p[:3]))
    images[hem] = Image.new("RGBA", (2, 2), bright[-12])
    images[METAL] = Image.new("RGBA", (2, 2), (54, 51, 50, 255))
    corner = source_index == 58
    mesh = Mesh()

    def point(t, radius, z):
        if corner:
            angle = t * pi / 2
            return -0.5 + radius * cos(angle), -0.5 + radius * sin(angle), z
        return -0.5 + radius, t - 0.5, z

    def profile(t):
        low = 2.017 - 0.21 - 0.052 * abs(sin((8 if corner else 4) * pi * t))
        return [point(t, radius, z) for radius, z in (
            (0.004, 2.40), (0.35, 2.251), (0.68, 2.099), (0.975, 2.017),
            (0.975, low + 0.021), (0.975, low), (0.965, low),
            (0.965, low + 0.021), (0.965, 2.008), (0.68, 2.089),
            (0.35, 2.241), (0.004, 2.390),
        )]

    def fabric(points, offset=0):
        uv = [source_uv((x, y, z + offset), values, sprite.size) for x, y, z in points]
        mesh.face(points, key, uv)

    count = 32 if corner else 24
    rings = [profile(i / count) for i in range(count + 1)]
    for left, right in zip(rings, rings[1:]):
        for i in range(len(left)):
            j = (i + 1) % len(left)
            face = [left[i], left[j], right[j], right[i]]
            if i == 4 and index not in (61, 62, 63):
                mesh.face(face, hem)
            else:
                # The reverse art shows dark fabric on the inner edge of the hanging skirt.
                fabric(face, 0.075 if i in (4, 5, 6, 7) else 0)
    for ring, reverse in ((rings[0], True), (rings[-1], False)):
        for indices in ((0, 1, 10, 11), (1, 2, 9, 10), (2, 3, 8, 9),
                        (3, 4, 7, 8), (4, 5, 6, 7)):
            face = [ring[i] for i in indices]
            fabric(face[::-1] if reverse else face)

    if corner:
        foot = (-0.49, -0.49, 1.956)
        mesh.segment(foot, (-0.49, -0.49, 2.39), 0.012, METAL, 4)
        for t in (0, 1):
            mesh.segment(foot, point(t, 0.965, 2.008), 0.012, METAL, 4)
    else:
        for y in (-0.477, 0.477):
            foot = (-0.477, y, 1.956)
            mesh.segment(foot, (-0.477, y, 2.391), 0.012, METAL, 4)
            mesh.segment(foot, (0.46, y, 2.008), 0.012, METAL, 4)

    oriented = mesh.transformed(rotation)
    if index not in BRACKET_OFFSETS:
        return oriented
    fitted = Mesh()
    for points, material, uv in oriented.faces:
        vertices = []
        for x, y, z in points:
            if material == METAL:
                dx, dy, foot_rise = BRACKET_OFFSETS[index]
                if index == 61:
                    far = min(1, max(0, (0.477 - x) / 0.954))
                    dx += 5 * far - 1
                    dy += 1.5 * far
                x += dx / 128
                y -= dx / 128
                z += foot_rise * min(1, max(0, (2.391-z) / 0.435)) - dy / 78.383666
            elif index == 63:
                # Its outer corner has a shallow dark valance under the striped canopy.
                angle = atan2(0.5 - y, 0.5 - x)
                interior = abs(sin(2 * angle))
                lift = (0.18 - 0.12 * interior) * min(1, 8 * interior)
                z += lift * min(1, max(0, (2.017 - z) / 0.20))
            vertices.append((x, y, z))
        fitted.face(vertices, material, uv)
    return fitted
