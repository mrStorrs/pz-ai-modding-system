"""Build source-fitted, finite Org-Dec colored wall-light strings."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
GROUP = "Org-Dec Light01"
CUSTOM = "Wall Lamp"
PREFIX = "estate_org_dec_light01_"
K = 78.383666
SOURCE_EXPOSURE = 1.09
SOURCE_TEXTURE_COSINE = 0.65
CAMERA = np.asarray((0.6123724357, 0.6123724357, 0.5), dtype=float)
CORD_RADIUS = 0.010
SOCKET_CABLE_RADIUS = 0.015
SOCKET_BULB_RADIUS = 0.025
SOCKET_START_DEPTH = 0.006
SOCKET_END_DEPTH = 0.030
WALL = -0.5
SPECS = {
    "robin_light_0": ("S", "attachedN", "six", False),
    "robin_light_1": ("S", "attachedN", "four", False),
    "robin_light_2": ("E", "attachedW", "four", True),
    "robin_light_3": ("E", "attachedW", "six", True),
}
BULBS = {
    "six": (
        (66.5, 31.5),
        (84.5, 31.0),
        (83.5, 51.5),
        (95.5, 60.5),
        (113.5, 54.0),
        (120.5, 73.5),
    ),
    "four": ((72.5, 33.0), (84.5, 47.0), (99.5, 56.0), (118.5, 41.0)),
}
CABLES = {
    "six": (
        (62.5, 20.5),
        (65.0, 24.0),
        (73.5, 33.5),
        (76.0, 36.0),
        (79.5, 39.5),
        (83.0, 41.5),
        (86.0, 43.0),
        (90.5, 47.0),
        (94.0, 49.5),
        (98.0, 52.0),
        (103.5, 56.0),
        (108.0, 59.0),
        (112.0, 61.5),
        (117.5, 63.0),
        (122.0, 65.5),
        (127.0, 69.5),
    ),
    "four": (
        (64.5, 38.5),
        (68.0, 40.5),
        (74.0, 42.0),
        (79.0, 43.5),
        (82.0, 45.0),
        (87.0, 46.5),
        (91.0, 47.5),
        (96.0, 48.5),
        (100.0, 48.5),
        (105.0, 48.5),
        (110.0, 49.0),
        (116.0, 48.5),
        (122.0, 49.0),
        (127.0, 50.5),
    ),
}


def _canvas(values, image):
    if tuple(values[6:8]) != (128, 256) or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing/canvas: {values}")
    full = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return full


def _opaque(image):
    pixels = np.asarray(image.convert("RGBA")).copy()
    alpha = pixels[:, :, 3]
    height, width = alpha.shape
    nearest = np.full((height, width), -1, dtype=np.int32)
    flat = nearest.ravel()
    queue = []
    for index in np.flatnonzero(alpha.ravel() > 0):
        flat[index] = index
        queue.append(index)
    head = 0
    while head < len(queue):
        index = queue[head]
        head += 1
        y, x = divmod(index, width)
        source_index = flat[index]
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < height and 0 <= nx < width:
                neighbor = ny * width + nx
                if flat[neighbor] < 0:
                    flat[neighbor] = source_index
                    queue.append(neighbor)
    empty = alpha == 0
    pixels[empty, :3] = pixels.reshape((-1, 4))[nearest[empty], :3]
    pixels[:, :, :3] = np.clip(
        np.rint(pixels[:, :, :3].astype(np.float32) * SOURCE_EXPOSURE), 0, 255
    ).astype(np.uint8)
    pixels[:, :, 3] = 255
    return Image.fromarray(pixels, "RGBA")


def _solid(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(map(int, color)) + (255,))
    return key


def _color_at(source, center, radius=3):
    u, v = center
    pixels = np.asarray(source.convert("RGBA"))
    x0, x1 = max(0, int(u - radius)), min(128, int(u + radius + 1))
    y0, y1 = max(0, int(v - radius)), min(256, int(v + radius + 1))
    patch = pixels[y0:y1, x0:x1]
    colors = patch[patch[:, :, 3] >= 128, :3]
    if not len(colors):
        raise ValueError(f"No opaque source samples near bulb {center}")
    max_channel = colors.max(axis=1)
    cord_like = (colors[:, 0] < 95) & (colors[:, 1] < 70) & (colors[:, 2] < 50)
    colors = colors[~cord_like & (max_channel > 85)]
    if not len(colors):
        raise ValueError(f"No bulb-color samples near {center}")
    return tuple(np.median(colors, axis=0).round().astype(int))


def _source_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    u = min(127.5, max(0.5, u))
    v = min(255.5, max(0.5, v))
    return (u - 0.5) / 127, (v - 0.5) / 255


def _point_from_pixel(u, v, facing, normal_offset):
    if facing == "S":
        y = WALL + normal_offset
        x = y + (u - 64) / 64
    else:
        x = WALL + normal_offset
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _unit(vector):
    length = math.sqrt(sum(value * value for value in vector))
    if length < 1e-10:
        raise ValueError("Degenerate geometry direction")
    return tuple(value / length for value in vector)


def _face(mesh, points, material, source=False, normals=None, reverse=False):
    points = list(points)
    if reverse:
        points.reverse()
        if normals is not None:
            normals = list(reversed(normals))
    uv = [_source_uv(point) for point in points] if source else None
    mesh.face(points, material, uv, normals)


def _lamp_centers(pattern, mirror):
    source = BULBS[pattern]
    if not mirror:
        return source
    return tuple((128 - u, v) for u, v in source)


def _cable_path(pattern, mirror):
    source = CABLES[pattern]
    if not mirror:
        return source
    return tuple((128 - u, v) for u, v in source)


def _tube(mesh, source_key, cord_key, path, facing):
    points = [_point_from_pixel(u, v, facing, CORD_RADIUS) for u, v in path]
    wall_normal = (0, 1, 0) if facing == "S" else (1, 0, 0)
    ring_sides = 8
    rings = []
    normals = []
    for index, point in enumerate(points):
        before = np.asarray(points[max(index - 1, 0)], dtype=float)
        after = np.asarray(points[min(index + 1, len(points) - 1)], dtype=float)
        tangent = _unit(tuple(after - before))
        cross = np.cross(np.asarray(tangent), np.asarray(wall_normal))
        in_wall = _unit(tuple(cross))
        ring, ring_normals = [], []
        for side in range(ring_sides):
            angle = side * math.tau / ring_sides
            direction = tuple(
                wall_normal[axis] * math.cos(angle) + in_wall[axis] * math.sin(angle)
                for axis in range(3)
            )
            ring.append(
                tuple(point[axis] + CORD_RADIUS * direction[axis] for axis in range(3))
            )
            ring_normals.append(_unit(direction))
        rings.append(ring)
        normals.append(ring_normals)

    first_tangent = _unit(tuple(np.asarray(points[1]) - np.asarray(points[0])))
    last_tangent = _unit(tuple(np.asarray(points[-1]) - np.asarray(points[-2])))
    _face(
        mesh,
        list(reversed(rings[0])),
        cord_key,
        normals=[tuple(-v for v in first_tangent)] * ring_sides,
    )
    _face(mesh, rings[-1], cord_key, normals=[last_tangent] * ring_sides)
    for row in range(len(rings) - 1):
        for side in range(ring_sides):
            following = (side + 1) % ring_sides
            quad = (
                rings[row][side],
                rings[row][following],
                rings[row + 1][following],
                rings[row + 1][side],
            )
            face_normals = (
                normals[row][side],
                normals[row][following],
                normals[row + 1][following],
                normals[row + 1][side],
            )
            midpoint = np.mean(np.asarray(face_normals), axis=0)
            source = float(np.dot(midpoint, CAMERA)) > SOURCE_TEXTURE_COSINE
            _face(
                mesh,
                quad,
                source_key if source else cord_key,
                source=source,
                normals=face_normals,
            )


def _ellipsoid(mesh, source_key, color_key, center, facing):
    cx, cy, cz = center
    if facing == "S":
        radii = (0.062, 0.055, 0.058)
    else:
        radii = (0.055, 0.062, 0.058)
    longitudes, latitude_rings = 12, 6

    def normal(point):
        return _unit(
            (
                (point[0] - cx) / radii[0] ** 2,
                (point[1] - cy) / radii[1] ** 2,
                (point[2] - cz) / radii[2] ** 2,
            )
        )

    rows, row_normals = [], []
    for ring in range(1, latitude_rings):
        phi = -math.pi / 2 + ring * math.pi / latitude_rings
        points, normals = [], []
        for side in range(longitudes):
            theta = side * math.tau / longitudes
            point = (
                cx + radii[0] * math.cos(phi) * math.cos(theta),
                cy + radii[1] * math.cos(phi) * math.sin(theta),
                cz + radii[2] * math.sin(phi),
            )
            points.append(point)
            normals.append(normal(point))
        rows.append(points)
        row_normals.append(normals)

    bottom = (cx, cy, cz - radii[2])
    top = (cx, cy, cz + radii[2])
    bottom_normal = (0.0, 0.0, -1.0)
    top_normal = (0.0, 0.0, 1.0)

    def add(points, vertex_normals):
        face_normal = _unit(tuple(np.mean(np.asarray(vertex_normals), axis=0)))
        source = float(np.dot(face_normal, CAMERA)) > SOURCE_TEXTURE_COSINE
        _face(
            mesh,
            points,
            source_key if source else color_key,
            source=source,
            normals=vertex_normals,
        )

    for side in range(longitudes):
        following = (side + 1) % longitudes
        add(
            (bottom, rows[0][following], rows[0][side]),
            (bottom_normal, row_normals[0][following], row_normals[0][side]),
        )
        add(
            (rows[-1][side], rows[-1][following], top),
            (row_normals[-1][side], row_normals[-1][following], top_normal),
        )
    for lower, upper, lower_normals, upper_normals in zip(
        rows, rows[1:], row_normals, row_normals[1:]
    ):
        for side in range(longitudes):
            following = (side + 1) % longitudes
            add(
                (lower[side], lower[following], upper[following], upper[side]),
                (
                    lower_normals[side],
                    lower_normals[following],
                    upper_normals[following],
                    upper_normals[side],
                ),
            )


def _pixel_from_point(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _socket(mesh, source_key, color_key, start_pixel, end_pixel, facing):
    projected_start = np.asarray(
        _point_from_pixel(*start_pixel, facing, 0.0), dtype=float
    )
    projected_end = np.asarray(_point_from_pixel(*end_pixel, facing, 0.0), dtype=float)
    axis = projected_end - projected_start
    length = np.linalg.norm(axis)
    if length < 1e-5:
        return
    axis /= length
    wall_normal = np.asarray((0.0, 1.0, 0.0) if facing == "S" else (1.0, 0.0, 0.0))
    side = np.cross(wall_normal, axis)
    side /= np.linalg.norm(side)
    rings, ring_normals = [], []
    sides = 8
    for t in (0.0, 1 / 3, 2 / 3, 1.0):
        pixel = np.asarray(start_pixel) * (1 - t) + np.asarray(end_pixel) * t
        depth = SOCKET_START_DEPTH * (1 - t) + SOCKET_END_DEPTH * t
        point = np.asarray(_point_from_pixel(*pixel, facing, depth), dtype=float)
        width_radius = SOCKET_CABLE_RADIUS * (1 - t) + SOCKET_BULB_RADIUS * t
        ring, normals = [], []
        for index in range(sides):
            angle = math.tau * index / sides
            cosine, sine = math.cos(angle), math.sin(angle)
            ring.append(
                tuple(point + width_radius * cosine * side + depth * sine * wall_normal)
            )
            normal = side * cosine / width_radius + wall_normal * sine / depth
            normal /= np.linalg.norm(normal)
            normals.append(tuple(normal))
        rings.append(ring)
        ring_normals.append(normals)
    axis_tuple = tuple(axis)
    _face(
        mesh,
        list(reversed(rings[0])),
        color_key,
        normals=[tuple(-v for v in axis_tuple)] * sides,
    )
    _face(mesh, rings[-1], color_key, normals=[axis_tuple] * sides)
    for index in range(sides):
        following = (index + 1) % sides
        for row in range(len(rings) - 1):
            quad = (
                rings[row][index],
                rings[row][following],
                rings[row + 1][following],
                rings[row + 1][index],
            )
            face_normals = (
                ring_normals[row][index],
                ring_normals[row][following],
                ring_normals[row + 1][following],
                ring_normals[row + 1][index],
            )
            face_normal = np.mean(np.asarray(face_normals), axis=0)
            source = float(np.dot(face_normal, CAMERA)) > SOURCE_TEXTURE_COSINE
            _face(mesh, quad, source_key if source else color_key, source, face_normals)


def _nearest_path_point(point, path):
    best_distance = float("inf")
    best_point = None
    for start, end in zip(path, path[1:]):
        direction = np.asarray(end, dtype=float) - np.asarray(start, dtype=float)
        amount = float(
            np.clip(
                np.dot(point - start, direction) / np.dot(direction, direction), 0, 1
            )
        )
        candidate = start + amount * direction
        distance = float(np.linalg.norm(point - candidate))
        if distance < best_distance:
            best_distance, best_point = distance, candidate
    return best_distance, best_point


def _socket_material(images, key, source):
    pixels = np.asarray(source.convert("RGBA"))
    rgb = pixels[:, :, :3]
    dark = (pixels[:, :, 3] >= 128) & (rgb.max(axis=2) < 30)
    if not np.any(dark):
        dark = (pixels[:, :, 3] >= 128) & (rgb.max(axis=2) < 75)
    color = tuple(np.median(rgb[dark], axis=0).round().astype(int))
    return _solid(images, key, color)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPECS:
        return None
    facing, attachment, pattern, mirror = SPECS[name]
    expected = {
        "Facing": facing,
        "GroupName": GROUP,
        "CustomName": CUSTOM,
        "MoveType": "WallObject",
        "LightRadius": "3",
        attachment: "",
    }
    for key, value in expected.items():
        if props.get(key) != value:
            raise ValueError(f"Unexpected {key} for {name}: {props}")
    for key in ("IsHigh", "IsMoveAble", "lightswitch", "lightR", "lightG", "lightB"):
        if key not in props:
            raise ValueError(f"Missing original property {key}: {name}")
    if source_art is None or set(SPECS) - set(source_art):
        raise ValueError("All four source facings/variants are required")

    source_key = PREFIX + name + "_art"
    if source_key not in images:
        images[source_key] = _opaque(_canvas(values, image))
    source = _canvas(values, image)
    source_pixels = np.asarray(source.convert("RGBA"))
    cord_samples = source_pixels[
        (source_pixels[:, :, 3] >= 128)
        & (source_pixels[:, :, 0] < 95)
        & (source_pixels[:, :, 1] < 70)
        & (source_pixels[:, :, 2] < 50)
    ][:, :3]
    if not len(cord_samples):
        raise ValueError(f"Missing source cord color: {name}")
    cord_color = tuple(np.median(cord_samples, axis=0).round().astype(int))
    cord_color = tuple(
        min(255, int(round(channel * SOURCE_EXPOSURE))) for channel in cord_color
    )
    cord_key = _solid(images, PREFIX + name + "_cord", cord_color)
    socket_key = _socket_material(images, PREFIX + name + "_socket", source)

    centers = _lamp_centers(pattern, mirror)
    bulb_keys = []
    for index, center in enumerate(centers):
        color = _color_at(source, center)
        color = tuple(
            min(255, int(round(channel * SOURCE_EXPOSURE))) for channel in color
        )
        bulb_keys.append(_solid(images, f"{PREFIX}{name}_bulb_{index}", color))

    mesh = Mesh()
    _tube(mesh, source_key, cord_key, _cable_path(pattern, mirror), facing)
    normal_radius = 0.055
    bulb_points = []
    cord_path = [
        np.asarray(_point_from_pixel(u, v, facing, CORD_RADIUS), dtype=float)
        for u, v in _cable_path(pattern, mirror)
    ]
    for center, color_key in zip(centers, bulb_keys):
        point = _point_from_pixel(center[0], center[1], facing, normal_radius)
        bulb_points.append(np.asarray(point, dtype=float))
        _ellipsoid(mesh, source_key, color_key, point, facing)

    if facing == "S":
        bulb_radii = np.asarray((0.062, 0.055, 0.058))
    else:
        bulb_radii = np.asarray((0.055, 0.062, 0.058))
    socket_count = 0
    for bulb in bulb_points:
        distance, nearest = _nearest_path_point(bulb, cord_path)
        if distance <= float(bulb_radii.min() + CORD_RADIUS):
            continue
        direction = nearest - bulb
        surface_scale = 1 / math.sqrt(float(np.sum((direction / bulb_radii) ** 2)))
        bulb_end = bulb + direction * (surface_scale * 0.90)
        start_pixel = _pixel_from_point(nearest)
        surface_pixel = np.asarray(_pixel_from_point(bulb_end))
        bulb_pixel = np.asarray(_pixel_from_point(bulb))
        end_pixel = None
        for fraction in np.linspace(0, 1, 101):
            candidate_pixel = surface_pixel * (1 - fraction) + bulb_pixel * fraction
            candidate = np.asarray(
                _point_from_pixel(*candidate_pixel, facing, SOCKET_END_DEPTH)
            )
            inside = float(np.sum(((candidate - bulb) / bulb_radii) ** 2))
            if inside <= 0.90:
                end_pixel = candidate_pixel
                break
        if end_pixel is None:
            raise ValueError(f"Could not place bulb socket inside source shell: {name}")
        _socket(mesh, source_key, socket_key, start_pixel, end_pixel, facing)
        socket_count += 1

    path = _cable_path(pattern, mirror)
    for u, v in (path[0], path[len(path) // 2], path[-1]):
        x, y, z = _point_from_pixel(u, v, facing, CORD_RADIUS)
        if facing == "S":
            mesh.box(
                x - 0.012, x + 0.012, WALL, WALL + 0.017, z - 0.010, z + 0.010, cord_key
            )
        else:
            mesh.box(
                WALL, WALL + 0.017, y - 0.012, y + 0.012, z - 0.010, z + 0.010, cord_key
            )
    wall_axis = 1 if facing == "S" else 0
    vertices = [point for points, _, _ in mesh.faces for point in points]
    minimum_wall = min(point[wall_axis] for point in vertices)
    if abs(minimum_wall - WALL) > 1e-6:
        raise ValueError(f"{name} does not contact its wall plane: {minimum_wall}")
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {mesh.triangles()}")
    description = (
        f"{facing}-facing finite Org-Dec wall light: {len(centers)} source-colored bulb shells, "
        f"one curved cord shell and {socket_count} dark tapered bulb sockets, contacting wall plane {attachment}; "
        f"{mesh.triangles()} triangles"
    )
    return mesh, description
