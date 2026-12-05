"""Finite countertop DEC VAX-G terminal and source-owned control surfaces."""

from __future__ import annotations

import math
from itertools import permutations
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".tools/pz-model-packs"))

from model_geometry import Mesh

NAMES = {"robin_furniture_light01_62", "robin_furniture_light01_63"}
PREFIX = "estate_light01_62_"
CAMERA_K = 78.383666
FACING = {"robin_furniture_light01_62": "E", "robin_furniture_light01_63": "S"}


def projected_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - CAMERA_K * z
    return max(0.0, min(1.0, (u - 0.5) / 127)), max(0.0, min(1.0, (v - 0.5) / 255))


def source_material(images, name, source, label, predicate, fallback):
    key = PREFIX + name + "_" + label
    if key not in images:
        pixels = np.asarray(source.crop(source.getbbox()))
        mask = np.array([[p[3] >= 128 and predicate(tuple(map(int, p[:3]))) for p in row] for row in pixels])
        side = 6
        counts = np.lib.stride_tricks.sliding_window_view(mask, (side, side)).sum(axis=(-1, -2))
        y, x = np.unravel_index(counts.argmax(), counts.shape)
        patch = pixels[y:y + side, x:x + side, :3].copy()
        tone = np.median(pixels[mask, :3], axis=0) if mask.any() else fallback
        patch[~mask[y:y + side, x:x + side]] = tone
        patch = tone + (patch - patch.mean(axis=(0, 1))) * 0.55
        images[key] = Image.fromarray(np.clip(patch, 0, 255).astype(np.uint8)).convert("RGBA")
    return key


def source_projection(images, name, source, fallback):
    key = PREFIX + name + "_source_surface"
    if key not in images:
        texture = Image.new("RGBA", source.size, fallback + (255,))
        texture.alpha_composite(source.convert("RGBA"))
        texture.putalpha(255)
        images[key] = texture
    return key


def prism_yz(mesh, x0, x1, profile, edge_materials, end_material):
    """Extrude a convex Y/Z casing profile across X with outward winding."""
    signed_area = (
        sum(
            profile[index][0] * profile[(index + 1) % len(profile)][1]
            - profile[(index + 1) % len(profile)][0] * profile[index][1]
            for index in range(len(profile))
        )
        / 2
    )
    if signed_area < 0:
        profile = list(reversed(profile))
        edge_materials = list(reversed(edge_materials))
    mesh.face([(x0, y, z) for y, z in profile][::-1], end_material)
    mesh.face([(x1, y, z) for y, z in profile], end_material)
    for index, (y, z) in enumerate(profile):
        next_y, next_z = profile[(index + 1) % len(profile)]
        material = edge_materials[index]
        mesh.face(
            [
                (x0, y, z),
                (x0, next_y, next_z),
                (x1, next_y, next_z),
                (x1, y, z),
            ],
            material,
        )


def surface_height(y, front_y, front_z, back_y, back_z):
    return front_z + (y - front_y) * (back_z - front_z) / (back_y - front_y)


def planar_prism(
    mesh,
    center,
    width_axis,
    tangent_axis,
    normal,
    half_width,
    half_height,
    thickness,
    side_material,
    top_material,
    bottom_material,
):
    """Add a finite rectangular raised panel on an arbitrary plane."""
    cx, cy, cz = center
    ux, uy, uz = width_axis
    vx, vy, vz = tangent_axis
    nx, ny, nz = normal
    coordinates = [
        (-half_width, -half_height),
        (-half_width, half_height),
        (half_width, half_height),
        (half_width, -half_height),
    ]
    top, bottom = [], []
    for a, b in coordinates:
        point = (cx + ux * a + vx * b, cy + uy * a + vy * b, cz + uz * a + vz * b)
        top.append(tuple(point[j] + normal[j] * thickness / 2 for j in range(3)))
        bottom.append(tuple(point[j] - normal[j] * thickness / 2 for j in range(3)))
    mesh.face(top, top_material, [projected_uv(point) for point in top])
    mesh.face(bottom[::-1], bottom_material)
    for index in range(4):
        nxt = (index + 1) % 4
        mesh.face([bottom[index], bottom[nxt], top[nxt], top[index]], side_material)


def add_front_box(mesh, bounds, material):
    x0, x1, z0, z1, y = bounds
    mesh.box(x0, x1, y, y + 0.006, z0, z1, material)


def source_mesh(images, name, source, surface):
    shell_material = source_material(
        images,
        name,
        source,
        "gray_case",
        lambda c: min(c) > 120 and max(c) - min(c) < 28,
        (184, 185, 183),
    )
    edge = source_material(
        images,
        name,
        source,
        "gray_edges",
        lambda c: min(c) > 95 and max(c) - min(c) < 40,
        (150, 153, 151),
    )
    dark = source_material(
        images, name, source, "dark_bezel", lambda c: max(c) < 90, (40, 46, 44)
    )
    grille = source_material(
        images,
        name,
        source,
        "vent_gray",
        lambda c: max(c) < 150 and min(c) > 70,
        (108, 113, 112),
    )
    projection = source_projection(images, name, source, (184, 185, 183))
    shell = Mesh()

    xhalf, front_y, back_y = 0.29, 0.21, -0.21
    base_top = surface + 0.20
    front_z, back_z = surface + 0.225, surface + 0.49
    profile = [
        (back_y, surface),
        (front_y, surface),
        (front_y, base_top),
        (front_y, front_z),
        (-0.025, back_z),
        (back_y, back_z),
    ]
    shell_start = len(shell.faces)
    prism_yz(
        shell,
        -xhalf,
        xhalf,
        profile,
        [shell_material, projection, projection, shell_material, projection, edge],
        shell_material,
    )

    # A recessed sloped CRT/control area and its small monochrome status display.
    depth, rise = front_y + 0.025, back_z - front_z
    length = math.hypot(depth, rise)
    tangent = (0.0, -depth / length, rise / length)
    normal = (0.0, rise / length, depth / length)
    panel_y = 0.072
    panel_z = surface_height(panel_y, front_y, front_z, -0.025, back_z)
    bezel = source_material(
        images, name, source, "screen_bezel", lambda c: 20 < c[0] < 62 and c[1] > c[0] + 24 and abs(c[1] - c[2]) < 14, (28, 72, 69)
    )
    main_screen = PREFIX + name + "_display"
    status_screen = PREFIX + name + "_status"
    main_x = -0.075 if name.endswith("_62") else 0.015
    small_x = 0.215 if name.endswith("_62") else -0.222
    planar_prism(
        shell,
        (main_x, panel_y, panel_z),
        (1.0, 0.0, 0.0),
        tangent,
        normal,
        0.151,
        0.112,
        0.012,
        edge,
        bezel,
        bezel,
    )
    planar_prism(
        shell,
        (main_x, panel_y, panel_z + 0.008),
        (1.0, 0.0, 0.0),
        tangent,
        normal,
        0.143,
        0.104,
        0.002,
        bezel,
        main_screen,
        bezel,
    )

    status_y = 0.085
    status_z = surface_height(status_y, front_y, front_z, -0.025, back_z)
    planar_prism(
        shell,
        (small_x, status_y, status_z),
        (1.0, 0.0, 0.0),
        tangent,
        normal,
        0.054,
        0.064,
        0.012,
        edge,
        bezel,
        bezel,
    )
    planar_prism(
        shell,
        (small_x, status_y, status_z + 0.008),
        (1.0, 0.0, 0.0),
        tangent,
        normal,
        0.041,
        0.048,
        0.002,
        dark,
        status_screen,
        dark,
    )

    # Lower front controls: a narrow status window and restrained molded seams.
    add_front_box(shell, (0.11, 0.19, surface + 0.105, surface + 0.14, front_y), edge)
    add_front_box(
        shell,
        (0.122, 0.176, surface + 0.11, surface + 0.135, front_y + 0.006),
        projection,
    )
    for x in (-0.17, -0.12, 0.01, 0.055):
        add_front_box(
            shell, (x, x + 0.012, surface + 0.17, surface + 0.178, front_y), grille
        )

    # The two orthogonal source facings both show lower side ventilation.
    # Keep the vents flush with the housing and break up the rear service cover.
    for side in (-1, 1):
        outer = sorted((side * xhalf, side * (xhalf + 0.002)))
        shell.box(*outer, -0.157, -0.025, surface + 0.06, surface + 0.177, edge)
        slot = sorted((side * (xhalf + 0.001), side * (xhalf + 0.003)))
        for row in range(5):
            y = -0.145 + row * 0.023
            for col in range(5):
                z = surface + 0.074 + col * 0.018
                shell.box(*slot, y, y + 0.010, z, z + 0.005, grille)
    shell.box(
        -0.199,
        0.199,
        back_y - 0.004,
        back_y + 0.001,
        surface + 0.078,
        surface + 0.379,
        edge,
    )
    for row in range(5):
        z = surface + 0.235 + row * 0.020
        shell.box(-0.117, 0.117, back_y - 0.006, back_y - 0.003, z, z + 0.006, grille)
    shell.box(
        -0.145,
        -0.067,
        back_y - 0.008,
        back_y - 0.003,
        surface + 0.121,
        surface + 0.153,
        dark,
    )

    # Broad top cover seam and a short hinge-like service line are shallow molded details.
    shell.box(-0.205, 0.205, -0.13, -0.124, back_z - 0.002, back_z + 0.001, edge)

    # Project the sampled source face only onto outward, camera-visible case facets.
    view = np.array((0.6123724357, 0.6123724357, 0.5))
    for index in range(shell_start, len(shell.faces)):
        points, material, uv = shell.faces[index]
        if material != projection:
            continue
        normal_vec = np.cross(
            np.subtract(points[1], points[0]), np.subtract(points[2], points[0])
        )
        length = float(np.linalg.norm(normal_vec))
        if length > 1e-12 and float(normal_vec @ view) > length * 0.05:
            shell.faces[index] = (
                points,
                material,
                [projected_uv(point) for point in points],
            )
    return shell


def align_bbox(mesh, source, projected_materials):
    # The source contour is about 4% tighter than the first physical fit in
    # each projected axis; preserve the Surface contact while reducing it.
    floor = 34 / 96 * math.sqrt(6)
    mesh = mesh.transformed(scale=0.96)
    mesh = mesh.transformed(dz=floor * (1 - 0.96))
    points = [point for face, _, _ in mesh.faces for point in face]
    projected = [
        (64 + 64 * (x - y), 224 + 32 * (x + y) - CAMERA_K * z) for x, y, z in points
    ]
    current = (
        (min(p[0] for p in projected) + max(p[0] for p in projected)) / 2,
        (min(p[1] for p in projected) + max(p[1] for p in projected)) / 2,
    )
    target_box = source.getbbox()
    target = ((target_box[0] + target_box[2]) / 2, (target_box[1] + target_box[3]) / 2)
    du, dv = target[0] - current[0], target[1] - current[1]
    dx, dy = (du / 64 + dv / 32) / 2, (dv / 32 - du / 64) / 2
    mesh = mesh.transformed(dx=dx, dy=dy)
    view = np.array((0.6123724357, 0.6123724357, 0.5))
    for index, (points, material, uv) in enumerate(mesh.faces):
        if material not in projected_materials:
            continue
        normal = np.cross(
            np.subtract(points[1], points[0]), np.subtract(points[2], points[0])
        )
        length = float(np.linalg.norm(normal))
        if length > 1e-12 and float(normal @ view) > length * 0.05:
            mesh.faces[index] = (
                points,
                material,
                [projected_uv(point) for point in points],
            )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if props.get("Facing") != FACING[name]:
        raise ValueError(f"Unexpected facing for {name}: {props.get('Facing')}")
    source = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    source.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    surface = float(props.get("Surface", 34)) / 96 * math.sqrt(6)
    mesh = source_mesh(images, name, source, surface)
    projection = PREFIX + name + "_source_surface"
    if props["Facing"] == "E":
        mesh = mesh.transformed(degrees=270)
    mesh = align_bbox(mesh, source, {projection})
    # Each display samples only the lit area inside its own source bezel.
    if name.endswith("_62"):
        quads = (((25,30),(40,22),(48,35),(33,43)), ((49,19),(55,16),(58,22),(52,25)))
    else:
        quads = (((16,35),(23,23),(38,30),(31,43)), ((5,22),(8,16),(14,19),(11,25)))
    for index, (points, material, _) in enumerate(mesh.faces):
        if material not in (PREFIX + name + "_display", PREFIX + name + "_status"):
            continue
        corners = quads[int(material.endswith("_status"))]
        source_uv = np.array([((x + values[4])/127, (y + values[5])/255) for x,y in corners])
        current = np.array([projected_uv(point) for point in points])
        centered = current - current.mean(axis=0)
        def error(order):
            aligned = source_uv[list(order)]
            return np.sum((aligned - aligned.mean(axis=0) - centered)**2)
        order = min(permutations(range(4)), key=error)
        mesh.faces[index] = points, projection, [tuple(source_uv[j]) for j in order]
    return mesh, (
        "Finite light-gray VAX-G countertop terminal with an angled source-textured display/control plane, "
        "separate dark status window, lower front controls, flush side vents and a fitted rear service cover."
    )
