"""Source-derived finite glass stair-balustrade pieces in both edge orientations."""

import math
import numpy as np
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_robin_stair01_16_"
CANVAS = (128, 256)
K = 78.383666
NORTH = {16, 17, 18, 19, 20, 48, 49, 50, 51, 52}
DARK = set(range(16, 29))
PALE = set(range(48, 61))
SHAPES = {
    16: "long_lower",
    17: "long_upper",
    18: "rising_glass_end",
    19: "falling_glass_end",
    20: "foot_connector",
    24: "long_lower",
    25: "long_upper",
    26: "rising_glass_end",
    27: "falling_glass_end",
    28: "foot_connector",
    48: "long_lower",
    49: "long_upper",
    50: "rising_glass_end",
    51: "falling_glass_end",
    52: "foot_connector",
    56: "long_lower",
    57: "long_upper",
    58: "rising_glass_end",
    59: "falling_glass_end",
    60: "foot_connector",
}
RAIL_IDS = {16, 17, 19, 20, 24, 25, 27, 28, 48, 49, 51, 52, 56, 57, 59, 60}


def source_name(name):
    try:
        return int(name.rsplit("_", 1)[1])
    except (ValueError, IndexError):
        return None


def restore(values, image):
    if list(values[6:8]) != list(CANVAS):
        raise ValueError(f"Unexpected source canvas for a 2x sprite: {values[6:8]}")
    full = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    full.alpha_composite(image, (values[4], values[5]))
    return full


def glass_mask(rgba):
    color = rgba[:, :, :3].astype(np.int16)
    alpha = rgba[:, :, 3]
    return (
        (alpha >= 80)
        & (alpha <= 125)
        & (color[:, :, 2] > color[:, :, 0] + 10)
        & (color[:, :, 1] > color[:, :, 0] + 5)
    )


def convex_hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("A glass panel needs at least three source corners")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for point in points:
        while len(lower) > 1 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) > 1 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def pane_outline(mask, minimum=80):
    ys, xs = np.where(mask)
    if len(xs) < minimum:
        raise ValueError("No source-defined glass infill found")
    cells = []
    for x, y in zip(xs, ys):
        cells.extend(((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
    return convex_hull(cells)


def world(u, v, zside):
    if zside == "N":
        x = (u - 94.72) / 64.0
        y = -0.48
        z = (208.64 + 32.0 * x - v) / K
        return x, y, z
    y = (33.28 - u) / 64.0
    x = -0.48
    z = (208.64 + 32.0 * y - v) / K
    return x, y, z


def cap_world(u, v, zside):
    if zside == "N":
        x = (u - 95.36) / 64.0
        y = -0.49
        return x, y, (208.32 + 32.0 * x - v) / K
    y = (32.64 - u) / 64.0
    x = -0.49
    return x, y, (208.32 + 32.0 * y - v) / K


def source_uv(u, v, crop):
    left, top, width, height, pad = crop
    return ((u - left + pad - 0.5) / (width - 1), (v - top + pad - 0.5) / (height - 1))


def glass_texture(name, rgba, mask, images):
    key = PREFIX + name + "_glass"
    ys, xs = np.where(mask)
    left, top = max(0, int(xs.min()) - 2), max(0, int(ys.min()) - 2)
    right, bottom = min(CANVAS[0], int(xs.max()) + 3), min(CANVAS[1], int(ys.max()) + 3)
    pad = 2
    size = (right - left + pad * 2, bottom - top + pad * 2)
    if key not in images:
        pixels = np.asarray(
            rgba.crop((left, top, right, bottom)).convert("RGBA")
        ).copy()
        submask = mask[top:bottom, left:right]
        pixels[~submask, 3] = 0
        inner = Image.fromarray(pixels, "RGBA")
        texture = Image.new("RGBA", size, (153, 183, 193, 0))
        texture.alpha_composite(inner, (pad, pad))
        images[key] = texture
    elif images[key].size != size:
        raise ValueError(f"Cached glass texture size changed: {name}")
    return key, (left, top, *size, pad)


def solid_sample(name, rgba, selector, fallback, images):
    key = PREFIX + name + "_" + selector
    if key not in images:
        rgb = np.asarray(rgba.convert("RGBA"), dtype=np.uint8)
        mask = rgb[:, :, 3] >= 200
        channels = rgb[:, :, :3].astype(np.int16)
        if selector == "handrail":
            mask &= (channels[:, :, 0] > channels[:, :, 1] + 2) & (
                channels[:, :, 1] >= channels[:, :, 2] - 3
            )
        else:
            mask &= (channels[:, :, 1] > channels[:, :, 0] + 2) & (
                channels[:, :, 2] >= channels[:, :, 0] - 5
            )
        selected = channels[mask]
        color = np.median(selected, axis=0) if len(selected) else np.asarray(fallback)
        rgb_color = tuple(max(0, min(255, int(round(c)))) for c in color)
        swatch = Image.new("RGBA", (8, 8), (*rgb_color, 255))
        images[key] = swatch
    return key


def rail_line(rgba):
    pix = np.asarray(rgba, dtype=np.uint8)
    c = pix[:, :, :3].astype(np.int16)
    mask = (
        (pix[:, :, 3] >= 200)
        & (c[:, :, 0] > c[:, :, 1] + 2)
        & (c[:, :, 1] >= c[:, :, 2] - 3)
    )
    ys, xs = np.where(mask)
    if len(xs) < 40 or xs.max() - xs.min() < 25:
        return None
    column_y = []
    column_x = []
    for x in range(int(xs.min()), int(xs.max()) + 1):
        cy = np.where(mask[:, x])[0]
        if len(cy) >= 3:
            column_x.append(x + 0.5)
            column_y.append(float(np.median(cy)) + 0.5)
    slope, intercept = np.polyfit(column_x, column_y, 1)
    x0, x1 = float(xs.min()) + 0.5, float(xs.max()) + 0.5
    return (x0, slope * x0 + intercept), (x1, slope * x1 + intercept), mask


def support_columns(rgba):
    pix = np.asarray(rgba, dtype=np.uint8)
    c = pix[:, :, :3].astype(np.int16)
    mask = (
        (pix[:, :, 3] >= 200)
        & (c[:, :, 1] > c[:, :, 0] + 2)
        & (c[:, :, 2] >= c[:, :, 0] - 5)
    )
    groups = []
    for x in np.where(mask.sum(axis=0) >= 18)[0]:
        if not groups or x > groups[-1][-1] + 1:
            groups.append([int(x)])
        else:
            groups[-1].append(int(x))
    columns = []
    for group in groups:
        sub = mask[:, group]
        ys, _ = np.where(sub)
        if len(ys) < 20:
            continue
        columns.append(
            (float(np.mean(group)) + 0.5, float(ys.min()) + 0.5, float(ys.max()) + 0.5)
        )
    return columns, mask


def add_glass(mesh, rgba, image_key, crop, outline, side, edge_material):
    back, front = [], []
    for u, v in outline:
        point = world(float(u), float(v), side)
        if side == "N":
            back.append((point[0], -0.5, point[2]))
            front.append((point[0], -0.48, point[2]))
        else:
            back.append((-0.5, point[1], point[2]))
            front.append((-0.48, point[1], point[2]))
    uv = [source_uv(float(u), float(v), crop) for u, v in outline]
    normal = np.cross(np.asarray(front[1]) - front[0], np.asarray(front[2]) - front[0])
    target = np.asarray((0.0, 1.0, 0.0) if side == "N" else (1.0, 0.0, 0.0))
    if float(normal @ target) < 0:
        front.reverse()
        back.reverse()
        uv.reverse()
    mesh.face(front, image_key, uv)
    mesh.face(back[::-1], image_key, uv[::-1])
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face([front[i], back[i], back[j], front[j]], edge_material)


def add_beam(mesh, a, b, radius, material, sides=8):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    axis = b - a
    length = np.linalg.norm(axis)
    if length < 1e-6:
        raise ValueError("Zero-length railing member")
    axis /= length
    ref = np.array((0.0, 1.0, 0.0)) if abs(axis[1]) < 0.9 else np.array((1.0, 0.0, 0.0))
    u = np.cross(axis, ref)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    rings = []
    for center in (a, b):
        rings.append(
            [
                center
                + radius
                * (u * np.cos(i * math.tau / sides) + v * np.sin(i * math.tau / sides))
                for i in range(sides)
            ]
        )
    mesh.face([point.tolist() for point in rings[0][::-1]], material)
    mesh.face([point.tolist() for point in rings[1]], material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            [
                rings[0][i].tolist(),
                rings[0][j].tolist(),
                rings[1][j].tolist(),
                rings[1][i].tolist(),
            ],
            material,
        )


def add_mount(mesh, point, side, material, span):
    x, y, z = point
    if side == "N":
        mesh.box(x - span, x + span, -0.5, y + 0.01, z - 0.014, z + 0.014, material)
    else:
        mesh.box(-0.5, x + 0.01, y - span, y + span, z - 0.014, z + 0.014, material)


def make(owner, name, props, values, image, images, source_art=None):
    index = source_name(name)
    if owner != OWNER or index not in SHAPES:
        return None
    if index in NORTH:
        side = "N"
        if "attachedN" not in props:
            raise ValueError(f"Unexpected north-edge placement on {name}")
    else:
        side = "W"
        if "attachedW" not in props:
            raise ValueError(f"Unexpected west-edge placement on {name}")
    shape = SHAPES[index]
    full = restore(values, image)
    data = np.asarray(full, dtype=np.uint8)
    gmask = glass_mask(data)
    rail_color = (100, 96, 92) if index in DARK else (221, 217, 212)
    post_color = (102, 111, 112) if index in DARK else (172, 181, 180)
    rail_mat = solid_sample(name, full, "handrail", rail_color, images)
    post_mat = solid_sample(name, full, "posts", post_color, images)
    edge_key = PREFIX + name + "_glass_edges"
    if edge_key not in images:
        edge_color = (91, 100, 101) if index in DARK else (161, 170, 169)
        images[edge_key] = Image.new("RGBA", (8, 8), (*edge_color, 255))
    mesh = Mesh()
    count = 0

    if shape != "foot_connector":
        outline = pane_outline(gmask)
        glass_mat, crop = glass_texture(name, full, gmask, images)
        add_glass(mesh, full, glass_mat, crop, outline, side, edge_key)
        count += 1
        columns, support_mask = support_columns(full)
        for src_x, src_y0, src_y1 in columns:
            start = world(src_x, src_y0, side)
            end = world(src_x, src_y1, side)
            if side == "N":
                a = (start[0], -0.48, start[2] + 0.015)
                b = (end[0], -0.48, end[2] - 0.015)
            else:
                a = (-0.48, start[1], start[2] + 0.015)
                b = (-0.48, end[1], end[2] - 0.015)
            add_beam(mesh, a, b, 0.018, post_mat, sides=6)
            add_mount(
                mesh, tuple((x + y) / 2 for x, y in zip(a, b)), side, post_mat, 0.014
            )
            count += 1
        rail = rail_line(full)
        if rail is not None and index in RAIL_IDS and shape != "foot_connector":
            p0, p1, _ = rail
            start, end = world(*p0, side), world(*p1, side)
            radius = 0.025
            depth_shift = radius - 0.02
            if side == "N":
                a = np.asarray(
                    (
                        start[0] + depth_shift,
                        -0.48 + depth_shift,
                        start[2] + 64.0 * depth_shift / K,
                    )
                )
                b = np.asarray(
                    (
                        end[0] + depth_shift,
                        -0.48 + depth_shift,
                        end[2] + 64.0 * depth_shift / K,
                    )
                )
            else:
                a = np.asarray(
                    (
                        -0.48 + depth_shift,
                        start[1] + depth_shift,
                        start[2] + 64.0 * depth_shift / K,
                    )
                )
                b = np.asarray(
                    (
                        -0.48 + depth_shift,
                        end[1] + depth_shift,
                        end[2] + 64.0 * depth_shift / K,
                    )
                )
            axis = b - a
            axis /= np.linalg.norm(axis)
            add_beam(
                mesh, a + axis * radius, b - axis * radius, radius, rail_mat, sides=8
            )
            for fraction in (0.18, 0.82):
                add_mount(
                    mesh,
                    a + axis * np.linalg.norm(b - a) * fraction,
                    side,
                    post_mat,
                    0.026,
                )
            count += 1
    else:
        opaque = data[:, :, 3] >= 160
        ys, xs = np.where(opaque)
        if len(xs) < 4:
            raise ValueError(f"No source-defined connector contour found: {name}")
        pixels = np.column_stack((xs + 0.5, ys + 0.5))
        center = pixels.mean(axis=0)
        _, _, axes = np.linalg.svd(pixels - center, full_matrices=False)
        along = (pixels - center) @ axes[0]
        across = (pixels - center) @ axes[1]
        radius = float(np.clip(np.percentile(np.abs(across), 80) / 64.0, 0.011, 0.019))
        start_pixel = center + axes[0] * (float(along.min()) + radius * 64.0)
        end_pixel = center + axes[0] * (float(along.max()) - radius * 64.0)
        start = cap_world(float(start_pixel[0]), float(start_pixel[1]), side)
        end = cap_world(float(end_pixel[0]), float(end_pixel[1]), side)
        mount_y = -0.5 + radius
        depth_shift = mount_y + 0.49
        if side == "N":
            start = (start[0] + depth_shift, mount_y, start[2] + 64.0 * depth_shift / K)
            end = (end[0] + depth_shift, mount_y, end[2] + 64.0 * depth_shift / K)
        else:
            start = (mount_y, start[1] + depth_shift, start[2] + 64.0 * depth_shift / K)
            end = (mount_y, end[1] + depth_shift, end[2] + 64.0 * depth_shift / K)
        add_beam(mesh, start, end, radius, rail_mat, sides=8)
        add_mount(
            mesh, tuple((a + b) / 2 for a, b in zip(start, end)), side, post_mat, 0.017
        )
        left, top = xs.min() - 3, ys.min() - 3
        width, height = xs.max() - left + 4, ys.max() - top + 4
        grid_y, grid_x = np.indices((height, width))
        nearest = ((grid_x[..., None] + left - xs) ** 2 +
                   (grid_y[..., None] + top - ys) ** 2).argmin(axis=2)
        colors = data[ys[nearest], xs[nearest]].copy()
        colors[:, :, 3] = 255
        detail = PREFIX + name + "_connector_finish"
        images[detail] = Image.fromarray(colors)
        for face_index, (points, _, _) in enumerate(mesh.faces):
            uv = [(float(np.clip((64 + 64 * (x-y) - left - 0.5) / (width-1), 0, 1)),
                   float(np.clip((224 + 32 * (x+y) - K*z - top - 0.5) / (height-1), 0, 1)))
                  for x, y, z in points]
            mesh.faces[face_index] = points, detail, uv
        mesh.smooth({detail})
        return mesh, f"Source-textured foot connector with closed ends on the {side} edge"

    mesh.smooth({rail_mat})
    return (
        mesh,
        f"{shape} stair railing with source-derived tinted glass infill, {count - 1 if shape != 'foot_connector' else 0} vertical support members, sampled rail finish, and {side}-edge mounting plane",
    )
