"""Physical Miku billiards tabletop from robin_decoration01_22."""

from __future__ import annotations

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_billiards_"
NAME = "robin_decoration01_22"
SURFACE_Z = (34.0 / 96.0) * 2.4494896
THICKNESS = 0.1295
SOURCE_XY_OFFSET = 0.10321225068912025
SOURCE_Z_OFFSET = 0.084272456
BALL_SOURCE_Z = 1.0588
BALL_RADIUS = 0.038
SOURCE_CAMERA = (0.519615, 0.69282, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)

# Centers are measured on the source's complete canvas. The group is a set of
# billiard balls scattered in the shallow playable bed, not a printed decal.
BALL_CENTERS = (
    (58.0, 147.5, "stripe"),
    (50.0, 151.5, "stripe"),
    (57.0, 151.5, "solid"),
    (65.0, 151.5, "solid"),
    (74.0, 152.0, "stripe"),
    (44.0, 156.0, "solid"),
    (52.0, 156.0, "stripe"),
    (60.0, 156.0, "solid"),
    (69.0, 156.0, "stripe"),
    (78.0, 156.0, "solid"),
    (48.0, 160.0, "stripe"),
    (56.0, 160.0, "solid"),
    (64.0, 160.0, "stripe"),
    (72.0, 160.0, "solid"),
    (80.0, 160.0, "stripe"),
    (64.0, 165.0, "solid"),
)


def _ball_radius(index):
    return 0.033 if index == 4 else 0.037 if index == 14 else BALL_RADIUS


def _point(x, y, z):
    return (float(x), float(y), float(z))


def _color_image(color):
    return Image.new("RGBA", (16, 16), tuple(color) + (255,))


def _material(images, name, color):
    key = PREFIX + name
    images.setdefault(key, _color_image(color))
    return key


def _restore_source(values, image):
    full = Image.new("RGBA", tuple(values[-2:]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    pixels = list(full.getdata())
    opaque = [pixel[:3] for pixel in pixels if pixel[3] >= 240]
    if not opaque:
        raise ValueError("Source art contains no opaque pixels")
    average = tuple(
        round(sum(pixel[i] for pixel in opaque) / len(opaque)) for i in range(3)
    )
    full.putdata(
        [pixel[:3] + (255,) if pixel[3] else average + (255,) for pixel in pixels]
    )
    return full


def _source_color(full, x, y, radius=2):
    region = full.crop(
        (
            round(x - radius),
            round(y - radius),
            round(x + radius + 1),
            round(y + radius + 1),
        )
    )
    pixels = [pixel[:3] for pixel in region.getdata()]
    return tuple(
        round(sum(pixel[i] for pixel in pixels) / len(pixels)) for i in range(3)
    )


def _projected_uv(point):
    x, y, z = point
    px = 64 + 64 * (x - y)
    py = 224 + 32 * (x + y) - 78.383666 * z
    return (
        max(0.0, min(1.0, (px - 0.5) / 127.0)),
        max(0.0, min(1.0, (py - 0.5) / 255.0)),
    )


def _source_material(images, full, shade):
    shade = round(shade / 0.05) * 0.05
    key = PREFIX + f"source_shade_{shade:.6f}"
    if key not in images:
        pixels = [
            tuple(min(255, round(channel / shade)) for channel in pixel[:3]) + (255,)
            for pixel in full.getdata()
        ]
        texture = Image.new("RGBA", full.size)
        texture.putdata(pixels)
        images[key] = texture
    return key


def _face(mesh, points, material, uv=None, normals=None):
    mesh.face(points, material, uv, normals)


def _quad(mesh, points, material, project_source=False):
    _face(mesh, points, material)


def _table_shell(mesh, materials, bounds, zbase, ztop, felt_z):
    x0, x1, y0, y1 = bounds
    inset_x, inset_y = 0.005, 0.005
    fx0, fx1 = x0 + inset_x, x1 - inset_x
    fy0, fy1 = y0 + inset_y, y1 - inset_y
    zstripe0, zstripe1 = zbase + 0.025, zbase + 0.045

    # One closed shell: full underside, four exterior walls, rail ring, well
    # walls, and a real felt floor at the bottom of the playing well.
    _quad(
        mesh,
        (
            _point(x0, y0, zbase),
            _point(x0, y1, zbase),
            _point(x1, y1, zbase),
            _point(x1, y0, zbase),
        ),
        materials["apron"],
    )
    wall_bands = (
        (zbase, zstripe0, materials["apron"]),
        (zstripe0, zstripe1, materials["teal"]),
        (zstripe1, ztop, materials["apron"]),
    )
    for za, zb, material in wall_bands:
        _quad(
            mesh,
            (
                _point(x0, y0, za),
                _point(x1, y0, za),
                _point(x1, y0, zb),
                _point(x0, y0, zb),
            ),
            material,
        )
        _quad(
            mesh,
            (
                _point(x1, y0, za),
                _point(x1, y1, za),
                _point(x1, y1, zb),
                _point(x1, y0, zb),
            ),
            material,
        )
        _quad(
            mesh,
            (
                _point(x1, y1, za),
                _point(x0, y1, za),
                _point(x0, y1, zb),
                _point(x1, y1, zb),
            ),
            material,
        )
        _quad(
            mesh,
            (
                _point(x0, y1, za),
                _point(x0, y0, za),
                _point(x0, y0, zb),
                _point(x0, y1, zb),
            ),
            material,
        )

    # Top rail and cushion ring around a shallow, genuinely recessed playing bed.
    _quad(
        mesh,
        (
            _point(x0, y0, ztop),
            _point(x1, y0, ztop),
            _point(fx1, fy0, ztop),
            _point(fx0, fy0, ztop),
        ),
        materials["rail"],
    )
    _quad(
        mesh,
        (
            _point(fx1, fy0, ztop),
            _point(x1, y0, ztop),
            _point(x1, y1, ztop),
            _point(fx1, fy1, ztop),
        ),
        materials["rail"],
    )
    _quad(
        mesh,
        (
            _point(fx0, fy1, ztop),
            _point(fx1, fy1, ztop),
            _point(x1, y1, ztop),
            _point(x0, y1, ztop),
        ),
        materials["rail"],
    )
    _quad(
        mesh,
        (
            _point(x0, y0, ztop),
            _point(fx0, fy0, ztop),
            _point(fx0, fy1, ztop),
            _point(x0, y1, ztop),
        ),
        materials["rail"],
    )

    # Inner cushion faces point into the open well; the bed closes its bottom.
    _quad(
        mesh,
        (
            _point(fx0, fy0, ztop),
            _point(fx1, fy0, ztop),
            _point(fx1, fy0, felt_z),
            _point(fx0, fy0, felt_z),
        ),
        materials["cushion"],
    )
    _quad(
        mesh,
        (
            _point(fx1, fy0, ztop),
            _point(fx1, fy1, ztop),
            _point(fx1, fy1, felt_z),
            _point(fx1, fy0, felt_z),
        ),
        materials["cushion"],
    )
    _quad(
        mesh,
        (
            _point(fx1, fy1, ztop),
            _point(fx0, fy1, ztop),
            _point(fx0, fy1, felt_z),
            _point(fx1, fy1, felt_z),
        ),
        materials["cushion"],
    )
    _quad(
        mesh,
        (
            _point(fx0, fy1, ztop),
            _point(fx0, fy0, ztop),
            _point(fx0, fy0, felt_z),
            _point(fx0, fy1, felt_z),
        ),
        materials["cushion"],
    )
    _quad(
        mesh,
        (
            _point(fx0, fy0, felt_z),
            _point(fx1, fy0, felt_z),
            _point(fx1, fy1, felt_z),
            _point(fx0, fy1, felt_z),
        ),
        materials["felt"],
    )
    return (fx0, fx1, fy0, fy1)


def _sphere(
    mesh,
    center,
    radius,
    material,
    stripe,
    white_material,
    source,
    images,
    segments=8,
    rings=5,
):
    cx, cy, cz = center
    rows = []
    for row in range(1, rings):
        phi = -math.pi / 2 + row * math.pi / rings
        rows.append(
            [
                (
                    cx + radius * math.cos(phi) * math.cos(i * math.tau / segments),
                    cy + radius * math.cos(phi) * math.sin(i * math.tau / segments),
                    cz + radius * math.sin(phi),
                )
                for i in range(segments)
            ]
        )
    south, north = (cx, cy, cz - radius), (cx, cy, cz + radius)
    triangles = []
    for i in range(segments):
        j = (i + 1) % segments
        triangles.append((south, rows[0][j], rows[0][i]))
        triangles.append((rows[-1][i], rows[-1][j], north))
    for lower, upper in zip(rows, rows[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            triangles.append((lower[i], lower[j], upper[j]))
            triangles.append((lower[i], upper[j], upper[i]))

    for triangle in triangles:
        points = list(triangle)
        a = tuple(points[1][k] - points[0][k] for k in range(3))
        b = tuple(points[2][k] - points[0][k] for k in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        centroid = tuple(sum(point[k] for point in points) / 3 for k in range(3))
        if sum(normal[k] * (centroid[k] - (cx, cy, cz)[k]) for k in range(3)) < 0:
            points[1], points[2] = points[2], points[1]
            normal = tuple(-value for value in normal)
        length = math.sqrt(sum(value * value for value in normal))
        face_normal = tuple(value / length for value in normal)
        vertex_normals = []
        for x, y, z in points:
            n = (
                (x - cx) / (radius * radius),
                (y - cy) / (radius * radius),
                (z - cz) / (radius * radius),
            )
            nlen = math.sqrt(sum(value * value for value in n))
            vertex_normals.append(tuple(value / nlen for value in n))
        average = tuple(sum(v[k] for v in vertex_normals) / 3 for k in range(3))
        if sum(face_normal[k] * SOURCE_CAMERA[k] for k in range(3)) > 0.025:
            shade = 0.65 + 0.35 * max(0.0, sum(average[k] * LIGHT[k] for k in range(3)))
            face_material = _source_material(images, source, shade)
            uv = [_projected_uv(point) for point in points]
        elif stripe:
            if abs(centroid[2] - cz) < radius * 0.22:
                face_material, uv = material, None
            else:
                face_material, uv = white_material, None
        else:
            face_material, uv = material, None
        _face(mesh, points, face_material, uv, vertex_normals)


def _ball_position(px, py, source_z):
    d = (px - 64.0) / 64.0
    s = (py - 224.0 + 78.383666 * source_z) / 32.0
    x_source, y_source = (d + s) / 2, (s - d) / 2
    return (
        x_source - SOURCE_XY_OFFSET,
        y_source - SOURCE_XY_OFFSET,
        source_z - SOURCE_Z_OFFSET,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != NAME:
        return None
    if props.get("CustomName") != "Miku Billiards" or props.get("Surface") != "34":
        raise ValueError("Unexpected Miku billiards source properties")
    full = _restore_source(values, image)
    finish_samples = {
        "apron": _source_color(full, 64, 174),
        "teal": _source_color(full, 32, 158, radius=0),
        "rail": _source_color(full, 64, 144),
        "cushion": _source_color(full, 48, 145),
        "felt": _source_color(full, 64, 147),
    }
    materials = {
        key: _material(images, key, color) for key, color in finish_samples.items()
    }
    white_material = _material(
        images, "ball_white", _source_color(full, 58, 148, radius=0)
    )

    x0, x1 = -0.11503975, 0.35961525
    y0, y1 = -0.05503725, 0.43521275
    zbase = SURFACE_Z
    ztop = zbase + THICKNESS
    felt_z = BALL_SOURCE_Z - SOURCE_Z_OFFSET - BALL_RADIUS
    bounds = (x0, x1, y0, y1)
    mesh = Mesh()
    field = _table_shell(mesh, materials, bounds, zbase, ztop, felt_z)

    for index, (px, py, style) in enumerate(BALL_CENTERS):
        radius = _ball_radius(index)
        source_z = felt_z + radius + SOURCE_Z_OFFSET
        x, y, _ = _ball_position(px, py, source_z)
        clearance = min(x - field[0], field[1] - x, y - field[2], field[3] - y)
        if clearance + 1e-6 < radius:
            raise ValueError(f"Ball {index} intersects an actual cushion wall")
        for other_index, (other_px, other_py, _) in enumerate(BALL_CENTERS[:index]):
            other_radius = _ball_radius(other_index)
            other_z = felt_z + other_radius + SOURCE_Z_OFFSET
            other_x, other_y, other_center_z = _ball_position(
                other_px, other_py, other_z
            )
            distance = math.dist(
                (x, y, felt_z + radius), (other_x, other_y, other_center_z)
            )
            if distance + 1e-6 < radius + other_radius:
                raise ValueError(f"Ball {index} intersects ball {other_index}")
        color = _source_color(full, px, py)
        ball_material = _material(images, f"ball_{index:02d}", color)
        _sphere(
            mesh,
            (x, y, felt_z + radius),
            radius,
            ball_material,
            style == "stripe",
            white_material,
            full,
            images,
        )

    description = (
        "Estate 39 Miku billiards: closed inset-felt tabletop, four finite rails, "
        "source-sampled top and apron finishes and 16 individually "
        "supported round balls"
    )
    return mesh, description
