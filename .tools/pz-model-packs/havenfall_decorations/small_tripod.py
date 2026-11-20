from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

FILE = Path(__file__).resolve()
for parent in FILE.parents:
    helpers = parent / ".tools/pz-model-packs"
    if helpers.is_dir():
        sys.path.insert(0, str(helpers))
        break
from model_geometry import Mesh

NAMES = {f"HavenFall-decorate-01_{i}" for i in (85, 86)}
PREFIX = "hf_photography_equipment03"
K = 78.383666
CAMERA = np.asarray((0.6123724357, 0.6123724357, 0.5))
FACING = {
    "HavenFall-decorate-01_85": (1.0, 0.0),
    "HavenFall-decorate-01_86": (0.0, 1.0),
}
FEET = {
    "HavenFall-decorate-01_85": ((54, 241), (39, 219), (89, 219)),
    "HavenFall-decorate-01_86": ((72, 241), (38, 219), (88, 214)),
}
HUB_U = {
    "HavenFall-decorate-01_85": (62.5, 54.5, 70.5),
    "HavenFall-decorate-01_86": (65.5, 59.5, 71.5),
}
BODY_U = {"HavenFall-decorate-01_85": 65.0, "HavenFall-decorate-01_86": 63.0}
SAMPLE_REGIONS = {
    "camera_shell": (54, 116, 77, 142),
    "lens_barrel": (54, 124, 68, 139),
    "lens_glass": (58, 128, 69, 136),
    "column": (59, 151, 67, 190),
    "tripod_legs": (37, 192, 91, 226),
    "brace_rods": (38, 202, 90, 225),
    "collars": (50, 186, 77, 200),
    "rubber_feet": (50, 233, 78, 244),
}
DESCRIPTIONS = {
    "HavenFall-decorate-01_85": "Compact dark photographic camera with source-shaped housing and lens on a pan head, telescoping center column, three source-positioned tripod legs, spreader braces and grounded rubber feet; Facing E",
    "HavenFall-decorate-01_86": "Compact dark photographic camera with source-shaped housing and lens on a pan head, telescoping center column, three source-positioned tripod legs, spreader braces and grounded rubber feet; Facing S",
}


def _unit_normal(points):
    a = np.asarray(points[1], dtype=float) - points[0]
    b = np.asarray(points[2], dtype=float) - points[0]
    cross = np.cross(a, b)
    length = float(np.linalg.norm(cross))
    if length <= 1e-10:
        raise ValueError("Degenerate authored face")
    return cross / length


def _canvas(values, crop):
    image = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    image.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return image


def _solid_sample(canvas, name, label):
    x0, y0, x1, y1 = SAMPLE_REGIONS[label]
    rgba = np.asarray(canvas.convert("RGBA"))
    colors = rgba[y0:y1, x0:x1, :3][rgba[y0:y1, x0:x1, 3] >= 128]
    if not len(colors):
        raise ValueError(f"No source pixels for {name} {label}")
    color = np.median(colors, axis=0).round().astype(np.uint8)
    return (*map(int, color), 255)


def _material(images, name, label, rgba):
    key = f"{PREFIX}_{name}_{label}"
    if key not in images:
        images[key] = Image.new("RGBA", (4, 4), rgba)
    return key


def _uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y) - 0.5
    v = 224 + 32 * (x + y) - K * z - 0.5
    return max(0.0, min(127.0, u)) / 127, max(0.0, min(255.0, v)) / 255


def _face(mesh, points, material):
    mesh.face(points, material, [(0.5, 0.5)] * len(points))


def _world_axes(facing):
    fx, fy = facing
    return (fy, -fx), (fx, fy)


def _basis_point(right, forward, r, f, z, origin=(0.0, 0.0)):
    return (
        origin[0] + right[0] * r + forward[0] * f,
        origin[1] + right[1] * r + forward[1] * f,
        z,
    )


def _chamfered_housing(
    mesh, right, forward, levels, material, sides=16, origin=(0.0, 0.0)
):
    rings = []
    outline = (
        (-1.0, -0.76),
        (-0.76, -1.0),
        (0.76, -1.0),
        (1.0, -0.76),
        (1.0, 0.76),
        (0.76, 1.0),
        (-0.76, 1.0),
        (-1.0, 0.76),
    )
    for z, half_width, half_depth in levels:
        ring = []
        for r_unit, f_unit in outline:
            r = half_width * r_unit
            f = half_depth * f_unit
            ring.append(_basis_point(right, forward, r, f, z, origin))
        rings.append(ring)
    _face(mesh, list(reversed(rings[0])), material)
    for lower, upper in zip(rings, rings[1:]):
        for index in range(len(outline)):
            following = (index + 1) % len(outline)
            _face(
                mesh,
                [lower[index], lower[following], upper[following], upper[index]],
                material,
            )
    _face(mesh, rings[-1], material)


def _cylinder(mesh, start, end, radius, material, sides=12, radius_end=None):
    start, end = np.asarray(start, dtype=float), np.asarray(end, dtype=float)
    axis = end - start
    length = float(np.linalg.norm(axis))
    if length <= 1e-8:
        raise ValueError("Zero-length cylinder")
    axis /= length
    reference = (
        np.asarray((1.0, 0.0, 0.0))
        if abs(axis[0]) < 0.8
        else np.asarray((0.0, 1.0, 0.0))
    )
    u = np.cross(axis, reference)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    r1 = radius if radius_end is None else radius_end
    lower = [
        tuple(
            start
            + radius
            * (u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides))
        )
        for i in range(sides)
    ]
    upper = [
        tuple(
            end
            + r1
            * (u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides))
        )
        for i in range(sides)
    ]
    _face(mesh, list(reversed(lower)), material)
    _face(mesh, upper, material)
    for index in range(sides):
        following = (index + 1) % sides
        _face(
            mesh,
            [lower[index], lower[following], upper[following], upper[index]],
            material,
        )


def _box(
    mesh,
    right,
    forward,
    center_r,
    center_f,
    half_r,
    half_f,
    z0,
    z1,
    material,
    origin=(0.0, 0.0),
):
    r0, r1 = center_r - half_r, center_r + half_r
    f0, f1 = center_f - half_f, center_f + half_f
    points = [
        _basis_point(right, forward, r0, f0, z0, origin),
        _basis_point(right, forward, r1, f0, z0, origin),
        _basis_point(right, forward, r1, f1, z0, origin),
        _basis_point(right, forward, r0, f1, z0, origin),
        _basis_point(right, forward, r0, f0, z1, origin),
        _basis_point(right, forward, r1, f0, z1, origin),
        _basis_point(right, forward, r1, f1, z1, origin),
        _basis_point(right, forward, r0, f1, z1, origin),
    ]
    a, b, c, d, e, f, g, h = points
    for face in (
        [a, d, c, b],
        [e, f, g, h],
        [a, b, f, e],
        [d, h, g, c],
        [a, e, h, d],
        [b, c, g, f],
    ):
        _face(mesh, face, material)


def _build_geometry(name, values, crop, images):
    canvas = _canvas(values, crop)
    image_key = f"{PREFIX}_{name}_original"
    if image_key not in images:
        images[image_key] = canvas
    materials = {
        label: _material(images, name, label, _solid_sample(canvas, name, label))
        for label in SAMPLE_REGIONS
    }
    fx, fy = FACING[name]
    right, forward = _world_axes((fx, fy))
    body_difference = (BODY_U[name] - 64.0) / 64
    body_origin = (body_difference * 0.5, -body_difference * 0.5)
    hub_center_u, left_root_u, right_root_u = HUB_U[name]
    hub_difference = (hub_center_u - 64.0) / 64
    mast_origin = (hub_difference * 0.5, -hub_difference * 0.5)
    mesh = Mesh()

    # The source shows a compact box camera, raised optic, and a small top finder.
    _chamfered_housing(
        mesh,
        right,
        forward,
        [
            (1.075, 0.019, 0.018),
            (1.105, 0.026, 0.024),
            (1.145, 0.045, 0.039),
            (1.200, 0.077, 0.066),
            (1.250, 0.107, 0.092),
            (1.325, 0.104, 0.074),
            (1.345, 0.042, 0.032),
            (1.375, 0.014, 0.012),
            (1.390, 0.008, 0.008),
        ],
        materials["camera_shell"],
        origin=body_origin,
    )
    finder_r = 0.074 if name.endswith("_85") else -0.080
    _box(
        mesh,
        right,
        forward,
        finder_r,
        -0.026,
        0.009,
        0.011,
        1.320,
        1.374,
        materials["camera_shell"],
        body_origin,
    )

    # The lens barrel and darker glass project from the forward camera face.
    lens_base = _basis_point(right, forward, 0.0, 0.055, 1.285, body_origin)
    lens_ring = _basis_point(right, forward, 0.0, 0.112, 1.285, body_origin)
    lens_front = _basis_point(right, forward, 0.0, 0.126, 1.285, body_origin)
    _cylinder(
        mesh,
        lens_base,
        lens_ring,
        0.039,
        materials["lens_barrel"],
        sides=12,
        radius_end=0.035,
    )
    _cylinder(mesh, lens_ring, lens_front, 0.031, materials["lens_glass"], sides=12)
    _cylinder(
        mesh,
        _basis_point(right, forward, 0, 0.126, 1.285, body_origin),
        _basis_point(right, forward, 0, 0.129, 1.285, body_origin),
        0.012,
        materials["lens_barrel"],
        sides=12,
    )

    # Pan head, lock collar and telescoping center column join the camera to the legs.
    _cylinder(
        mesh,
        (*mast_origin, 0.950),
        (*mast_origin, 1.106),
        0.025,
        materials["collars"],
        sides=12,
    )
    mesh.ellipsoid(
        mast_origin[0],
        mast_origin[1],
        1.055,
        0.031,
        0.031,
        0.030,
        materials["collars"],
        sides=12,
        rings=6,
    )
    _cylinder(
        mesh,
        (*mast_origin, 0.437),
        (*mast_origin, 0.980),
        0.020,
        materials["column"],
        sides=12,
        radius_end=0.018,
    )
    _cylinder(
        mesh,
        (*mast_origin, 0.886),
        (*mast_origin, 0.914),
        0.026,
        materials["collars"],
        sides=12,
    )
    _cylinder(
        mesh,
        (*mast_origin, 0.435),
        (*mast_origin, 0.475),
        0.080,
        materials["collars"],
        sides=14,
    )
    _cylinder(
        mesh,
        (*mast_origin, 0.095),
        (*mast_origin, 0.130),
        0.034,
        materials["collars"],
        sides=12,
    )

    # Each grounded support is placed from its source-projected foot landmark.
    endpoints = []
    for u, v in FEET[name]:
        difference = (u - 64) / 64
        depth = (v - 224) / 32
        endpoints.append(((depth + difference) * 0.5, (depth - difference) * 0.5, 0.0))
    root_pixels = (hub_center_u, left_root_u, right_root_u)
    for leg_index, (endpoint, root_u) in enumerate(zip(endpoints, root_pixels)):
        root_difference = (root_u - 64) / 64
        root_sum = (190 - 224 + K * 0.437) / 32
        root = (
            (root_sum + root_difference) * 0.5,
            (root_sum - root_difference) * 0.5,
            0.437,
        )
        foot = np.asarray(endpoint, dtype=float)
        leg_end = foot + np.asarray((0, 0, 0.025))
        if leg_index == 0:
            joint = (*mast_origin, 0.060)
            _cylinder(
                mesh,
                root,
                joint,
                0.025,
                materials["tripod_legs"],
                sides=10,
                radius_end=0.022,
            )
            _cylinder(
                mesh,
                joint,
                tuple(leg_end),
                0.032,
                materials["tripod_legs"],
                sides=10,
                radius_end=0.012,
            )
            mesh.ellipsoid(
                mast_origin[0],
                mast_origin[1],
                0.060,
                0.064,
                0.064,
                0.026,
                materials["collars"],
                sides=12,
                rings=6,
            )
        else:
            _cylinder(
                mesh,
                root,
                tuple(leg_end),
                0.014,
                materials["tripod_legs"],
                sides=10,
                radius_end=0.012,
            )
        _cylinder(
            mesh,
            tuple(foot),
            tuple(foot + np.asarray((0, 0, 0.025))),
            0.014,
            materials["rubber_feet"],
            sides=10,
            radius_end=0.011,
        )
        if leg_index:
            brace_t = 0.43
            brace_end = tuple(
                np.asarray(root) * (1 - brace_t) + np.asarray(endpoint) * brace_t
            )
            brace_start = (*mast_origin, 0.112)
            _cylinder(
                mesh, brace_start, brace_end, 0.014, materials["brace_rods"], sides=8
            )

    # Map original source pixels to all geometry facing the source camera.
    for index, (points, base_material, _) in enumerate(mesh.faces):
        normal = _unit_normal(points)
        if float(normal @ CAMERA) > 0.02:
            mesh.faces[index] = (points, image_key, [_uv(point) for point in points])
        else:
            mesh.faces[index] = (points, base_material, [(0.5, 0.5)] * len(points))
    return mesh, materials


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    return _build_geometry(name, values, image, images)[
        0
    ], "Camera with grounded three-leg tripod and closed photographic hardware"
