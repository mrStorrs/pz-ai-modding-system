"""Source-shaped, two-cell deluxe bath variants for HavenFall."""

import math

from PIL import Image

from mesh_clip import partition
from model_geometry import Mesh


PREFIX = "havenfall_bathroom01_24"
K = 78.383666
SOURCE_HEIGHT_SCALE = 0.74
SEGMENTS = 12
QUARTER_STEPS = 8
ROOT2 = math.sqrt(2.0)

GROUPS = {
    "N": {
        "names": ("HavenFall-bathroom-01_24", "HavenFall-bathroom-01_25"),
        "cells": ((0, 1), (0, 0)),
        "turn": 90,
        "center": (0.06, 0.56),
    },
    "W": {
        "names": ("HavenFall-bathroom-01_26", "HavenFall-bathroom-01_27"),
        "cells": ((0, 0), (1, 0)),
        "turn": 0,
        "center": (0.56, 0.06),
    },
    "S": {
        "names": ("HavenFall-bathroom-01_32", "HavenFall-bathroom-01_33"),
        "cells": ((0, 1), (0, 0)),
        "turn": 270,
        "center": (0.06, 0.56),
    },
    "E": {
        "names": ("HavenFall-bathroom-01_34", "HavenFall-bathroom-01_35"),
        "cells": ((0, 0), (1, 0)),
        "turn": 180,
        "center": (0.56, 0.06),
    },
}
NAME_GROUP = {
    name: facing for facing, group in GROUPS.items() for name in group["names"]
}


def _solid(rgb):
    return Image.new("RGBA", (4, 4), tuple(rgb) + (255,))


def _sample_color(source_art, names, predicate, fallback):
    pixels = []
    for name in names:
        image = source_art[name][1].convert("RGBA")
        pixels.extend(
            pixel[:3]
            for pixel in image.getdata()
            if pixel[3] >= 240 and predicate(pixel[:3])
        )
    if not pixels:
        return fallback
    return tuple(
        sorted(pixel[channel] for pixel in pixels)[len(pixels) // 2]
        for channel in range(3)
    )


def _restore_canvas(values, image):
    width, height = map(int, values[6:8])
    x, y = map(int, values[4:6])
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (x, y))
    return canvas


def _padded(image, background):
    image = image.convert("RGBA")
    opaque = Image.new("RGBA", image.size, tuple(background) + (255,))
    opaque.alpha_composite(image)
    padded = Image.new("RGBA", (opaque.width + 2, opaque.height + 2))
    padded.paste(opaque, (1, 1))
    padded.paste(opaque.crop((0, 0, opaque.width, 1)), (1, 0))
    padded.paste(
        opaque.crop((0, opaque.height - 1, opaque.width, opaque.height)),
        (1, opaque.height + 1),
    )
    padded.paste(opaque.crop((0, 0, 1, opaque.height)), (0, 1))
    padded.paste(
        opaque.crop((opaque.width - 1, 0, opaque.width, opaque.height)),
        (opaque.width + 1, 1),
    )
    for point, sample in (
        ((0, 0), (0, 0)),
        ((opaque.width + 1, 0), (opaque.width - 1, 0)),
        ((0, opaque.height + 1), (0, opaque.height - 1)),
        ((opaque.width + 1, opaque.height + 1), (opaque.width - 1, opaque.height - 1)),
    ):
        padded.putpixel(point, opaque.getpixel(sample))
    return padded


def _source_canvas(facing, source_art):
    group = GROUPS[facing]
    records = []
    for name, (gx, gy) in zip(group["names"], group["cells"]):
        values, image = source_art[name]
        canvas = _restore_canvas(values, image)
        records.append((64 * (gx - gy), 32 * (gx + gy), gx + gy, name, canvas))
    left = min(record[0] for record in records)
    top = min(record[1] for record in records)
    right = max(record[0] + image.width for record in records for image in (record[4],))
    bottom = max(
        record[1] + image.height for record in records for image in (record[4],)
    )
    canvas = Image.new("RGBA", (right - left, bottom - top), (0, 0, 0, 0))
    for x, y, depth, name, image in sorted(
        records, key=lambda record: (record[2], record[3])
    ):
        canvas.alpha_composite(image, (x - left, y - top))
    return canvas, left, top


def _world(point, facing):
    x, y, z = point
    group = GROUPS[facing]
    angle = math.radians(group["turn"])
    cosine, sine = math.cos(angle), math.sin(angle)
    cx, cy = group["center"]
    return (
        cx + x * cosine - y * sine,
        cy + x * sine + y * cosine,
        z * SOURCE_HEIGHT_SCALE,
    )


def _uv(point, canvas_size, offsets):
    x, y, z = point
    left, top = offsets
    sx = 64 + 64 * (x - y) - left
    sy = 224 + 32 * (x + y) - K * z - top
    width, height = canvas_size
    u = (sx + 0.5) / (width + 1)
    v = (sy + 0.5) / (height + 1)
    return min(1.0, max(0.0, u)), min(1.0, max(0.0, v))


def _face(mesh, points, material, uv_function):
    mesh.face(points, material, [uv_function(point) for point in points])


def _rounded_rectangle(length, width, radius, z):
    points = []
    corners = (
        (length / 2 - radius, width / 2 - radius, 0),
        (-length / 2 + radius, width / 2 - radius, 90),
        (-length / 2 + radius, -width / 2 + radius, 180),
        (length / 2 - radius, -width / 2 + radius, 270),
    )
    for cx, cy, degrees in corners:
        for step in range(QUARTER_STEPS):
            angle = math.radians(degrees + step * 90 / QUARTER_STEPS)
            points.append(
                (cx + radius * math.cos(angle), cy + radius * math.sin(angle), z)
            )
    return points


def _connect_rings(mesh, lower, upper, material, uv_function, inward=False):
    if len(lower) != len(upper):
        raise ValueError("Ring vertex counts must agree")
    for index in range(len(lower)):
        next_index = (index + 1) % len(lower)
        if inward:
            points = [lower[index], upper[index], upper[next_index], lower[next_index]]
        else:
            points = [lower[index], lower[next_index], upper[next_index], upper[index]]
        _face(mesh, points, material, uv_function)


def _cap(mesh, ring, material, uv_function, upward):
    center = (
        sum(point[0] for point in ring) / len(ring),
        sum(point[1] for point in ring) / len(ring),
        ring[0][2],
    )
    for index in range(len(ring)):
        next_index = (index + 1) % len(ring)
        points = (
            [center, ring[index], ring[next_index]]
            if upward
            else [center, ring[next_index], ring[index]]
        )
        _face(mesh, points, material, uv_function)


def _triangulate(mesh):
    triangles = Mesh()
    for points, material, uv in mesh.faces:
        for index in range(1, len(points) - 1):
            triangles.face(
                (points[0], points[index], points[index + 1]),
                material,
                (uv[0], uv[index], uv[index + 1]),
            )
    return triangles


def _finish_normals(mesh, materials):
    mesh.smooth(materials)
    for index, (points, _, _) in enumerate(mesh.faces):
        a, b, c = points
        ab = tuple(b[axis] - a[axis] for axis in range(3))
        ac = tuple(c[axis] - a[axis] for axis in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        length = math.sqrt(sum(value * value for value in normal))
        if length <= 1e-12:
            raise ValueError("Degenerate exported triangle")
        normal = tuple(value / length for value in normal)
        if any(
            sum(normal[axis] * vertex[axis] for axis in range(3)) <= 0.05
            for vertex in mesh.face_normals[index]
        ):
            mesh.face_normals[index] = [normal, normal, normal]


def _tub(mesh, facing, marble_uv, art_uv, ceramic_key):
    outer_profiles = (
        (1.82, 0.82, 0.13, 0.00),
        (1.90, 0.87, 0.15, 0.07),
        (1.96, 0.89, 0.16, 0.48),
        (1.98, 0.91, 0.17, 0.70),
        (2.02, 0.95, 0.19, 0.77),
    )
    inner_profiles = (
        (1.64, 0.65, 0.16, 0.77),
        (1.56, 0.59, 0.15, 0.65),
        (1.42, 0.49, 0.14, 0.52),
        (1.25, 0.40, 0.13, 0.46),
    )
    outer = [
        [
            _world(point, facing)
            for point in _rounded_rectangle(length, width, radius, z)
        ]
        for length, width, radius, z in outer_profiles
    ]
    inner = [
        [
            _world(point, facing)
            for point in _rounded_rectangle(length, width, radius, z)
        ]
        for length, width, radius, z in inner_profiles
    ]
    for lower, upper in zip(outer, outer[1:]):
        for index in range(len(lower)):
            next_index = (index + 1) % len(lower)
            points = [lower[index], lower[next_index], upper[next_index], upper[index]]
            normal = _face_normal(points)
            if (
                sum(
                    normal[axis] * (0.6123724357, 0.6123724357, 0.5)[axis]
                    for axis in range(3)
                )
                > 0
            ):
                _face(mesh, points, art_uv.key, art_uv)
            else:
                _face(mesh, points, marble_uv.key, marble_uv)
    rim_outer, rim_inner = outer[-1], inner[0]
    _connect_rings(mesh, rim_outer, rim_inner, ceramic_key, lambda point: (0.5, 0.5))
    for lower, upper in zip(reversed(inner), reversed(inner[:-1])):
        _connect_rings(
            mesh, lower, upper, ceramic_key, lambda point: (0.5, 0.5), inward=True
        )
    _cap(mesh, outer[0], marble_uv.key, marble_uv, upward=False)
    _cap(mesh, inner[-1], ceramic_key, lambda point: (0.5, 0.5), upward=True)


class _MarbleUV:
    def __init__(self, key, facing):
        self.key = key
        self.facing = facing

    def __call__(self, point):
        x, y, z = point
        group = GROUPS[self.facing]
        cx, cy = group["center"]
        angle = math.radians(group["turn"])
        cosine, sine = math.cos(angle), math.sin(angle)
        dx, dy = x - cx, y - cy
        local_x = dx * cosine + dy * sine
        local_y = -dx * sine + dy * cosine
        u = (math.atan2(local_y, local_x) / math.tau) % 1.0
        return u, min(1.0, max(0.0, 1.0 - z / (0.78 * SOURCE_HEIGHT_SCALE)))


def _marble_patch(facing, source_art):
    group = GROUPS[facing]
    values, cropped = source_art[group["names"][0]]
    image = _restore_canvas(values, cropped)
    bounds = {
        "N": (72, 218, 120, 242),
        "S": (72, 218, 120, 242),
        "W": (8, 218, 56, 242),
        "E": (16, 218, 64, 242),
    }[facing]
    patch = image.crop(bounds)
    samples = [pixel[:3] for pixel in patch.getdata() if pixel[3] >= 240]
    base = (
        tuple(
            round(sum(pixel[channel] for pixel in samples) / len(samples))
            for channel in range(3)
        )
        if samples
        else (171, 176, 174)
    )
    return _padded(patch, base)


class _Projection:
    def __init__(self, key, canvas_size, offsets):
        self.key = key
        self.canvas_size = canvas_size
        self.offsets = offsets

    def __call__(self, point):
        return _uv(point, self.canvas_size, self.offsets)


def _face_normal(points):
    a, b, c = points[:3]
    ab = tuple(b[index] - a[index] for index in range(3))
    ac = tuple(c[index] - a[index] for index in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(value * value for value in normal))
    return tuple(value / length for value in normal)


def _surface_loft(
    mesh,
    facing,
    center,
    radii,
    z0,
    height,
    rows,
    material,
    uv_function,
    phases=None,
    sides=16,
    band_materials=None,
):
    cx, cy = center
    rx, ry = radii
    rings = []
    for row_index, (t, scale, shift_x, shift_y) in enumerate(rows):
        ring = []
        for index in range(sides):
            angle = index * math.tau / sides
            wave = (
                1
                + 0.07 * math.sin(3 * angle + row_index * 0.8)
                + 0.035 * math.sin(5 * angle - row_index)
            )
            local = (
                cx + shift_x + rx * scale * wave * math.cos(angle),
                cy + shift_y + ry * scale * wave * math.sin(angle),
                z0 + height * t,
            )
            ring.append(_world(local, facing))
        rings.append(ring)
    for index, (lower, upper) in enumerate(zip(rings, rings[1:])):
        band = band_materials[index] if band_materials else material
        _connect_rings(mesh, lower, upper, band, uv_function)
    _cap(
        mesh,
        rings[0],
        band_materials[0] if band_materials else material,
        uv_function,
        upward=False,
    )
    _cap(
        mesh,
        rings[-1],
        band_materials[-1] if band_materials else material,
        uv_function,
        upward=True,
    )


def _bag(mesh, facing, center, dimensions, z0, material, uv_function):
    rows = (
        (0.00, 0.64, 0.00, 0.00),
        (0.10, 0.88, -0.02, -0.01),
        (0.30, 1.00, -0.03, 0.02),
        (0.54, 0.93, 0.02, 0.02),
        (0.70, 0.68, 0.04, -0.01),
        (0.82, 0.37, 0.02, -0.02),
        (0.86, 0.20, 0.00, -0.01),
    )
    _surface_loft(
        mesh,
        facing,
        center,
        dimensions[:2],
        z0,
        dimensions[2] * 0.86,
        rows,
        material,
        uv_function,
        sides=16,
    )
    knot_center = (center[0] - 0.01, center[1] - 0.01)
    knot_size = (dimensions[0] * 0.18, dimensions[1] * 0.17, dimensions[2] * 0.20)
    _surface_loft(
        mesh,
        facing,
        knot_center,
        knot_size[:2],
        z0 + dimensions[2] * 0.70,
        knot_size[2],
        (
            (0.0, 0.40, 0.0, 0.0),
            (0.35, 0.95, 0.0, 0.0),
            (0.70, 0.86, 0.0, 0.0),
            (1.0, 0.30, 0.0, 0.0),
        ),
        material,
        uv_function,
        sides=10,
    )


def _cloth(mesh, facing, center, dimensions, z0, material, uv_function):
    rows = (
        (0.00, 0.36, 0.00, 0.00),
        (0.12, 0.78, -0.01, 0.00),
        (0.32, 1.00, 0.01, 0.01),
        (0.48, 0.90, 0.02, -0.01),
        (0.64, 0.66, -0.01, 0.02),
        (0.82, 0.45, 0.00, 0.00),
        (1.00, 0.18, 0.00, 0.00),
    )
    _surface_loft(
        mesh,
        facing,
        center,
        dimensions[:2],
        z0,
        dimensions[2] * 0.58,
        rows,
        material,
        uv_function,
        sides=12,
    )


def _hanging_cloth(
    mesh,
    facing,
    center_x,
    center_y,
    width,
    top,
    bottom,
    material,
    uv_function,
    printed_material,
    printed_uv,
):
    sections = 6
    xs = [
        center_x - width / 2 + width * index / sections for index in range(sections + 1)
    ]
    rows = []
    for row_index, z in enumerate((top, (top + bottom) / 2, bottom)):
        row = []
        for index, x in enumerate(xs):
            wave = math.sin(index * math.pi / 3)
            z_offset = (
                0.018 * wave
                if row_index == 2
                else (0.008 * wave if row_index == 1 else 0.0)
            )
            y = (
                center_y
                + 0.018 * math.sin(index * math.pi / 2)
                + 0.006 * math.sin(index * 1.7 + row_index * 0.8)
            )
            row.append((x, y, z + z_offset))
        rows.append(row)

    thickness = 0.016
    front = [
        [_world((x, y - thickness / 2, z), facing) for x, y, z in row] for row in rows
    ]
    back = [
        [_world((x, y + thickness / 2, z), facing) for x, y, z in row] for row in rows
    ]
    for row_index in range(2):
        for index in range(sections):
            front_quad = (
                front[row_index][index],
                front[row_index + 1][index],
                front[row_index + 1][index + 1],
                front[row_index][index + 1],
            )
            back_quad = (
                back[row_index][index],
                back[row_index][index + 1],
                back[row_index + 1][index + 1],
                back[row_index + 1][index],
            )
            _face(mesh, front_quad, material, uv_function)
            _face(mesh, back_quad, printed_material, printed_uv)
    for index in range(sections):
        _face(
            mesh,
            (front[0][index], front[0][index + 1], back[0][index + 1], back[0][index]),
            material,
            uv_function,
        )
        _face(
            mesh,
            (front[2][index], back[2][index], back[2][index + 1], front[2][index + 1]),
            material,
            uv_function,
        )
    for row_index in range(2):
        _face(
            mesh,
            (
                front[row_index][0],
                back[row_index][0],
                back[row_index + 1][0],
                front[row_index + 1][0],
            ),
            material,
            uv_function,
        )
        _face(
            mesh,
            (
                front[row_index][-1],
                front[row_index + 1][-1],
                back[row_index + 1][-1],
                back[row_index][-1],
            ),
            material,
            uv_function,
        )


def _striped_bundle(
    mesh, facing, center, dimensions, z0, green_key, label_key, uv_function
):
    cx, cy = center
    length, width, height = dimensions
    top = z0 + height * 0.72
    profiles = (
        (length * 0.82, width * 0.80, 0.035, z0),
        (length, width, 0.055, z0 + height * 0.14),
        (length * 0.96, width * 0.94, 0.050, z0 + height * 0.80),
        (length * 0.84, width * 0.82, 0.040, top),
    )
    rings = [
        [
            _world((point[0] + cx, point[1] + cy, point[2]), facing)
            for point in _rounded_rectangle(a, b, radius, z)
        ]
        for a, b, radius, z in profiles
    ]
    for lower, upper in zip(rings, rings[1:]):
        _connect_rings(mesh, lower, upper, green_key, uv_function)
    _cap(mesh, rings[0], green_key, uv_function, upward=False)
    label_length, label_width = length * 0.64, width * 0.58
    label_ring = [
        _world((point[0] + cx, point[1] + cy, point[2]), facing)
        for point in _rounded_rectangle(label_length, label_width, 0.025, top)
    ]
    _connect_rings(mesh, rings[-1], label_ring, green_key, uv_function)
    center_world = _world((cx, cy, top), facing)
    angle = math.radians(GROUPS[facing]["turn"])
    cosine, sine = math.cos(angle), math.sin(angle)

    def label_uv(point):
        dx, dy = point[0] - center_world[0], point[1] - center_world[1]
        local_x = dx * cosine + dy * sine
        local_y = -dx * sine + dy * cosine
        return (local_x / label_length + 0.5, local_y / label_width + 0.5)

    _cap(mesh, label_ring, label_key, label_uv, upward=True)


def _cylinder(mesh, facing, a, b, radius, material, uv_function, sides=12):
    vector = [b[index] - a[index] for index in range(3)]
    length = math.sqrt(sum(value * value for value in vector))
    axis = [value / length for value in vector]
    reference = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.8 else (0.0, 1.0, 0.0)
    tangent = [
        axis[1] * reference[2] - axis[2] * reference[1],
        axis[2] * reference[0] - axis[0] * reference[2],
        axis[0] * reference[1] - axis[1] * reference[0],
    ]
    magnitude = math.sqrt(sum(value * value for value in tangent))
    tangent = [value / magnitude for value in tangent]
    bitangent = [
        axis[1] * tangent[2] - axis[2] * tangent[1],
        axis[2] * tangent[0] - axis[0] * tangent[2],
        axis[0] * tangent[1] - axis[1] * tangent[0],
    ]
    rings = []
    for endpoint in (a, b):
        ring = []
        for index in range(sides):
            angle = index * math.tau / sides
            point = tuple(
                endpoint[dimension]
                + radius
                * (
                    tangent[dimension] * math.cos(angle)
                    + bitangent[dimension] * math.sin(angle)
                )
                for dimension in range(3)
            )
            ring.append(_world(point, facing))
        rings.append(ring)
    _connect_rings(mesh, rings[0], rings[1], material, uv_function)
    _cap(mesh, rings[0], material, uv_function, upward=False)
    _cap(mesh, rings[1], material, uv_function, upward=True)


def _box(mesh, facing, center, dimensions, material, uv_function):
    cx, cy, cz = center
    length, width, height = dimensions
    x0, x1 = cx - length / 2, cx + length / 2
    y0, y1 = cy - width / 2, cy + width / 2
    z0, z1 = cz - height / 2, cz + height / 2
    local_faces = (
        ((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)),
        ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
        ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
        ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
        ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)),
        ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)),
    )
    for face in local_faces:
        _face(mesh, [_world(point, facing) for point in face], material, uv_function)


def _open_carton(mesh, facing, center, dimensions, z0, material, uv_function):
    cx, cy = center
    length, width, height = dimensions
    wall = 0.025

    def ring(x, y, radius, z):
        return [
            _world((px + cx, py + cy, pz), facing)
            for px, py, pz in _rounded_rectangle(x, y, radius, z)
        ]

    outer = [
        ring(length, width, 0.025, z0),
        ring(length, width, 0.025, z0 + height),
    ]
    inner = [
        ring(length - wall * 2, width - wall * 2, 0.012, z0 + height),
        ring(length - wall * 2, width - wall * 2, 0.012, z0 + wall),
    ]
    _connect_rings(mesh, outer[0], outer[1], material, uv_function)
    _connect_rings(mesh, outer[1], inner[0], material, uv_function)
    for lower, upper in zip(reversed(inner), reversed(inner[:-1])):
        _connect_rings(mesh, lower, upper, material, uv_function, inward=True)
    _cap(mesh, outer[0], material, uv_function, upward=False)
    _cap(mesh, inner[-1], material, uv_function, upward=True)
    _box(
        mesh,
        facing,
        (cx + length * 0.42, cy, z0 + height + 0.012),
        (length * 0.34, width * 0.78, 0.024),
        material,
        uv_function,
    )


def _add_faucet(mesh, facing, metal_key):
    constant_uv = lambda point: (0.5, 0.5)
    head = {
        "N": (0.79, 0.01),
        "W": (0.78, 0.00),
        "S": (0.97, -0.11),
        "E": (0.99, 0.09),
    }[facing]
    hx, hy = head
    wall_x = 0.94 if facing in ("N", "W") else 1.06
    _cylinder(
        mesh,
        facing,
        (hx, hy, 2.70),
        (wall_x - 0.02, hy, 2.70),
        0.022,
        metal_key,
        constant_uv,
        10,
    )
    _cylinder(
        mesh,
        facing,
        (wall_x - 0.025, hy, 2.70),
        (wall_x, hy, 2.70),
        0.074,
        metal_key,
        constant_uv,
        16,
    )
    _cylinder(
        mesh,
        facing,
        (hx, hy, 2.68),
        (hx, hy - 0.08, 2.71),
        0.006,
        metal_key,
        constant_uv,
        8,
    )
    _cylinder(
        mesh,
        facing,
        (hx, hy - 0.08, 2.66),
        (hx, hy + 0.04, 2.72),
        0.048,
        metal_key,
        constant_uv,
        14,
    )
    _cylinder(
        mesh,
        facing,
        (hx, hy + 0.04, 2.69),
        (hx, hy + 0.04, 2.72),
        0.052,
        metal_key,
        constant_uv,
        14,
    )
    for y in (-0.26, 0.0, 0.26):
        _cylinder(
            mesh,
            facing,
            (0.88, y, 0.77),
            (0.97, y, 0.77),
            0.050,
            metal_key,
            constant_uv,
            12,
        )
    _cylinder(
        mesh,
        facing,
        (0.91, 0.0, 0.78),
        (0.66, 0.0, 0.78),
        0.022,
        metal_key,
        constant_uv,
        10,
    )
    _cylinder(
        mesh,
        facing,
        (0.66, 0.0, 0.78),
        (0.60, 0.0, 0.69),
        0.022,
        metal_key,
        constant_uv,
        10,
    )
    _cylinder(
        mesh,
        facing,
        (0.62, 0.0, 0.72),
        (0.62, 0.0, 0.68),
        0.022,
        metal_key,
        constant_uv,
        10,
    )


def _add_contents(mesh, facing, material, uv_function, printed_material, printed_uv):
    black = material["bag"]
    brown = material["cardboard"]
    cream = material["cream"]
    blue = material["blue"]
    green = material["green"]
    yellow = material["yellow"]
    bottle = material["bottle"]
    orange = material["orange"]
    if facing == "N":
        _bag(mesh, facing, (-0.30, 0.03), (0.30, 0.25, 0.56), 0.445, black, uv_function)
        _open_carton(
            mesh, facing, (0.34, -0.08), (0.40, 0.33, 0.22), 0.445, brown, uv_function
        )
        _cloth(
            mesh, facing, (0.34, 0.10), (0.18, 0.12, 0.10), 0.445, cream, uv_function
        )
        _cloth(
            mesh, facing, (0.12, -0.24), (0.19, 0.13, 0.09), 0.445, blue, uv_function
        )
        _cloth(
            mesh, facing, (0.67, 0.10), (0.13, 0.11, 0.07), 0.445, cream, uv_function
        )
    elif facing == "W":
        _bag(
            mesh, facing, (-0.33, -0.04), (0.32, 0.27, 0.56), 0.445, black, uv_function
        )
        _bag(mesh, facing, (0.34, 0.04), (0.31, 0.26, 0.54), 0.445, black, uv_function)
        _cloth(
            mesh, facing, (-0.65, 0.15), (0.16, 0.12, 0.08), 0.445, blue, uv_function
        )
        _cloth(
            mesh, facing, (0.02, -0.25), (0.17, 0.12, 0.08), 0.445, cream, uv_function
        )
    elif facing == "S":
        _striped_bundle(
            mesh,
            facing,
            (-0.54, 0.02),
            (0.38, 0.28, 0.24),
            0.445,
            green,
            material["label"],
            uv_function,
        )
        _cloth(
            mesh, facing, (-0.05, 0.12), (0.20, 0.14, 0.09), 0.445, cream, uv_function
        )
        _cloth(
            mesh, facing, (0.22, -0.15), (0.18, 0.13, 0.08), 0.445, blue, uv_function
        )
        _cloth(
            mesh, facing, (0.57, 0.12), (0.15, 0.12, 0.08), 0.445, cream, uv_function
        )
        _hanging_cloth(
            mesh,
            facing,
            0.02,
            0.455,
            0.36,
            0.77,
            0.38,
            yellow,
            uv_function,
            printed_material,
            printed_uv,
        )
    else:
        _open_carton(
            mesh, facing, (-0.38, 0.08), (0.42, 0.32, 0.24), 0.445, brown, uv_function
        )
        _cloth(
            mesh, facing, (-0.56, -0.20), (0.16, 0.12, 0.08), 0.445, cream, uv_function
        )
        _cloth(
            mesh, facing, (0.08, -0.03), (0.19, 0.13, 0.09), 0.445, cream, uv_function
        )
        _cylinder(
            mesh,
            facing,
            (0.49, -0.04, 0.445),
            (0.49, -0.04, 0.68),
            0.064,
            bottle,
            lambda point: (0.5, 0.5),
            14,
        )
        _cylinder(
            mesh,
            facing,
            (0.49, -0.04, 0.68),
            (0.49, -0.04, 0.73),
            0.035,
            material["cap"],
            lambda point: (0.5, 0.5),
            12,
        )
        _cylinder(
            mesh,
            facing,
            (0.73, 0.09, 0.445),
            (0.73, 0.09, 0.67),
            0.052,
            orange,
            lambda point: (0.5, 0.5),
            14,
        )
        _cylinder(
            mesh,
            facing,
            (0.73, 0.09, 0.67),
            (0.73, 0.09, 0.71),
            0.030,
            material["cap"],
            lambda point: (0.5, 0.5),
            12,
        )
        _bag(
            mesh, facing, (-0.51, -0.05), (0.24, 0.20, 0.26), 0.445, black, uv_function
        )


def _build_whole(facing, source_art, images):
    group = GROUPS[facing]
    canvas, left, top = _source_canvas(facing, source_art)
    art_key = PREFIX + f"_{facing}_facade"
    marble_key = PREFIX + f"_{facing}_marble"
    ceramic_key = PREFIX + f"_{facing}_ceramic"
    metal_key = PREFIX + f"_{facing}_chrome"
    keys = {
        name: PREFIX + f"_{facing}_{name}"
        for name in (
            "bag",
            "cardboard",
            "cream",
            "blue",
            "green",
            "yellow",
            "label",
            "bottle",
            "orange",
            "cap",
        )
    }
    if marble_key not in images:
        names = group["names"]
        source_pixels = [
            pixel[:3]
            for name in names
            for pixel in source_art[name][1].getdata()
            if pixel[3] >= 240
        ]
        neutral = [
            pixel
            for pixel in source_pixels
            if min(pixel) > 185 and max(pixel) - min(pixel) < 38
        ]
        ceramic = (
            tuple(
                round(sum(pixel[channel] for pixel in neutral) / len(neutral))
                for channel in range(3)
            )
            if neutral
            else (206, 218, 221)
        )
        images[art_key] = _padded(canvas, (173, 179, 178))
        images[marble_key] = _marble_patch(facing, source_art)
        images[ceramic_key] = _solid(ceramic)
        images[metal_key] = _solid(
            _sample_color(
                source_art,
                names,
                lambda p: max(p) < 160 and max(p) - min(p) < 45,
                (129, 137, 143),
            )
        )
        predicates = {
            "bag": lambda p: max(p) < 75 and max(p) - min(p) < 28,
            "cardboard": lambda p: p[0] > p[1] + 16 and p[1] > p[2] + 10 and p[0] < 190,
            "cream": lambda p: 150 < p[0] < 245
            and p[0] >= p[1] >= p[2]
            and p[0] - p[2] > 8
            and p[0] - p[1] < 34,
            "blue": lambda p: p[2] > p[0] + 25 and p[2] > p[1] + 10 and p[2] < 180,
            "green": lambda p: p[1] > p[0] + 12 and p[1] > p[2] + 8 and p[1] < 165,
            "yellow": lambda p: p[0] > p[1] + 20 and p[1] > p[2] + 15 and p[0] < 200,
            "orange": lambda p: p[0] > p[1] + 22
            and p[1] > p[2] + 16
            and p[0] > 95
            and p[0] < 220
            and p[1] < 175,
        }
        fallback = {
            "bag": (38, 37, 40),
            "cardboard": (124, 91, 52),
            "cream": (204, 203, 179),
            "blue": (53, 86, 142),
            "green": (84, 111, 48),
            "yellow": (184, 150, 43),
            "orange": (175, 101, 40),
        }
        for key, predicate in predicates.items():
            images[keys[key]] = _solid(
                _sample_color(source_art, names, predicate, fallback[key])
            )
        label = Image.new("RGBA", (16, 16), images[keys["yellow"]].getpixel((0, 0)))
        green_pixel = images[keys["green"]].getpixel((0, 0))
        for y in (3, 7, 11):
            for x in range(label.width):
                label.putpixel((x, y), green_pixel)
        images[keys["label"]] = label
        images[keys["bottle"]] = _solid(
            _sample_color(
                source_art,
                names,
                lambda p: p[1] > p[0] + 12 and p[1] > p[2] + 8 and p[1] < 165,
                (75, 113, 54),
            )
        )
        images[keys["cap"]] = _solid((62, 71, 44))
    marble_uv = _MarbleUV(marble_key, facing)
    art_uv = _Projection(art_key, canvas.size, (left, top))
    mesh = Mesh()
    _tub(mesh, facing, marble_uv, art_uv, ceramic_key)
    _add_contents(mesh, facing, keys, lambda point: (0.5, 0.5), art_key, art_uv)
    _add_faucet(mesh, facing, metal_key)
    smooth = {art_key, marble_key, ceramic_key, metal_key, *keys.values()}
    return mesh, smooth


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAME_GROUP:
        return None
    if source_art is None:
        return None
    facing = NAME_GROUP[name]
    if props.get("Facing") != facing:
        raise ValueError(f"Facing mismatch for {name}: {props.get('Facing')}")
    grid = tuple(map(int, props.get("SpriteGridPos", "0,0").split(",")))
    if grid not in GROUPS[facing]["cells"]:
        raise ValueError(f"Unexpected grid position for {name}: {grid}")
    whole, smooth = _build_whole(facing, source_art, images)
    local = whole.transformed(dx=-grid[0], dy=-grid[1])
    partition_props = dict(props, _GridCells=GROUPS[facing]["cells"])
    section = partition(local, partition_props)
    section = _triangulate(section)
    _finish_normals(section, smooth)
    return section, (
        f"Two-cell open marble-and-porcelain bathtub assembly, {facing} facing, with "
        "source-sampled cracked marble exterior, open inset ceramic basin, compact connected chrome shower "
        "fixture, and this facing's modeled contents. The second grid section owns only "
        "its partitioned portion of the same complete assembly."
    )
