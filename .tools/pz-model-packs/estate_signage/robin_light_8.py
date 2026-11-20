"""Source-measured wall-mounted branch lights for Org-Dec Light03."""

from __future__ import annotations

import math

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {f"robin_light_{i}" for i in (8, 9, 10, 11)}
PREFIX = "estate_robin_light_8_"
K = 78.383666
WALL = -0.5

BULBS = {
    "robin_light_8": (
        (65.7, 30.9),
        (82.8, 50.9),
        (83.9, 30.6),
        (94.8, 59.8),
        (112.9, 53.6),
        (119.8, 72.8),
    ),
    "robin_light_9": ((71.9, 32.6), (83.9, 46.7), (98.8, 55.8), (117.9, 40.6)),
    "robin_light_10": ((8.1, 40.6), (27.2, 55.8), (42.1, 46.7), (54.1, 32.6)),
    "robin_light_11": (
        (6.2, 72.8),
        (13.1, 53.6),
        (31.2, 59.8),
        (42.1, 30.6),
        (43.2, 50.9),
        (60.3, 30.9),
    ),
}

BRANCH = {
    "robin_light_8": (
        (60, 16),
        (60, 19),
        (64, 25),
        (72, 35),
        (80, 41),
        (88, 46),
        (96, 52),
        (104, 58),
        (112, 62),
        (120, 66),
        (127, 70),
    ),
    "robin_light_9": (
        (64, 39),
        (68, 41),
        (72, 42),
        (76, 43),
        (88, 47),
        (96, 48),
        (104, 48),
        (112, 49),
        (120, 49),
        (127, 50),
    ),
    "robin_light_10": (
        (0, 50),
        (8, 49),
        (16, 49),
        (24, 48),
        (32, 48),
        (36, 46),
        (44, 44),
        (52, 42),
        (60, 38),
        (63, 37),
    ),
    "robin_light_11": (
        (0, 68),
        (8, 63),
        (16, 60),
        (24, 54),
        (32, 48),
        (40, 42),
        (48, 36),
        (56, 25),
        (63, 20),
    ),
}


def _canvas(values, image):
    canvas = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return canvas


def _median(pixels, fallback):
    if not pixels:
        return fallback
    return tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))


def _surface_materials(name, images, values, image):
    keys = {key: PREFIX + name + "_" + key for key in ("branch", "bulb", "bulb_center")}
    missing = [key for key, value in keys.items() if value not in images]
    if not missing:
        return keys

    canvas = _canvas(values, image)
    pixels = list(canvas.getdata())
    brown = [
        p[:3]
        for p in pixels
        if p[3] > 160 and 12 < p[0] < 100 and p[0] > p[1] * 1.18 and p[1] > p[2] * 1.12
    ]
    pale = [p[:3] for p in pixels if p[3] > 160 and min(p[:3]) > 90]
    center_pixels = []
    for cx, cy in BULBS[name]:
        for y in range(max(0, int(cy - 1.5)), min(canvas.height, int(cy + 2.5))):
            for x in range(max(0, int(cx - 1.5)), min(canvas.width, int(cx + 2.5))):
                r, g, b, a = canvas.getpixel((x, y))
                if a > 160 and max(r, g, b) < 100:
                    center_pixels.append((r, g, b))
    colors = {
        "branch": _median(brown, (55, 34, 22)),
        "bulb": _median(pale, (174, 174, 174)),
        "bulb_center": _median(center_pixels, (70, 70, 70)),
    }
    for key in missing:
        images[keys[key]] = Image.new("RGBA", (8, 8), colors[key] + (255,))
    return keys


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(v):
    length = math.sqrt(sum(q * q for q in v))
    if length < 1e-10:
        raise ValueError("zero-length source branch tangent")
    return tuple(q / length for q in v)


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def _oriented_face(mesh, points, material, outward):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    if _dot(_cross(a, b), outward) < 0:
        points = list(reversed(points))
    mesh.face(points, material)


def _tube(mesh, points, radius, material, wall_normal, sides=8):
    tangents = []
    for i, point in enumerate(points):
        if i == 0:
            tangent = tuple(points[1][j] - point[j] for j in range(3))
        elif i == len(points) - 1:
            tangent = tuple(point[j] - points[i - 1][j] for j in range(3))
        else:
            before = _unit(tuple(point[j] - points[i - 1][j] for j in range(3)))
            after = _unit(tuple(points[i + 1][j] - point[j] for j in range(3)))
            tangent = tuple(before[j] + after[j] for j in range(3))
        tangents.append(_unit(tangent))

    rings = []
    for point, tangent in zip(points, tangents):
        u = _unit(_cross(tangent, wall_normal))
        v = _unit(_cross(tangent, u))
        rings.append(
            [
                tuple(
                    point[k]
                    + radius
                    * (
                        u[k] * math.cos(i * math.tau / sides)
                        + v[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )

    _oriented_face(
        mesh, list(reversed(rings[0])), material, tuple(-q for q in tangents[0])
    )
    _oriented_face(mesh, rings[-1], material, tangents[-1])
    for segment_index, (start, end) in enumerate(zip(rings, rings[1:])):
        axis = tuple(
            (points[segment_index][k] + points[segment_index + 1][k]) / 2
            for k in range(3)
        )
        for i in range(sides):
            j = (i + 1) % sides
            face = [start[i], start[j], end[j], end[i]]
            center = tuple(sum(p[k] for p in face) / 4 for k in range(3))
            outward = tuple(center[k] - axis[k] for k in range(3))
            _oriented_face(mesh, face, material, outward)


def _world(u, v, facing, depth):
    u += 0.5
    v += 0.5
    if facing == "S":
        y = WALL + depth
        x = (u - 64) / 64 + y
    else:
        x = WALL + depth
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _lamp(name, facing, mats):
    outward = (0.0, 1.0, 0.0) if facing == "S" else (1.0, 0.0, 0.0)
    branch_normal = outward
    branch_points = [_world(u, v, facing, 0.009) for u, v in BRANCH[name]]
    bulb_points = [_world(u, v, facing, 0.06) for u, v in BULBS[name]]
    mesh = Mesh()

    _tube(mesh, branch_points, 0.009, mats["branch"], branch_normal, sides=8)
    for center in bulb_points:
        nearest = min(
            branch_points, key=lambda p: sum((p[k] - center[k]) ** 2 for k in (0, 2))
        )
        _tube(mesh, [nearest, center], 0.007, mats["branch"], branch_normal, sides=6)
        if facing == "S":
            mesh.ellipsoid(
                *center, 0.070, 0.060, 0.057, mats["bulb"], sides=12, rings=6
            )
            cap_center = (center[0], center[1] + 0.055, center[2])
            mesh.ellipsoid(
                *cap_center, 0.018, 0.006, 0.018, mats["bulb_center"], sides=10, rings=4
            )
        else:
            mesh.ellipsoid(
                *center, 0.060, 0.070, 0.057, mats["bulb"], sides=12, rings=6
            )
            cap_center = (center[0] + 0.055, center[1], center[2])
            mesh.ellipsoid(
                *cap_center, 0.006, 0.018, 0.018, mats["bulb_center"], sides=10, rings=4
            )
    mesh.smooth({mats["branch"], mats["bulb"]})
    for x, y, z in (
        branch_points[0],
        branch_points[len(branch_points) // 2],
        branch_points[-1],
    ):
        if facing == "S":
            mesh.box(
                x - 0.011,
                x + 0.011,
                WALL,
                WALL + 0.016,
                z - 0.009,
                z + 0.009,
                mats["branch"],
            )
        else:
            mesh.box(
                WALL,
                WALL + 0.016,
                y - 0.011,
                y + 0.011,
                z - 0.009,
                z + 0.009,
                mats["branch"],
            )

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Exact lamp source art is required")
    facing = "S" if name in ("robin_light_8", "robin_light_9") else "E"
    attachment = "attachedN" if facing == "S" else "attachedW"
    if (
        props.get("Facing") != facing
        or props.get("MoveType") != "WallObject"
        or attachment not in props
    ):
        raise ValueError(f"Placement metadata changed for {name}")
    if (int(values[6]), int(values[7])) != (128, 256):
        raise ValueError(f"Unexpected source canvas size for {name}: {values[6:8]}")
    mats = _surface_materials(name, images, values, image)
    mesh = _lamp(name, facing, mats)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds the 5000 triangle limit")
    return (
        mesh,
        "Org-Dec Light03 wall-mounted branch light with source-counted round bulbs and supported brown branch wiring",
    )
