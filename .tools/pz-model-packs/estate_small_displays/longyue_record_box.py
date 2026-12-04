"""Finite tabletop record crate with the observed albums and decorations."""

import math

from PIL import Image
from model_geometry import Mesh

PREFIX = "estate_longyue_record_box_"
PAGE = (128, 256)
TABLETOP_Z = 34 / 96 * 2.4494896
FACING_TURNS = {"S": 0, "E": 270, "N": 180, "W": 90}


def record_cover_art(canvas, facing):
    quad = (
        (40, 110, 40, 129, 64, 140, 64, 121)
        if facing == "E"
        else (61, 121, 61, 140, 85, 128, 85, 109)
    )
    return canvas.transform(
        (25, 22), Image.Transform.QUAD, quad, Image.Resampling.BILINEAR
    )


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
        mesh.faces[i] = (
            points,
            key,
            [
                (
                    (s * width - left) / (right - left - 1),
                    (t * height - top) / (bottom - top - 1),
                )
                for s, t in uv
            ],
        )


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
        height = z - 0.105 + i * 0.025
        t = (height - stem_base) / (z - stem_base)
        a = (x + direction[0] * t, y + direction[1] * t, height)
        b = (
            a[0] + math.cos(angle) * 0.065,
            a[1] + math.sin(angle) * 0.065,
            a[2] + 0.02,
        )
        mesh.segment(a, b, 0.005, stem, sides=5)
        mesh.ellipsoid(*b, 0.038, 0.028, 0.02, leaf, sides=6, rings=2)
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


def _album_finish(mesh, cover, album_art, facing):
    axis = 0 if facing == "E" else 1
    for index, (points, material, _) in enumerate(mesh.faces):
        if material == cover and all(
            abs(p[axis] - points[0][axis]) < 1e-8 for p in points
        ):
            a, b, c = points[:3]
            ab = tuple(q - p for p, q in zip(a, b))
            ac = tuple(q - p for p, q in zip(a, c))
            i, j = (axis + 1) % 3, (axis + 2) % 3
            if ab[i] * ac[j] - ab[j] * ac[i] > 0:
                mesh.faces[index] = (
                    points,
                    album_art,
                    ((0, 1), (0, 0), (1, 0), (1, 1)),
                )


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
    can_top = _flat(images, name, "can_top", (194, 194, 183))

    canvas = Image.new("RGBA", PAGE)
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    canonical = (
        canvas if facing == "E" else canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    )
    for key, quad in (
        (body, (63, 143, 63, 154, 89, 142, 89, 131)),
        (planter, (16, 147, 16, 157, 29, 164, 29, 154)),
    ):
        images[key] = (
            canonical.transform(
                (24, 10), Image.Transform.QUAD, quad, Image.Resampling.NEAREST
            )
            .convert("RGB")
            .convert("RGBA")
        )
    edges = []
    for index, (u, v) in enumerate(
        ((64, 99), (59, 102), (53, 105), (48, 107), (42, 110))
    ):
        key = PREFIX + name + f"_printed_edge_{index}"
        images[key] = (
            canonical.transform(
                (28, 3),
                Image.Transform.QUAD,
                (u, v, u - 2, v + 1, u + 19, v + 12, u + 21, v + 11),
                Image.Resampling.NEAREST,
            )
            .convert("RGB")
            .convert("RGBA")
        )
        edges.append(key)

    mesh = Mesh()
    base_z = TABLETOP_Z
    # A hollow, open-top teal storage box provides a real floor and continuous walls.
    _hollow_box(mesh, 0, 0, 0.52, 0.36, base_z, base_z + 0.245, 0.035, 0.035, body)

    # Five finite upright record sleeves rest on the crate floor; the row exposes
    # the decorated leading cover and the thin colored jacket edges.
    floor_z = base_z + 0.035
    row_y = (-0.105, -0.052, 0.001, 0.054, 0.107)
    for i, cy in enumerate(row_y):
        center_x = (i - 2) * 0.006
        h = (0.395, 0.425, 0.41, 0.44, 0.40)[i]
        z1 = floor_z + h
        first = len(mesh.faces)
        mesh.box(
            center_x - 0.21,
            center_x + 0.21,
            cy - 0.019,
            cy + 0.019,
            floor_z,
            z1,
            cover if i == len(row_y) - 1 else (record if i % 2 else paper),
        )

        for side in (1, 4, 5):
            points, _, _ = mesh.faces[first + side]
            mesh.faces[first + side] = (
                points,
                edges[i],
                [(0, 0), (0, 1), (1, 1), (1, 0)]
                if side != 1
                else [(0, 0), (1, 0), (1, 1), (0, 1)],
            )

    crate_end = len(mesh.faces)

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
    mesh.box(
        px - pw / 2 + 0.026,
        px + pw / 2 - 0.026,
        py - pd / 2 + 0.026,
        py + pd / 2 - 0.026,
        planter_z + 0.025,
        planter_z + 0.125,
        soil,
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
            planter_z + dz - 0.045,
            flower,
            flower_center,
            leaf,
            leaf,
            i,
        )

    groups = [
        (0, crate_end, (0, 0), (72, 155)),
        (crate_end, len(mesh.faces), (px, py), (30, 161)),
    ]
    for index, (x, radius, height, pixel, box) in enumerate(
        (
            (0.08, 0.055, 0.205, (43, 168), (38, 155, 47, 167)),
            (0.215, 0.048, 0.155, (51, 160), (48, 147, 55, 157)),
        )
    ):
        start = len(mesh.faces)
        key = PREFIX + name + f"_tin_{index}"
        stripe = canonical.crop(box).convert("RGB").convert("RGBA")
        images[key] = stripe
        _cylinder(mesh, x, -0.235, base_z, radius, height, key, 12, can_top)
        for i in range(12):
            face, material, _ = mesh.faces[start + 2 + i]
            u = (1 - math.cos(i * math.tau / 12)) / 2
            v = (1 - math.cos((i + 1) * math.tau / 12)) / 2
            mesh.faces[start + 2 + i] = (
                face,
                material,
                [(u, 1), (v, 1), (v, 0), (u, 0)],
            )
        groups.append((start, len(mesh.faces), (x, -0.235), pixel))
    mesh = _orient(mesh, facing)
    _fit_source_proportions(mesh)
    for start, end, (x, y), (u, v) in groups:
        if facing == "S":
            u = 128 - u
        else:
            x, y = y, -x
        delta = (u - 64) / 64
        total = (v - 224 + 78.383666 * base_z) / 32
        dx, dy = (delta + total) / 2 - x * 1.08, (total - delta) / 2 - y * 1.08
        if start == 0:
            if facing == "S":
                dx -= 0.105
            else:
                dy -= 0.105
        for i in range(start, end):
            points, material, uv = mesh.faces[i]
            mesh.faces[i] = ([(a + dx, b + dy, c) for a, b, c in points], material, uv)
    album_art = PREFIX + name + "_album"
    images[album_art] = record_cover_art(canvas.convert("RGB").convert("RGBA"), facing)
    _album_finish(mesh, cover, album_art, facing)
    mesh = mesh.transformed(
        dx=-0.125 if facing == "E" else 0,
        dy=-0.125 if facing == "S" else 0,
        dz=math.sqrt(6) / 96,
    )
    return mesh, (
        "Estate 39 open-top teal record crate with five supported jackets, open planter and flowers, two closed labeled tins; "
        f"tabletop base z={base_z + math.sqrt(6) / 96:.6f}"
    )
