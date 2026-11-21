"""Wrap ceramic finishes around closed lathed vessels."""

import math

from PIL import Image

from model_geometry import Mesh


def glaze(images, material, bands, flutes=0):
    exterior = Image.new("RGBA", (48, 96))
    interior = Image.new("RGBA", (4, 32))
    for y in range(exterior.height):
        height = 1 - y / (exterior.height - 1)
        base = next(color for maximum, color in bands if height <= maximum)
        for x in range(exterior.width):
            angle = x * math.tau / (exterior.width - 1)
            delta = round(2 * math.sin(3 * angle + y * 0.31))
            if flutes:
                delta += round(49 * max(0, math.cos(flutes * angle)) ** 3)
            exterior.putpixel(
                (x, y),
                tuple(max(0, min(255, value + delta)) for value in base) + (255,),
            )
    lip = bands[-1][1]
    for y in range(interior.height):
        color = tuple(round(value * (0.49 + 0.37 * math.exp(-y / 6))) for value in lip)
        for x in range(interior.width):
            interior.putpixel((x, y), (*color, 255))
    images.setdefault(material, exterior)
    images.setdefault(material + "_inside", interior)


def glazed_vessel(cx, cy, profile, material, sides=14):
    mesh = Mesh()
    max_height = max(z for z, _ in profile)
    inner_start = max(index for index, (z, _) in enumerate(profile) if z == max_height)
    rows = [
        [
            (
                cx + radius * math.cos(i * math.tau / sides),
                cy + radius * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, radius in profile
    ]
    wall = material + "_inside"
    for index, (lower, upper) in enumerate(zip(rows, rows[1:])):
        low_v, high_v = (
            max(0, min(1, 1 - ring[0][2] / max_height)) for ring in (lower, upper)
        )
        for i in range(sides):
            j = (i + 1) % sides
            u0, u1 = i / sides, (i + 1) / sides
            mesh.face(
                [lower[i], lower[j], upper[j], upper[i]],
                material if index < inner_start else wall,
                [(u0, low_v), (u1, low_v), (u1, high_v), (u0, high_v)],
            )
    for index, face_material in ((0, material), (-1, wall)):
        floor = rows[index][:: -1 if index == 0 else 1]
        mesh.face(floor, face_material, [(0.5, 1)] * sides)
    mesh.smooth({material, wall})
    return mesh


def wrap_vessel(mesh, cx, cy, project):
    def sample(point):
        x, y, z = point
        depth = min(0, (x - cx) + (y - cy))
        return project((x - depth, y - depth, z))

    mesh.faces = [
        (points, "vessel_finish", [sample(point) for point in points])
        for points, _, _ in mesh.faces
    ]
    return mesh
