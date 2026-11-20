"""Finite source-shaped post box for the two Ro-Miku MF-Mail facings."""

from __future__ import annotations

import math
import random

from PIL import Image
from PIL import ImageDraw

from model_geometry import Mesh


NAMES = {"robin_furniture02_38", "robin_furniture02_39"}
PREFIX = "estate_pallet_glpg_"


def _mat(images, name, rgb, grain=0):
    key = PREFIX + name
    if key in images:
        return key
    rng = random.Random(key)
    im = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            drift = (
                (y % 5 == 0 and grain) + rng.randrange(-grain, grain + 1)
                if grain
                else 0
            )
            im.putpixel(
                (x, y),
                tuple(max(0, min(255, c + drift)) for c in rgb) + (255,),
            )
    images[key] = im
    return key


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def _unit(v):
    size = math.sqrt(_dot(v, v))
    if size < 1e-10:
        raise ValueError("Degenerate post-box geometry")
    return tuple(x / size for x in v)


def _face(mesh, points, normal, material, uv=None):
    n = _cross(_sub(points[1], points[0]), _sub(points[2], points[0]))
    if _dot(n, normal) < 0:
        points = list(reversed(points))
        if uv is not None:
            uv = uv[::-1]
    mesh.face(points, material, uv)


def _box(mesh, bounds, material):
    mesh.box(*bounds, material)


def _beam(mesh, a, b, width, depth, material):
    axis = _unit(_sub(b, a))
    ref = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.8 else (0.0, 1.0, 0.0)
    side = _unit(_cross(axis, ref))
    up = _unit(_cross(axis, side))
    rings = []
    for center in (a, b):
        ring = []
        for s, u in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            ring.append(
                tuple(
                    center[k] + side[k] * s * width / 2 + up[k] * u * depth / 2
                    for k in range(3)
                )
            )
        rings.append(ring)
    center = tuple((a[k] + b[k]) / 2 for k in range(3))
    faces = [rings[0][::-1], rings[1]]
    faces.extend(
        [rings[0][i], rings[0][(i + 1) % 4], rings[1][(i + 1) % 4], rings[1][i]]
        for i in range(4)
    )
    for face in faces:
        centroid = tuple(sum(p[k] for p in face) / len(face) for k in range(3))
        n = _cross(_sub(face[1], face[0]), _sub(face[2], face[0]))
        if _dot(n, _sub(centroid, center)) < 0:
            face = face[::-1]
        mesh.face(face, material)


def _gable_roof(mesh, x0, x1, yedge, eave, ridge, thickness, panel, fascia, underside):
    profile = [
        (-yedge, eave),
        (0.0, ridge),
        (yedge, eave),
        (yedge, eave - thickness),
        (-yedge, eave - thickness),
    ]
    left = [(x0, y, z) for y, z in profile]
    right = [(x1, y, z) for y, z in profile]
    _face(mesh, left, (-1, 0, 0), fascia)
    _face(mesh, right, (1, 0, 0), fascia)
    panel_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for index, (a, b) in enumerate(zip(profile, profile[1:] + profile[:1])):
        points = [
            (x0, a[0], a[1]),
            (x1, a[0], a[1]),
            (x1, b[0], b[1]),
            (x0, b[0], b[1]),
        ]
        if index == 0:
            material, normal, uv = panel, (0, -1, 1), panel_uv
        elif index == 1:
            material, normal, uv = panel, (0, 1, 1), panel_uv
        elif index == 3:
            material, normal, uv = underside, (0, 0, -1), None
        else:
            y = (a[0] + b[0]) / 2
            normal, uv = (0, 1 if y > 0 else -1, 0), None
            material = fascia
        _face(mesh, points, normal, material, uv)


def _canonical(images):
    mesh = Mesh()
    timber = _mat(images, "box_wood", (158, 114, 88), 3)
    timber_light = _mat(images, "cut_timber", (155, 105, 78), 2)
    post = _mat(images, "post_wood", (235, 184, 145), 3)
    timber_dark = _mat(images, "wood_seam", (102, 73, 59), 2)
    body = _mat(images, "enamel_teal", (98, 153, 147), 2)
    body_light = _mat(images, "enamel_edge", (255, 255, 242), 1)
    roof_under = _mat(images, "roof_underlay", (68, 113, 108), 2)
    grid_key = PREFIX + "roof_grid"
    if grid_key not in images:
        pattern = Image.new("RGBA", (32, 32), (85, 125, 121, 255))
        pattern_draw = ImageDraw.Draw(pattern)
        for x in (8, 16, 24):
            pattern_draw.line((x, 0, x, 31), fill=(236, 232, 218, 255), width=1)
        pattern_draw.line((0, 16, 31, 16), fill=(236, 232, 218, 255), width=1)
        pattern_draw.rectangle((0, 0, 31, 31), outline=(255, 255, 242, 255), width=2)
        images[grid_key] = pattern
    cream = _mat(images, "gable_cream", (255, 224, 198), 2)
    slot = _mat(images, "slot_dark", (43, 39, 36), 1)
    interior = _mat(images, "slot_interior", (72, 64, 59), 1)

    # The tapered ground shoe and timber post are finite, closed pieces.
    pad = _mat(images, "ground_pad", (190, 165, 140), 2)
    _box(mesh, (-0.105, 0.105, -0.060, 0.060, 0.000, 0.045), pad)
    _box(mesh, (-0.071, 0.071, -0.050, 0.050, 0.045, 0.095), timber_dark)
    _box(mesh, (-0.025, 0.025, -0.020, 0.020, 0.045, 1.095), post)
    _box(mesh, (-0.065, 0.065, -0.060, 0.060, 0.990, 1.040), timber_dark)
    _box(mesh, (-0.155, 0.155, -0.135, 0.135, 1.020, 1.075), timber_light)
    _box(mesh, (-0.130, 0.130, -0.115, 0.115, 1.065, 1.105), timber)

    # Body exterior is a closed gabled prism with a real blind mail-slot recess.
    xmin, xmax, yfront, yback = -0.150, 0.150, 0.140, -0.140
    zbottom, zeave, zridge = 1.080, 1.290, 1.477
    slot0, slot1, slot_z0, slot_z1 = -0.105, 0.105, 1.230, 1.270

    # Teal front wall split around the narrow mail aperture.
    def xz_quad(x0, x1, z0, z1, y, material, n=(0, 1, 0)):
        _face(mesh, [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)], n, material)

    for x0, x1 in ((xmin, slot0), (slot1, xmax)):
        for z0, z1 in (
            (zbottom, slot_z0),
            (slot_z0, slot_z1),
            (slot_z1, zeave),
        ):
            xz_quad(x0, x1, z0, z1, yfront, body)
    xz_quad(slot0, slot1, zbottom, slot_z0, yfront, body)
    xz_quad(slot0, slot1, slot_z1, zeave, yfront, body)
    # The recess walls and dark rear surface expose a true finite opening.
    depth = 0.070
    _face(
        mesh,
        [
            (slot0, yfront, slot_z0),
            (slot0, yfront, slot_z1),
            (slot0, yfront - depth, slot_z1),
            (slot0, yfront - depth, slot_z0),
        ],
        (1, 0, 0),
        interior,
    )
    _face(
        mesh,
        [
            (slot1, yfront, slot_z0),
            (slot1, yfront - depth, slot_z0),
            (slot1, yfront - depth, slot_z1),
            (slot1, yfront, slot_z1),
        ],
        (-1, 0, 0),
        interior,
    )
    _face(
        mesh,
        [
            (slot0, yfront, slot_z0),
            (slot0, yfront - depth, slot_z0),
            (slot1, yfront - depth, slot_z0),
            (slot1, yfront, slot_z0),
        ],
        (0, 0, 1),
        interior,
    )
    _face(
        mesh,
        [
            (slot0, yfront, slot_z1),
            (slot1, yfront, slot_z1),
            (slot1, yfront - depth, slot_z1),
            (slot0, yfront - depth, slot_z1),
        ],
        (0, 0, -1),
        interior,
    )
    _face(
        mesh,
        [
            (slot0, yfront - depth, slot_z0),
            (slot0, yfront - depth, slot_z1),
            (slot1, yfront - depth, slot_z1),
            (slot1, yfront - depth, slot_z0),
        ],
        (0, 1, 0),
        slot,
    )
    # The pale metal lip follows the real slot without covering its opening.
    for x in (slot0 - 0.004, slot1 + 0.004):
        _beam(
            mesh,
            (x, yfront + 0.004, slot_z0 - 0.003),
            (x, yfront + 0.004, slot_z1 + 0.003),
            0.006,
            0.006,
            body_light,
        )
    for z in (slot_z0 - 0.003, slot_z1 + 0.003):
        _beam(
            mesh,
            (slot0 - 0.004, yfront + 0.004, z),
            (slot1 + 0.004, yfront + 0.004, z),
            0.006,
            0.006,
            body_light,
        )

    # Wall and pitched roof faces form one closed gabled shell.
    x_breaks = (xmin, slot0, slot1, xmax)
    z_breaks = (zbottom, slot_z0, slot_z1, zeave)
    for xa, xb in zip(x_breaks, x_breaks[1:]):
        for za, zb in zip(z_breaks, z_breaks[1:]):
            _face(
                mesh,
                [(xa, yback, za), (xb, yback, za), (xb, yback, zb), (xa, yback, zb)],
                (0, -1, 0),
                body,
            )
        _face(
            mesh,
            [
                (xa, yback, zbottom),
                (xa, yfront, zbottom),
                (xb, yfront, zbottom),
                (xb, yback, zbottom),
            ],
            (0, 0, -1),
            timber_dark,
        )
    for x, normal in ((xmin, (-1, 0, 0)), (xmax, (1, 0, 0))):
        for za, zb in ((zbottom, slot_z0), (slot_z0, slot_z1)):
            _face(
                mesh,
                [(x, yback, za), (x, yfront, za), (x, yfront, zb), (x, yback, zb)],
                normal,
                cream,
            )
        _face(
            mesh,
            [
                (x, yback, slot_z1),
                (x, yfront, slot_z1),
                (x, yfront, zeave),
                (x, yback, zeave),
            ],
            normal,
            cream,
        )
        _face(
            mesh,
            [(x, yback, zeave), (x, yfront, zeave), (x, 0.0, zridge)],
            normal,
            cream,
        )
        # Source shows a lower run of narrow vertical timber cladding on both ends.
        slat_step = (yfront - yback) / 5
        slat_top = zbottom + (zeave - zbottom) * 0.58
        for i in range(5):
            y0 = yback + 0.010 + i * slat_step
            y1 = y0 + 0.026
            if x > 0:
                _box(
                    mesh,
                    (x - 0.001, x + 0.012, y0, y1, zbottom + 0.018, slat_top),
                    timber if i % 2 else timber_light,
                )
            else:
                _box(
                    mesh,
                    (x - 0.012, x + 0.001, y0, y1, zbottom + 0.018, slat_top),
                    timber if i % 2 else timber_light,
                )
        # Cream gable remains visible above the end slats.
    # Thin enamel edge strips emphasize the two front corners.
    for x in (xmin + 0.008, xmax - 0.018):
        _box(
            mesh,
            (
                x,
                x + 0.010,
                yfront - 0.002,
                yfront + 0.008,
                zbottom + 0.012,
                zeave - 0.012,
            ),
            body_light,
        )
    _beam(
        mesh,
        (xmin + 0.006, yfront + 0.006, zbottom + 0.010),
        (xmax - 0.006, yfront + 0.006, zbottom + 0.010),
        0.010,
        0.010,
        body_light,
    )

    for xa, xb in zip(x_breaks, x_breaks[1:]):
        u0, u1 = (xa - xmin) / (xmax - xmin), (xb - xmin) / (xmax - xmin)
        roof_uv = [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]
        _face(
            mesh,
            [
                (xa, yfront, zeave),
                (xb, yfront, zeave),
                (xb, 0.0, zridge),
                (xa, 0.0, zridge),
            ],
            (0, 1, 1),
            grid_key,
            roof_uv,
        )
        _face(
            mesh,
            [
                (xa, 0.0, zridge),
                (xb, 0.0, zridge),
                (xb, yback, zeave),
                (xa, yback, zeave),
            ],
            (0, -1, 1),
            grid_key,
            roof_uv,
        )
    _gable_roof(
        mesh,
        -0.182,
        0.182,
        0.160,
        1.2653,
        1.479,
        0.012,
        grid_key,
        body_light,
        roof_under,
    )
    return mesh


def _mirror_view(mesh, dx, dy, scale):
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        mirrored = [
            (dx + scale * p[1], dy + scale * p[0], scale * p[2]) for p in points
        ]
        normals = mesh.face_normals.get(index)
        out.face(
            mirrored[::-1],
            material,
            uv[::-1],
            [(n[1], n[0], n[2]) for n in normals[::-1]] if normals else None,
        )
    return out


def _build(images, facing):
    mesh = _canonical(images)
    if facing == "E":
        mesh = mesh.transformed(dx=-0.2811, dy=-0.0311, scale=0.92)
    else:
        mesh = _mirror_view(mesh, dx=-0.0467, dy=-0.2655, scale=0.92)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    facing = props.get("Facing", "S")
    if facing not in ("S", "E"):
        return None
    return (
        _build(images, facing),
        "Single-post MF mail box with a recessed mail slot, gabled teal grid roof, sided end walls and finite grounded timber support",
    )
