"""Closed crumpled cloth and filled rubbish bags for three source props."""

import math
from statistics import median

from PIL import Image

from model_geometry import Mesh

FORMS = {
    "shisan_resident_21": (
        (-0.08, 0.02, 0.52, 0.41, 0.30, -0.55, 1.2),
        (0.17, 0.06, 0.27, 0.28, 0.19, 0.41, 1.8),
        (-0.29, -0.12, 0.32, 0.20, 0.09, -0.29, 3.0),
    ),
    "shisan_rpd7_86": (
        (-0.14, 0.05, 0.34, 0.27, 0.27, 0.30, 0.4),
        (0.18, -0.06, 0.25, 0.23, 0.39, -0.48, 1.8),
    ),
    "shisan_rpd7_87": (
        (-0.19, 0.03, 0.31, 0.24, 0.43, 0.04, 2.0),
        (0.17, -0.04, 0.34, 0.25, 0.33, -0.23, 0.8),
        (0.06, -0.18, 0.20, 0.18, 0.17, 0.10, 3.5),
    ),
}


def _loft(mesh, shape, material, cloth):
    cx, cy, rx, ry, height, yaw, phase = shape
    profile = (
        (0, 0.59),
        (0.10, 0.87),
        (0.29, 1),
        (0.52, 0.96),
        (0.72, 0.80),
        (0.89, 0.48),
        (0.97, 0.20),
        (1, 0.085),
    )
    count = 24
    rows = []
    for z, radius in profile:
        row = []
        for i in range(count):
            a = i * math.tau / count
            ripple = (
                1
                + 0.11 * math.cos(a * 5 + z * 2 + phase)
                + 0.07 * math.sin(a * 9 - z * 3)
            )
            x = rx * radius * ripple * math.cos(a) + rx * z * 0.22
            y = ry * radius * ripple * math.sin(a) - ry * z * 0.19
            wrinkled = z * (1 + (0.08 if cloth else 0.04) * math.sin(5 * a + phase))
            row.append(
                (
                    cx + math.cos(yaw) * x - math.sin(yaw) * y,
                    cy + math.sin(yaw) * x + math.cos(yaw) * y,
                    height * wrinkled,
                )
            )
        rows.append(row)

    _cap(mesh, rows[0][::-1], material)
    for level, (lower, upper) in enumerate(zip(rows, rows[1:])):
        v0 = level / (len(rows) - 1)
        v1 = (level + 1) / (len(rows) - 1)
        for i in range(count):
            j = (i + 1) % count
            u0, u1 = i / count, (i + 1) / count
            mesh.face(
                [lower[i], lower[j], upper[j], upper[i]],
                material,
                [(u0, v0), (u1, v0), (u1, v1), (u0, v1)],
            )
    _cap(mesh, rows[-1], material)
    if not cloth:
        x, y, z = (sum(p[i] for p in rows[-1]) / count for i in range(3))
        mesh.ellipsoid(
            x + 0.012, y, z + 0.007, 0.044, 0.028, 0.028, material, sides=12, rings=6
        )


def _cap(mesh, ring, material):
    center = tuple(sum(p[i] for p in ring) / len(ring) for i in range(3))
    for index, point in enumerate(ring):
        mesh.face([center, point, ring[(index + 1) % len(ring)]], material)


def _screen(point):
    x, y, z = point
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)


def _fit(mesh, source, values):
    x0, y0, x1, y1 = (
        source.getchannel("A").point(lambda a: 255 if a > 217 else 0).getbbox()
    )
    points = [p for ps, _, _ in mesh.faces for p in ps]
    screen = [_screen(p) for p in points]
    scale = (x1 - x0) / (max(x for x, _ in screen) - min(x for x, _ in screen))
    scaled = [(x * scale, y * scale, z * scale) for x, y, z in points]
    screen = [_screen(p) for p in scaled]
    center_x = (min(x for x, _ in screen) + max(x for x, _ in screen)) / 2
    center_y = (min(y for _, y in screen) + max(y for _, y in screen)) / 2
    shift_x = (values[4] + (x0 + x1) / 2 - center_x) / 64
    shift_y = (values[5] + (y0 + y1) / 2 - center_y) / 32
    return mesh.transformed(
        dx=(shift_x + shift_y) / 2, dy=(shift_y - shift_x) / 2, scale=scale
    )


def _finishes(image, key, images):
    palette = [p[:3] for p in image.getdata() if p[3] > 217]
    background = tuple(round(median(channel)) for channel in zip(*palette)) + (255,)
    mapped = Image.new("RGBA", image.size, background)
    mapped.alpha_composite(image)
    images[key + "_front"] = mapped
    width, height = image.size
    crop = mapped.crop((width // 4, height // 3, width * 3 // 4, height * 4 // 5))
    images[key + "_folds"] = crop.resize((32, 24), Image.Resampling.BICUBIC)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in FORMS:
        return None
    cloth = name == "shisan_resident_21"
    key = name + "_crumpled"
    _finishes(image, key, images)
    mesh = Mesh()
    for lobe in FORMS[name]:
        _loft(mesh, lobe, key + "_folds", cloth)
    mesh = _fit(mesh, image, values)
    for index, (points, material, uv) in enumerate(mesh.faces):
        a, b, c = points[:3]
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        facing = u[1] * v[2] - u[2] * v[1] + u[2] * v[0] - u[0] * v[2]
        facing += 0.76 * (u[0] * v[1] - u[1] * v[0])
        if facing > 0:
            sample = [
                ((x - values[4]) / image.width, (y - values[5]) / image.height)
                for x, y in map(_screen, points)
            ]
            if all(0 <= x <= 1 and 0 <= y <= 1 for x, y in sample):
                mesh.faces[index] = (points, key + "_front", sample)
    mesh.smooth({key + "_folds", key + "_front"})
    if cloth:
        return (
            mesh,
            "Grounded folded shroud with overlapping cloth lobes and weathered finish",
        )
    return (
        mesh,
        "Grounded pile of irregular tied rubbish bags with rounded folds on both sides",
    )
