"""Closed wall-mounted electrical control cabinet for RaccoonCityB42."""

from PIL import Image

from model_geometry import Mesh


NAMES = ("shisan_rpd5_22", "shisan_rpd5_23")
ANGLES = {"S": 0, "E": 270}
SOURCES = {"S": "shisan_rpd5_22", "E": "shisan_rpd5_23"}


def _material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def _source_texture(images, facing, source_entry, color):
    key = "boiler_device5_source_" + facing.lower()
    if key not in images:
        values, artwork = source_entry
        canvas_size = (values[-2], values[-1])
        base = Image.new("RGBA", canvas_size, color + (255,))
        base.alpha_composite(artwork, (values[4], values[5]))
        images[key] = base
    return key


def _outline(back_half_width, front_half_width, back, front, bevel):
    return [
        (-back_half_width + bevel, back),
        (back_half_width - bevel, back),
        (back_half_width, back + bevel),
        (front_half_width, front - bevel),
        (front_half_width - bevel, front),
        (-front_half_width + bevel, front),
        (-front_half_width, front - bevel),
        (-back_half_width, back + bevel),
    ]


def _project_uv(point, values):
    _, _, width, height, ox, oy, original_width, original_height = values
    scale = 1 if (original_width, original_height) == (64, 128) else 2
    x, y, z = point
    px = (32 * scale * (x - y) + original_width / 2 - ox - 0.5) / (width - 1)
    py = (
        original_height
        - 16 * scale
        + 16 * scale * (x + y)
        - 39.191833 * scale * z
        - oy
        - 0.5
    ) / (height - 1)
    return px, py


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _cabinet(body):
    levels = [
        (1.07, 0.3275, -0.470, -0.195, 0.012),
        (1.09, 0.3375, -0.470, -0.185, 0.012),
        (1.515, 0.3375, -0.470, -0.185, 0.012),
        (1.535, 0.3500, -0.470, -0.165, 0.012),
        (1.565, 0.3500, -0.470, -0.165, 0.012),
        (1.585, 0.3375, -0.470, -0.185, 0.012),
        (2.095, 0.3375, -0.470, -0.185, 0.012),
        (2.120, 0.3440, -0.470, -0.178, 0.012),
    ]
    mesh = Mesh()
    rings = [
        [(x, y, z) for x, y in _outline(width + 0.020, width, back, front, bevel)]
        for z, width, back, front, bevel in levels
    ]
    mesh.face(rings[0][::-1], body)
    for lower, upper in zip(rings, rings[1:]):
        for index in range(len(lower)):
            following = (index + 1) % len(lower)
            mesh.face(
                [lower[index], lower[following], upper[following], upper[index]],
                body,
            )
    mesh.face(rings[-1], body)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing not in ANGLES:
        raise ValueError(f"Unexpected Device5 facing for {name}: {facing}")
    if source_art is None or SOURCES[facing] not in source_art:
        raise ValueError("Device5 finish requires both original orthogonal views")

    samples = []
    for source_name, bounds in (
        ("shisan_rpd5_22", (53, 29, 64, 94)),
        ("shisan_rpd5_23", (3, 37, 14, 55)),
    ):
        source = source_art[source_name][1]
        x0, y0, x1, y1 = bounds
        samples.extend(
            source.getpixel((x, y))[:3]
            for y in range(y0, y1)
            for x in range(x0, x1)
            if source.getpixel((x, y))[3] > 200
        )
    samples.sort(key=lambda color: color[0])
    body_color = tuple(
        sorted(c[i] for c in samples)[len(samples) // 2] for i in range(3)
    )
    body = _material(images, "boiler_device5_enamel", body_color)
    source_entry = source_art[SOURCES[facing]]
    source = _source_texture(images, facing, source_entry, body_color)
    texture_values = (
        0,
        0,
        source_entry[0][-2],
        source_entry[0][-1],
        0,
        0,
        source_entry[0][-2],
        source_entry[0][-1],
    )

    mesh = _cabinet(body)
    body_face_count = len(mesh.faces)
    for x in (-0.25, 0.25):
        for z in (1.20, 1.95):
            mesh.box(x - 0.02, x + 0.02, -0.5, -0.469, z - 0.02, z + 0.02, body)
    mesh = mesh.transformed(ANGLES[facing])
    view = (0.58, 0.58, 0.0)
    textured = []
    for face_index, (points, material, uv) in enumerate(mesh.faces):
        normal = _normal(points)
        visible = normal[0] * view[0] + normal[1] * view[1] > 1e-8 or normal[2] > 1e-8
        projected = [_project_uv(point, texture_values) for point in points]
        in_bounds = all(
            -1e-8 <= u <= 1 + 1e-8 and -1e-8 <= v <= 1 + 1e-8 for u, v in projected
        )
        if face_index < body_face_count and visible and in_bounds:
            textured.append((points, source, projected))
        else:
            textured.append((points, material, uv))
    mesh.faces = textured
    return (
        mesh,
        "Closed two-bay ivory electrical control cabinet with source-matched front panels, weathered brown trim, plain side, and direct north/west wall support",
    )
