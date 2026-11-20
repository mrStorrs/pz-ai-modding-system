"""Finite tabletop tea tray and lavender arrangement for Ro-Miku MD-WSP."""

from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))

from model_geometry import Mesh

NAMES = {f"robin_decoration01_{index}" for index in range(4, 8)}
PREFIX = "estate_decoration01_4_"
CAMERA_K = 78.383666
SURFACE_Z = 34 / 96 * math.sqrt(6)

# Screen-space center landmarks read from each restored 128x256 source.
LAYOUT = {
    "robin_decoration01_4": {
        "Facing": "E",
        "tray": (54.5, 153.5),
        "plant": (57, 131),
        "jug": (37, 136),
        "cups": [(42, 151), (63, 158), (80, 149)],
    },
    "robin_decoration01_5": {
        "Facing": "S",
        "tray": (72.5, 153.5),
        "plant": (73, 131),
        "jug": (94, 137),
        "cups": [(52, 151), (74, 158), (96, 150)],
    },
    "robin_decoration01_6": {
        "Facing": "W",
        "tray": (73.5, 161.5),
        "plant": (89, 145),
        "jug": (56, 148),
        "cups": [(46, 161), (69, 169), (94, 160)],
    },
    "robin_decoration01_7": {
        "Facing": "N",
        "tray": (53.5, 161.5),
        "plant": (36, 145),
        "jug": (66, 149),
        "cups": [(52, 162), (75, 170), (86, 160)],
    },
}


def projected_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - CAMERA_K * z
    return max(0.0, min(1.0, (u - 0.5) / 127)), max(0.0, min(1.0, (v - 0.5) / 255))


def world_at(u, v, z):
    difference = (u - 64) / 64
    total = (v - 224 + CAMERA_K * z) / 32
    return (total + difference) / 2, (total - difference) / 2


def color_material(images, name, source, label, predicate, fallback):
    key = PREFIX + name + "_" + label
    if key not in images:
        colors = [
            pixel[:3]
            for pixel in source.convert("RGBA").getdata()
            if pixel[3] >= 128 and predicate(pixel[:3])
        ]
        if colors:
            rgb = tuple(
                sorted(pixel[channel] for pixel in colors)[len(colors) // 2]
                for channel in range(3)
            )
        else:
            rgb = fallback
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def opaque_source_canvas(images, name, source, wood):
    key = PREFIX + name + "_tray_source"
    if key not in images:
        wood_pixels = [
            pixel[:3]
            for pixel in source.convert("RGBA").getdata()
            if pixel[3] >= 128
            and pixel[0] > pixel[1] * 1.15
            and pixel[1] > pixel[2] * 1.2
            and 60 < pixel[1] < 145
        ]
        if wood_pixels:
            tones = [
                tuple(
                    sorted(pixel[channel] for pixel in wood_pixels)[
                        min(len(wood_pixels) - 1, int((len(wood_pixels) - 1) * q))
                    ]
                    for channel in range(3)
                )
                for q in (0.20, 0.55, 0.85)
            ]
        else:
            tones = [wood, wood, wood]
        texture = Image.new("RGBA", source.size)
        pixels = texture.load()
        for y in range(source.height):
            band = (y // 4) % 9
            tone = (
                tones[0]
                if band in (0, 4)
                else (tones[2] if band in (2, 7) else tones[1])
            )
            for x in range(source.width):
                noise = ((x * 17 + y * 13) % 5) - 2
                pixels[x, y] = tuple(max(0, min(255, c + noise)) for c in tone) + (255,)
        images[key] = texture
    return key


def source_projection(images, name, source, label, fallback):
    key = PREFIX + name + "_" + label
    if key not in images:
        source = source.convert("RGBA")
        texture = Image.new("RGBA", source.size, fallback + (255,))
        texture.alpha_composite(source)
        texture.putalpha(255)
        images[key] = texture
    return key


def project_front_faces(mesh, first, material):
    view = np.array((0.6123724357, 0.6123724357, 0.5))
    for index in range(first, len(mesh.faces)):
        points, _, _ = mesh.faces[index]
        normal = np.cross(
            np.subtract(points[1], points[0]), np.subtract(points[2], points[0])
        )
        length = float(np.linalg.norm(normal))
        if length <= 1e-12 or float(normal @ view) <= length * 0.05:
            continue
        mesh.faces[index] = (
            points,
            material,
            [projected_uv(point) for point in points],
        )


def tray_box(mesh, bounds, top, side):
    first = len(mesh.faces)
    mesh.box(*bounds, side)
    for index in range(first, len(mesh.faces)):
        points, material, uv = mesh.faces[index]
        normal = __import__("numpy").cross(
            __import__("numpy").subtract(points[1], points[0]),
            __import__("numpy").subtract(points[2], points[0]),
        )
        if normal[2] > 0.1:
            mesh.faces[index] = (points, top, [projected_uv(point) for point in points])


def lathe_open(
    mesh,
    center,
    base_z,
    profile,
    inner_profile,
    side_materials,
    inside_material,
    bottom_material,
    close_inner=True,
):
    """Build one closed, outward ceramic shell with a real open rim and inner floor."""
    x, y = center
    sides = 10
    outer = []
    for z, radius in profile:
        outer.append(
            [
                (
                    x + radius * math.cos(i * math.tau / sides),
                    y + radius * math.sin(i * math.tau / sides),
                    base_z + z,
                )
                for i in range(sides)
            ]
        )
    mesh.face(list(reversed(outer[0])), bottom_material)
    for band, (low, high) in enumerate(zip(outer, outer[1:])):
        material = side_materials[min(band, len(side_materials) - 1)]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([low[i], low[j], high[j], high[i]], material)
    inner = []
    for z, radius in inner_profile:
        inner.append(
            [
                (
                    x + radius * math.cos(i * math.tau / sides),
                    y + radius * math.sin(i * math.tau / sides),
                    base_z + z,
                )
                for i in range(sides)
            ]
        )
    outer_top, inner_top = outer[-1], inner[0]
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            [outer_top[i], outer_top[j], inner_top[j], inner_top[i]], side_materials[-1]
        )
    for low, high in zip(inner, inner[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([high[j], high[i], low[i], low[j]], inside_material)
    if close_inner:
        mesh.face(inner[-1], inside_material)


def soil_insert(mesh, center, z, radius, height, material, sides=12):
    x, y = center
    bottom = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z,
        )
        for i in range(sides)
    ]
    top = [(px, py, pz + height) for px, py, pz in bottom]
    mesh.face(top, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def leaf(mesh, base, tip, width, thickness, material):
    """Closed narrow leaf prism, attached at its base to a stem."""
    import numpy as np

    b, t = np.array(base, dtype=float), np.array(tip, dtype=float)
    axis = t - b
    axis /= np.linalg.norm(axis)
    side = np.array((-axis[1], axis[0], 0.0))
    if np.linalg.norm(side) < 1e-8:
        side = np.array((1.0, 0.0, 0.0))
    side /= np.linalg.norm(side)
    thick = np.cross(axis, side)
    center = b + axis * np.linalg.norm(t - b) * 0.5
    front = [b, center + side * width, t, center - side * width]
    back = [point - thick * thickness for point in front]
    # Face normals are corrected by consistent prism orientation through positive volume.
    mesh.face(front[::-1], material)
    mesh.face(back, material)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([front[i], front[j], back[j], back[i]], material)


def set_mesh_center(source_center, z):
    x, y = world_at(source_center[0] + 0.5, source_center[1] + 0.5, z)
    return x, y


def tray_supported_center(center, radius, bounds):
    x0, x1, y0, y1 = bounds
    return (
        min(max(center[0], x0 + radius), x1 - radius),
        min(max(center[1], y0 + radius), y1 - radius),
    )


def refine_anchor_and_height(
    mesh, surface, tray_material, ceramic_material, plant_material, facing
):
    dx, dy, vertical_scale = -0.1015625, -0.0859375, 0.92
    horizontal_scale, screen_shift = 1.0, 0
    projected_u = [
        64 + 64 * (x - y) for points, _, _ in mesh.faces for x, y, _ in points
    ]
    horizontal_center = (min(projected_u) + max(projected_u)) / 2
    projected_materials = {tray_material, ceramic_material, plant_material}
    for index, (points, material, uv) in enumerate(mesh.faces):
        transformed = []
        for x, y, z in points:
            x += dx
            y += dy
            u = 64 + 64 * (x - y)
            u = (
                horizontal_center
                + (u - horizontal_center) * horizontal_scale
                + screen_shift
            )
            horizontal_delta = (u - (64 + 64 * (x - y))) / 128
            transformed.append(
                (
                    x + horizontal_delta,
                    y - horizontal_delta,
                    surface + (z - surface) * vertical_scale,
                )
            )
        if material in projected_materials:
            uv = [projected_uv(point) for point in transformed]
        mesh.faces[index] = (transformed, material, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    source_layout = LAYOUT[name]
    if props.get("Facing") != source_layout["Facing"]:
        raise ValueError(f"Unexpected facing for {name}: {props.get('Facing')}")
    layout = source_layout
    source = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    source.alpha_composite(image.convert("RGBA"), (values[4], values[5]))

    wood = color_material(
        images,
        name,
        source,
        "wood_side",
        lambda c: c[0] > c[1] * 1.15 and c[1] > c[2] * 1.2 and 60 < c[1] < 145,
        (112, 83, 50),
    )
    ivory = color_material(
        images,
        name,
        source,
        "ceramic",
        lambda c: min(c) > 170 and max(c) - min(c) < 60,
        (218, 211, 191),
    )
    blue = color_material(
        images,
        name,
        source,
        "cobalt",
        lambda c: c[2] > c[0] * 1.45 and c[2] > c[1] * 1.25 and c[2] < 210,
        (47, 63, 145),
    )
    dark_blue = color_material(
        images,
        name,
        source,
        "tea",
        lambda c: c[2] > c[0] * 1.35 and c[2] > c[1] * 1.15 and max(c) < 115,
        (30, 43, 82),
    )
    leaf_green = color_material(
        images,
        name,
        source,
        "leaf",
        lambda c: c[1] > c[0] * 1.2 and c[1] > c[2] * 1.3 and c[1] < 175,
        (60, 104, 40),
    )
    flower = color_material(
        images,
        name,
        source,
        "lavender",
        lambda c: c[2] > c[0] * 1.15 and c[0] > c[1] * 0.72 and c[2] > 90,
        (117, 124, 193),
    )
    source_wood = images[wood].getpixel((0, 0))[:3]
    tray_top = opaque_source_canvas(images, name, source, source_wood)
    ceramic_source = source_projection(
        images, name, source, "ceramic_projection", images[ivory].getpixel((0, 0))[:3]
    )
    plant_source = source_projection(
        images,
        name,
        source,
        "plant_projection",
        images[leaf_green].getpixel((0, 0))[:3],
    )

    mesh = Mesh()
    surface = float(props.get("Surface", 34)) / 96 * math.sqrt(6)
    board_bottom = surface
    board_top = surface + 0.045
    tray_center = set_mesh_center(layout["tray"], board_top)
    cx, cy = tray_center
    length, depth = 0.7109375, 0.4609375
    if props["Facing"] in {"E", "W"}:
        length, depth = depth, length
    x0, x1 = cx - length / 2, cx + length / 2
    y0, y1 = cy - depth / 2, cy + depth / 2
    tray_bounds = (x0, x1, y0, y1)
    tray_box(mesh, (x0, x1, y0, y1, board_bottom, board_top), tray_top, wood)
    top = board_top

    # The potted lavender is a true hollow, blue-banded ceramic planter.
    plant_xy = tray_supported_center(
        set_mesh_center(layout["plant"], board_top + 0.13), 0.062, tray_bounds
    )
    pot_profiles = [
        (0.0, 0.062),
        (0.025, 0.102),
        (0.09, 0.132),
        (0.17, 0.105),
        (0.205, 0.065),
        (0.24, 0.067),
    ]
    pot_inner = [(0.24, 0.050), (0.21, 0.048), (0.12, 0.080)]
    first_pot_face = len(mesh.faces)
    lathe_open(
        mesh,
        plant_xy,
        top,
        pot_profiles,
        pot_inner,
        [ivory, blue, ivory, ivory, ivory],
        dark_blue,
        ivory,
        close_inner=False,
    )
    project_front_faces(mesh, first_pot_face, ceramic_source)
    soil_z = top + 0.12
    soil_insert(mesh, plant_xy, soil_z, 0.080, 0.006, wood, 10)
    first_plant_face = len(mesh.faces)
    foliage_xy = plant_xy
    stem_base = (foliage_xy[0], foliage_xy[1], soil_z + 0.005)
    bloom_z = top + 0.73
    mesh.segment(
        stem_base, (foliage_xy[0], foliage_xy[1], bloom_z), 0.008, leaf_green, 6
    )
    # Long narrow leaves fan from the central stalk and physically meet it.
    for idx, angle in enumerate((18, 54, 90, 126, 162, 205, 242, 280, 316, 344)):
        a = math.radians(angle)
        start_z = top + 0.20 + (idx % 4) * 0.055
        reach = 0.20 if idx % 2 == 0 else 0.17
        base = (foliage_xy[0], foliage_xy[1], start_z)
        tip = (
            foliage_xy[0] + reach * math.cos(a),
            foliage_xy[1] + reach * math.sin(a),
            start_z + (0.10 if idx % 3 == 0 else 0.05),
        )
        mesh.segment(
            base,
            (
                base[0] + (tip[0] - base[0]) * 0.42,
                base[1] + (tip[1] - base[1]) * 0.42,
                base[2] + (tip[2] - base[2]) * 0.42,
            ),
            0.005,
            leaf_green,
            5,
        )
        leaf(mesh, base, tip, 0.043 if idx % 2 == 0 else 0.034, 0.006, leaf_green)
    # Three supported flowering spikes reproduce the central and side blooms.
    for branch, (dx, dy, height) in enumerate(
        ((-0.075, -0.012, 0.60), (0.0, 0.0, 0.73), (0.074, 0.018, 0.57))
    ):
        base = (foliage_xy[0], foliage_xy[1], top + 0.38)
        endpoint = (foliage_xy[0] + dx, foliage_xy[1] + dy, top + height)
        mesh.segment(base, endpoint, 0.006, leaf_green, 6)
        for idx in range(7):
            t = idx / 6
            z = endpoint[2] - 0.09 + t * 0.13
            angle = (idx + branch * 4) * 2.399963
            offset = 0.008 if idx % 2 else 0.010
            mesh.ellipsoid(
                endpoint[0] + offset * math.cos(angle),
                endpoint[1] + offset * math.sin(angle),
                z,
                0.022,
                0.019,
                0.029,
                flower,
                5,
                2,
            )
    project_front_faces(mesh, first_plant_face, plant_source)

    # Small cream jug/carafe has a real mouth, cobalt foot band, spout and handle.
    jug_xy = tray_supported_center(
        set_mesh_center(layout["jug"], board_top + 0.13), 0.045, tray_bounds
    )
    jug_profiles = [
        (0.0, 0.045),
        (0.018, 0.071),
        (0.075, 0.083),
        (0.14, 0.068),
        (0.18, 0.038),
        (0.215, 0.036),
        (0.235, 0.046),
    ]
    jug_inner = [(0.235, 0.032), (0.21, 0.030), (0.14, 0.044)]
    first_jug_face = len(mesh.faces)
    lathe_open(
        mesh,
        jug_xy,
        top,
        jug_profiles,
        jug_inner,
        [blue, blue, ivory, ivory, ivory, ivory],
        ivory,
        ivory,
    )
    # Handle loop is made from overlapping closed tube segments anchored into the body.
    hx, hy = jug_xy
    handle_points = [
        (hx + 0.052, hy, top + 0.185),
        (hx + 0.105, hy, top + 0.205),
        (hx + 0.125, hy, top + 0.145),
        (hx + 0.108, hy, top + 0.075),
        (hx + 0.059, hy, top + 0.060),
    ]
    for a, b in zip(handle_points, handle_points[1:]):
        mesh.segment(a, b, 0.009, ivory, 6)
    # Short hollow-looking pouring lip: closed tapered spout intersects the jug shoulder.
    spout_direction = 1 if props.get("Facing") in {"S", "E"} else -1
    start = (hx - 0.055 * spout_direction, hy, top + 0.16)
    end = (hx - 0.13 * spout_direction, hy, top + 0.195)
    mesh.segment(start, end, 0.022, ivory, 8)
    project_front_faces(mesh, first_jug_face, ceramic_source)

    # Three low bowls/cups; each has a blue interior visible through its actual opening.
    for cupx, cupy in layout["cups"]:
        cup_xy = tray_supported_center(
            set_mesh_center(
                (cupx, cupy + (0 if props["Facing"] == "E" else 3)), board_top + 0.07
            ),
            0.035,
            tray_bounds,
        )
        first_cup_face = len(mesh.faces)
        cup_profiles = [(0.0, 0.035), (0.014, 0.060), (0.052, 0.073), (0.087, 0.076)]
        cup_inner = [(0.087, 0.061), (0.069, 0.060), (0.026, 0.037)]
        lathe_open(
            mesh,
            cup_xy,
            top,
            cup_profiles,
            cup_inner,
            [ivory, ivory, blue],
            dark_blue,
            ivory,
        )
        project_front_faces(mesh, first_cup_face, ceramic_source)

    refine_anchor_and_height(
        mesh, surface, tray_top, ceramic_source, plant_source, props["Facing"]
    )
    return mesh, (
        "Finite shallow wood serving tray with source-sampled grain, three open blue-lined cups, "
        "open cobalt-banded cream jug, and a hollow ceramic lavender planter with connected stems, "
        "solid leaves and clustered lavender florets. Tray bottom is on the audited Surface support plane."
    )
