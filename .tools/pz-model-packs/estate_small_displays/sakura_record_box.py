"""Finite Ro-Miku Sakura record-box still life, fitted to both source facings."""

import hashlib
import math

import numpy as np
from PIL import Image

from model_geometry import Mesh
from .longyue_record_box import crop_projected_art, record_cover_art


OWNER = "Estate 39"
SURFACE_Z = 34 / 96 * math.sqrt(6)
SOURCE_VALUES = {
    "robin_decoration01_44": (184, 942, 79, 74, 14, 98, 128, 256),
    "robin_decoration01_45": (399, 744, 79, 74, 33, 98, 128, 256),
}
SOURCE_HASHES = {
    "robin_decoration01_44": "9f9106a77d587c3e1a77a7dd75b1bd1c916b84dacf7bf0a8bd266d56482fc6e6",
    "robin_decoration01_45": "56bfc158ad613d0a52e011210cf1adc3811a1e8a05ce4a117c62b7bdda184202",
}
FACING = {"robin_decoration01_44": "E", "robin_decoration01_45": "S"}
P = "estate_sakura_record_box_"
CAMERA = (0.612, 0.612, 0.5)


def _canvas(values, image):
    result = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return result


def _source_world(pixel, z):
    u, v = pixel
    difference = (u - 64) / 64
    total = (v - 224 + 78.383666 * z) / 32
    return ((difference + total) / 2, (total - difference) / 2, z)


def _project(point):
    x, y, z = point
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)


def _uv(pixel):
    x, y = pixel
    x = max(0.5, min(127.5, x))
    y = max(0.5, min(255.5, y))
    return ((x - 0.5) / 127, (y - 0.5) / 255)


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    length = math.sqrt(sum(q * q for q in n))
    return tuple(q / length for q in n)


def _face(mesh, points, material, expected=None, uv=None):
    points = list(points)
    if (
        expected is not None
        and sum(a * b for a, b in zip(_normal(points), expected)) < 0
    ):
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _source_face(mesh, points, material, expected=None):
    _face(mesh, points, material, expected, [_uv(_project(point)) for point in points])


def _sample(pixels, predicate, fallback):
    chosen = [p[:3] for p in pixels if p[3] >= 200 and predicate(*p[:3])]
    if not chosen:
        return fallback
    return tuple(sorted(channel)[len(channel) // 2] for channel in zip(*chosen))


def _circle(center, radius, sides, z):
    x, y = center
    return [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]


def _box_shell(mesh, bounds, z0, z1, wall, outside, rim, inside, floor_material):
    x0, x1, y0, y1 = bounds
    ix0, ix1, iy0, iy1 = x0 + wall, x1 - wall, y0 + wall, y1 - wall
    iz = z0 + wall
    ob = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    ot = [(x, y, z1) for x, y, _ in ob]
    ib = [(ix0, iy0, iz), (ix1, iy0, iz), (ix1, iy1, iz), (ix0, iy1, iz)]
    it = [(x, y, z1) for x, y, _ in ib]
    _face(mesh, list(reversed(ob)), floor_material, (0, 0, -1))
    _face(mesh, ib, floor_material, (0, 0, 1))
    for i in range(4):
        j = (i + 1) % 4
        normal = ((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))[i]
        _face(mesh, [ob[i], ob[j], ot[j], ot[i]], outside, normal)
        _face(mesh, [ib[i], it[i], it[j], ib[j]], inside, tuple(-q for q in normal))
        _face(mesh, [ot[i], ot[j], it[j], it[i]], rim, (0, 0, 1))


def _prism_quad(
    mesh, points, normal, depth, front_material, side_material, front_uv=None
):
    points = list(points)
    if sum(a * b for a, b in zip(_normal(points), normal)) < 0:
        points.reverse()
        if front_uv is not None:
            front_uv = list(reversed(front_uv))
    front = [tuple(p[i] + normal[i] * depth for i in range(3)) for p in points]
    _face(mesh, front, front_material, normal, front_uv)
    _face(mesh, list(reversed(points)), side_material, tuple(-q for q in normal))
    center = tuple(sum(p[i] for p in points + front) / 8 for i in range(3))
    for i in range(4):
        j = (i + 1) % 4
        side = [front[j], front[i], points[i], points[j]]
        c = tuple(sum(p[k] for p in side) / 4 for k in range(3))
        expected = tuple(c[k] - center[k] for k in range(3))
        _face(mesh, side, side_material, expected)


def _record_card(
    mesh, q, material, back_material, thickness=0.025, offset=0, cover=False
):
    normal = _normal(q)
    if sum(a * b for a, b in zip(normal, CAMERA)) < 0:
        q = list(reversed(q))
        normal = tuple(-x for x in normal)
    if offset:
        q = [tuple(p[i] + normal[i] * offset for i in range(3)) for p in q]
    uv = [(1, 1), (0, 1), (0, 0), (1, 0)] if cover else None
    _prism_quad(mesh, q, normal, thickness, material, back_material, uv)


def _card_from_source(
    mesh,
    top_left,
    top_right,
    bottom_right,
    bottom_left,
    bottom_z,
    material,
    backing,
    offset=0,
):
    bottom_r = _source_world(bottom_right, bottom_z)
    bottom_l = _source_world(bottom_left, bottom_z)
    top_l = (
        bottom_l[0],
        bottom_l[1],
        bottom_z + (bottom_left[1] - top_left[1]) / 78.383666,
    )
    top_r = (
        bottom_r[0],
        bottom_r[1],
        bottom_z + (bottom_right[1] - top_right[1]) / 78.383666,
    )
    q = [
        top_l,
        top_r,
        bottom_r,
        bottom_l,
    ]
    _record_card(mesh, q, material, backing, offset=offset)


def _cylinder(
    mesh,
    center,
    z0,
    height,
    radius,
    levels,
    materials,
    top_material,
    inside_material,
    source_material=None,
):
    sides = 12
    x, y = center
    rings = []
    for h, r in levels:
        rings.append(_circle(center, r, sides, z0 + height * h))
    for band, (lower, upper) in enumerate(zip(rings, rings[1:])):
        key = materials[band]
        for i in range(sides):
            j = (i + 1) % sides
            middle = (i + 0.5) * math.tau / sides
            points = [lower[i], lower[j], upper[j], upper[i]]
            normal = (math.cos(middle), math.sin(middle), 0)
            if (
                source_material is not None
                and sum(a * b for a, b in zip(normal, CAMERA)) > 0.05
            ):
                _source_face(mesh, points, source_material, normal)
            else:
                _face(mesh, points, key, normal)
    _face(mesh, list(reversed(rings[0])), inside_material, (0, 0, -1))
    top_outer = rings[-1]
    top_inner = _circle(center, radius * 0.48, sides, z0 + height)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh,
            [top_outer[i], top_outer[j], top_inner[j], top_inner[i]],
            top_material,
            (0, 0, 1),
        )
    inner_low = _circle(center, radius * 0.48, sides, z0 + height * 0.82)
    for i in range(sides):
        j = (i + 1) % sides
        middle = (i + 0.5) * math.tau / sides
        _face(
            mesh,
            [top_inner[i], inner_low[i], inner_low[j], top_inner[j]],
            inside_material,
            (-math.cos(middle), -math.sin(middle), 0),
        )
    _face(mesh, inner_low, inside_material, (0, 0, 1))


def _leaf(mesh, center, axis, length, width, color, sides=5, rings=2):
    a = tuple(axis[i] / math.sqrt(sum(x * x for x in axis)) for i in range(3))
    ref = (0, 0, 1) if abs(a[2]) < 0.92 else (1, 0, 0)
    u = (
        a[1] * ref[2] - a[2] * ref[1],
        a[2] * ref[0] - a[0] * ref[2],
        a[0] * ref[1] - a[1] * ref[0],
    )
    ul = math.sqrt(sum(x * x for x in u))
    u = tuple(x / ul for x in u)
    v = (
        a[1] * u[2] - a[2] * u[1],
        a[2] * u[0] - a[0] * u[2],
        a[0] * u[1] - a[1] * u[0],
    )
    rows = []
    for ri in range(1, rings):
        phi = -math.pi / 2 + ri * math.pi / rings
        along = math.sin(phi) * length / 2
        radial = math.cos(phi)
        row = []
        for j in range(sides):
            theta = j * math.tau / sides
            row.append(
                tuple(
                    center[k]
                    + a[k] * along
                    + radial
                    * (u[k] * math.cos(theta) + v[k] * math.sin(theta))
                    * (width * 0.5)
                    for k in range(3)
                )
            )
        rows.append(row)
    bottom = tuple(center[k] - a[k] * length * 0.5 for k in range(3))
    tip = tuple(center[k] + a[k] * length * 0.5 for k in range(3))
    for j in range(sides):
        jn = (j + 1) % sides
        _face(mesh, [bottom, rows[0][jn], rows[0][j]], color)
        _face(mesh, [rows[-1][j], rows[-1][jn], tip], color)
    for ra, rb in zip(rows, rows[1:]):
        for j in range(sides):
            jn = (j + 1) % sides
            _face(mesh, [ra[j], ra[jn], rb[jn], rb[j]], color)


def _materials(source, name):
    values = list(source.getdata())

    magenta = _sample(
        values, lambda r, g, b: r > g * 1.4 and b > g * 1.3 and r < 150, (87, 38, 61)
    )
    tan = _sample(
        values,
        lambda r, g, b: r > g * 1.08 and g > b * 1.08 and r > 125 and r < 245,
        (213, 180, 126),
    )
    green = _sample(
        values, lambda r, g, b: g > r * 1.12 and g > b * 1.15 and g < 190, (74, 115, 36)
    )
    pale = _sample(
        values, lambda r, g, b: r > 150 and g > 160 and b < 210, (210, 225, 166)
    )
    colors = {
        "crate": magenta,
        "crate_rim": tuple(min(255, c + 10) for c in magenta),
        "crate_inside": tuple(max(0, c - 24) for c in magenta),
        "pot": tan,
        "pot_rim": tan,
        "soil": (46, 40, 31),
        "leaf": green,
        "leaf_light": tuple(min(255, c + 20) for c in green),
        "flower": pale,
        "flower_center": (232, 190, 68),
        "album_back": (111, 93, 103),
        "spine1": (166, 146, 176),
        "spine2": (94, 90, 104),
        "spine3": (198, 176, 185),
        "cup_white": (224, 221, 211),
        "cup_pink": (196, 143, 163),
        "cup_brown": (117, 73, 51),
        "cup_red": (216, 73, 48),
        "cup_yellow": (217, 173, 69),
        "lid": (203, 204, 195),
        "opening": (31, 30, 29),
    }
    keys = {}
    images = {}
    album_key = P + name + "_album_cover"
    cup_centers = (
        ((43, 163), (51, 155)) if FACING[name] == "E" else ((85, 163), (77, 155))
    )
    cup_boxes = (
        ((37, 148, 50, 175), (45, 140, 59, 167))
        if FACING[name] == "E"
        else ((78, 148, 91, 175), (69, 140, 83, 167))
    )
    for index, (center, bounds) in enumerate(zip(cup_centers, cup_boxes), start=1):
        cx, cy = center
        x0, y0, x1, y1 = bounds
        rx, ry = (x1 - x0) * 0.5, (y1 - y0) * 0.5
        texture = Image.new("RGBA", source.size, colors["cup_white"] + (255,))
        src, dst = source.load(), texture.load()
        for y in range(y0, y1):
            for x in range(x0, x1):
                if ((x + 0.5 - cx) / rx) ** 2 + (
                    (y + 0.5 - cy) / ry
                ) ** 2 <= 1.1 and src[x, y][3] >= 200:
                    dst[x, y] = src[x, y][:3] + (255,)
        key = P + name + f"_cup{index}_src"
        images[key] = texture
        keys[f"cup{index}_src"] = key
    album = Image.new("RGBA", source.size, colors["album_back"] + (255,))
    album.alpha_composite(source)
    images[album_key] = record_cover_art(album, FACING[name])
    canonical = (
        source
        if FACING[name] == "E"
        else source.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    )
    pixels = np.asarray(canonical.crop(canonical.getbbox())).astype(float)
    patches = np.lib.stride_tricks.sliding_window_view(pixels, (3, 3), axis=(0, 1))
    for key, color in colors.items():
        material = P + name + "_" + key
        distances = np.abs(patches[:, :, :3] - np.asarray(color)[:, None, None]).mean(
            axis=(2, 3, 4)
        )
        distances[patches[:, :, 3].min(axis=(2, 3)) < 200] = np.inf
        y, x = np.unravel_index(distances.argmin(), distances.shape)
        patch = pixels[y : y + 3, x : x + 3, :3]
        swatch = np.clip(
            np.asarray(color) + np.clip(patch - patch.mean(axis=(0, 1)), -15, 15),
            0,
            255,
        ).astype(np.uint8)
        images[material] = Image.fromarray(swatch).convert("RGBA")
        if key in ("crate", "pot"):
            quad = (
                (63, 144, 63, 155, 89, 142, 89, 131)
                if key == "crate"
                else (16, 147, 16, 157, 29, 164, 29, 154)
            )
            images[material] = (
                canonical.transform(
                    (24, 10), Image.Transform.QUAD, quad, Image.Resampling.NEAREST
                )
                .convert("RGB")
                .convert("RGBA")
            )
        keys[key] = material
    for index, (u, v) in enumerate(
        ((64, 99), (60, 101), (56, 103), (52, 105), (48, 107), (42, 110))
    ):
        key = P + name + f"_printed_edge_{index}"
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
        keys[f"edge{index}"] = key
    keys["album"] = album_key
    return images, keys


def _build_e(mesh, material):
    surface = SURFACE_Z
    box_center = _source_world((72, 155), surface)
    bx, by = box_center[:2]
    box_bounds = (bx - 0.214, bx + 0.214, by - 0.210, by + 0.210)
    _box_shell(
        mesh,
        box_bounds,
        surface,
        surface + 0.29,
        0.025,
        material["crate"],
        material["crate_rim"],
        material["crate_inside"],
        material["crate_inside"],
    )

    pot_center = _source_world((30, 161), surface)
    px, py = pot_center[:2]
    pot_bounds = (px - 0.14, px + 0.14, py - 0.115, py + 0.115)
    _box_shell(
        mesh,
        pot_bounds,
        surface,
        surface + 0.18,
        0.022,
        material["pot"],
        material["pot_rim"],
        material["soil"],
        material["soil"],
    )
    soil_bounds = (
        pot_bounds[0] + 0.027,
        pot_bounds[1] - 0.027,
        pot_bounds[2] + 0.027,
        pot_bounds[3] - 0.027,
    )
    mesh.box(*soil_bounds, surface + 0.022, surface + 0.155, material["soil"])

    record_bottom = surface + 0.021
    for i, offset in enumerate((-0.162, -0.107, -0.047, 0.009, 0.067, 0.127)):
        x = bx + offset
        width = 0.360 - 0.004 * (i % 2)
        top = record_bottom + (0.55, 0.59, 0.58, 0.558, 0.56, 0.51)[i]
        face = [
            (x, by - width / 2, record_bottom),
            (x, by + width / 2, record_bottom),
            (x - 0.016, by + width / 2, top),
            (x - 0.016, by - width / 2, top),
        ]
        paper = material["album_back"] if i % 3 == 0 else material[f"spine{i % 3 + 1}"]
        start = len(mesh.faces)
        _record_card(
            mesh,
            face,
            material["album"] if i == 5 else paper,
            paper,
            thickness=0.035,
            cover=i == 5,
        )
        for j in range(start + 2, len(mesh.faces)):
            pts, _, _ = mesh.faces[j]
            # The long dimension follows each exposed sleeve edge.
            mesh.faces[j] = (
                pts,
                material[f"edge{i}"],
                [(1, 0), (0, 0), (0, 1), (1, 1)],
            )

    cup_a = _source_world((43, 168), surface)
    cup_b = _source_world((51, 160), surface)
    _cylinder(
        mesh,
        cup_a[:2],
        surface,
        0.235,
        0.049,
        [
            (0, 0.038),
            (0.18, 0.044),
            (0.43, 0.048),
            (0.59, 0.05),
            (0.70, 0.049),
            (0.82, 0.047),
            (1, 0.049),
        ],
        [
            material["cup_brown"],
            material["cup_white"],
            material["cup_red"],
            material["cup_white"],
            material["cup_yellow"],
            material["cup_brown"],
        ],
        material["lid"],
        material["opening"],
        material["cup1_src"],
    )
    _cylinder(
        mesh,
        cup_b[:2],
        surface,
        0.205,
        0.043,
        [
            (0, 0.034),
            (0.2, 0.038),
            (0.47, 0.041),
            (0.63, 0.043),
            (0.78, 0.042),
            (1, 0.041),
        ],
        [
            material["cup_pink"],
            material["cup_white"],
            material["cup_pink"],
            material["cup_white"],
            material["leaf_light"],
        ],
        material["lid"],
        material["opening"],
        material["cup2_src"],
    )

    cx, cy = px, py
    base_z = surface
    stems = [
        ((-0.11, -0.08, 0.14), (-0.14, -0.07, 0.34)),
        ((-0.07, -0.06, 0.14), (-0.06, -0.12, 0.43)),
        ((-0.03, -0.08, 0.14), (0.01, -0.12, 0.38)),
        ((0.03, -0.07, 0.14), (0.07, -0.10, 0.44)),
        ((0.09, -0.06, 0.14), (0.13, -0.09, 0.34)),
        ((-0.09, 0.02, 0.14), (-0.14, 0.06, 0.31)),
        ((-0.02, 0.02, 0.14), (-0.03, 0.08, 0.39)),
        ((0.05, 0.01, 0.14), (0.04, 0.07, 0.32)),
    ]
    flower_tips = []
    for i, (start, end) in enumerate(stems):
        a = (cx + start[0], cy + start[1], base_z + start[2])
        b = (cx + end[0], cy + end[1], base_z + end[2])
        mesh.segment(a, b, 0.0035, material["leaf"], sides=6)
        flower_tips.append(b)
        for branch, sign in enumerate((-1, 1, -1, 1)):
            t = 0.35 + branch * 0.19
            c = tuple(a[k] * (1 - t) + b[k] * t for k in range(3))
            leaf_end = (
                c[0] + sign * (0.045 + 0.004 * (i % 3)),
                c[1] + (0.042 if (i + branch // 2) % 2 else -0.042),
                c[2] + (0.025 if branch else -0.005),
            )
            axis = tuple(leaf_end[k] - c[k] for k in range(3))
            leaf_center = tuple((leaf_end[k] + c[k]) / 2 for k in range(3))
            _leaf(
                mesh,
                leaf_center,
                axis,
                0.12,
                0.061,
                material["leaf_light"] if (i + branch) % 3 == 0 else material["leaf"],
            )
    for i in (1, 3, 5, 7):
        center = flower_tips[i]
        for j in range(5):
            angle = j * math.tau / 5
            offset = (
                math.cos(angle) * 0.007,
                math.sin(angle) * 0.007,
                math.sin(angle * 2) * 0.003,
            )
            leaf_axis = (math.cos(angle) * 0.028, math.sin(angle) * 0.028, 0.004)
            petal_center = tuple(
                center[k] + offset[k] + leaf_axis[k] * 0.17 for k in range(3)
            )
            _leaf(mesh, petal_center, leaf_axis, 0.027, 0.014, material["flower"])
        mesh.ellipsoid(
            center[0],
            center[1],
            center[2] + 0.003,
            0.012,
            0.012,
            0.011,
            material["flower_center"],
            sides=6,
            rings=2,
        )


def _transform_s(mesh):
    transformed = Mesh()
    projected_materials = (
        "_cup1_src",
        "_cup2_src",
    )
    for points, material, uv in mesh.faces:
        q = [(p[1] - 0.015625, p[0] + 0.015625, p[2]) for p in points]
        q.reverse()
        if any(material.endswith(suffix) for suffix in projected_materials):
            uv = [_uv(_project(p)) for p in q]
        elif material.endswith("_album_cover"):
            uv = [(1 - u, v) for u, v in reversed(uv)]
        else:
            uv = list(reversed(uv))
        transformed.face(q, material, uv)
    return transformed


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in FACING:
        return None
    if props.get("Facing") != FACING[name] or props.get("Surface") != "34":
        raise ValueError(f"Unexpected record-box metadata: {name}")
    if tuple(values) != SOURCE_VALUES[name]:
        raise ValueError(f"Source packing changed: {name}")
    source = _canvas(values, image)
    if hashlib.sha256(source.tobytes()).hexdigest() != SOURCE_HASHES[name]:
        raise ValueError(f"Source art changed: {name}")
    generated, material = _materials(source, name)
    images.update(generated)
    mesh = Mesh()
    _build_e(mesh, material)
    if name == "robin_decoration01_45":
        mesh = _transform_s(mesh)
    for key in ("cup1_src", "cup2_src"):
        crop_projected_art(mesh, images, material[key])
    # Center the full arrangement on the narrow SGT-BCM counter.
    dx, dy = (-0.128, 0) if FACING[name] == "E" else (0, -0.128)
    mesh = mesh.transformed(dx=dx, dy=dy, dz=math.sqrt(6) / 96)
    return (
        mesh,
        f"{FACING[name]}-facing tabletop still life with open record bin, upright printed sleeves, two banded cups and planted square pot",
    )
