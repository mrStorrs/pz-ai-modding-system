"""Source-fitted office swivel chair for shisan_rpd5_127."""

import math

from PIL import Image

from model_geometry import Mesh


P = "stars_office_chair3_"
PROJECTION = P + "source_projection"
UPHOLSTERY = P + "upholstery"
METAL = P + "painted_metal"
ARM_PAD = P + "arm_pad"
MECHANISM = P + "mechanism"
RUBBER = P + "rubber"
HUB = P + "caster_hub"
CAMERA = (0.612372436, 0.612372436, 0.5)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _mul(a, scale):
    return tuple(x * scale for x in a)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(a):
    size = math.sqrt(_dot(a, a))
    if size <= 1e-10:
        raise ValueError("Zero-length chair detail")
    return tuple(x / size for x in a)


def _project(point):
    x, y, z = point
    return 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z


def _project_uv(point, values):
    px, py = _project(point)
    width, height, offset_x, offset_y = values[2:6]
    px, py = px - offset_x, py - offset_y
    return (
        max(0, min(1, px / (width - 1))),
        max(0, min(1, py / (height - 1))),
    )


def _projection_supported(points, source, values):
    width, height, offset_x, offset_y = values[2:6]
    probes = list(points) + [
        tuple(sum(p[i] for p in points) / len(points) for i in range(3))
    ]
    for point in probes:
        px, py = _project(point)
        px, py = int(round(px - offset_x)), int(round(py - offset_y))
        if not (0 <= px < width and 0 <= py < height):
            return False
        if source.getpixel((px, py))[3] < 160:
            return False
    return True


def _face(mesh, points, material, expected, uv, normals=None):
    normal = _cross(_sub(points[1], points[0]), _sub(points[2], points[0]))
    if _dot(normal, expected) < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
        if normals is not None:
            normals = list(reversed(normals))
    mesh.face(points, material, uv, normals)


def _solid_texture(images, key, source, region, fallback, values):
    if key in images:
        return
    x0, y0, x1, y1 = region
    crop_x, crop_y = values[4:6]
    crop = source.crop((x0 - crop_x, y0 - crop_y, x1 - crop_x, y1 - crop_y)).convert(
        "RGBA"
    )
    useful = [p for p in crop.getdata() if p[3] >= 192 and min(p[:3]) >= 18]
    if useful:
        color = tuple(round(sum(p[i] for p in useful) / len(useful)) for i in range(3))
    else:
        color = fallback
    images[key] = Image.new("RGBA", (16, 16), color + (255,))


def _round_rect_xy(cx, cy, hx, hy, radius, z, segments=4):
    points = []
    corners = (
        (cx + hx - radius, cy + hy - radius, 0),
        (cx - hx + radius, cy + hy - radius, 90),
        (cx - hx + radius, cy - hy + radius, 180),
        (cx + hx - radius, cy - hy + radius, 270),
    )
    for x, y, angle in corners:
        for i in range(segments + 1):
            theta = math.radians(angle + 90 * i / segments)
            points.append(
                (x + radius * math.cos(theta), y + radius * math.sin(theta), z)
            )
    return points


def _cushion(mesh, source, values, cx, cy, rings, material, under_material):
    max_hx = max(ring[0] for ring in rings)
    max_hy = max(ring[1] for ring in rings)
    outlines = [
        _round_rect_xy(cx, cy, hx, hy, radius, z, 3) for hx, hy, radius, z in rings
    ]
    count = len(outlines[0])
    bottom = outlines[0]
    mesh.face(
        bottom[::-1], under_material, [_project_uv(p, values) for p in bottom[::-1]]
    )
    for lower, upper in zip(outlines, outlines[1:]):
        for i in range(count):
            j = (i + 1) % count
            points = [lower[i], lower[j], upper[j], upper[i]]
            center = tuple(sum(p[k] for p in points) / 4 for k in range(3))
            expected = _unit((center[0] - cx, center[1] - cy, 0.08))
            if _dot(expected, CAMERA) > 0.12 and _projection_supported(
                points, source, values
            ):
                key, uv = PROJECTION, [_project_uv(p, values) for p in points]
            else:
                key = material
                uv = [
                    (
                        (p[0] - (cx - max_hx)) / (2 * max_hx),
                        (p[1] - (cy - max_hy)) / (2 * max_hy),
                    )
                    for p in points
                ]
            _face(mesh, points, key, expected, uv)

    top = outlines[-1]
    center = (cx, cy, rings[-1][3] + 0.012)
    for i in range(count):
        j = (i + 1) % count
        points = [center, top[i], top[j]]
        if _projection_supported(points, source, values):
            key, uv = PROJECTION, [_project_uv(p, values) for p in points]
        else:
            key = material
            uv = [
                (0.5, 0.5),
                (
                    (top[i][0] - (cx - max_hx)) / (2 * max_hx),
                    (top[i][1] - (cy - max_hy)) / (2 * max_hy),
                ),
                (
                    (top[j][0] - (cx - max_hx)) / (2 * max_hx),
                    (top[j][1] - (cy - max_hy)) / (2 * max_hy),
                ),
            ]
        _face(mesh, points, key, (0, 0, 1), uv)


def _back_outline(cx, bottom_z, width, height, radius, y_at, segments=4):
    points = []
    hx = width / 2
    top_z = bottom_z + height
    corners = (
        (cx + hx - radius, top_z - radius, 0),
        (cx - hx + radius, top_z - radius, 90),
        (cx - hx + radius, bottom_z + radius, 180),
        (cx + hx - radius, bottom_z + radius, 270),
    )
    for x, z, angle in corners:
        for i in range(segments + 1):
            theta = math.radians(angle + 90 * i / segments)
            xx = x + radius * math.cos(theta)
            zz = z + radius * math.sin(theta)
            points.append((xx, y_at(zz), zz))
    return points


def _backrest(mesh, source, values, images, cx, bottom_z, bottom_y, top_y):
    height, width, depth = 0.40, 0.25, 0.080
    y_at = lambda z: bottom_y + (top_y - bottom_y) * (z - bottom_z) / height
    outer = _back_outline(cx, bottom_z, width, height, 0.050, y_at)
    inner = []
    for x, y, z in outer:
        inner.append(
            (
                cx + (x - cx) * 0.86,
                y + depth * 0.27,
                bottom_z + height / 2 + (z - (bottom_z + height / 2)) * 0.86,
            )
        )
    back = [(x, y - depth, z) for x, y, z in outer]
    count = len(outer)
    back_center = (cx, y_at(bottom_z + height / 2) - depth, bottom_z + height / 2)
    for i in range(count):
        j = (i + 1) % count
        points = [outer[i], outer[j], inner[j], inner[i]]
        expected = (0, 1, 0)
        if _projection_supported(points, source, values):
            key, uv = PROJECTION, [_project_uv(p, values) for p in points]
        else:
            key = UPHOLSTERY
            uv = [
                ((p[0] - (cx - width / 2)) / width, (p[2] - bottom_z) / height)
                for p in points
            ]
        _face(mesh, points, key, expected, uv)

        side = [outer[i], back[i], back[j], outer[j]]
        outward = _unit(
            (
                outer[i][0] + outer[j][0] - 2 * cx,
                0,
                outer[i][2] + outer[j][2] - 2 * (bottom_z + height / 2),
            )
        )
        use_projection = _dot(outward, CAMERA) > 0.12 and _projection_supported(
            side, source, values
        )
        key = PROJECTION if use_projection else UPHOLSTERY
        uv = (
            [_project_uv(p, values) for p in side]
            if use_projection
            else [(0, 0), (0, 1), (1, 1), (1, 0)]
        )
        _face(mesh, side, key, outward, uv)

        back_triangle = [back_center, back[j], back[i]]
        _face(mesh, back_triangle, UPHOLSTERY, (0, -1, 0), [(0.5, 0.5), (1, 1), (0, 1)])
        front_center = (
            cx,
            y_at(bottom_z + height / 2) + depth * 0.45,
            bottom_z + height / 2,
        )
        front_triangle = [front_center, inner[i], inner[j]]
        key = (
            PROJECTION
            if _projection_supported(front_triangle, source, values)
            else UPHOLSTERY
        )
        uv = (
            [_project_uv(p, values) for p in front_triangle]
            if key == PROJECTION
            else [(0.5, 0.5), (0, 0), (1, 0)]
        )
        _face(mesh, front_triangle, key, (0, 1, 0), uv)


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _textures(images, image, values):
    if PROJECTION not in images:
        projection = image.convert("RGBA").copy()
        projection.putalpha(255)
        images[PROJECTION] = projection
    _solid_texture(
        images, UPHOLSTERY, image, (64, 187, 89, 196), (171, 158, 142), values
    )
    _solid_texture(images, METAL, image, (68, 208, 82, 213), (126, 133, 124), values)
    _solid_texture(images, ARM_PAD, image, (75, 176, 90, 179), (45, 43, 39), values)
    _solid_texture(images, MECHANISM, image, (68, 200, 92, 206), (45, 44, 40), values)
    _solid_texture(images, RUBBER, image, (49, 228, 52, 230), (27, 29, 27), values)
    _solid_texture(images, HUB, image, (60, 224, 67, 231), (89, 91, 80), values)


def _support_frame(mesh, cx, cy, z0, key, radius=0.012):
    for side in (-1, 1):
        x = cx + side * 0.19
        points = [
            (x, cy + 0.12, z0),
            (x, cy + 0.13, 0.82),
            (x, cy - 0.10, 0.82),
            (x, cy - 0.10, z0),
        ]
        for a, b in zip(points, points[1:]):
            mesh.segment(a, b, radius, key, 8)


def _base(mesh, cx, cy, metal, rubber, hub):
    mesh.ellipsoid(cx, cy, 0.105, 0.070, 0.070, 0.040, hub, sides=12, rings=4)
    mesh.segment((cx, cy, 0.12), (cx, cy, 0.50), 0.032, MECHANISM, sides=10)
    mesh.segment((cx, cy, 0.43), (cx, cy, 0.51), 0.038, metal, sides=10)
    mesh.ellipsoid(cx, cy, 0.495, 0.080, 0.080, 0.035, metal, sides=10, rings=4)
    for i in range(5):
        angle = math.tau * i / 5 + math.radians(18)
        ex, ey = cx + 0.39 * math.cos(angle), cy + 0.39 * math.sin(angle)
        mesh.segment((cx, cy, 0.105), (ex, ey, 0.065), 0.016, metal, sides=6)
        mesh.segment((ex, ey, 0.035), (ex, ey, 0.080), 0.013, hub, sides=8)
        mesh.box(ex - 0.016, ex + 0.016, ey - 0.016, ey + 0.016, 0, 0.020, rubber)
        mesh.ellipsoid(ex, ey, 0.031, 0.036, 0.036, 0.031, rubber, sides=10, rings=4)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != "shisan_rpd5_127":
        return None
    _textures(images, image, values)
    mesh = Mesh()
    cx, cy = 0.25, 0.04

    _base(mesh, cx, cy, METAL, RUBBER, HUB)
    _box(mesh, cx - 0.14, cx + 0.14, cy - 0.135, cy + 0.135, 0.49, 0.555, MECHANISM)
    mesh.segment(
        (cx - 0.11, cy - 0.11, 0.52), (cx + 0.11, cy + 0.11, 0.55), 0.018, METAL, 8
    )

    _support_frame(mesh, cx, cy, 0.53, METAL)
    for side in (-1, 1):
        x = cx + side * 0.19
        _box(mesh, x - 0.036, x + 0.036, cy - 0.095, cy + 0.145, 0.815, 0.855, ARM_PAD)

    _cushion(
        mesh,
        image,
        values,
        cx,
        cy,
        [
            (0.185, 0.213, 0.055, 0.535),
            (0.205, 0.235, 0.064, 0.565),
            (0.205, 0.235, 0.064, 0.655),
            (0.188, 0.213, 0.060, 0.685),
        ],
        UPHOLSTERY,
        MECHANISM,
    )
    _backrest(mesh, image, values, images, cx + 0.04, 0.665, -0.11, -0.25)

    for side in (-1, 1):
        x = cx + side * 0.09
        mesh.segment((x, cy - 0.11, 0.52), (x, -0.11, 0.73), 0.018, METAL, 8)
        mesh.segment((x, -0.11, 0.73), (x, -0.20, 0.89), 0.018, METAL, 8)

    mesh.smooth({UPHOLSTERY, PROJECTION, ARM_PAD})
    angle = 40
    radians = math.radians(angle)
    c, si = math.cos(radians), math.sin(radians)
    dx = cx - (cx * c - cy * si)
    dy = cy - (cx * si + cy * c)
    mesh = mesh.transformed(degrees=angle, dx=dx, dy=dy)
    for index, (points, material, uv) in enumerate(mesh.faces):
        points = [
            (cx + (x - cx) * 0.90 - 0.007, cy + (y - cy) * 0.90 - 0.053, z)
            for x, y, z in points
        ]
        if material == PROJECTION:
            if _projection_supported(points, image, values):
                uv = [_project_uv(p, values) for p in points]
            else:
                material = UPHOLSTERY
                uv = [(0, 0), (1, 0), (1, 1), (0, 1)][: len(points)]
        mesh.faces[index] = (points, material, uv)
    mesh.smooth({UPHOLSTERY, ARM_PAD})
    return (
        mesh,
        "Stars office swivel chair with rounded pale upholstery, paired armrests and support loops, reclined back pad, gas lift, five-spoke caster base, and real floor-contact wheels",
    )
