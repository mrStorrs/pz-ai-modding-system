"""Source-shaped finite stack of closed books for ESHF_books sculpture."""

from collections import deque
import math

from PIL import Image

from model_geometry import Mesh


NAME = "HavenFall-decorate-01_80"
PREFIX = "hf_books_sculpture80_"
CAMERA_Z = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
LENGTH_SCALE = 0.82
DEPTH_SCALE = 0.58
HEIGHT_SCALE = 1.0
DIAGONAL = -0.02
SCREEN_U_SHIFT = 1.0
LAYER_LENGTH_FACTORS = (1.30, 0.88, 1.17, 1.00, 0.98, 1.10, 0.87, 1.00, 1.00, 0.67)
LAYER_U_ADJUSTMENTS = (-2, 0, 3, 0, 0, 0, -4, 0, 0, 1)
LAYERS = [
    # z0, z1, cover length, cover depth, source-facing U shift, yaw degrees, source sample row
    (0.000, 0.190, 0.570, 0.265, 0, 0, 165),
    (0.170, 0.410, 0.595, 0.255, 0, -42, 148),
    (0.390, 0.590, 0.535, 0.225, -2, -51, 137),
    (0.570, 0.860, 0.610, 0.245, -1, -44, 119),
    (0.840, 1.035, 0.565, 0.245, -1, -48, 99),
    (1.015, 1.345, 0.605, 0.255, 0, -40, 78),
    (1.325, 1.555, 0.575, 0.265, 1, -49, 60),
    (1.535, 1.735, 0.520, 0.230, 0, -43, 46),
    (1.715, 1.990, 0.555, 0.245, -1, -40, 29),
    (1.970, 2.155, 0.485, 0.205, 4, -43, 9),
]
LAYER_DEPTH_FACTORS = (0.75, 1.0, 1.0, 1.0, 1.0, 0.75, 1.0, 1.0, 1.0, 1.0)
LAYER_DIAGONAL_ADJUSTMENTS = (-0.25,) + (0.0,) * (len(LAYERS) - 1)


def _project(points):
    return [
        (
            (64 + 64 * (x - y)) / 128,
            (224 + 32 * (x + y) - CAMERA_Z * z) / 256,
        )
        for x, y, z in points
    ]


def _local_uv(points):
    spans = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    axes = sorted(range(3), key=lambda i: spans[i], reverse=True)[:2]
    low = [min(p[i] for p in points) for i in axes]
    width = [max(spans[i], 1e-8) for i in axes]
    return [
        tuple(
            max(0.0, min(1.0, (p[a] - lo) / size))
            for a, lo, size in zip(axes, low, width)
        )
        for p in points
    ]


def _face(mesh, points, outward, source_key, hidden_key):
    points = list(points)
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(normal[i] * outward[i] for i in range(3)) < 0:
        points.reverse()
    source_facing = sum(outward[i] * CAMERA[i] for i in range(3)) > 1e-7
    mesh.face(
        points,
        source_key if source_facing else hidden_key,
        _project(points) if source_facing else _local_uv(points),
    )


def _opaque_canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (105, 79, 55, 255))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    rgba = canvas.load()
    queue = deque()
    for y in range(canvas.height):
        for x in range(canvas.width):
            if rgba[x, y][3] >= 128:
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        pixel = rgba[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= nx < canvas.width
                and 0 <= ny < canvas.height
                and rgba[nx, ny][3] < 128
            ):
                rgba[nx, ny] = (pixel[0], pixel[1], pixel[2], 255)
                queue.append((nx, ny))
    return canvas


def _source_materials(name, values, image, images):
    base = _opaque_canvas(values, image)
    result = {}
    for suffix, exposure in (("side", 1.20), ("top", 1.05)):
        key = PREFIX + "source_" + name + "_" + suffix
        if key not in images:
            rgb = base.convert("RGB").point(
                lambda value: min(255, round(value * exposure))
            )
            images[key] = Image.merge(
                "RGBA", (*rgb.split(), Image.new("L", (128, 256), 255))
            )
        result[suffix] = key
    return result


def _hidden_material(name, image, images, layer_index, sample_y):
    key = PREFIX + f"hidden_{name}_{str(layer_index).zfill(2)}"
    if key not in images:
        rgba = image.convert("RGBA")
        candidates = [
            rgba.getpixel((x, y))[:3]
            for y in range(max(0, sample_y - 5), min(rgba.height, sample_y + 6))
            for x in range(
                max(0, rgba.width // 2 - 5), min(rgba.width, rgba.width // 2 + 6)
            )
            if rgba.getpixel((x, y))[3] >= 200
        ]
        if not candidates:
            candidates = [(122, 83, 49)]
        color = tuple(
            sorted(p[i] for p in candidates)[len(candidates) // 2] for i in range(3)
        )
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def _outline(length, depth, chamfer, angle, center, z):
    radius = min(chamfer, depth * 0.48)
    corners = (
        (length / 2 - radius, -depth / 2 + radius, -90),
        (length / 2 - radius, depth / 2 - radius, 0),
        (-length / 2 + radius, depth / 2 - radius, 90),
        (-length / 2 + radius, -depth / 2 + radius, 180),
    )
    points = [
        (
            cx + radius * math.cos(math.radians(start + step * 30)),
            cy + radius * math.sin(math.radians(start + step * 30)),
        )
        for cx, cy, start in corners
        for step in range(3)
    ]
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return [
        (center[0] + x * c - y * s, center[1] + x * s + y * c, z) for x, y in points
    ]


def _book(mesh, row, layer_index, center, name, source_keys, hidden_key):
    z0, z1, length, depth, _, angle, _ = row
    z0, z1 = z0 * HEIGHT_SCALE, z1 * HEIGHT_SCALE
    length = length * LENGTH_SCALE * LAYER_LENGTH_FACTORS[layer_index]
    depth *= DEPTH_SCALE * LAYER_DEPTH_FACTORS[layer_index]
    bevel = min(0.024, length * 0.045, depth * 0.12)
    cover = min(0.016, (z1 - z0) * 0.11)
    rings = [
        (z0, length, depth),
        (z0 + cover, length - 0.026, depth - 0.018),
        (z1 - cover, length - 0.026, depth - 0.018),
        (z1, length, depth),
    ]
    outlines = [_outline(w, d, bevel, angle, center, z) for z, w, d in rings]
    for low, high in zip(outlines, outlines[1:]):
        for i in range(len(low)):
            j = (i + 1) % len(low)
            dx, dy = low[j][0] - low[i][0], low[j][1] - low[i][1]
            _face(
                mesh,
                (low[i], low[j], high[j], high[i]),
                (dy, -dx, 0),
                source_keys["side"],
                hidden_key,
            )
    _face(mesh, list(reversed(outlines[0])), (0, 0, -1), source_keys["top"], hidden_key)
    _face(mesh, outlines[-1], (0, 0, 1), source_keys["top"], hidden_key)


def _scroll(mesh, center, angle_degrees, top_height, name, source_keys, hidden_key):
    angle = math.radians(angle_degrees)
    long_axis = (math.cos(angle), math.sin(angle), 0.0)
    depth_axis = (-math.sin(angle), math.cos(angle), 0.0)
    origin = (
        center[0] - long_axis[0] * 0.105 + depth_axis[0] * 0.075,
        center[1] - long_axis[1] * 0.105 + depth_axis[1] * 0.020,
        top_height + 0.024,
    )
    length, outer_radius, inner_radius, sides = 0.13, 0.034, 0.017, 10

    def ring(t, radius):
        return [
            tuple(
                origin[k]
                + long_axis[k] * t
                + radius
                * (
                    depth_axis[k] * math.cos(i * math.tau / sides)
                    + (1.0 if k == 2 else 0.0) * math.sin(i * math.tau / sides)
                )
                for k in range(3)
            )
            for i in range(sides)
        ]

    outer0, outer1 = ring(-length / 2, outer_radius), ring(length / 2, outer_radius)
    inner0, inner1 = ring(-length / 2, inner_radius), ring(length / 2, inner_radius)
    for i in range(sides):
        j = (i + 1) % sides
        radial = tuple(
            depth_axis[k] * math.cos((i + 0.5) * math.tau / sides)
            + (1.0 if k == 2 else 0.0) * math.sin((i + 0.5) * math.tau / sides)
            for k in range(3)
        )
        _face(
            mesh,
            (outer0[i], outer0[j], outer1[j], outer1[i]),
            radial,
            source_keys["side"],
            hidden_key,
        )
        _face(
            mesh,
            (inner1[i], inner1[j], inner0[j], inner0[i]),
            tuple(-v for v in radial),
            source_keys["side"],
            hidden_key,
        )
        _face(
            mesh,
            (outer0[i], inner0[i], inner0[j], outer0[j]),
            tuple(-v for v in long_axis),
            source_keys["side"],
            hidden_key,
        )
        _face(
            mesh,
            (outer1[i], outer1[j], inner1[j], inner1[i]),
            long_axis,
            source_keys["side"],
            hidden_key,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if (
        owner != "HavenFall"
        or name != NAME
        or props.get("CustomName") != "ESHF_books sculpture"
    ):
        return None
    source_keys = _source_materials(name, values, image, images)
    mesh = Mesh()
    diagonal = DIAGONAL
    for index, row in enumerate(LAYERS):
        z0, z1, length, depth, source_u, angle, sample_y = row
        u_offset = (source_u + SCREEN_U_SHIFT + LAYER_U_ADJUSTMENTS[index]) / 64
        diagonal_offset = diagonal + LAYER_DIAGONAL_ADJUSTMENTS[index]
        center = ((diagonal_offset + u_offset) / 2, (diagonal_offset - u_offset) / 2)
        hidden = _hidden_material(name, image, images, index, sample_y)
        _book(mesh, row, index, center, name, source_keys, hidden)
    top = LAYERS[-1]
    top_u = (top[4] + SCREEN_U_SHIFT + LAYER_U_ADJUSTMENTS[-1]) / 64
    top_center = ((diagonal + top_u) / 2, (diagonal - top_u) / 2)
    scroll_hidden = _hidden_material(name, image, images, "scroll", 9)
    _scroll(
        mesh,
        top_center,
        top[5],
        top[1] * HEIGHT_SCALE,
        name,
        source_keys,
        scroll_hidden,
    )
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "Finite ten-book stack sculpture with separate rounded cover/page profiles and a rolled-paper detail on the top book",
    )
