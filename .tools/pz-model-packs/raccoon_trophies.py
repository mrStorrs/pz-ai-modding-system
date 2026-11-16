"""Reference silhouettes rebuilt as rounded heads, curved antlers and carved shields."""

import math
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from authored_models import project_front


def curve(points, steps=3, closed=False):
    result = []
    count = len(points) if closed else len(points) - 1
    for i in range(count):
        p0 = points[(i - 1) % len(points)] if closed or i else points[0]
        p1 = points[i]
        p2 = points[(i + 1) % len(points)]
        p3 = (
            points[(i + 2) % len(points)]
            if closed or i + 2 < len(points)
            else points[-1]
        )
        for j in range(steps):
            t = j / steps
            result.append(
                tuple(
                    0.5
                    * (
                        2 * b
                        + (-a + c) * t
                        + (2 * a - 5 * b + 4 * c - d) * t * t
                        + (-a + 3 * b - 3 * c + d) * t * t * t
                    )
                    for a, b, c, d in zip(p0, p1, p2, p3)
                )
            )
    if not closed:
        result.append(points[-1])
    return result


def shield(mesh, images, pixels):
    wood = material(images, "raccoon_trophy_shield", (100, 50, 22))
    bevel = material(images, "raccoon_trophy_carved_rim", (142, 85, 39))
    points = curve(pixels, 3, True)
    front = [source_point(px, py, -0.435) for px, py in points]
    area = sum(a[0] * b[2] - b[0] * a[2] for a, b in zip(front, front[1:] + front[:1]))
    if area < 0:
        front.reverse()
    back = [(x, -0.49, z) for x, y, z in front]
    center = sum(x for x, y, z in front) / len(front)
    middle = sum(z for x, y, z in front) / len(front)
    inner = [
        (center + (x - center) * 0.88, -0.412, middle + (z - middle) * 0.88)
        for x, y, z in front
    ]
    mid = (center, -0.412, middle)
    for i, a in enumerate(front):
        j = (i + 1) % len(front)
        b = front[j]
        mesh.face([mid, inner[j], inner[i]], wood)
        mesh.face([a, inner[i], inner[j], b], bevel)
        mesh.face([back[i], a, b, back[j]], wood)
    for i in range(len(back)):
        j = (i + 1) % len(back)
        mesh.face([(center, -0.49, middle), back[i], back[j]], wood)


def horn(mesh, points, radii, color, sides=8):
    if len(points) > 2:
        points = curve(points, 2)
        radii = [
            radii[i // 2] * (1 - i % 2 / 2)
            + radii[min(len(radii) - 1, i // 2 + 1)] * (i % 2 / 2)
            for i in range(len(points))
        ]
    for a, b, r0, r1 in zip(points, points[1:], radii, radii[1:]):
        part = Mesh()
        length = math.dist(a, b)
        part.frustum(0, 0, 0, r0, r1, length, color, sides)
        axis = tuple((b[j] - a[j]) / length for j in range(3))
        ref = (0, 0, 1) if abs(axis[2]) < 0.9 else (0, 1, 0)
        u = (
            ref[1] * axis[2] - ref[2] * axis[1],
            ref[2] * axis[0] - ref[0] * axis[2],
            ref[0] * axis[1] - ref[1] * axis[0],
        )
        size = math.sqrt(sum(v * v for v in u))
        u = tuple(v / size for v in u)
        v = (
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        )
        for ps, mat, uv in part.faces:
            mesh.face(
                [
                    tuple(a[j] + x * u[j] + y * v[j] + z * axis[j] for j in range(3))
                    for x, y, z in ps
                ],
                mat,
                uv,
            )


def head(v, im, polygon, images, key):
    polygon = curve(polygon, 3, True)
    center = (
        sum(x for x, y in polygon) / len(polygon),
        sum(y for x, y in polygon) / len(polygon),
    )

    def point(px, py, depth):
        y = -0.43 + (max(0, (90 - px) / 64) * 0.9 if "42" in key else 0)
        x = (px - 64) / 64 + y
        z = (224 + 32 * (x + y) - py) / 78.383666
        return (x + depth, y + depth, z + depth * 0.8164966)

    rings = []
    for radius in (1, 0.8, 0.55, 0.28):
        depth = 0.025 + 0.14 * math.sqrt(1 - radius * radius)
        pixels = [
            (center[0] + (x - center[0]) * radius, center[1] + (y - center[1]) * radius)
            for x, y in polygon
        ]
        rings.append((pixels, [point(x, y, depth) for x, y in pixels]))
    color = material(
        images, key + "_back", (170, 158, 120) if "38" in key else (104, 80, 53)
    )
    texture = Image.new(
        "RGBA", im.size, (175, 163, 132, 255) if "38" in key else (108, 81, 51, 255)
    )
    texture.alpha_composite(im)
    images[key] = texture
    mesh = Mesh()
    for (pixels, a), (other, b) in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            ps = [a[i], a[j], b[j], b[i]]
            pp = [pixels[i], pixels[j], other[j], other[i]]
            for aa, bb, cc in ((0, 1, 2), (0, 2, 3)):
                mesh.face(
                    [ps[aa], ps[bb], ps[cc]],
                    key,
                    [
                        ((pp[q][0] - v[4]) / im.width, (pp[q][1] - v[5]) / im.height)
                        for q in (aa, bb, cc)
                    ],
                )
    pixels, a = rings[-1]
    middle = point(*center, 0.165)
    for i in range(len(a)):
        j = (i + 1) % len(a)
        pp = [pixels[i], pixels[j], center]
        mesh.face(
            [a[i], a[j], middle],
            key,
            [((x - v[4]) / im.width, (y - v[5]) / im.height) for x, y in pp],
        )
    pixels, front = rings[0]
    back = [point(x, y, -0.01) for x, y in pixels]
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face([front[i], back[i], back[j], front[j]], color)
        mesh.face([point(*center, -0.01), back[j], back[i]], color)
    return mesh


def source_point(px, py, y):
    x = (px - 64) / 64 + y
    return x, y, (224 + 32 * (x + y) - py) / 78.383666


def antlers(images, values, image):
    mesh = Mesh()
    ivory = material(images, "raccoon_deer_antler", (181, 167, 132))
    paths = [
        (
            [
                (70, 80),
                (61, 73),
                (56, 66),
                (51, 56),
                (49, 46),
                (48, 36),
                (49, 25),
                (51, 16),
                (57, 13),
                (64, 7),
            ],
            [0.043, 0.043, 0.040, 0.037, 0.034, 0.030, 0.026, 0.022, 0.016, 0],
        ),
        ([(51, 16), (47, 18), (44, 13), (44, 11)], [0.023, 0.021, 0.014, 0]),
        ([(51, 16), (54, 8), (58, 8)], [0.022, 0.016, 0]),
        ([(48, 36), (45, 35), (46, 32)], [0.023, 0.017, 0]),
        ([(51, 56), (46, 54), (48, 50)], [0.025, 0.020, 0]),
        (
            [(56, 66), (52, 69), (47, 69), (42, 66), (40, 60)],
            [0.030, 0.027, 0.024, 0.017, 0],
        ),
        ([(61, 73), (59, 65), (57, 59)], [0.028, 0.023, 0]),
        (
            [
                (75, 77),
                (80, 72),
                (87, 67),
                (91, 59),
                (93, 48),
                (97, 41),
                (103, 35),
                (111, 37),
                (115, 34),
                (117, 31),
            ],
            [0.045, 0.044, 0.041, 0.036, 0.031, 0.027, 0.022, 0.018, 0.012, 0],
        ),
        ([(91, 59), (83, 56), (77, 49), (75, 45)], [0.027, 0.025, 0.016, 0]),
        (
            [(93, 48), (87, 43), (81, 35), (76, 29), (73, 26)],
            [0.026, 0.024, 0.020, 0.012, 0],
        ),
        ([(103, 35), (96, 31), (91, 26), (86, 20)], [0.024, 0.022, 0.016, 0]),
    ]
    for pixels, radii in paths:
        points = [
            source_point(px, py, -0.18 - max(0, 77 - py) * 0.0017) for px, py in pixels
        ]
        horn(mesh, points, radii, ivory)
    return project_front(mesh, "raccoon_deer_antler_photo", values, image, images)


def cattle_horns(images, values, image):
    mesh = Mesh()
    brown = material(images, "raccoon_cattle_horn", (91, 68, 38))
    paths = [
        (
            [(85, 78), (75, 75), (65, 69), (57, 66), (50, 66), (48, 66)],
            [0.035, 0.032, 0.027, 0.022, 0.014, 0],
        ),
        (
            [(93, 78), (98, 76), (100, 73), (101, 71)],
            [0.028, 0.023, 0.014, 0],
        ),
    ]
    for pixels, radii in paths:
        points = [source_point(px, py, -0.30 + (85 - px) * 0.001) for px, py in pixels]
        horn(mesh, points, radii, brown, 10)
    return project_front(mesh, "raccoon_cattle_horn_photo", values, image, images)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in {
        "shisan_bedroom_38",
        "shisan_bedroom_39",
        "shisan_bedroom_42",
        "shisan_bedroom_43",
    }:
        return None
    if source_art is None:
        raise ValueError("Trophy reconstruction requires matching south reference art")
    cattle = name in ("shisan_bedroom_38", "shisan_bedroom_39")
    key = "shisan_bedroom_38" if cattle else "shisan_bedroom_42"
    values, image = source_art[key]
    mesh = Mesh()
    if cattle:
        shield(
            mesh,
            images,
            [
                (84, 57),
                (93, 62),
                (103, 64),
                (108, 69),
                (108, 98),
                (102, 105),
                (94, 109),
                (87, 103),
                (82, 91),
                (82, 70),
            ],
        )
        polygon = [
            (87, 68),
            (92, 69),
            (96, 75),
            (97, 84),
            (100, 92),
            (98, 99),
            (91, 103),
            (85, 98),
            (81, 89),
            (80, 81),
            (83, 73),
        ]
        mesh.add(cattle_horns(images, values, image))
    else:
        shield(
            mesh,
            images,
            [
                (87, 67),
                (96, 73),
                (106, 78),
                (112, 87),
                (114, 98),
                (111, 107),
                (105, 113),
                (96, 111),
                (87, 106),
                (84, 94),
                (84, 77),
            ],
        )
        polygon = [
            (75, 77),
            (85, 77),
            (94, 81),
            (102, 86),
            (106, 94),
            (105, 104),
            (100, 110),
            (93, 111),
            (83, 107),
            (77, 102),
            (69, 100),
            (61, 99),
            (53, 97),
            (49, 94),
            (52, 90),
            (59, 85),
            (66, 81),
        ]
        mesh.add(antlers(images, values, image))
    mesh.add(head(values, image, polygon, images, key + "_rounded_head"))
    if props.get("Facing") == "E":
        mirrored = Mesh()
        for ps, mat, uv in mesh.faces:
            mirrored.face([(y, x, z) for x, y, z in ps[::-1]], mat, uv[::-1])
        mesh = mirrored
    return (
        mesh,
        "Raccoon reference rounded trophy head, source-shaped horns and carved shield",
    )
