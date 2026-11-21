"""Finite tabletop record crate with the observed albums and decorations."""

import math

from PIL import Image
from model_geometry import Mesh

PREFIX = "estate_longyue_record_box_"
PAGE = (128, 256)
SCREEN_CAMERA = (0.519615, 0.69282, 0.5)
TABLETOP_Z = 34 / 96 * 2.4494896
FACING_TURNS = {"S": 0, "E": 270, "N": 180, "W": 90}


def record_cover_art(canvas, facing):
    quad = (
        (40, 110, 40, 129, 64, 140, 64, 121)
        if facing == "E"
        else (61, 121, 61, 140, 85, 128, 85, 109)
    )
    return canvas.transform((25, 22), Image.Transform.QUAD, quad, Image.Resampling.BILINEAR)


def crop_projected_art(mesh, images, material):
    faces = [i for i, (_, key, _) in enumerate(mesh.faces) if key == material]
    if not faces:
        images.pop(material)
        return
    image = images[material]
    width, height = image.width - 1, image.height - 1
    u, v = zip(*(uv for i in faces for uv in mesh.faces[i][2]))
    left = max(0, math.floor(min(u) * width) - 1)
    top = max(0, math.floor(min(v) * height) - 1)
    right = min(image.width, math.ceil(max(u) * width) + 2)
    bottom = min(image.height, math.ceil(max(v) * height) + 2)
    images[material] = image.crop((left, top, right, bottom))
    for i in faces:
        points, key, uv = mesh.faces[i]
        mesh.faces[i] = (points, key, [
            ((s * width - left) / (right - left - 1), (t * height - top) / (bottom - top - 1))
            for s, t in uv
        ])


def _solid(images, image, values, name, role, color):
    key = PREFIX + name + "_" + role
    canvas = Image.new("RGBA", PAGE, tuple(color) + (255,))
    source = Image.new("RGBA", PAGE, (0, 0, 0, 0))
    source.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    canvas.alpha_composite(source)
    canvas.putalpha(255)
    images[key] = canvas
    return key


def _flat(images, name, role, rgb):
    key = PREFIX + name + "_flat_" + role
    if key not in images:
        images[key] = Image.new("RGBA", (1, 1), tuple(rgb) + (255,))
    return key


def _ring(cx, cy, radius, z, count=8):
    return [
        (
            cx + radius * math.cos(i * math.tau / count),
            cy + radius * math.sin(i * math.tau / count),
            z,
        )
        for i in range(count)
    ]


def _hollow_box(
    mesh, cx, cy, width, depth, z0, z1, wall, floor, color, inner_floor=None
):
    def rect(w, d, z):
        return [
            (cx - w / 2, cy - d / 2, z),
            (cx + w / 2, cy - d / 2, z),
            (cx + w / 2, cy + d / 2, z),
            (cx - w / 2, cy + d / 2, z),
        ]

    outer0 = rect(width, depth, z0)
    outer1 = rect(width, depth, z1)
    inner1 = rect(width - 2 * wall, depth - 2 * wall, z1)
    inner0 = rect(width - 2 * wall, depth - 2 * wall, z0 + floor)
    mesh.face(list(reversed(outer0)), color)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([outer0[i], outer0[j], outer1[j], outer1[i]], color)
        mesh.face([outer1[i], outer1[j], inner1[j], inner1[i]], color)
        mesh.face([inner1[i], inner1[j], inner0[j], inner0[i]], color)
    mesh.face(inner0, inner_floor or color)


def _cylinder(mesh, x, y, z, radius, height, material, sides=12, top_material=None):
    low = _ring(x, y, radius, z, sides)
    high = _ring(x, y, radius, z + height, sides)
    mesh.face(list(reversed(low)), material)
    mesh.face(high, top_material or material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([low[i], low[j], high[j], high[i]], material)


def _tube(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides)


def _flower(mesh, x, y, stem_base, z, purple, pale, stem, leaf, seed):
    direction = (-0.014 if seed % 2 else 0.012, 0.01 if seed % 3 else -0.012)
    tip = (x + direction[0], y + direction[1], z)
    _tube(mesh, (x, y, stem_base), tip, 0.008, stem, 6)
    for i in range(3):
        angle = math.tau * (i / 3 + seed * 0.11)
        height = z - 0.09 + i * 0.025
        t = (height - stem_base) / (z - stem_base)
        a = (x + direction[0] * t, y + direction[1] * t, height)
        b = (
            a[0] + math.cos(angle) * 0.065,
            a[1] + math.sin(angle) * 0.065,
            a[2] + 0.02,
        )
        _tube(mesh, a, b, 0.014, leaf, 6)
    for i in range(5):
        angle = math.tau * i / 5
        petal_center = (
            tip[0] + math.cos(angle) * 0.025,
            tip[1] + math.sin(angle) * 0.025,
            z,
        )
        mesh.ellipsoid(*petal_center, 0.027, 0.025, 0.022, purple, sides=5, rings=2)
    mesh.ellipsoid(*tip, 0.018, 0.018, 0.016, pale, sides=5, rings=2)


def _orient(mesh, facing):
    angle = math.radians(FACING_TURNS[facing])
    c, s = math.cos(angle), math.sin(angle)
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        out.face(
            [(c * x - s * y, s * x + c * y, z) for x, y, z in points],
            material,
            uv,
        )
    return out


def _center_on_source(mesh, image, values):
    alpha = image.getchannel("A")
    bbox = alpha.getbbox()
    target_u = values[4] + (bbox[0] + bbox[2]) / 2
    target_v = (
        values[5] + (bbox[1] + bbox[3]) / 2 - 1
    )  # Correct the visible-mask centroid against vertex-bounds centering.
    projected = [
        (
            64 + 64 * (x - y),
            224 + 32 * (x + y) - 78.383666 * z,
        )
        for face, _, _ in mesh.faces
        for x, y, z in face
    ]
    lo_u, hi_u = min(p[0] for p in projected), max(p[0] for p in projected)
    lo_v, hi_v = min(p[1] for p in projected), max(p[1] for p in projected)
    du, dv = target_u - (lo_u + hi_u) / 2, target_v - (lo_v + hi_v) / 2
    dx, dy = (du / 64 + dv / 32) / 2, (dv / 32 - du / 64) / 2
    for i, (face, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = ([(x + dx, y + dy, z) for x, y, z in face], material, uv)
    return dx, dy


def _fit_source_proportions(mesh):
    xy_scale, height_scale = 1.08, 1.28
    for i, (face, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = (
            [
                (
                    x * xy_scale,
                    y * xy_scale,
                    TABLETOP_Z + (z - TABLETOP_Z) * height_scale,
                )
                for x, y, z in face
            ],
            material,
            uv,
        )


def _projected_finish(mesh, role_keys, album, album_art, facing):
    for index, (points, material, _uv) in enumerate(mesh.faces):
        if material not in role_keys:
            continue
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        if sum(normal[i] * SCREEN_CAMERA[i] for i in range(3)) <= 1e-9:
            continue
        if material == album:
            if normal[0 if facing == "E" else 1] > 1e-9:
                mesh.faces[index] = (points, album_art, ((0, 1), (0, 0), (1, 0), (1, 1)))
            continue
        page_uv = []
        for x, y, z in points:
            u = 64 + 64 * (x - y)
            v = 224 + 32 * (x + y) - 78.383666 * z
            if not (0.5 <= u <= 127.5 and 0.5 <= v <= 255.5):
                page_uv = []
                break
            page_uv.append(((u - 0.5) / 127, (v - 0.5) / 255))
        if page_uv:
            mesh.faces[index] = (points, role_keys[material], page_uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in (
        "robin_decoration01_8",
        "robin_decoration01_9",
    ):
        return None

    facing = props.get("Facing", "S")
    body = _flat(images, name, "body", (37, 86, 79))
    record = _flat(images, name, "record", (156, 128, 143))
    paper = _flat(images, name, "paper", (194, 188, 176))
    cover = _flat(images, name, "cover", (88, 116, 106))
    planter = _flat(images, name, "planter", (213, 179, 126))
    soil = _flat(images, name, "soil", (60, 48, 36))
    leaf = _flat(images, name, "leaf", (66, 87, 44))
    flower = _flat(images, name, "flower", (173, 97, 162))
    flower_center = _flat(images, name, "flower_center", (237, 207, 146))
    can = _flat(images, name, "can", (225, 207, 160))
    can_top = _flat(images, name, "can_top", (194, 194, 183))

    mesh = Mesh()
    base_z = TABLETOP_Z
    # A hollow, open-top teal storage box provides a real floor and continuous walls.
    _hollow_box(mesh, 0, 0, 0.58, 0.36, base_z, base_z + 0.245, 0.035, 0.035, body)

    # Five finite upright record sleeves rest on the crate floor; the row exposes
    # the decorated leading cover and the thin colored jacket edges.
    floor_z = base_z + 0.035
    row_y = (-0.105, -0.052, 0.001, 0.054, 0.107)
    for i, cy in enumerate(row_y):
        center_x = -0.025 + (i - 2) * 0.018
        h = (0.395, 0.425, 0.41, 0.44, 0.40)[i]
        z1 = floor_z + h
        mesh.box(
            center_x - 0.155,
            center_x + 0.155,
            cy - 0.014,
            cy + 0.014,
            floor_z,
            z1,
            cover if i == len(row_y) - 1 else (record if i % 2 else paper),
        )

    # Open timber planter and real soil sit on the front-left top edge.
    px, py = -0.38, 0.01
    pw, pd, ph = 0.18, 0.20, 0.16
    planter_z = base_z
    _hollow_box(
        mesh,
        px,
        py,
        pw,
        pd,
        planter_z,
        planter_z + ph,
        0.025,
        0.025,
        planter,
        inner_floor=soil,
    )
    for i, (dx, dy, dz) in enumerate(
        (
            (-0.08, -0.04, 0.35),
            (-0.02, -0.025, 0.38),
            (0.055, -0.015, 0.34),
            (-0.075, 0.045, 0.37),
            (0.005, 0.045, 0.41),
            (0.075, 0.055, 0.35),
        )
    ):
        _flower(
            mesh,
            px + dx,
            py + dy,
            planter_z + 0.025,
            planter_z + dz,
            flower,
            flower_center,
            leaf,
            leaf,
            i,
        )

    # Two closed drink tins with metal ends and source-owned printed sides.
    _cylinder(mesh, 0.08, -0.235, base_z, 0.055, 0.205, can, 12, can_top)
    _cylinder(mesh, 0.215, -0.235, base_z, 0.048, 0.155, can, 12, can_top)

    mesh = _orient(mesh, facing)
    _fit_source_proportions(mesh)
    dx, dy = _center_on_source(mesh, image, values)
    source_finish = _solid(images, image, values, name, "source_finish", (37, 86, 79))
    album_art = PREFIX + name + "_album"
    images[album_art] = record_cover_art(images[source_finish], facing)
    _projected_finish(mesh, {cover: album_art, can: source_finish}, cover, album_art, facing)
    crop_projected_art(mesh, images, source_finish)
    return mesh, (
        "Estate 39 open-top teal record crate with five supported jackets, open planter and flowers, two closed labeled tins; "
        f"tabletop base z={base_z:.6f}, source-anchor translation=({dx:.5f},{dy:.5f})"
    )
