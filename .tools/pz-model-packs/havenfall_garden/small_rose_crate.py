"""Source-driven meshes for the HavenFall flower crates."""

from __future__ import annotations

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh  # noqa: E402


PREFIX = "hf_wallvines02_108_"


def _palette(image: Image.Image) -> dict[str, tuple[int, int, int]]:
    a = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    rgb = a[:, :, :3].astype(float)
    alpha = a[:, :, 3] >= 96
    r, g, b = rgb.transpose(2, 0, 1)
    masks = {
        "wood": alpha
        & (r > 24)
        & (r > g * 1.02)
        & (g > b * 1.03)
        & (r < 190)
        & (g < 160),
        "leaf": alpha & (g > r * 1.08) & (g > b * 1.08) & (g < 180) & (g > 28),
        "pink": alpha & (r > g * 1.12) & (b > g * 1.10) & (r > 80) & (b > 55),
        "cream": alpha & (r > 110) & (g > 90) & (b > 50) & (r - b < 100) & (r - g < 65),
        "soil": alpha & (r > g * 1.07) & (g > b * 1.02) & (g < 105),
    }
    defaults = {
        "wood": (125, 89, 55),
        "leaf": (71, 111, 48),
        "pink": (186, 82, 115),
        "cream": (203, 187, 139),
        "soil": (62, 48, 34),
    }
    colors = {}
    for key, mask in masks.items():
        pixels = rgb[mask]
        chosen = (
            tuple(int(round(x)) for x in np.median(pixels, axis=0))
            if len(pixels)
            else defaults[key]
        )
        if key == "leaf":
            chosen = tuple(
                min(255, max(floor, int(round(c * 1.1))))
                for c, floor in zip(chosen, (12, 14, 8))
            )
        elif key == "cream":
            chosen = tuple(min(255, int(round(c * 1.32))) for c in chosen)
        colors[key] = chosen
    wood_mask = masks["wood"]
    yy = np.where(wood_mask)[0]
    if len(yy):
        split = int((int(yy.min()) + int(yy.max())) * 0.5)
        for key, mask in (
            ("wood_upper", wood_mask & (np.indices(wood_mask.shape)[0] < split)),
            ("wood_lower", wood_mask & (np.indices(wood_mask.shape)[0] >= split)),
        ):
            samples = rgb[mask]
            colors[key] = (
                tuple(int(round(c)) for c in np.median(samples, axis=0))
                if len(samples)
                else colors["wood"]
            )
    else:
        colors["wood_upper"] = colors["wood_lower"] = colors["wood"]
    wood_base = colors["wood"]
    colors["wood_seam"] = tuple(int(round(c * 0.58)) for c in wood_base)
    return colors


def _material(colors, key):
    rgb = colors[key]
    return PREFIX + key + "_" + "".join(f"{c:02x}" for c in rgb)


def _box(mesh: Mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        mesh.face(points, material, uv=((0, 0), (1, 0), (1, 1), (0, 1)))


def _tube(mesh: Mesh, a, b, radius, material, sides=6):
    axis = np.asarray(b, float) - np.asarray(a, float)
    axis /= np.linalg.norm(axis)
    ref = np.array((1.0, 0.0, 0.0)) if abs(axis[0]) < 0.8 else np.array((0.0, 1.0, 0.0))
    u = np.cross(axis, ref)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    rings = []
    for p in (np.asarray(a, float), np.asarray(b, float)):
        rings.append(
            [
                tuple(
                    p
                    + radius
                    * (
                        u * math.cos(i * math.tau / sides)
                        + v * math.sin(i * math.tau / sides)
                    )
                )
                for i in range(sides)
            ]
        )
    low, high = rings
    mesh.face(low[::-1], material)
    mesh.face(high, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face((low[i], low[j], high[j], high[i]), material)


def _ellipsoid(mesh, center, radii, material, sides=8, rings=4):
    x, y, z = center
    rx, ry, rz = radii
    rows = [
        [
            (
                x + rx * math.cos(phi) * math.cos(i * math.tau / sides),
                y + ry * math.cos(phi) * math.sin(i * math.tau / sides),
                z + rz * math.sin(phi),
            )
            for i in range(sides)
        ]
        for phi in (-math.pi / 2 + j * math.pi / rings for j in range(1, rings))
    ]
    low, high = (x, y, z - rz), (x, y, z + rz)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face((low, rows[0][j], rows[0][i]), material)
        mesh.face((rows[-1][i], rows[-1][j], high), material)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face((lower[i], lower[j], upper[j], upper[i]), material)


def _planter(mesh, color):
    wood, soil = _material(color, "wood"), _material(color, "soil")
    plank = [
        _material(color, key)
        for key in ("wood_lower", "wood_seam", "wood_seam", "wood_upper", "wood_upper")
    ]
    outer, inner = 0.37, 0.325
    floor, top, dirt = 0.0, 0.285, 0.185
    ob = [
        (-outer, -outer, floor),
        (outer, -outer, floor),
        (outer, outer, floor),
        (-outer, outer, floor),
    ]
    profiles = [
        [(x * r / outer, y * r / outer, z) for x, y, _ in ob]
        for z, r in (
            (0.1375, outer),
            (0.1405, outer - 0.003),
            (0.1445, outer - 0.003),
            (0.1475, outer),
            (top, outer),
        )
    ]
    outer_rings = [ob, *profiles]
    ib = [
        (-inner, -inner, dirt),
        (inner, -inner, dirt),
        (inner, inner, dirt),
        (-inner, inner, dirt),
    ]
    it = [(x, y, top) for x, y, _ in ib]
    ot = outer_rings[-1]
    mesh.face((ob[3], ob[2], ob[1], ob[0]), wood, ((0, 0), (1, 0), (1, 1), (0, 1)))
    for i in range(4):
        j = (i + 1) % 4
        for level in range(len(outer_rings) - 1):
            low, high = outer_rings[level], outer_rings[level + 1]
            mesh.face(
                (low[i], low[j], high[j], high[i]),
                plank[level],
                ((0, 1), (1, 1), (1, 0), (0, 0)),
            )
        mesh.face((it[i], it[j], ib[j], ib[i]), wood, ((0, 0), (1, 0), (1, 1), (0, 1)))
        mesh.face((ot[i], ot[j], it[j], it[i]), wood, ((0, 0), (1, 0), (1, 1), (0, 1)))
    mesh.face((ib[0], ib[1], ib[2], ib[3]), soil, ((0, 0), (1, 0), (1, 1), (0, 1)))


def _plant(mesh, color):
    leaf = _material(color, "leaf")
    pink = _material(color, "pink")
    cream = _material(color, "cream")
    centers = [
        (-0.20, -0.18),
        (-0.03, -0.20),
        (0.17, -0.16),
        (-0.20, 0.02),
        (0, 0.0),
        (0.20, 0.04),
        (-0.12, 0.20),
        (0.12, 0.20),
    ]
    for i, (x, y) in enumerate(centers):
        height = 0.39 + (i % 3) * 0.035
        # Stems root below the soil surface; every leaf and flower is a closed volume.
        _tube(mesh, (x * 0.68, y * 0.68, 0.14), (x, y, height + 0.012), 0.012, leaf, 6)
        for dx, dy, dz, angle in (
            (-0.055, 0, 0.09, 0),
            (0.05, 0.025, 0.07, 0.8),
            (0, -0.065, 0.13, 0),
        ):
            xx, yy = x + dx, y + dy
            leaf_z = height - dz
            _tube(mesh, (xx, yy, 0.14), (xx, yy, leaf_z + 0.032), 0.008, leaf, 6)
            _ellipsoid(mesh, (xx, yy, leaf_z), (0.09, 0.05, 0.025), leaf, 7, 3)
        if i in (0, 1, 2, 4, 5, 6, 7):
            mat = cream if i in (0, 5, 6) else pink
            # Layered compact petals and a small center produce a rounded flower head.
            fx, fy, fz = x, y, height + 0.045
            _ellipsoid(mesh, (fx, fy, fz), (0.052, 0.048, 0.040), mat, 8, 4)
            for j in range(7):
                theta = math.tau * j / 7
                _ellipsoid(
                    mesh,
                    (fx + 0.035 * math.cos(theta), fy + 0.035 * math.sin(theta), fz),
                    (0.036, 0.026, 0.018),
                    mat,
                    6,
                    3,
                )
                _ellipsoid(
                    mesh,
                    (
                        fx + 0.017 * math.cos(theta + 0.22),
                        fy + 0.017 * math.sin(theta + 0.22),
                        fz + 0.012,
                    ),
                    (0.024, 0.019, 0.015),
                    mat,
                    6,
                    3,
                )
            _ellipsoid(
                mesh,
                (fx, fy, fz + 0.006),
                (0.014, 0.014, 0.012),
                _material(color, "flower_center"),
                6,
                3,
            )
    # Additional visible cream clusters are lower and slightly offset from the roses.
    for x, y in ((-0.25, 0.12), (0.24, -0.04)):
        _tube(mesh, (x, y, 0.14), (x, y, 0.43), 0.010, leaf, 6)
        for j in range(5):
            theta = math.tau * j / 5
            _ellipsoid(
                mesh,
                (x + 0.017 * math.cos(theta), y + 0.017 * math.sin(theta), 0.43),
                (0.018, 0.015, 0.012),
                cream,
                6,
                3,
            )
        _ellipsoid(
            mesh,
            (x, y, 0.435),
            (0.009, 0.009, 0.009),
            _material(color, "flower_center"),
            6,
            3,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in {
        "HavenFall-f_wallvines-02_108",
        "HavenFall-f_wallvines-02_109",
    }:
        return None
    colors = _palette(image)
    crate_sprites = ("HavenFall-f_wallvines-02_108", "HavenFall-f_wallvines-02_109")
    if source_art and all(tile in source_art for tile in crate_sprites):
        source_palettes = [_palette(source_art[tile][1]) for tile in crate_sprites]
        for key in ("wood", "wood_upper", "wood_lower"):
            samples = [palette[key] for palette in source_palettes if key in palette]
            if samples:
                colors[key] = tuple(
                    min(255, int(round(float(np.mean(samples, axis=0)[channel]) * 2.1)))
                    for channel in range(3)
                )
        colors["wood_seam"] = tuple(int(round(c * 0.58)) for c in colors["wood"])
    colors["flower_center"] = (159, 112, 52)
    for key, rgb in colors.items():
        material = PREFIX + key + "_" + "".join(f"{c:02x}" for c in rgb)
        if material not in images:
            images[material] = Image.new("RGBA", (8, 8), rgb + (255,))
    center = _material(colors, "flower_center")
    if center not in images:
        images[center] = Image.new("RGBA", (8, 8), (159, 112, 52, 255))
    mesh = Mesh()
    _planter(mesh, colors)
    _plant(mesh, colors)
    # The source canvases carry distinct tile-origin offsets for the two facings.
    # Fit those measured alpha centers while keeping one shared crate footprint.
    facing = props.get("Facing")
    dx, dy = (-0.114, 0.054) if facing == "E" else (0.026, -0.132)
    flower_height = -0.01 if facing == "E" else 0.013
    for face_index, (points, material, uv) in enumerate(mesh.faces):
        moved = []
        for x, y, z in points:
            if facing == "S":
                x, y = -y, x
            if "wood" not in material and "soil" not in material:
                z += flower_height
            moved.append((x * 0.98 + dx, y * 0.98 + dy, z))
        mesh.faces[face_index] = (moved, material, uv)
    return (
        mesh,
        "Floor-standing open flower crate with a two-course grooved wood shell, finite soil fill, rooted leaf stems, closed foliage and layered pink/cream blossoms.",
    )
