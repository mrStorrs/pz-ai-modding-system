"""Finite source-fitted curtains and wall-mounted rods for Estate 39."""

import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / ".tools/pz-model-packs"))
from model_geometry import Mesh


K = 78.383666
NAMES = {f"robin_furniture02_{n}": n for n in range(40, 48)}
FACINGS = {name: ("N" if number <= 43 else "W") for name, number in NAMES.items()}
PANEL_STATES = {
    "robin_furniture02_40": "narrow-left",
    "robin_furniture02_41": "full",
    "robin_furniture02_42": "narrow-right",
    "robin_furniture02_43": "rod-only",
    "robin_furniture02_44": "narrow-left",
    "robin_furniture02_45": "full",
    "robin_furniture02_46": "narrow-right",
    "robin_furniture02_47": "rod-only",
}


def color_masks(image):
    rgba = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    r, g, b, a = (rgba[:, :, i].astype(np.int16) for i in range(4))
    cloth = (a >= 32) & (g > r * 1.08) & (b > r * 1.02) & (g > 90)
    gray = (
        (a >= 32)
        & (
            (
                np.max(rgba[:, :, :3], axis=2).astype(np.int16)
                - np.min(rgba[:, :, :3], axis=2).astype(np.int16)
            )
            < 38
        )
        & (rgba[:, :, :3].mean(axis=2) > 90)
    )
    return rgba, cloth, gray


def restore_canvas(values, image):
    full = Image.new("RGBA", (int(values[6]), int(values[7])))
    full.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return full


def make_cloth_texture(name, image, images):
    key = f"curtain02_{name}_cloth"
    if key in images:
        return key
    rgba, cloth, _ = color_masks(image)
    rgba, _, _ = color_masks(image)
    ys, xs = np.where(cloth)
    if len(xs) < 1000:
        raise ValueError(f"Missing cloth source pixels for {name}")
    x0, x1, y0 = int(xs.min()), int(xs.max()), int(ys.min())
    rows = np.arange(rgba.shape[0])[:, None]
    panel_alpha = (rgba[:, x0 : x1 + 1, 3] >= 32) & (rows >= 78)
    y1 = int(np.where(panel_alpha)[0].max())
    source = rgba[y0 : y1 + 1, x0 : x1 + 1].copy()
    mask = cloth[y0 : y1 + 1, x0 : x1 + 1]
    valid_rows = np.where(mask.any(axis=1))[0]
    if not len(valid_rows):
        raise ValueError(f"Empty textile field for {name}")
    for row in range(source.shape[0]):
        if mask[row].any():
            known = np.where(mask[row])[0]
            for col in range(source.shape[1]):
                nearest = known[np.argmin(np.abs(known - col))]
                source[row, col] = source[row, nearest]
        else:
            nearest = valid_rows[np.argmin(np.abs(valid_rows - row))]
            source[row] = source[nearest]
    source[:, :, :3] = np.clip(
        np.rint(source[:, :, :3].astype(np.float32) * 1.26), 0, 255
    ).astype(np.uint8)
    images[key] = Image.fromarray(source, "RGBA")
    return key


def make_metal_texture(source_art, images):
    keys = {
        "top": "curtain02_metal_top",
        "mid": "curtain02_metal_mid",
        "low": "curtain02_metal_low",
    }
    if all(key in images for key in keys.values()):
        return keys
    samples = {"top": [], "mid": [], "low": []}
    for name in ("robin_furniture02_43", "robin_furniture02_47"):
        values, image = source_art[name]
        image = restore_canvas(values, image)
        rgba, _, gray = color_masks(image)
        yy, xx = np.indices(gray.shape)
        rail = gray & (yy < 70) & (np.abs(xx - (40 if name.endswith("43") else 84)) > 4)
        colors = rgba[rail, :3]
        if len(colors):
            value = colors.mean(axis=1)
            for label, low, high in (
                ("low", 100, 145),
                ("mid", 145, 200),
                ("top", 200, 256),
            ):
                selected = colors[(value >= low) & (value < high)]
                samples[label].extend(selected.tolist())
    if not all(samples.values()):
        raise ValueError("Missing original rod finish samples")
    gains = {"top": 1.28, "mid": 1.25, "low": 1.05}
    for label, key in keys.items():
        color = tuple(
            min(255, int(round(value * gains[label])))
            for value in np.median(np.asarray(samples[label]), axis=0)
        )
        images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return keys


def wall_xy(facing, px):
    if facing == "N":
        return 0.5 + (px - 64) / 64, 0.5
    return 0.5, 1.5 - px / 64


def source_z(facing, px, py):
    x, y = wall_xy(facing, px)
    return (224 + 32 * (x + y) - py) / K


def rod_fit(name, facing, image):
    rgba, _, gray = color_masks(image)
    yy, xx = np.indices(gray.shape)
    gray &= yy < 76
    if not gray.any():
        raise ValueError(f"No source rod pixels for {name}")
    counts = gray.sum(axis=0)
    bracket_x = int(np.argmax(counts))
    points = []
    for px in range(128):
        if abs(px - bracket_x) <= 4:
            continue
        rows = np.where(gray[:, px])[0]
        rows = rows[(rows >= 24) & (rows <= 72)]
        if len(rows):
            center = float(np.median(rows))
            points.append((px, center))
    if len(points) < 8:
        raise ValueError(f"Insufficient source rail line for {name}")
    centers = np.asarray(points)
    slope, intercept = np.polyfit(centers[:, 0], centers[:, 1], 1)
    mid_x = float(np.median(centers[:, 0]))
    mid_y = slope * mid_x + intercept
    z = source_z(facing, mid_x, mid_y)
    extents = np.where(gray.any(axis=0))[0]
    x0, x1 = float(extents.min() + 1), float(extents.max() - 1)
    bracket_world = wall_xy(facing, bracket_x)
    return x0, x1, z, bracket_world


def add_rail_and_bracket(mesh, facing, image, metal):
    name = "robin_furniture02_43" if facing == "N" else "robin_furniture02_47"
    x0, x1, z, bracket = rod_fit(name, facing, image)
    a, b = wall_xy(facing, x0), wall_xy(facing, x1)
    radius = 0.018
    axis_depth = 0.012
    z_axis = z + 0.816497 * axis_depth
    if facing == "N":
        rail_box(
            mesh,
            (
                min(a[0], b[0]) + axis_depth,
                max(a[0], b[0]) + axis_depth,
                0.512 - 0.024,
                0.512 + 0.024,
                z_axis - radius,
                z_axis + radius,
            ),
            metal,
            "N",
        )
        cx = bracket[0]
        box(
            mesh,
            (cx - 0.032, cx + 0.032, 0.5, 0.535, z - 0.025, z + 0.20),
            metal["mid"],
        )
    else:
        rail_box(
            mesh,
            (
                0.512 - 0.024,
                0.512 + 0.024,
                min(a[1], b[1]) + axis_depth,
                max(a[1], b[1]) + axis_depth,
                z_axis - radius,
                z_axis + radius,
            ),
            metal,
            "W",
        )
        cy = bracket[1]
        box(
            mesh,
            (0.5, 0.535, cy - 0.032, cy + 0.032, z - 0.025, z + 0.20),
            metal["mid"],
        )
    return z, radius


def rail_box(mesh, bounds, materials, facing):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    if facing == "N":
        faces = (
            ((a, d, c, b), materials["low"]),
            ((e, f, g, h), materials["low"]),
            ((a, b, f, e), materials["low"]),
            ((d, h, g, c), materials["top"]),
            ((a, e, h, d), materials["mid"]),
            ((b, c, g, f), materials["mid"]),
        )
    else:
        faces = (
            ((a, d, c, b), materials["low"]),
            ((e, f, g, h), materials["low"]),
            ((a, b, f, e), materials["mid"]),
            ((d, h, g, c), materials["low"]),
            ((a, e, h, d), materials["low"]),
            ((b, c, g, f), materials["top"]),
        )
    uv = ((0, 0), (0, 1), (1, 1), (1, 0))
    for points, material in faces:
        mesh.face(points, material, uv)


def box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    points = (
        ((x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)),
        ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
        ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)),
        ((x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)),
        ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),
        ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
    )
    uv = ((0, 0), (0, 1), (1, 1), (1, 0))
    for face in points:
        mesh.face(face, material, uv)


def cloth_bounds(image):
    rgba, cloth, _ = color_masks(image)
    ys, xs = np.where(cloth)
    x0, x1 = int(xs.min()), int(xs.max())
    top_values, bottom_values = [], []
    for px in range(x0, x1 + 1):
        top = np.where(cloth[:, px])[0]
        opaque_rows = np.where(
            (rgba[:, px, 3] >= 32) & (np.arange(rgba.shape[0]) >= 78)
        )[0]
        top_values.append(float(top.min()) if len(top) else None)
        bottom_values.append(float(opaque_rows.max()) if len(opaque_rows) else None)
    valid_top = [(i, value) for i, value in enumerate(top_values) if value is not None]
    valid_bottom = [
        (i, value) for i, value in enumerate(bottom_values) if value is not None
    ]
    for i in range(len(top_values)):
        if top_values[i] is None:
            j, value = min(valid_top, key=lambda pair: abs(pair[0] - i))
            top_values[i] = value
        if bottom_values[i] is None:
            nearest = min(valid_bottom, key=lambda pair: abs(pair[0] - i), default=None)
            bottom_values[i] = (
                max(top_values[i] + 1, nearest[1]) if nearest else top_values[i] + 1
            )
        if bottom_values[i] < top_values[i]:
            bottom_values[i] = top_values[i] + 1
    panel_alpha = (rgba[:, x0 : x1 + 1, 3] >= 32) & (
        np.arange(rgba.shape[0])[:, None] >= 78
    )
    image_y0 = int(ys.min())
    image_y1 = int(np.where(panel_alpha)[0].max())
    return x0, x1, top_values, bottom_values, image_y0, image_y1


def add_cloth(mesh, name, facing, image, material, rail_z, rail_radius):
    rgba, cloth, _ = color_masks(image)
    x0, x1, top_values, bottom_values, image_y0, image_y1 = cloth_bounds(image)
    width = x1 - x0
    columns = max(9, int(math.ceil(width / 3)) + 1)
    rows = 9
    state = PANEL_STATES[name]
    folds = 6 if state == "full" else 3
    amplitude = 0.01 if state == "full" else 0.008
    front, back, uvs = [], [], []
    for row in range(rows):
        f = row / (rows - 1)
        front_row, back_row, uv_row = [], [], []
        for col in range(columns):
            t = col / (columns - 1)
            sx = x0 + width * t
            nearest = int(round(sx - x0))
            top = top_values[max(0, min(len(top_values) - 1, nearest))]
            bottom = bottom_values[max(0, min(len(bottom_values) - 1, nearest))]
            sy = top + f * (bottom - top)
            x, y = wall_xy(facing, sx)
            z = source_z(facing, sx, sy)
            if row == 0:
                z = max(z, rail_z - rail_radius * 0.45)
            wave = amplitude * math.sin(math.pi * t) * math.cos(math.tau * folds * t)
            depth = 0.02 + wave
            z_front = z + 0.816497 * depth
            z_back = z_front - 0.816497 * 0.008
            front_row.append((x + depth, y + depth, z_front))
            back_row.append((x + depth - 0.008, y + depth - 0.008, z_back))
            uv_row.append((t, (sy - image_y0) / max(1, image_y1 - image_y0)))
        front.append(front_row)
        back.append(back_row)
        uvs.append(uv_row)

    edge_material = f"{material}_edge"
    for row in range(rows - 1):
        for col in range(columns - 1):
            mesh.face(
                [
                    front[row][col],
                    front[row][col + 1],
                    front[row + 1][col + 1],
                    front[row + 1][col],
                ],
                material,
                [
                    uvs[row][col],
                    uvs[row][col + 1],
                    uvs[row + 1][col + 1],
                    uvs[row + 1][col],
                ],
            )
            mesh.face(
                [
                    back[row][col],
                    back[row + 1][col],
                    back[row + 1][col + 1],
                    back[row][col + 1],
                ],
                material,
                [
                    uvs[row][col],
                    uvs[row + 1][col],
                    uvs[row + 1][col + 1],
                    uvs[row][col + 1],
                ],
            )
    for row in range(rows - 1):
        mesh.face(
            [front[row][0], front[row + 1][0], back[row + 1][0], back[row][0]],
            edge_material,
            [uvs[row][0], uvs[row + 1][0], uvs[row + 1][0], uvs[row][0]],
        )
        mesh.face(
            [front[row][-1], back[row][-1], back[row + 1][-1], front[row + 1][-1]],
            edge_material,
            [uvs[row][-1], uvs[row][-1], uvs[row + 1][-1], uvs[row + 1][-1]],
        )
    for col in range(columns - 1):
        mesh.face(
            [front[0][col], back[0][col], back[0][col + 1], front[0][col + 1]],
            edge_material,
            [uvs[0][col], uvs[0][col], uvs[0][col + 1], uvs[0][col + 1]],
        )
        mesh.face(
            [front[-1][col], front[-1][col + 1], back[-1][col + 1], back[-1][col]],
            edge_material,
            [uvs[-1][col], uvs[-1][col + 1], uvs[-1][col + 1], uvs[-1][col]],
        )
    mesh.smooth({material})


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Source art is required for the curtain's own finish")
    facing = FACINGS[name]
    if props.get("Facing") != facing:
        raise ValueError(f"Facing mismatch for {name}")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected source canvas size for {name}: {values[6:8]}")
    image = restore_canvas(values, image)
    metal = make_metal_texture(source_art, images)
    mesh = Mesh()
    rail_z, radius = add_rail_and_bracket(mesh, facing, image, metal)
    state = PANEL_STATES[name]
    if state != "rod-only":
        fabric = make_cloth_texture(name, image, images)
        images[f"{fabric}_edge"] = images[fabric]
        add_cloth(mesh, name, facing, image, fabric, rail_z, radius)
    desc = f"{facing}-facing fitted rod/bracket with {state} corrugated cloth"
    return mesh, desc
