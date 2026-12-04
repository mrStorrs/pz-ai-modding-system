"""Source-measured wall-mounted branch lights for Org-Dec Light03."""

from __future__ import annotations

import math

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {f"robin_light_{i}" for i in (0, 1, 2, 3, 8, 9, 10, 11)}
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


def _surface_materials(name, shape, images, values, image):
    keys = {key: PREFIX + name + "_" + key for key in ("branch", "socket")}
    pixels = list(image.getdata())
    brown = [
        p[:3]
        for p in pixels
        if p[3] > 160 and 12 < p[0] < 100 and p[0] > p[1] * 1.18 and p[1] > p[2] * 1.12
    ]
    canvas = _canvas(values, image)
    sockets = [
        canvas.getpixel((round(x), round(y)))[:3]
        for x, y in filter(None, SOCKETS[shape])
    ]
    images[keys["branch"]] = Image.new(
        "RGBA", (8, 8), (*_median(brown, (55, 34, 22)), 255)
    )
    images[keys["socket"]] = Image.new(
        "RGBA", (8, 8), (*_median(sockets, (14, 12, 12)), 255)
    )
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


SOCKETS = {
    "robin_light_8": ((71, 31), (86, 46), (80, 37), (99, 55), (108, 58), (123, 68)),
    "robin_light_9": ((68.5, 38.3), None, (102.3, 50.6), (113.2, 46.6)),
    "robin_light_10": ((12.8, 46.6), (23.7, 50.6), None, (57.5, 38.3)),
    "robin_light_11": (
        (3.2, 68),
        (18.1, 58),
        (27, 55),
        (45.6, 36.8),
        (39.7, 45.8),
        (55, 31),
    ),
}


def _globe(mesh, center, pixel, canvas, images, key, colored):
    cx, cy = pixel
    x0, y0 = round(cx) - 5, round(cy) - 5
    tint = canvas.getpixel((round(cx), round(cy)))[:3]
    texels = [
        (x, y)
        for x in range(x0, x0 + 11)
        for y in range(y0, y0 + 11)
        if canvas.getpixel((x, y))[3] > 128
        and (
            math.dist(canvas.getpixel((x, y))[:3], tint) < 100
            and min(canvas.getpixel((x, y))[:3]) >= 35
            if colored
            else min(canvas.getpixel((x, y))[:3]) >= 90
        )
    ]
    patch = Image.new("RGBA", (11, 11))
    for u in range(11):
        for v in range(11):
            pt = min(texels, key=lambda pt: math.dist(pt, (u + x0, v + y0)))
            patch.putpixel((u, v), (*canvas.getpixel(pt)[:3], 255))
    images[key] = patch
    start = len(mesh.faces)
    mesh.ellipsoid(*center, 0.052, 0.052, 0.052, key, sides=12, rings=6)
    for idx in range(start, len(mesh.faces)):
        face, mat, _ = mesh.faces[idx]
        uv = []
        for x, y, z in face:
            dx, dy, dz = x - center[0], y - center[1], z - center[2]
            uv.append(
                (
                    (cx - x0 + 64 * (dx - dy)) / 10,
                    (cy - y0 + 32 * (dx + dy) - K * dz) / 10,
                )
            )
        mesh.faces[idx] = face, mat, uv


def _lamp(name, shape, facing, mats, canvas, images):
    branch_normal = (0, 1, 0) if facing == "S" else (1, 0, 0)
    axis = int(facing == "E")
    ends = {
        "robin_light_8": ((-0.5, 2.220), (0.5, 1.960)),
        "robin_light_9": ((-0.5, 1.960), (0.5, 2.220)),
        "robin_light_10": ((0.5, 2.208), (-0.5, 1.985)),
        "robin_light_11": ((0.5, 1.985), (-0.5, 2.208)),
    }
    first, last = ends[shape]

    def joint(t, z):
        return (t, -0.491, z) if axis == 0 else (-0.491, t, z)

    branch_points = [joint(*first)]
    branch_points.extend(
        p
        for u, v in BRANCH[shape][1:-1]
        if -0.49 < (p := _world(u, v, facing, 0.009))[axis] < 0.49
    )
    branch_points.append(joint(*last))
    mesh = Mesh()
    _tube(mesh, branch_points, 0.009, mats["branch"], branch_normal, sides=8)
    for index, (pixel, socket) in enumerate(zip(BULBS[shape], SOCKETS[shape])):
        center = _world(*pixel, facing, 0.057)
        stem = _world(*(socket or pixel), facing, 0.015)
        candidates = []
        for a, b in zip(branch_points, branch_points[1:]):
            d = tuple(bi - ai for ai, bi in zip(a, b))
            t = max(
                0,
                min(1, _dot(tuple(si - ai for si, ai in zip(stem, a)), d) / _dot(d, d)),
            )
            candidates.append(tuple(ai + t * di for ai, di in zip(a, d)))
        anchor = min(candidates, key=lambda p: math.dist(p, stem))
        if math.dist(anchor, stem) > 0.006:
            mesh.segment(anchor, stem, 0.008, mats["branch"], 6)
        mesh.segment(stem, center, 0.022 if socket else 0.009, mats["socket"], 8)
        _globe(
            mesh,
            center,
            pixel,
            canvas,
            images,
            PREFIX + name + f"_glass_{index}",
            name != shape,
        )
    mesh.smooth({mats["branch"]})
    for x, y, z in (
        branch_points[0],
        branch_points[len(branch_points) // 2],
        branch_points[-1],
    ):
        tangent = x if facing == "S" else y
        low = max(-0.4999, tangent - 0.011)
        high = min(0.4999, tangent + 0.011)
        if facing == "S":
            bounds = (low, high, WALL, WALL + 0.016)
        else:
            bounds = (WALL, WALL + 0.016, low, high)
        mesh.box(*bounds, z - 0.009, z + 0.009, mats["branch"])

    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Exact lamp source art is required")
    index = int(name.rsplit("_", 1)[1])
    colored = index < 4
    shape = f"robin_light_{index + 8}" if colored else name
    facing = "S" if shape in ("robin_light_8", "robin_light_9") else "E"
    group = "Org-Dec Light01" if colored else "Org-Dec Light03"
    if props.get("GroupName") != group or props.get("CustomName") != "Wall Lamp":
        raise ValueError(f"Unexpected globe string identity: {name}")
    if colored and (
        props.get("LightRadius") != "3"
        or any(
            key not in props
            for key in (
                "IsHigh",
                "IsMoveAble",
                "lightswitch",
                "lightR",
                "lightG",
                "lightB",
            )
        )
        or any(f"robin_light_{i}" not in source_art for i in range(4))
    ):
        raise ValueError(
            f"Incomplete original colored lamp properties or artwork: {name}"
        )
    attachment = "attachedN" if facing == "S" else "attachedW"
    if (
        props.get("Facing") != facing
        or props.get("MoveType") != "WallObject"
        or attachment not in props
    ):
        raise ValueError(f"Placement metadata changed for {name}")
    if (int(values[6]), int(values[7])) != (128, 256):
        raise ValueError(f"Unexpected source canvas size for {name}: {values[6:8]}")
    mats = _surface_materials(name, shape, images, values, image)
    mesh = _lamp(name, shape, facing, mats, _canvas(values, image), images)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds the 5000 triangle limit")
    return (
        mesh,
        f"{group} wall-mounted globe lights with source-sampled glass, dark sockets and continuous brown cable",
    )
