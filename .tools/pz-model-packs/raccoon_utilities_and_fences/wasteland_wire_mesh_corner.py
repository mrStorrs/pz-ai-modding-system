"""Build the single stone-footed barbed-wire NW corner assembly."""

from __future__ import annotations

import math
from collections import deque

import numpy as np
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_wasteland_102"}
PREFIX = "wasteland-wire-corner-"
CAMERA = (0.612372436, 0.612372436, 0.5)
PROJECTION_Z = 78.383666
WIRE_SLOPES = (-0.41, 1.23)
WIRE_PHASES = {(0, -0.41): 0.06, (0, 1.23): 0.06, (1, -0.41): 0.04, (1, 1.23): 0.05}


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(a):
    length = math.sqrt(_dot(a, a))
    if length <= 1e-10:
        raise ValueError("zero-length wire segment")
    return tuple(value / length for value in a)


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - PROJECTION_Z * z


def _uv(point):
    x, y = _project(point)
    return (min(1.0, max(0.0, x / 128)), min(1.0, max(0.0, y / 256)))


def _face(mesh, points, surface):
    normal = _cross(_sub(points[1], points[0]), _sub(points[2], points[0]))
    front = _dot(normal, CAMERA) > 1e-10
    material = PREFIX + ("sampled-" + surface if front else surface)
    mesh.face(points, material, [_uv(point) for point in points])


def _tube_segment(mesh, a, b, radius, surface, sides=6):
    axis = _unit(_sub(b, a))
    reference = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = _unit(_cross(axis, reference))
    v = _cross(axis, u)

    def ring(center):
        return [
            tuple(
                center[k]
                + radius
                * (
                    u[k] * math.cos(index * math.tau / sides)
                    + v[k] * math.sin(index * math.tau / sides)
                )
                for k in range(3)
            )
            for index in range(sides)
        ]

    start, end = ring(a), ring(b)
    _face(mesh, start[::-1], surface)
    _face(mesh, end, surface)
    for index in range(sides):
        nxt = (index + 1) % sides
        _face(mesh, [start[index], start[nxt], end[nxt], end[index]], surface)


def _tube_path(mesh, points, radius, surface, sides=6):
    tangents = []
    for index, point in enumerate(points):
        if index == 0:
            tangent = _sub(points[1], point)
        elif index == len(points) - 1:
            tangent = _sub(point, points[index - 1])
        else:
            tangent = _sub(points[index + 1], points[index - 1])
        tangents.append(_unit(tangent))

    tangent = tangents[0]
    ref = (1, 0, 0) if abs(tangent[0]) < 0.8 else (0, 1, 0)
    u = _unit(_cross(tangent, ref))
    rings = []
    for point, tangent in zip(points, tangents):
        u = _unit(_sub(u, tuple(_dot(u, tangent) * component for component in tangent)))
        v = _cross(tangent, u)
        rings.append(
            [
                tuple(
                    point[k]
                    + radius
                    * (
                        u[k] * math.cos(index * math.tau / sides)
                        + v[k] * math.sin(index * math.tau / sides)
                    )
                    for k in range(3)
                )
                for index in range(sides)
            ]
        )
    _face(mesh, rings[0][::-1], surface)
    _face(mesh, rings[-1], surface)
    for before, after in zip(rings, rings[1:]):
        for index in range(sides):
            nxt = (index + 1) % sides
            _face(mesh, [before[index], before[nxt], after[nxt], after[index]], surface)


def _footing(mesh):
    outline = [
        (-0.5, -0.5),
        (0.40625, -0.5),
        (0.40625, 0.15625),
        (0.15625, 0.15625),
        (0.15625, 0.40625),
        (-0.5, 0.40625),
    ]
    lower = [(x, y, 0.0) for x, y in outline]
    upper = [(x, y, 0.30) for x, y in outline]

    def polygon(points, reverse=False):
        # The two convex legs share only the inner diagonal edge.
        for quad in ((0, 1, 2, 3), (0, 3, 4, 5)):
            face = [points[i] for i in quad]
            _face(mesh, face[::-1] if reverse else face, "concrete")

    polygon(upper)
    polygon(lower, reverse=True)
    for index in range(6):
        nxt = (index + 1) % 6
        _face(mesh, [lower[index], lower[nxt], upper[nxt], upper[index]], "concrete")


def _clip_line(slope, intercept, q0, q1, z0, z1):
    points = []
    for q in (q0, q1):
        z = slope * q + intercept
        if z0 - 1e-9 <= z <= z1 + 1e-9:
            points.append((q, z))
    for z in (z0, z1):
        if abs(slope) < 1e-9:
            continue
        q = (z - intercept) / slope
        if q0 + 1e-9 < q < q1 - 1e-9:
            points.append((q, z))
    unique = []
    for point in points:
        if not any(math.dist(point, other) < 1e-7 for other in unique):
            unique.append(point)
    if len(unique) != 2:
        return None
    return tuple(sorted(unique))


def _panel(mesh, axis, fixed):
    q0, q1 = -0.5, 0.32
    z0, z1 = 0.33, 1.35

    def point(q, z):
        return (q, fixed, z) if axis == 0 else (fixed, q, z)

    at = point(q1, 0.24)
    top = point(q1, 1.42)
    _tube_segment(mesh, at, top, 0.021, "rust", sides=8)

    # Round rails and border rods physically meet the posts and concrete footing.
    for z in (0.32, 1.35):
        _tube_segment(mesh, point(q0, z), point(q1, z), 0.012, "rust", sides=6)
    _tube_segment(mesh, point(q1, 0.32), point(q1, 1.35), 0.016, "rust", sides=8)

    spacing = 0.07
    for slope in WIRE_SLOPES:
        low = min(z0 - slope * q0, z0 - slope * q1)
        high = max(z1 - slope * q0, z1 - slope * q1)
        first = math.floor(low / spacing) - 1
        last = math.ceil(high / spacing) + 1
        for index in range(first, last + 1):
            clipped = _clip_line(
                slope, index * spacing + WIRE_PHASES[(axis, slope)], q0, q1, z0, z1
            )
            if clipped is None:
                continue
            a, b = clipped
            radius = 0.0032 if slope < 0 else 0.0012
            _tube_segment(mesh, point(*a), point(*b), radius, "wire", sides=4)

    # Short ties secure the mesh to rails; these are supported junctions, not painted bars.
    for q in (q0 + 0.16, q0 + 0.38, q0 + 0.60, q0 + 0.82):
        if q < q1 - 0.04:
            _tube_segment(mesh, point(q, 0.30), point(q, 0.39), 0.0045, "rust", sides=4)


def _barbed_coil(mesh, axis, fixed):
    q0, q1 = -0.5, 0.32
    center_z, radius, turns = 1.84, 0.32, 5.5

    def strand(strand_radius, phase):
        count = round(turns * 10)
        points = []
        for index in range(count + 1):
            t = index / count
            angle = math.tau * turns * t + phase
            q = q0 + (q1 - q0) * t
            depth = strand_radius * math.cos(angle)
            z = center_z + strand_radius * math.sin(angle)
            points.append((q, fixed + depth, z) if axis == 0 else (fixed + depth, q, z))
        _tube_path(mesh, points, 0.005, "barbed", sides=4)
        return points

    main_coil = strand(radius, 0.0)
    inner_coil = strand(radius * 0.88, math.pi)
    _tube_segment(mesh, main_coil[0], inner_coil[0], 0.004, "rust", sides=4)
    _tube_segment(mesh, main_coil[-1], inner_coil[-1], 0.004, "rust", sides=4)

    # A low tension strand and hangers join each coil to the rail and end posts.
    tension_start = (
        (q0, fixed, center_z - radius) if axis == 0 else (fixed, q0, center_z - radius)
    )
    tension_end = (
        (q1, fixed, center_z - radius) if axis == 0 else (fixed, q1, center_z - radius)
    )
    _tube_segment(mesh, tension_start, tension_end, 0.0035, "barbed", sides=4)

    for index in range(1, 6):
        t = index / turns
        q = q0 + (q1 - q0) * t
        # Each barb begins on a front-facing coil turn and remains physically joined.
        attach = (
            (q, fixed + radius, center_z)
            if axis == 0
            else (fixed + radius, q, center_z)
        )
        if axis == 0:
            tips = (
                (q - 0.035, fixed + radius + 0.035, center_z + 0.055),
                (q + 0.035, fixed + radius + 0.035, center_z - 0.055),
            )
        else:
            tips = (
                (fixed + radius + 0.035, q - 0.035, center_z + 0.055),
                (fixed + radius + 0.035, q + 0.035, center_z - 0.055),
            )
        for tip in tips:
            _tube_segment(mesh, attach, tip, 0.0035, "barbed", sides=4)
    for index in range(5):
        t = (index + 0.75) / turns
        q = q0 + (q1 - q0) * t
        bottom = (
            (q, fixed, center_z - radius)
            if axis == 0
            else (fixed, q, center_z - radius)
        )
        rail = (q, fixed, 1.35) if axis == 0 else (fixed, q, 1.35)
        _tube_segment(mesh, rail, bottom, 0.004, "rust", sides=4)


def _fallback(image, region, default):
    array = np.asarray(image.convert("RGBA"))
    x0, y0, x1, y1 = region
    crop = array[y0:y1, x0:x1]
    mask = (crop[:, :, 3] > 32) & (crop[:, :, :3].max(axis=2) < 245)
    pixels = crop[:, :, :3][mask]
    if not len(pixels):
        return default
    return tuple(int(value) for value in np.median(pixels, axis=0))


def _opaque_source(canvas, region):
    rgba = np.asarray(canvas.convert("RGBA")).copy()
    x0, y0, x1, y1 = region
    known = np.zeros(rgba.shape[:2], dtype=bool)
    known[y0:y1, x0:x1] = rgba[y0:y1, x0:x1, 3] > 0
    queue = deque((int(y), int(x)) for y, x in np.argwhere(known))
    height, width = known.shape
    while queue:
        y, x = queue.popleft()
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < height and 0 <= nx < width and not known[ny, nx]:
                rgba[ny, nx, :3] = rgba[y, x, :3]
                rgba[ny, nx, 3] = 255
                known[ny, nx] = True
                queue.append((ny, nx))
    rgba[:, :, 3] = 255
    return Image.fromarray(rgba, "RGBA")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.paste(image.convert("RGBA"), (int(values[4]), int(values[5])))
    fallback_regions = {
        "concrete": ((14, 195, 116, 245), (122, 120, 111)),
        "rust": ((50, 72, 78, 202), (76, 49, 34)),
        "wire": ((9, 102, 118, 190), (64, 63, 59)),
        "barbed": ((8, 15, 119, 122), (49, 47, 43)),
    }
    surface_regions = {
        "concrete": (5, 185, 123, 256),
        "rust": (52, 58, 78, 212),
        "wire": (0, 100, 128, 192),
        "barbed": (0, 8, 128, 130),
    }
    for key, (region, default) in fallback_regions.items():
        plain_key = PREFIX + key
        sampled_key = PREFIX + "sampled-" + key
        if plain_key not in images or sampled_key not in images:
            color = _fallback(canvas, region, default)
            if plain_key not in images:
                images[plain_key] = Image.new("RGBA", (4, 4), color + (255,))
            if sampled_key not in images:
                images[sampled_key] = _opaque_source(canvas, surface_regions[key])

    mesh = Mesh()
    _footing(mesh)
    # The two open fence bays meet at one shared, floor-anchored corner post.
    _panel(mesh, axis=0, fixed=-0.5)
    _panel(mesh, axis=1, fixed=-0.5)
    _tube_segment(mesh, (-0.5, -0.5, 0.24), (-0.5, -0.5, 2.26), 0.023, "rust", sides=8)
    _barbed_coil(mesh, axis=0, fixed=-0.5)
    _barbed_coil(mesh, axis=1, fixed=-0.5)
    mesh.smooth(
        {PREFIX + "sampled-" + key for key in fallback_regions}
        | {PREFIX + key for key in ("rust", "wire", "barbed")}
    )
    return (
        mesh,
        "Finite NW-corner fence: two supported open diamond-wire bays on a closed L-shaped concrete footing, shared rusted posts, welded rails, and tied concertina barbed-wire coils.",
    )
