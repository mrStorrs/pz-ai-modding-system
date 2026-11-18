"""Author the two wall-mounted Unhappy emoji reliefs from their source art."""

import math
import statistics

from PIL import Image

from model_geometry import Mesh


OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {
    "cathaya_furniture_03_90": "west",
    "cathaya_furniture_03_91": "north",
}
SCALE_Z = 78.383666
GEOMETRY_ALPHA = 24
CELL = 2
OUTLINE_TOLERANCE = 0.45


def _edge_contour(polygons):
    """Trace exposed directed edges from a conforming front-surface grid."""
    pending = {}
    for polygon in polygons:
        for start, end in zip(polygon, polygon[1:] + polygon[:1]):
            key = tuple(sorted((start, end)))
            if key in pending:
                old = pending.pop(key)
                if old != (end, start):
                    raise ValueError("Shared front-surface edge directions disagree")
            else:
                pending[key] = (start, end)
    outgoing = {}
    for start, end in pending.values():
        outgoing.setdefault(start, []).append(end)
    branches = {point: ends for point, ends in outgoing.items() if len(ends) != 1}
    loops = []
    while outgoing:
        start = min(outgoing)
        point = start
        loop = [start]
        while True:
            if not outgoing.get(point):
                raise ValueError("Front-surface boundary did not close")
            following = outgoing[point].pop()
            if not outgoing[point]:
                del outgoing[point]
            point = following
            if point == start:
                break
            loop.append(point)
            if len(loop) > len(pending):
                raise ValueError("Contour did not close")
        loops.append(loop)
    if len(loops) != 1:
        raise ValueError(
            "Expected one outside contour, found "
            + repr(
                [
                    (len(loop), min(p[0] for p in loop), min(p[1] for p in loop))
                    for loop in loops
                ]
            )
            + f"; boundary branches: {branches}"
        )
    return loops[0]


def _mask_outline(mask):
    """Trace the exact source-threshold silhouette from pixel-cell boundaries."""
    height, width = len(mask), len(mask[0])
    edges = []
    for y, row in enumerate(mask):
        for x, active in enumerate(row):
            if not active:
                continue
            if y == 0 or not mask[y - 1][x]:
                edges.append(((x, y), (x + 1, y)))
            if x + 1 == width or not row[x + 1]:
                edges.append(((x + 1, y), (x + 1, y + 1)))
            if y + 1 == height or not mask[y + 1][x]:
                edges.append(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or not row[x - 1]:
                edges.append(((x, y + 1), (x, y)))
    outgoing = {}
    for start, end in edges:
        outgoing.setdefault(start, []).append(end)
    loops = []
    while outgoing:
        start = min(outgoing)
        point = start
        loop = [start]
        while True:
            following = outgoing[point].pop()
            if not outgoing[point]:
                del outgoing[point]
            point = following
            if point == start:
                break
            loop.append(point)
            if len(loop) > len(edges):
                raise ValueError("Source mask contour did not close")
        loops.append(loop)
    if len(loops) != 1:
        raise ValueError(f"Expected one source silhouette, found {len(loops)} loops")
    return loops[0]


def _segment_distance(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length2 = dx * dx + dy * dy
    if length2 <= 1e-16:
        return math.dist(point, start)
    t = max(
        0.0,
        min(1.0, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length2),
    )
    return math.hypot(point[0] - start[0] - t * dx, point[1] - start[1] - t * dy)


def _rdp(points, tolerance):
    if len(points) <= 2:
        return points
    start, end = points[0], points[-1]
    index = max(
        range(1, len(points) - 1),
        key=lambda i: _segment_distance(points[i], start, end),
    )
    if _segment_distance(points[index], start, end) <= tolerance:
        return [start, end]
    return _rdp(points[: index + 1], tolerance)[:-1] + _rdp(points[index:], tolerance)


def _simplify_closed(loop, tolerance):
    """Simplify cyclic source contours and return measured maximum deviation."""
    first, opposite = max(
        ((i, j) for i in range(len(loop)) for j in range(i + 1, len(loop))),
        key=lambda pair: math.dist(loop[pair[0]], loop[pair[1]]),
    )
    first_arc = loop[first : opposite + 1]
    second_arc = loop[opposite:] + loop[: first + 1]
    simplified = _rdp(first_arc, tolerance)[:-1] + _rdp(second_arc, tolerance)[:-1]
    error = max(
        min(
            _segment_distance(
                point, simplified[i], simplified[(i + 1) % len(simplified)]
            )
            for i in range(len(simplified))
        )
        for point in loop
    )
    if error > tolerance + 1e-9:
        raise ValueError(f"Simplified source contour deviates by {error:.4f} pixels")
    return simplified, error


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def _inside_triangle(point, a, b, c):
    values = (_cross(a, b, point), _cross(b, c, point), _cross(c, a, point))
    return all(value >= -1e-9 for value in values) or all(
        value <= 1e-9 for value in values
    )


def _triangulate(loop):
    """Ear-clip a concave outline and retain every collinear boundary segment."""
    center = (
        sum(point[0] for point in loop) / len(loop),
        sum(point[1] for point in loop) / len(loop),
    )
    if all(
        _cross(loop[index], loop[(index + 1) % len(loop)], center) > 1e-8
        for index in range(len(loop))
    ):
        return [
            (loop[index], loop[(index + 1) % len(loop)], center)
            for index in range(len(loop))
        ]
    keep = []
    for index, point in enumerate(loop):
        if _cross(loop[index - 1], point, loop[(index + 1) % len(loop)]) != 0:
            keep.append(index)
    reduced = [loop[index] for index in keep]

    def ear_clip(points):
        vertices = list(range(len(points)))
        triangles = []
        while len(vertices) > 3:
            ear = None
            for index, current in enumerate(vertices):
                previous = vertices[index - 1]
                following = vertices[(index + 1) % len(vertices)]
                a, b, c = points[previous], points[current], points[following]
                if _cross(a, b, c) <= 1e-8:
                    continue
                if any(
                    _inside_triangle(points[other], a, b, c)
                    for other in vertices
                    if other not in (previous, current, following)
                ):
                    continue
                ear = index
                triangles.append((previous, current, following))
                break
            if ear is None:
                raise ValueError("Could not triangulate source silhouette")
            del vertices[ear]
        if _cross(*(points[index] for index in vertices)) <= 1e-8:
            raise ValueError("Source silhouette leaves a degenerate cap triangle")
        triangles.append(tuple(vertices))
        return triangles

    triangles = ear_clip(reduced)
    output = []
    for triangle in triangles:
        expanded = []
        for index in range(3):
            a_position = triangle[index]
            b_position = triangle[(index + 1) % 3]
            a = keep[a_position]
            b = keep[b_position]
            chain = [a]
            if b_position == (a_position + 1) % len(keep):
                cursor = (a + 1) % len(loop)
                while cursor != b:
                    chain.append(cursor)
                    cursor = (cursor + 1) % len(loop)
                    if len(chain) > len(loop):
                        raise ValueError("Silhouette edge subdivision did not close")
            expanded.extend(loop[point_index] for point_index in chain)
        if len(expanded) == 3:
            output.append(tuple(expanded))
            continue
        for child in ear_clip(expanded):
            output.append(tuple(expanded[index] for index in child))
    return output


def _local_uv(x, y, width, height):
    # Atlas.uv maps [0,1] to source texel centers; clamp the half-texel edges.
    return (
        max(0.0, min(1.0, (x - 0.5) / (width - 1))),
        max(0.0, min(1.0, (y - 0.5) / (height - 1))),
    )


def _wall_point(name, u, v, depth):
    if NAMES[name] == "west":
        x = -0.5 + depth
        y = x + (64 - u) / 64
    else:
        y = -0.5 + depth
        x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / SCALE_Z
    return x, y, z


def _dome_depth(point, center, width, height):
    rx, ry = width * 0.52, height * 0.52
    nx, ny = (point[0] - center[0]) / rx, (point[1] - center[1]) / ry
    return 0.025 + 0.135 * max(0.0, 1 - nx * nx - ny * ny)


def _dome_normal(name, point, center, width, height):
    rx, ry = width * 0.52, height * 0.52
    nx, ny = (point[0] - center[0]) / rx, (point[1] - center[1]) / ry
    active = nx * nx + ny * ny < 1
    du = -0.27 * nx / rx if active else 0.0
    dv = -0.27 * ny / ry if active else 0.0
    if NAMES[name] == "west":
        pu = (du, du - 1 / 64, 64 * du / SCALE_Z - 0.5 / SCALE_Z)
        pv = (dv, dv, 64 * dv / SCALE_Z - 1 / SCALE_Z)
    else:
        pu = (du + 1 / 64, du, 64 * du / SCALE_Z + 0.5 / SCALE_Z)
        pv = (dv, dv, 64 * dv / SCALE_Z - 1 / SCALE_Z)
    normal = (
        pu[1] * pv[2] - pu[2] * pv[1],
        pu[2] * pv[0] - pu[0] * pv[2],
        pu[0] * pv[1] - pu[1] * pv[0],
    )
    length = math.sqrt(sum(value * value for value in normal))
    normal = tuple(value / length for value in normal)
    if normal[0 if NAMES[name] == "west" else 1] < 0:
        normal = tuple(-value for value in normal)
    return normal


def _aligned_dome_normals(name, points, source_points, center, width, height):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    geometric = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    length = math.sqrt(sum(value * value for value in geometric))
    geometric = tuple(value / length for value in geometric)
    normals = [
        _dome_normal(name, point, center, width, height) for point in source_points
    ]
    weight = 0.0
    while any(
        sum(normal[i] * geometric[i] for i in range(3)) <= 1e-5 for normal in normals
    ):
        weight = 0.1 if weight == 0 else min(1.0, weight * 2)
        normals = [
            tuple((1 - weight) * normal[i] + weight * geometric[i] for i in range(3))
            for normal in normals
        ]
        normals = [
            tuple(
                value / math.sqrt(sum(component * component for component in normal))
                for value in normal
            )
            for normal in normals
        ]
    return normals


def _polygon_centroid(loop):
    area2 = sum(
        loop[i][0] * loop[(i + 1) % len(loop)][1]
        - loop[(i + 1) % len(loop)][0] * loop[i][1]
        for i in range(len(loop))
    )
    if area2 <= 1e-8:
        raise ValueError("Source silhouette must have positive area")
    x = sum(
        (loop[i][0] + loop[(i + 1) % len(loop)][0])
        * (
            loop[i][0] * loop[(i + 1) % len(loop)][1]
            - loop[(i + 1) % len(loop)][0] * loop[i][1]
        )
        for i in range(len(loop))
    ) / (3 * area2)
    y = sum(
        (loop[i][1] + loop[(i + 1) % len(loop)][1])
        * (
            loop[i][0] * loop[(i + 1) % len(loop)][1]
            - loop[(i + 1) % len(loop)][0] * loop[i][1]
        )
        for i in range(len(loop))
    ) / (3 * area2)
    return x, y


def _surface_finish(image):
    """Sample the visible perimeter for a restrained opaque rear/edge resin."""
    pixels = image.load()
    samples = []
    w, h = image.size
    for y in range(h):
        for x in range(w):
            r, g, b, alpha = pixels[x, y]
            if alpha < 180 or min(x, w - 1 - x, y, h - 1 - y) > 4:
                continue
            if max(r, g, b) < 35:
                continue
            samples.append((r, g, b))
    if not samples:
        raise ValueError("Could not sample the source perimeter finish")
    color = tuple(round(statistics.median(c[i] for c in samples)) for i in range(3))
    texture = Image.new("RGBA", (8, 8))
    for y in range(8):
        for x in range(8):
            variation = ((x * 5 + y * 3) % 5) - 2
            texture.putpixel(
                (x, y), tuple(max(0, min(255, c + variation)) for c in color) + (255,)
            )
    return color, texture


def _compensate_preview_light(mesh, material, source):
    """Offset the preview's measured face-light attenuation without removing normals."""
    width, height = source.size
    factors = [[[] for _ in range(width)] for _ in range(height)]
    light = (0.3, 0.4, 0.8660254)
    for face_index, (points, face_material, uv) in enumerate(mesh.faces):
        if face_material != material:
            continue
        normals = mesh.face_normals.get(face_index)
        if normals is None:
            raise ValueError("Face-light compensation requires exported front normals")
        for index in range(1, len(points) - 1):
            corners = (0, index, index + 1)
            tex = [
                (uv[i][0] * (width - 1) + 0.5, uv[i][1] * (height - 1) + 0.5)
                for i in corners
            ]
            den = (tex[1][1] - tex[2][1]) * (tex[0][0] - tex[2][0]) + (
                tex[2][0] - tex[1][0]
            ) * (tex[0][1] - tex[2][1])
            if abs(den) < 1e-10:
                continue
            x0 = max(0, math.floor(min(p[0] for p in tex) - 0.5))
            x1 = min(width, math.ceil(max(p[0] for p in tex) - 0.5) + 1)
            y0 = max(0, math.floor(min(p[1] for p in tex) - 0.5))
            y1 = min(height, math.ceil(max(p[1] for p in tex) - 0.5) + 1)
            for y in range(y0, y1):
                for x in range(x0, x1):
                    px, py = x + 0.5, y + 0.5
                    a = (
                        (tex[1][1] - tex[2][1]) * (px - tex[2][0])
                        + (tex[2][0] - tex[1][0]) * (py - tex[2][1])
                    ) / den
                    b = (
                        (tex[2][1] - tex[0][1]) * (px - tex[2][0])
                        + (tex[0][0] - tex[2][0]) * (py - tex[2][1])
                    ) / den
                    c = 1 - a - b
                    if min(a, b, c) < -1e-8:
                        continue
                    normal = [
                        a * normals[corners[0]][axis]
                        + b * normals[corners[1]][axis]
                        + c * normals[corners[2]][axis]
                        for axis in range(3)
                    ]
                    length = math.sqrt(sum(value * value for value in normal))
                    if length < 1e-12:
                        continue
                    factor = 0.65 + 0.35 * max(
                        0,
                        sum(normal[axis] * light[axis] for axis in range(3)) / length,
                    )
                    factors[y][x].append(factor)

    compensated = source.copy()
    clipped_channels = opaque_channels = covered_pixels = 0
    for y in range(height):
        for x in range(width):
            r, g, b, alpha = source.getpixel((x, y))
            if alpha == 0 or not factors[y][x]:
                continue
            factor = sum(factors[y][x]) / len(factors[y][x])
            rgb = (r, g, b)
            adjusted = tuple(min(255, round(channel / factor)) for channel in rgb)
            if alpha >= 128:
                opaque_channels += 3
                clipped_channels += sum(channel / factor > 255 for channel in rgb)
                covered_pixels += 1
            compensated.putpixel((x, y), adjusted + (alpha,))
    clipped_fraction = clipped_channels / max(1, opaque_channels)
    return compensated, clipped_fraction, covered_pixels


def _build(name, props, values, source, images):
    ox, oy = values[4], values[5]
    width, height = source.size
    alpha = source.getchannel("A")
    mask = [
        [alpha.getpixel((x, y)) >= 128 for x in range(width)] for y in range(height)
    ]
    raw_contour = _mask_outline(mask)
    contour, contour_error = _simplify_closed(raw_contour, OUTLINE_TOLERANCE)
    center = _polygon_centroid(contour)

    face_key = f"cathaya_emoji_unhappy_face_{name}"
    shell_key = "cathaya_emoji_unhappy_sampled_perimeter_shell"
    images.setdefault(face_key, source.copy())
    if shell_key not in images:
        _, images[shell_key] = _surface_finish(source)

    mesh = Mesh()
    rings = []
    for scale in (1.0, 0.85, 0.70, 0.55, 0.40, 0.25, 0.10):
        ring = [
            (
                center[0] + (point[0] - center[0]) * scale,
                center[1] + (point[1] - center[1]) * scale,
            )
            for point in contour
        ]
        depths = [_dome_depth(point, center, width, height) for point in ring]
        rings.append((ring, depths))
    for (outer, outer_depths), (inner, inner_depths) in zip(rings, rings[1:]):
        for index in range(len(contour)):
            following = (index + 1) % len(contour)
            source_points = (
                outer[index],
                outer[following],
                inner[following],
                inner[index],
            )
            points = [
                _wall_point(name, ox + x, oy + y, depth)
                for (x, y), depth in zip(
                    source_points,
                    (
                        outer_depths[index],
                        outer_depths[following],
                        inner_depths[following],
                        inner_depths[index],
                    ),
                )
            ]
            uv = [_local_uv(x, y, width, height) for x, y in source_points]
            normals = _aligned_dome_normals(
                name, points[:3], source_points[:3], center, width, height
            )
            mesh.face(
                [points[0], points[1], points[2]],
                face_key,
                uv[:3],
                normals,
            )
            second_normals = _aligned_dome_normals(
                name,
                [points[0], points[2], points[3]],
                [source_points[0], source_points[2], source_points[3]],
                center,
                width,
                height,
            )
            mesh.face(
                [points[0], points[2], points[3]],
                face_key,
                [uv[0], uv[2], uv[3]],
                second_normals,
            )

    inner, inner_depths = rings[-1]
    for triangle in _triangulate(inner):
        points = [
            _wall_point(
                name, ox + x, oy + y, _dome_depth((x, y), center, width, height)
            )
            for x, y in triangle
        ]
        normals = _aligned_dome_normals(name, points, triangle, center, width, height)
        mesh.face(
            points,
            face_key,
            [_local_uv(x, y, width, height) for x, y in triangle],
            normals,
        )

    back_tris = _triangulate(contour)

    for triangle in back_tris:
        points, uv = [], []
        for px, py in reversed(triangle):
            u, v = ox + px, oy + py
            points.append(_wall_point(name, u, v, 0))
            uv.append((0.5, 0.5))
        mesh.face(points, shell_key, uv)

    outer, outer_depths = rings[0]
    for index, (a, b) in enumerate(zip(outer, outer[1:] + outer[:1])):
        following = (index + 1) % len(outer)
        front_a = _wall_point(name, ox + a[0], oy + a[1], outer_depths[index])
        front_b = _wall_point(name, ox + b[0], oy + b[1], outer_depths[following])
        back_a = _wall_point(name, ox + a[0], oy + a[1], 0)
        back_b = _wall_point(name, ox + b[0], oy + b[1], 0)
        mesh.face([front_b, front_a, back_a, back_b], shell_key)

    images[face_key], clipped_fraction, lit_pixels = _compensate_preview_light(
        mesh, face_key, source
    )
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} uses {mesh.triangles()} triangles")
    expected_wall = -0.5
    normal_axis = 0 if NAMES[name] == "west" else 1
    back_points = [
        point
        for points, material, _ in mesh.faces
        if material == shell_key
        and all(abs(point[normal_axis] - expected_wall) < 1e-8 for point in points)
        for point in points
    ]
    if not back_points:
        raise ValueError(f"{name} has no rear wall-contact surface")
    if max(abs(point[normal_axis] - expected_wall) for point in back_points) > 1e-8:
        raise ValueError(f"{name} back does not contact its renderer wall plane")
    return mesh, (
        f"Curved, finite unhappy-face shell with a source-fitted {len(contour)}-vertex "
        f"outline (max error {contour_error:.3f} px); sampled perimeter shell edge/back "
        f"contacts the attached wall. Preserved face normals and compensated the "
        f"offline renderer over {lit_pixels} source pixels; clipped {clipped_fraction:.1%} "
        "of opaque RGB channels."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = "attachedW" if NAMES[name] == "west" else "attachedN"
    if props.get("MoveType") != "WallObject" or expected not in props:
        raise ValueError(f"Unexpected wall attachment for {name}")
    if source_art is None or name not in source_art:
        raise ValueError("Exact source artwork is required")
    actual_values, source = source_art[name]
    if tuple(actual_values) != tuple(values) or source.size != image.size:
        raise ValueError("Source art/value mismatch")
    return _build(name, props, values, source, images)
