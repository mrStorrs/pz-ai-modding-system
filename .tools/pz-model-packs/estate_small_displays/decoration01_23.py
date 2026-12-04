"""Finite tabletop rover model for Estate 39's MK2 decoration."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_mk2"
TABLE_Z = 32 * math.sqrt(6) / 96
POSITION_ADJUSTMENT = (TABLE_Z - 34 / 32) * 78.383666 / 64
SOURCE_YAW = math.radians(-12)
AXIS_LONG = (math.cos(SOURCE_YAW), math.sin(SOURCE_YAW))
AXIS_WIDE = (-math.sin(SOURCE_YAW), math.cos(SOURCE_YAW))
CENTER = (0.15 + POSITION_ADJUSTMENT, 0.30 + POSITION_ADJUSTMENT)


def _surface(image, region):
    x0, y0, x1, y1 = region
    pixels = np.asarray(image.convert("RGBA"))[y0:y1, x0:x1]
    opaque = pixels[pixels[:, :, 3] >= 128, :3]
    color = np.median(opaque, axis=0).astype(np.uint8)
    rgb = pixels[:, :, :3].copy()
    rgb[pixels[:, :, 3] < 128] = color
    return Image.fromarray(rgb).convert("RGBA")


def _point(longitudinal, lateral, z):
    return (
        CENTER[0] + AXIS_LONG[0] * longitudinal + AXIS_WIDE[0] * lateral,
        CENTER[1] + AXIS_LONG[1] * longitudinal + AXIS_WIDE[1] * lateral,
        z,
    )


def _local(x, y):
    dx, dy = x - CENTER[0], y - CENTER[1]
    return (
        dx * AXIS_LONG[0] + dy * AXIS_LONG[1],
        dx * AXIS_WIDE[0] + dy * AXIS_WIDE[1],
    )


def _normal(points):
    a = np.asarray(points[1], dtype=float) - points[0]
    b = np.asarray(points[2], dtype=float) - points[0]
    value = np.cross(a, b)
    length = np.linalg.norm(value)
    return value / length if length else np.zeros(3)


def _project_uv(point):
    x, y, z = point
    u = (64 + 64 * (x - y)) / 128
    v = (224 + 32 * (x + y) - 78.383666 * z) / 256
    return max(0, min(1, u)), max(0, min(1, v))


def _face_out(mesh, points, material, center, projected=False):
    points = list(points)
    normal = _normal(points)
    if np.dot(normal, np.mean(points, axis=0) - np.asarray(center)) < 0:
        points.reverse()
    uv = [_project_uv(point) for point in points] if projected else None
    mesh.face(points, material, uv)


def _octagon(longitudinal, lateral, bevel):
    return [
        (-longitudinal + bevel, -lateral),
        (longitudinal - bevel, -lateral),
        (longitudinal, -lateral + bevel),
        (longitudinal, lateral - bevel),
        (longitudinal - bevel, lateral),
        (-longitudinal + bevel, lateral),
        (-longitudinal, lateral - bevel),
        (-longitudinal, -lateral + bevel),
    ]


def _loft(
    mesh,
    lower,
    upper,
    z0,
    z1,
    top_material,
    side_materials,
    bottom_material,
    projected_material=None,
):
    lc, lw, ll, lb = lower
    uc, uw, ul, ub = upper
    bottom = [
        _point(lc + l, lw + w, z0) for l, w in _octagon(ll, lb, min(0.018, lb / 3))
    ]
    top = [_point(uc + l, uw + w, z1) for l, w in _octagon(ul, ub, min(0.015, ub / 3))]
    center = _point((lc + uc) / 2, (lw + uw) / 2, (z0 + z1) / 2)
    for i in range(1, len(bottom) - 1):
        _face_out(mesh, [bottom[0], bottom[i + 1], bottom[i]], bottom_material, center)
        _face_out(
            mesh,
            [top[0], top[i], top[i + 1]],
            top_material,
            center,
            top_material == projected_material,
        )
    for i in range(len(bottom)):
        j = (i + 1) % len(bottom)
        points = [bottom[i], bottom[j], top[j], top[i]]
        normal = _normal(points)
        if normal[0] > 0.22:
            material = side_materials[0]
        elif normal[1] > 0.22:
            material = side_materials[1]
        else:
            material = side_materials[2]
        _face_out(mesh, points, material, center, material == projected_material)


def _source_projection(values, image, fill_rgb):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    pixels = np.asarray(canvas)
    visible = pixels[:, :, 3] > 0
    rgb = pixels[:, :, :3].copy()
    rgb[~visible] = fill_rgb
    return Image.fromarray(
        np.dstack((rgb, np.full((256, 128), 255, dtype=np.uint8))), "RGBA"
    )


def _segment(mesh, a, b, radius, material, sides=8):
    axis = np.asarray(b, dtype=float) - np.asarray(a, dtype=float)
    axis /= np.linalg.norm(axis)
    reference = np.asarray((1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0), dtype=float)
    u = np.cross(axis, reference)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    rings = []
    for center in (np.asarray(a, dtype=float), np.asarray(b, dtype=float)):
        rings.append(
            [
                center
                + radius
                * (
                    u * math.cos(index * math.tau / sides)
                    + v * math.sin(index * math.tau / sides)
                )
                for index in range(sides)
            ]
        )
    bottom, top = rings
    midpoint = (np.asarray(a, dtype=float) + np.asarray(b, dtype=float)) / 2
    for i in range(1, sides - 1):
        _face_out(mesh, [bottom[0], bottom[i + 1], bottom[i]], material, midpoint)
        _face_out(mesh, [top[0], top[i], top[i + 1]], material, midpoint)
    for i in range(sides):
        j = (i + 1) % sides
        _face_out(mesh, [bottom[i], bottom[j], top[j], top[i]], material, midpoint)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != "robin_decoration01_23":
        return None

    mats = {
        "top": PREFIX + "_paint_teal",
        "dark": PREFIX + "_dark_enamel",
        "frame": PREFIX + "_charcoal_frame",
        "metal": PREFIX + "_steel",
        "tire": PREFIX + "_rubber",
        "hub": PREFIX + "_olive_hub",
        "sensor": PREFIX + "_sensor_case",
        "lens": PREFIX + "_sensor_lens",
    }
    regions = {
        "top": (14, 20, 34, 32),
        "dark": (5, 25, 16, 38),
        "frame": (14, 43, 32, 55),
        "metal": (30, 47, 34, 50),
        "hub": (6, 65, 12, 71),
        "sensor": (13, 0, 29, 8),
        "lens": (24, 8, 27, 11),
    }
    for key, region in regions.items():
        images.setdefault(mats[key], _surface(image, region))
    rim = PREFIX + "_oxidized_wheel_rim"
    images.setdefault(rim, _surface(image, (6, 64, 13, 70)))
    images.setdefault(mats["tire"], _surface(image, (2, 65, 6, 71)))
    source_key = PREFIX + "_source_projected_paint"
    fill_rgb = np.asarray(images[mats["top"]])[0, 0, :3]
    images.setdefault(source_key, _source_projection(values, image, fill_rgb))

    mesh = Mesh()

    # A shallow belly pan closes the center while leaving the wheel bays open.
    _loft(
        mesh,
        (0, 0, 0.09, 0.05),
        (0, 0, 0.12, 0.068),
        TABLE_Z + 0.255,
        TABLE_Z + 0.34,
        mats["frame"],
        (mats["dark"], mats["frame"], mats["dark"]),
        mats["dark"],
    )

    # Rear wheel modules share the axle spacing of the source-visible front pair.
    wheel_radius = 0.055
    wheel_positions = tuple(
        (longitudinal, lateral)
        for longitudinal in (-0.18, 0.18)
        for lateral in (-0.155, 0.155)
    )
    for longitudinal, lateral in wheel_positions:
        # The forward axle rests on the crate lid’s recessed grille.
        wheel_z = TABLE_Z + wheel_radius - (0.009 if longitudinal > 0 else 0)
        x, y, _ = _point(longitudinal, lateral, wheel_z)
        axis = AXIS_WIDE
        _segment(
            mesh,
            (x - axis[0] * 0.034, y - axis[1] * 0.034, wheel_z),
            (x + axis[0] * 0.034, y + axis[1] * 0.034, wheel_z),
            wheel_radius,
            mats["tire"],
            10,
        )
        for side in (-1, 1):
            cx = x + axis[0] * 0.036 * side
            cy = y + axis[1] * 0.036 * side
            _segment(
                mesh,
                (x + (cx - x) * 0.90, y + (cy - y) * 0.90, wheel_z),
                (cx + axis[0] * side * 0.002, cy + axis[1] * side * 0.002, wheel_z),
                wheel_radius * 0.78,
                rim,
            )
            _segment(
                mesh,
                (cx, cy, wheel_z),
                (cx + axis[0] * side * 0.009, cy + axis[1] * side * 0.009, wheel_z),
                wheel_radius * 0.48,
                mats["hub"],
                8,
            )
        inner = _point(
            longitudinal * 0.58,
            max(-0.08, min(0.08, lateral * 0.75)),
            TABLE_Z + 0.375,
        )
        knuckle = (x, y, wheel_z + 0.074)
        elbow = _point(longitudinal * 0.76, lateral * 0.73, TABLE_Z + 0.235)
        _segment(mesh, knuckle, elbow, 0.014, mats["metal"], 6)
        _segment(mesh, elbow, inner, 0.015, mats["metal"], 6)
        _segment(
            mesh,
            (x, y, wheel_z + 0.004),
            knuckle,
            0.016,
            mats["frame"],
            6,
        )
        outer_mount = _point(
            longitudinal * 0.68,
            max(-0.105, min(0.105, lateral * 1.3)),
            TABLE_Z + 0.45,
        )
        _segment(mesh, elbow, outer_mount, 0.011, mats["frame"], 6)

    # Beveled armor shell: the bright and dark sides follow the observed angled hull.
    _loft(
        mesh,
        (0.02, 0.02, 0.22, 0.12),
        (0, 0, 0.20, 0.12),
        TABLE_Z + 0.34,
        TABLE_Z + 0.585,
        source_key,
        (source_key, source_key, mats["dark"]),
        mats["frame"],
        source_key,
    )

    # A raised top access panel is a separate, supported part of the shell.
    _loft(
        mesh,
        (0, 0, 0.108, 0.075),
        (0, 0, 0.108, 0.075),
        TABLE_Z + 0.585,
        TABLE_Z + 0.592,
        source_key,
        (source_key, source_key, mats["top"]),
        mats["top"],
        source_key,
    )

    # Short mast supports the elevated optical head.
    head_center = (0.09 + POSITION_ADJUSTMENT, 0.275 + POSITION_ADJUSTMENT)
    head_long, head_wide = _local(*head_center)
    mast_x, mast_y, _ = _point(head_long, head_wide, TABLE_Z + 0.605)
    _segment(
        mesh,
        (mast_x, mast_y, TABLE_Z + 0.588),
        (mast_x, mast_y, TABLE_Z + 0.733),
        0.012,
        mats["metal"],
        8,
    )

    # The head is a small beveled sensor enclosure with a real lens bead.
    head_z0, head_z1 = TABLE_Z + 0.727, TABLE_Z + 0.821
    _loft(
        mesh,
        (head_long, head_wide, 0.070, 0.052),
        (head_long, head_wide, 0.070, 0.052),
        head_z0,
        head_z1,
        mats["sensor"],
        (mats["sensor"], mats["dark"], mats["sensor"]),
        mats["dark"],
    )

    # The green/pink optical mark is a supported physical lens, not a flat cutout.
    lens = _point(head_long + 0.071, head_wide, TABLE_Z + 0.778)
    mesh.ellipsoid(*lens, 0.012, 0.013, 0.013, mats["lens"], sides=8, rings=4)

    return (
        mesh,
        "MK2 rover with four supported wheel modules, flared armor, linked suspension and optical head",
    )
