"""Source-fitted, floor-supported swept tube for the Constown purple snake."""

import math
import hashlib
import json
from collections import defaultdict, deque

from PIL import Image

from model_geometry import Mesh


NAME = "pineville_tiles_01_49"
SOURCE_HASH = "7ee1b9321605699afe4987810f9bdf2306b8109c5b44e476edd868d9116d7171"
RADIUS = 0.036
SIDES = 12
MATERIAL = "constown_purple_snake_source"
BACK_MATERIAL = "constown_purple_snake_body"


def _curve(source):
    alpha = source.getchannel("A")
    points = []
    widths = []
    for x in range(source.width):
        weighted = [(y + 0.5, alpha.getpixel((x, y))) for y in range(source.height)]
        weighted = [(y, a) for y, a in weighted if a >= 128]
        if not weighted:
            continue
        total = sum(a for _, a in weighted)
        center_y = sum(y * a for y, a in weighted) / total
        points.append((x + 0.5, center_y))
        widths.append(max(y for y, _ in weighted) - min(y for y, _ in weighted) + 1)
    if len(points) < 12:
        raise ValueError("Source silhouette does not contain a continuous body")
    points, widths = points[3:-3], widths[3:-3]
    radii = []
    for index in range(len(widths)):
        nearby = widths[max(0, index - 2) : min(len(widths), index + 3)]
        average = sum(nearby) / len(nearby)
        radii.append(RADIUS * average / 7.0)
    return points, radii


def _source_surface(source):
    pixels = [
        source.getpixel((x, y))[:3]
        for y in range(source.height)
        for x in range(source.width)
        if source.getpixel((x, y))[3] >= 200
    ]
    base = tuple(sorted(channel)[len(channel) // 4] for channel in zip(*pixels))
    result = Image.new("RGBA", source.size, base + (255,))
    result.alpha_composite(source)
    return result


def _world_point(pixel_x, pixel_y, radius=RADIUS):
    dx = (pixel_x - 64.0) / 64.0
    summed = (pixel_y - 224.0 + 78.383666 * radius) / 32.0
    return ((dx + summed) * 0.5, (summed - dx) * 0.5, radius)


def _tangent(points, index):
    lo, hi = max(0, index - 1), min(len(points) - 1, index + 1)
    dx, dy = points[hi][0] - points[lo][0], points[hi][1] - points[lo][1]
    p0, p1 = _world_point(*points[lo]), _world_point(*points[hi])
    t = (p1[0] - p0[0], p1[1] - p0[1], 0.0)
    length = math.hypot(t[0], t[1])
    if length <= 1e-9 or (dx == 0 and dy == 0):
        raise ValueError("Source curve contains a stationary segment")
    return (t[0] / length, t[1] / length, 0.0)


def _projection(point):
    x, y, z = point
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)


def _uv(point, width, height):
    px, py = _projection(point)
    return ((px - 0.5) / (width - 1), (py - 0.5) / (height - 1))


def _orient_closed(mesh):
    edges = defaultdict(list)
    for face_index, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            ka = tuple(round(value, 7) for value in a)
            kb = tuple(round(value, 7) for value in b)
            edges[tuple(sorted((ka, kb)))].append((face_index, ka < kb))
    neighbors = defaultdict(list)
    for edge, uses in edges.items():
        if len(uses) != 2:
            raise ValueError(f"Non-closed sweep edge {edge}: {len(uses)} uses")
        (a, direction_a), (b, direction_b) = uses
        neighbors[a].append((b, direction_a == direction_b))
        neighbors[b].append((a, direction_a == direction_b))
    flips = {}
    for root in range(len(mesh.faces)):
        if root in flips:
            continue
        flips[root] = False
        queue = deque([root])
        while queue:
            current = queue.popleft()
            for neighbor, invert in neighbors[current]:
                expected = flips[current] ^ invert
                if neighbor in flips and flips[neighbor] != expected:
                    raise ValueError("Sweep shell is not orientable")
                if neighbor not in flips:
                    flips[neighbor] = expected
                    queue.append(neighbor)
    mesh.faces = [
        (points[::-1], material, uv[::-1]) if flips[i] else (points, material, uv)
        for i, (points, material, uv) in enumerate(mesh.faces)
    ]
    volume = 0.0
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            cross = (
                b[1] * c[2] - b[2] * c[1],
                b[2] * c[0] - b[0] * c[2],
                b[0] * c[1] - b[1] * c[0],
            )
            volume += sum(a[j] * cross[j] for j in range(3)) / 6
    if abs(volume) <= 1e-10:
        raise ValueError("Swept body has no positive volume")
    if volume < 0:
        mesh.faces = [
            (points[::-1], material, uv[::-1]) for points, material, uv in mesh.faces
        ]


def _sweep(points, radii, width, height):
    centers = [_world_point(*p, radius) for p, radius in zip(points, radii)]
    tangents = [_tangent(points, i) for i in range(len(points))]
    ring_data = []
    first_t, last_t = tangents[0], tangents[-1]
    first_radius, last_radius = radii[0], radii[-1]

    for step in range(1, 5):
        angle = math.pi / 2 - step * math.pi / 8
        ring_data.append(
            (
                tuple(
                    centers[0][k] - first_t[k] * first_radius * math.sin(angle)
                    for k in range(3)
                ),
                first_radius * math.cos(angle),
                first_t,
            )
        )
    ring_data.extend(
        (center, radius, tangent)
        for center, radius, tangent in zip(centers[1:], radii[1:], tangents[1:])
    )
    for step in range(1, 4):
        angle = step * math.pi / 8
        ring_data.append(
            (
                tuple(
                    centers[-1][k] + last_t[k] * last_radius * math.sin(angle)
                    for k in range(3)
                ),
                last_radius * math.cos(angle),
                last_t,
            )
        )

    def ring(center, radius, tangent):
        tx, ty, _ = tangent
        side = (ty, -tx, 0.0)
        return [
            tuple(
                center[k]
                + radius
                * (
                    side[k] * math.cos(i * math.tau / SIDES)
                    + (1.0 if k == 2 else 0.0) * math.sin(i * math.tau / SIDES)
                )
                for k in range(3)
            )
            for i in range(SIDES)
        ]

    rings = [ring(*data) for data in ring_data]
    expected_normals = {}
    start_cap_rings = 4
    middle_ring_count = len(centers) - 1
    for index, (center, radius, tangent) in enumerate(ring_data):
        if index < start_cap_rings:
            cap_center = centers[0]
            cap_radius = first_radius
        elif index >= start_cap_rings + middle_ring_count:
            cap_center = centers[-1]
            cap_radius = last_radius
        else:
            cap_center = center
            cap_radius = radius
        for point in rings[index]:
            normal = tuple(
                (point[axis] - cap_center[axis]) / cap_radius for axis in range(3)
            )
            length = math.sqrt(sum(value * value for value in normal))
            expected_normals[tuple(round(value, 7) for value in point)] = tuple(
                value / length for value in normal
            )
    start_pole = tuple(centers[0][k] - first_t[k] * first_radius for k in range(3))
    end_pole = tuple(centers[-1][k] + last_t[k] * last_radius for k in range(3))
    expected_normals[tuple(round(value, 7) for value in start_pole)] = tuple(
        -value for value in first_t
    )
    expected_normals[tuple(round(value, 7) for value in end_pole)] = last_t
    mesh = Mesh()
    source_camera = (0.519615, 0.69282, 0.5)

    def add_face(face):
        normals = [
            expected_normals[tuple(round(value, 7) for value in point)]
            for point in face
        ]
        facing = sum(
            sum(normals[i][axis] * source_camera[axis] for axis in range(3))
            for i in range(len(face))
        ) / len(face)
        material = MATERIAL if facing > 0 else BACK_MATERIAL
        face_uv = (
            [_uv(point, width, height) for point in face]
            if material == MATERIAL
            else [(0.5, 0.5)] * len(face)
        )
        mesh.face(face, material, face_uv)

    for j in range(SIDES):
        k = (j + 1) % SIDES
        face = [start_pole, rings[0][k], rings[0][j]]
        add_face(face)
    for a, b in zip(rings, rings[1:]):
        center_a = tuple(sum(p[k] for p in a) / SIDES for k in range(3))
        center_b = tuple(sum(p[k] for p in b) / SIDES for k in range(3))
        center_mid = tuple((center_a[k] + center_b[k]) * 0.5 for k in range(3))
        for j in range(SIDES):
            k = (j + 1) % SIDES
            candidates = (
                ((a[j], a[k], b[k]), (a[j], b[k], b[j])),
                ((a[j], a[k], b[j]), (a[k], b[k], b[j])),
            )

            def quality(pair):
                values = []
                for tri in pair:
                    e1 = tuple(tri[1][axis] - tri[0][axis] for axis in range(3))
                    e2 = tuple(tri[2][axis] - tri[0][axis] for axis in range(3))
                    normal = (
                        e1[1] * e2[2] - e1[2] * e2[1],
                        e1[2] * e2[0] - e1[0] * e2[2],
                        e1[0] * e2[1] - e1[1] * e2[0],
                    )
                    centroid = tuple(
                        sum(point[axis] for point in tri) / 3 for axis in range(3)
                    )
                    radial = tuple(
                        centroid[axis] - center_mid[axis] for axis in range(3)
                    )
                    values.append(sum(normal[axis] * radial[axis] for axis in range(3)))
                return min(values)

            for face in max(candidates, key=quality):
                add_face(face)
    for j in range(SIDES):
        k = (j + 1) % SIDES
        face = [rings[-1][k], rings[-1][j], end_pole]
        add_face(face)
    _orient_closed(mesh)
    mesh.face_normals = {}
    for face_index, (face, _, _) in enumerate(mesh.faces):
        a, b, c = face
        e1 = tuple(b[axis] - a[axis] for axis in range(3))
        e2 = tuple(c[axis] - a[axis] for axis in range(3))
        geometric = (
            e1[1] * e2[2] - e1[2] * e2[1],
            e1[2] * e2[0] - e1[0] * e2[2],
            e1[0] * e2[1] - e1[1] * e2[0],
        )
        length = math.sqrt(sum(value * value for value in geometric))
        geometric = tuple(value / length for value in geometric)
        normals = []
        for point in face:
            expected = expected_normals[tuple(round(value, 7) for value in point)]
            normals.append(
                expected
                if sum(geometric[i] * expected[i] for i in range(3)) > 1e-6
                else geometric
            )
        mesh.face_normals[face_index] = normals
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if name != NAME or owner != "Constown42":
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Exact Constown source art is required")
    source_values, source = source_art[name]
    if tuple(source_values) != tuple(values):
        raise ValueError("Source packing metadata differs from the audited sprite")
    if tuple(source_values[6:8]) != (128, 256):
        raise ValueError("Unexpected source canvas scale")
    art_hash = hashlib.sha256(
        json.dumps(source_values[2:]).encode() + source.convert("RGBa").tobytes()
    ).hexdigest()
    if art_hash != SOURCE_HASH:
        raise ValueError("Constown source artwork hash changed")
    canvas = Image.new("RGBA", (source_values[6], source_values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(source, (source_values[4], source_values[5]))
    if canvas.size != (128, 256):
        raise ValueError("Unexpected source canvas scale")
    surface = _source_surface(canvas)
    images[MATERIAL] = surface
    base = surface.getpixel((0, 0))
    images[BACK_MATERIAL] = Image.new("RGBA", (4, 4), base)
    points, radii = _curve(canvas)
    mesh = _sweep(points, radii, canvas.width, canvas.height)
    mesh.faces = [
        ([(x, y, 0.0 if z < 0.007 else z) for x, y, z in points], material, uv)
        for points, material, uv in mesh.faces
    ]
    mesh.face_normals.clear()
    return mesh, "source-fitted grounded round purple snake tube"
