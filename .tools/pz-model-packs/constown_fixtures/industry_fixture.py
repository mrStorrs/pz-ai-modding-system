"""Source-fitted industrial column enclosure for pineville_industry_40."""

import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh


NAME = "pineville_industry_40"
OWNER = "Constown42"
ART_HASH = "83a0cceb77fd799770ac4182d13a26b8af74f6dd1c2cf0ac3b5402bebbf823ec"
MATERIAL = "constown_industry_fixture"
CAMERA = (0.519615, 0.69282, 0.5)
POST_CX = -0.453125
POST_CY = 0.03125
FOOT_CX = -0.44921875
FOOT_CY = 0.02734375
SHOULDER_CX = -0.453125
SHOULDER_CY = 0.03125
HEAD_CX = -0.4453125
HEAD_CY = 0.0234375


def _projection(point):
    x, y, z = point
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)


def _uv(point, width, height):
    x, y = _projection(point)
    return ((x - 0.5) / (width - 1), (y - 0.5) / (height - 1))


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _normal(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(_dot(n, n))
    if length <= 1e-12:
        raise ValueError("Degenerate industrial fixture face")
    return tuple(value / length for value in n)


def _outline(cx, cy, hx, hy, chamfer, z):
    offsets = (
        (-hx + chamfer, -hy),
        (hx - chamfer, -hy),
        (hx, -hy + chamfer),
        (hx, hy - chamfer),
        (hx - chamfer, hy),
        (-hx + chamfer, hy),
        (-hx, hy - chamfer),
        (-hx, -hy + chamfer),
    )
    return [(cx + x, cy + y, z) for x, y in offsets]


def _add_surface(mesh, points, source_key, metal_key, source_size):
    normal = _normal(points)
    source_facing = _dot(normal, CAMERA) > 0.02
    material = source_key if source_facing else metal_key
    uv = (
        [_uv(point, *source_size) for point in points]
        if source_facing
        else [(0.5, 0.5)] * len(points)
    )
    mesh.face(points, material, uv)


def _loft(mesh, rings, source_key, metal_key, source_size):
    for lower, upper in zip(rings, rings[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            _add_surface(
                mesh,
                [lower[i], lower[j], upper[j], upper[i]],
                source_key,
                metal_key,
                source_size,
            )
    _add_surface(mesh, list(reversed(rings[0])), source_key, metal_key, source_size)
    _add_surface(mesh, rings[-1], source_key, metal_key, source_size)


def _box(mesh, bounds, source_key, metal_key, source_size):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for face in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _add_surface(mesh, list(face), source_key, metal_key, source_size)


def _mounted_latch(
    mesh, z0, z1, y0, y1, x_at_z, thickness, source_key, metal_key, source_size
):
    back = [(x_at_z(z), y, z) for z, y in ((z0, y0), (z0, y1), (z1, y1), (z1, y0))]
    front = [(point[0] + thickness, point[1], point[2]) for point in back]
    faces = (
        (list(reversed(back)), source_key, metal_key),
        (front, source_key, metal_key),
        ([back[0], back[1], front[1], front[0]], source_key, metal_key),
        ([back[1], back[2], front[2], front[1]], source_key, metal_key),
        ([back[2], back[3], front[3], front[2]], source_key, metal_key),
        ([back[3], back[0], front[0], front[3]], source_key, metal_key),
    )
    solid_center = tuple(sum(point[i] for point in back + front) / 8 for i in range(3))
    for points, face_source, face_metal in faces:
        normal = _normal(points)
        face_center = tuple(
            sum(point[i] for point in points) / len(points) for i in range(3)
        )
        outward = tuple(face_center[i] - solid_center[i] for i in range(3))
        if _dot(normal, outward) <= 0:
            points = list(reversed(points))
        _add_surface(mesh, list(points), face_source, face_metal, source_size)


def _opaque_source(canvas):
    samples = [p[:3] for p in canvas.getdata() if p[3] >= 200]
    base = tuple(sorted(channel)[len(channel) // 2] for channel in zip(*samples))
    result = Image.new("RGBA", canvas.size, base + (255,))
    result.alpha_composite(canvas)
    return result, base


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("Exact Constown source art is required")
    source_values, crop = source_art[name]
    if list(source_values) != list(values) or tuple(values[6:8]) != (128, 256):
        raise ValueError("Audited source metadata/canvas changed")
    digest = hashlib.sha256(
        json.dumps(values[2:]).encode() + crop.convert("RGBa").tobytes()
    ).hexdigest()
    if digest != ART_HASH:
        raise ValueError("Constown source art hash changed")
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(crop, (values[4], values[5]))
    source_image, base = _opaque_source(canvas)
    source_key = MATERIAL + "_pineville_industry_40_S"
    metal_key = MATERIAL + "_sampled_metal"
    images[source_key] = source_image
    images[metal_key] = Image.new("RGBA", (4, 4), base + (255,))

    mesh = Mesh()
    rings = [
        _outline(FOOT_CX, FOOT_CY, 0.045, 0.050, 0.008, 0.000),
        _outline(POST_CX, POST_CY, 0.040, 0.044, 0.006, 0.018),
        _outline(POST_CX, POST_CY, 0.039, 0.039, 0.005, 0.035),
        _outline(POST_CX, POST_CY, 0.039, 0.039, 0.005, 0.680),
        _outline(SHOULDER_CX, SHOULDER_CY, 0.047, 0.074, 0.008, 0.820),
        _outline(HEAD_CX, HEAD_CY, 0.059, 0.104, 0.008, 0.940),
        _outline(HEAD_CX, HEAD_CY, 0.059, 0.104, 0.008, 1.145),
        _outline(HEAD_CX, HEAD_CY, 0.053, 0.098, 0.006, 1.170),
    ]
    _loft(mesh, rings, source_key, metal_key, canvas.size)

    front_x = HEAD_CX + 0.059
    panel_bounds = (
        front_x - 0.001,
        front_x + 0.006,
        HEAD_CY - 0.082,
        HEAD_CY + 0.082,
        0.958,
        1.128,
    )
    _box(mesh, panel_bounds, source_key, metal_key, canvas.size)

    latch_y = HEAD_CY + 0.055
    latch_z = 0.804

    def latch_surface_x(z):
        transition = (z - 0.680) / (0.820 - 0.680)
        return (POST_CX + 0.039) * (1 - transition) + (SHOULDER_CX + 0.047) * transition

    _mounted_latch(
        mesh,
        latch_z - 0.014,
        latch_z + 0.014,
        latch_y - 0.009,
        latch_y + 0.009,
        latch_surface_x,
        0.010,
        source_key,
        metal_key,
        canvas.size,
    )
    return (
        mesh,
        "closed tapered electrical/instrument cabinet on a grounded chamfered column",
    )
