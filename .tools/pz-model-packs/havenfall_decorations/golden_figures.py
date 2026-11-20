"""Finite source-fitted gold sculpture models for HavenFall."""

import itertools
import math
import statistics

from model_geometry import Mesh
from PIL import Image

NAMES = ("HavenFall-decorate-01_69", "HavenFall-decorate-01_116")
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
BUCKETS = {
    "cam": (0.6123724357, 0.6123724357, 0.5),
    "x": (1.0, 0.0, 0.0),
    "y": (0.0, 1.0, 0.0),
    "z": (0.0, 0.0, 1.0),
    "xy": (0.70710678, 0.70710678, 0.0),
    "xz": (0.4472136, 0.0, 0.89442719),
    "yz": (0.0, 0.4472136, 0.89442719),
}
K = 78.383666
TRIANGLE_BUDGET = 5000


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(_dot(n, n))
    if length < 1e-12:
        raise ValueError("Degenerate sculpture face")
    return tuple(v / length for v in n)


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _local_uv(points, normal):
    axis = max(range(3), key=lambda i: abs(normal[i]))
    coords = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[axis]
    a, b = coords
    lo_a, hi_a = min(p[a] for p in points), max(p[a] for p in points)
    lo_b, hi_b = min(p[b] for p in points), max(p[b] for p in points)
    return [
        (
            0.5 if hi_a - lo_a < 1e-9 else (p[a] - lo_a) / (hi_a - lo_a),
            0.5 if hi_b - lo_b < 1e-9 else (p[b] - lo_b) / (hi_b - lo_b),
        )
        for p in points
    ]


def _lathe(mesh, center, profile, material, sides=16):
    cx, cy = center
    rings = [
        [
            (
                cx + rx * math.cos(i * math.tau / sides),
                cy + ry * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, rx, ry in profile
    ]
    mesh.face(list(reversed(rings[0])), material)
    for bottom, top in itertools.pairwise(rings):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face((bottom[i], bottom[j], top[j], top[i]), material)
    mesh.face(rings[-1], material)


def _lathe_diagonal(mesh, center, profile, material, sides=16):
    cx, cy = center
    rings = [
        [
            (
                cx
                + (
                    rd * math.cos(i * math.tau / sides)
                    - rw * math.sin(i * math.tau / sides)
                )
                / math.sqrt(2),
                cy
                + (
                    rd * math.cos(i * math.tau / sides)
                    + rw * math.sin(i * math.tau / sides)
                )
                / math.sqrt(2),
                z,
            )
            for i in range(sides)
        ]
        for z, rd, rw in profile
    ]
    mesh.face(list(reversed(rings[0])), material)
    for bottom, top in itertools.pairwise(rings):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face((bottom[i], bottom[j], top[j], top[i]), material)
    mesh.face(rings[-1], material)


def _ellipsoid(
    mesh, center, radii, material="form", sides=16, rings=8, screen_shift=0.0
):
    start = len(mesh.faces)
    mesh.ellipsoid(*center, *radii, material, sides=sides, rings=rings)
    if screen_shift:
        dx, dy = -screen_shift / 128.0, screen_shift / 128.0
        for index in range(start, len(mesh.faces)):
            points, face_material, uv = mesh.faces[index]
            mesh.faces[index] = (
                [(x + dx, y + dy, z) for x, y, z in points],
                face_material,
                uv,
            )


def _shape_scale(mesh, center, horizontal, vertical):
    cx, cy = center
    mesh.faces = [
        (
            [
                (
                    cx + (p[0] - cx) * horizontal,
                    cy + (p[1] - cy) * horizontal,
                    p[2] * vertical,
                )
                for p in points
            ],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]


def _surface_image(values, crop, image, name, images):
    opaque = [p[:3] for p in image.convert("RGBA").getdata() if p[3] > 240]
    base = tuple(int(statistics.median(p[i] for p in opaque)) for i in range(3))
    full = Image.new("RGBA", (values[6], values[7]), base + (255,))
    full.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    prefix = "hf_golden_" + name.rsplit("_", 1)[1]
    for bucket, n in BUCKETS.items():
        shade = 0.65 + 0.35 * max(0.0, _dot(n, LIGHT))
        key = prefix + "_source_" + bucket
        corrected = Image.new("RGBA", full.size)
        src, dst = full.load(), corrected.load()
        clipped = 0
        for y in range(full.height):
            for x in range(full.width):
                r, g, b, _ = src[x, y]
                raw = (r / shade, g / shade, b / shade)
                clipped += sum(c > 255 for c in raw)
                dst[x, y] = tuple(min(255, round(c)) for c in raw) + (255,)
        images[key] = corrected
    gold = prefix + "_gold"
    images[gold] = Image.new("RGBA", (8, 8), base + (255,))
    return prefix, gold, base


def _add_69(mesh, offset):
    ox, oy = offset
    center = (ox - 0.08, oy + 0.08)
    _lathe_diagonal(
        mesh,
        center,
        (
            (0.0, 0.04, 0.03),
            (0.025, 0.34, 0.17),
            (0.065, 0.34, 0.17),
            (0.105, 0.29, 0.15),
            (0.14, 0.21, 0.12),
        ),
        "hard",
    )
    _ellipsoid(mesh, (ox, oy + 0.018, 0.205), (0.16, 0.12, 0.06), "form")
    _ellipsoid(mesh, (ox, oy + 0.055, 0.27), (0.295, 0.215, 0.12), "form")
    _ellipsoid(
        mesh, (ox - 0.14, oy + 0.22, 0.40), (0.15, 0.12, 0.25), "form", screen_shift=10
    )
    _ellipsoid(
        mesh, (ox + 0.29, oy - 0.035, 0.25), (0.26, 0.17, 0.13), "form", screen_shift=10
    )
    _ellipsoid(
        mesh, (ox, oy - 0.025, 0.56), (0.235, 0.195, 0.285), "form", screen_shift=2
    )
    _ellipsoid(mesh, (ox, oy + 0.115, 0.56), (0.19, 0.15, 0.18), "form", screen_shift=2)
    _ellipsoid(
        mesh, (ox - 0.06, oy - 0.012, 0.75), (0.16, 0.14, 0.15), "form", screen_shift=2
    )
    head_x = ox - 0.18
    head_z = 0.85
    _ellipsoid(mesh, (head_x, oy - 0.005, 0.77), (0.085, 0.075, 0.085), "form")
    for side in (-1, 1):
        if side < 0:
            _ellipsoid(
                mesh,
                (ox - 0.25, oy + 0.025, 0.59),
                (0.12, 0.13, 0.195),
                "form",
                screen_shift=2,
            )
            _ellipsoid(mesh, (ox - 0.30, oy + 0.095, 0.43), (0.115, 0.13, 0.14), "form")
        else:
            _ellipsoid(
                mesh,
                (ox + 0.27, oy + 0.025, 0.59),
                (0.11, 0.13, 0.195),
                "form",
                screen_shift=2,
            )
            _ellipsoid(mesh, (ox + 0.34, oy + 0.095, 0.43), (0.12, 0.13, 0.15), "form")
        _ellipsoid(
            mesh,
            (ox + side * 0.205, oy + 0.19, 0.335),
            (0.09, 0.075, 0.052),
            "form",
            screen_shift=-9,
        )
        _ellipsoid(
            mesh,
            (ox + side * 0.205, oy + 0.225, 0.355),
            (0.045, 0.052, 0.029),
            "form",
            12,
            6,
            -9,
        )
        _ellipsoid(
            mesh,
            (head_x + side * 0.10, oy + 0.005, 0.86),
            (0.032, 0.04, 0.052),
            "form",
            12,
            6,
            -4,
        )
    _ellipsoid(
        mesh,
        (head_x, oy + 0.01, head_z + 0.04),
        (0.115, 0.10, 0.18),
        "form",
        screen_shift=-1,
    )
    _ellipsoid(
        mesh, (head_x, oy + 0.104, 0.87), (0.019, 0.025, 0.034), "form", 12, 6, -2
    )
    _ellipsoid(
        mesh, (head_x, oy + 0.102, 0.835), (0.012, 0.018, 0.009), "form", 12, 6, -2
    )
    for side in (-1, 1):
        _ellipsoid(
            mesh,
            (ox + side * 0.14, oy + 0.24, 0.245),
            (0.105, 0.045, 0.035),
            "form",
            12,
            6,
        )


def _add_116(mesh, offset):
    ox, oy = offset
    _lathe(
        mesh,
        (ox, oy),
        (
            (0.0, 0.345, 0.335),
            (0.035, 0.365, 0.35),
            (0.085, 0.365, 0.35),
            (0.105, 0.335, 0.32),
            (0.145, 0.335, 0.32),
            (0.18, 0.305, 0.29),
            (0.215, 0.315, 0.30),
            (0.275, 0.315, 0.30),
            (0.305, 0.285, 0.27),
            (0.355, 0.285, 0.27),
            (0.39, 0.255, 0.245),
            (0.43, 0.255, 0.245),
        ),
        "hard",
        20,
    )
    _ellipsoid(mesh, (ox, oy + 0.035, 0.565), (0.275, 0.235, 0.17), "form")
    for side in (-1, 1):
        _ellipsoid(
            mesh, (ox + side * 0.205, oy + 0.18, 0.67), (0.17, 0.16, 0.13), "form"
        )
    _ellipsoid(mesh, (ox, oy + 0.045, 0.72), (0.25, 0.21, 0.27), "form")
    _ellipsoid(mesh, (ox, oy - 0.025, 1.30), (0.245, 0.21, 0.50), "form")
    _ellipsoid(mesh, (ox, oy + 0.13, 1.38), (0.205, 0.16, 0.34), "form")
    _ellipsoid(mesh, (ox, oy - 0.01, 1.78), (0.25, 0.20, 0.24), "form")
    for side in (-1, 1):
        _ellipsoid(
            mesh, (ox + side * 0.27, oy + 0.045, 1.60), (0.095, 0.12, 0.31), "form"
        )
        _ellipsoid(
            mesh, (ox + side * 0.23, oy + 0.17, 1.18), (0.10, 0.11, 0.29), "form"
        )
        _ellipsoid(
            mesh, (ox + side * 0.13, oy + 0.25, 1.04), (0.12, 0.09, 0.07), "form"
        )
    _ellipsoid(mesh, (ox - 0.29, oy + 0.14, 1.03), (0.11, 0.13, 0.31), "form")
    _ellipsoid(mesh, (ox + 0.25, oy - 0.02, 1.22), (0.16, 0.13, 0.36), "form")
    head_x = ox + 0.09
    _ellipsoid(mesh, (head_x, oy - 0.01, 2.28), (0.114, 0.103, 0.28), "form")
    for side in (-1, 1):
        _ellipsoid(
            mesh,
            (head_x + side * 0.105, oy + 0.005, 2.26),
            (0.036, 0.040, 0.074),
            "form",
            12,
            6,
        )
    _ellipsoid(mesh, (head_x, oy + 0.103, 2.225), (0.019, 0.024, 0.043), "form", 12, 6)
    _ellipsoid(mesh, (head_x, oy + 0.105, 2.175), (0.014, 0.018, 0.012), "form", 12, 6)
    for side in (-1, 1):
        _ellipsoid(
            mesh,
            (head_x + side * 0.045, oy + 0.08, 2.245),
            (0.018, 0.012, 0.009),
            "form",
            12,
            6,
        )


def _texture_faces(mesh, prefix, gold, width, height):
    mesh.smooth({"form"})
    for index, (points, material, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index, [_normal(points)] * len(points))
        avg = tuple(sum(n[i] for n in normals) / len(normals) for i in range(3))
        length = math.sqrt(_dot(avg, avg))
        avg = tuple(v / length for v in avg)
        normal = _normal(points)
        if _dot(normal, CAMERA) > 0.015:
            bucket = max(BUCKETS, key=lambda key: _dot(avg, BUCKETS[key]))
            key = prefix + "_source_" + bucket
            projected = [_project(p) for p in points]
            uvs = [
                (
                    max(0.0, min(1.0, (x - 0.5) / (width - 1))),
                    max(0.0, min(1.0, (y - 0.5) / (height - 1))),
                )
                for x, y in projected
            ]
            mesh.faces[index] = (points, key, uvs)
        else:
            mesh.faces[index] = (points, gold, _local_uv(points, normal))
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if not ("IsTableTop" in props and "IsSurfaceOffset" in props):
        raise ValueError(f"Unexpected placement flags for {name}")
    prefix, gold, _base = _surface_image(values, image, image, name, images)
    mesh = Mesh()
    if name.endswith("_69"):
        center = (0.14, 0.0)
        _add_69(mesh, center)
        base = Mesh()
        body = Mesh()
        base.faces = mesh.faces[:66]
        body.faces = mesh.faces[66:]
        _shape_scale(base, (center[0] - 0.08, center[1] + 0.08), 1.9, 1.0)
        _shape_scale(body, center, 1.2, 0.97)
        body.faces = [
            ([(x - 0.03125, y + 0.03125, z) for x, y, z in points], material, uv)
            for points, material, uv in body.faces
        ]
        mesh.faces = base.faces + body.faces
        mesh.faces = [
            ([(x + 0.04, y, z) for x, y, z in points], material, uv)
            for points, material, uv in mesh.faces
        ]
    else:
        center = (0.0475, -0.0625)
        _add_116(mesh, center)
        _shape_scale(mesh, center, 1.3, 0.45)
    _texture_faces(mesh, prefix, gold, values[6], values[7])
    if mesh.triangles() > TRIANGLE_BUDGET:
        raise ValueError(f"{name} exceeds the triangle budget")
    variant = (
        "rounded laughing seated Buddha"
        if name.endswith("_69")
        else "tall seated Buddha on a tiered relief pedestal"
    )
    description = (
        f"Source-fitted {variant}: supported round torso, bald sculpted head, ears, face relief, "
        "bent arms and resting hands, folded robed legs, solid ornamented base, projected own-source gold finish; "
        f"table-surface bearing at local Z=0, {mesh.triangles()} triangles."
    )
    return mesh, description
