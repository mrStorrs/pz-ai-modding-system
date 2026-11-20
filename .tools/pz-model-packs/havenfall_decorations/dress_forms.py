from __future__ import annotations

import math
import sys
from pathlib import Path
from collections import deque

from PIL import Image

FILE = Path(__file__).resolve()
for parent in FILE.parents:
    if parent.name == "pz-model-packs" and parent.parent.name == ".tools":
        sys.path.insert(0, str(parent))
        break
    helpers = parent / ".tools/pz-model-packs"
    if helpers.is_dir():
        sys.path.insert(0, str(helpers))
        break
from model_geometry import Mesh

PREFIX = "hf_dressing_model01"
K = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
NAMES = [
    f"HavenFall-decorate-01_{i}" for i in (100, 101, *range(88, 95), *range(96, 100))
]

# The centers are the measured midpoints of the read-only before geometry bounds;
# source silhouette rows adjust only their screen-horizontal component.
CENTERS = {
    "HavenFall-decorate-01_100": (-0.0291, -0.0150),
    "HavenFall-decorate-01_101": (0.0380, -0.0150),
    "HavenFall-decorate-01_88": (-0.1143, -0.1365),
    "HavenFall-decorate-01_89": (-0.0154, -0.0188),
    "HavenFall-decorate-01_90": (-0.0154, -0.0188),
    "HavenFall-decorate-01_91": (-0.0051, 0.0239),
    "HavenFall-decorate-01_92": (-0.0938, -0.0904),
    "HavenFall-decorate-01_93": (-0.0648, -0.0188),
    "HavenFall-decorate-01_94": (-0.0113, -0.0251),
    "HavenFall-decorate-01_96": (-0.0766, -0.1365),
    "HavenFall-decorate-01_97": (-0.1353, -0.1645),
    "HavenFall-decorate-01_98": (-0.0570, -0.1393),
    "HavenFall-decorate-01_99": (-0.0012, -0.0569),
}
STANDS = {
    "HavenFall-decorate-01_100": ("round", 211),
    "HavenFall-decorate-01_101": ("round", 214),
    "HavenFall-decorate-01_94": ("square", 216),
}
DEPTH = {
    "HavenFall-decorate-01_100": 0.30,
    "HavenFall-decorate-01_101": 0.45,
    "HavenFall-decorate-01_88": 0.90,
    "HavenFall-decorate-01_89": 0.90,
    "HavenFall-decorate-01_90": 0.90,
    "HavenFall-decorate-01_91": 0.80,
    "HavenFall-decorate-01_92": 0.90,
    "HavenFall-decorate-01_93": 0.90,
    "HavenFall-decorate-01_94": 0.30,
    "HavenFall-decorate-01_96": 0.90,
    "HavenFall-decorate-01_97": 0.85,
    "HavenFall-decorate-01_98": 0.90,
    "HavenFall-decorate-01_99": 0.80,
}
DESCRIPTIONS = {
    "HavenFall-decorate-01_100": "Black gothic mannequin dress with white collar, gold bodice trim, separate layered skirt panels, pole and round wood stand",
    "HavenFall-decorate-01_101": "Black and red trimmed ruffled mannequin gown with tiered skirt and round wood stand",
    "HavenFall-decorate-01_88": "Ivory bridal mannequin gown with fitted bodice, short sleeves, layered skirt and floor train",
    "HavenFall-decorate-01_89": "Black strapless mannequin gown with fitted bodice and gathered floor skirt",
    "HavenFall-decorate-01_90": "Simple dark strapless mannequin gown with a close bodice and long flared hem",
    "HavenFall-decorate-01_91": "Red mannequin gown with gold and green bodice decoration and a narrow trailing skirt",
    "HavenFall-decorate-01_92": "Ivory bridal mannequin gown with ornate bodice, sleeves and tiered skirt",
    "HavenFall-decorate-01_93": "White embroidered mannequin gown with fitted bodice and flared train",
    "HavenFall-decorate-01_94": "Narrow patterned robe on a headless dress form with square pedestal and support pole",
    "HavenFall-decorate-01_96": "Blue and gold mannequin ball gown with broad layered skirt and decorated bodice",
    "HavenFall-decorate-01_97": "Purple, red and gold mannequin court gown with broad sleeves and layered skirt",
    "HavenFall-decorate-01_98": "Black and gold Victorian mannequin gown with puff shoulders and gathered bustle",
    "HavenFall-decorate-01_99": "Patterned long robe with wide hanging sleeves and overlapping front panels",
}
SLEEVE_RANGES = {
    "HavenFall-decorate-01_100": (108, 158, 54, 74),
    "HavenFall-decorate-01_88": (107, 129, 53, 75),
    "HavenFall-decorate-01_92": (102, 151, 52, 76),
    "HavenFall-decorate-01_93": (100, 154, 55, 73),
    "HavenFall-decorate-01_94": (101, 147, 56, 72),
    "HavenFall-decorate-01_97": (103, 144, 49, 79),
    "HavenFall-decorate-01_98": (95, 145, 50, 78),
    "HavenFall-decorate-01_99": (100, 170, 50, 78),
}


def _opaque_edge_fill(image, seed_mask):
    """Extend source fabric pixels into transparent texture margins without holes."""
    import numpy as np

    rgba = np.asarray(image.convert("RGBA")).copy()
    seeds = seed_mask & (rgba[:, :, 3] >= 128)
    if not seeds.any():
        raise ValueError("Source artwork has no opaque garment pixels")
    h, w = seeds.shape
    queue = deque()
    visited = seeds.copy()
    for y, x in zip(*np.where(seeds)):
        queue.append((int(y), int(x)))
    while queue:
        y, x = queue.popleft()
        color = rgba[y, x, :3]
        for yy in range(max(0, y - 1), min(h, y + 2)):
            for xx in range(max(0, x - 1), min(w, x + 2)):
                if visited[yy, xx]:
                    continue
                visited[yy, xx] = True
                a = int(rgba[yy, xx, 3])
                rgba[yy, xx, :3] = (
                    rgba[yy, xx, :3] * a + color * (255 - a) + 127
                ) // 255
                rgba[yy, xx, 3] = 255
                queue.append((yy, xx))
    return Image.fromarray(rgba, "RGBA")


def _back_texture(canvas, mask, name, lower, upper):
    import numpy as np

    rgba = np.asarray(canvas.convert("RGBA"))
    skirt = mask.copy()
    skirt[: int(lower + 0.52 * (upper - lower)), :] = False
    pixels = rgba[skirt & (rgba[:, :, 3] >= 128), :3]
    if not len(pixels):
        pixels = rgba[mask & (rgba[:, :, 3] >= 128), :3]
    # The rear is hidden in the reference. Use a real sampled fabric tone,
    # rather than repeating a front-view crop into conspicuous stripes.
    color = np.median(pixels, axis=0).round().astype(np.uint8)
    return Image.new("RGBA", (64, 64), (*map(int, color), 255))


def _uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y) - 0.5
    v = 224 + 32 * (x + y) - K * z - 0.5
    return max(0.0, min(127.0, u)) / 127, max(0.0, min(255.0, v)) / 255


def _unit_normal(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(value * value for value in n))
    return tuple(value / length for value in n)


def _face(mesh, points, front_key, rear_key, local_uv=None):
    normal = _unit_normal(points)
    if sum(normal[i] * CAMERA[i] for i in range(3)) > 0.0:
        mesh.face(points, front_key, [_uv(point) for point in points])
    else:
        mesh.face(points, rear_key, local_uv or [(0.5, 0.5)] * len(points))


def _quad(mesh, points, front_key, rear_key):
    _face(mesh, [points[0], points[1], points[2]], front_key, rear_key)
    _face(mesh, [points[0], points[2], points[3]], front_key, rear_key)


def _interval(mask, row, fallback):
    row = max(0, min(mask.shape[0] - 1, int(round(row))))
    xs = [i for i, value in enumerate(mask[row]) if value]
    if xs:
        return min(xs), max(xs) + 1
    for delta in range(1, 8):
        for index in (row - delta, row + delta):
            if 0 <= index < mask.shape[0]:
                xs = [i for i, value in enumerate(mask[index]) if value]
                if xs:
                    return min(xs), max(xs) + 1
    return fallback


def _source_profile(name, canvas, center, stand_bottom):
    import numpy as np

    rgba = np.asarray(canvas.convert("RGBA"))
    mask = rgba[:, :, 3] >= 96
    if stand_bottom is not None:
        mask[stand_bottom:, :] = False
    source_mask = mask.copy()
    profile_mask = mask.copy()
    profile_bottom = stand_bottom - 1 if stand_bottom is not None else None
    if name.endswith("_100"):
        profile_bottom = 180
        profile_mask[profile_bottom:, :] = False
    ys, xs = np.where(profile_mask)
    if not len(xs):
        raise ValueError(f"No source silhouette for {name}")
    top, bottom = int(ys.min()), int(ys.max())
    source_ys = np.where(source_mask)[0]
    source_bottom = int(source_ys.max()) if len(source_ys) else bottom
    base_x, base_y = center
    base_sum = base_x + base_y
    base_diff = base_x - base_y
    src_top = _interval(mask, top + 1, (int(xs.min()), int(xs.max()) + 1))
    top_width = src_top[1] - src_top[0]
    top_center_v = top + max(1.0, top_width / 4)
    z_top = (224 + 32 * base_sum - top_center_v) / K
    if stand_bottom is None:
        z_bottom = 0.0
    else:
        bottom_row = profile_bottom if name.endswith("_100") else stand_bottom - 1
        src_bottom = _interval(
            profile_mask, bottom_row - 1, (int(xs.min()), int(xs.max()) + 1)
        )
        width = src_bottom[1] - src_bottom[0]
        depth_correction = max(
            1.0, width * DEPTH[name] / 4 - (2.0 if name.endswith("_100") else 0.0)
        )
        center_v = bottom_row - depth_correction
        z_bottom = max(0.08, (224 + 32 * base_sum - center_v) / K)
    if z_top <= z_bottom + 0.2:
        raise ValueError(f"Invalid source height for {name}: {z_bottom}..{z_top}")
    count = max(36, min(48, int(round((z_top - z_bottom) * 32))))
    rings = []
    fallback = (int(xs.min()), int(xs.max()) + 1)
    row_widths = []
    row_centers = []
    for row in range(top, bottom + 1):
        left, right = _interval(profile_mask, row, fallback)
        row_widths.append(float(right - left))
        row_centers.append((left + right) * 0.5)
    widths = np.asarray(row_widths, dtype=float)
    centers = np.asarray(row_centers, dtype=float)
    widths = np.convolve(
        np.pad(widths, (2, 2), mode="edge"), np.ones(5) / 5, mode="valid"
    )
    centers = np.convolve(
        np.pad(centers, (2, 2), mode="edge"), np.ones(5) / 5, mode="valid"
    )
    for index in range(count + 1):
        t = index / count
        z = z_bottom + (z_top - z_bottom) * t
        row = 224 + 32 * base_sum - K * z
        source_row = min(bottom, max(top, int(round(row)))) - top
        width = max(5.0, float(widths[source_row]))
        radius = max(0.026, width / (128 * math.sqrt(2)))
        u_center = float(centers[source_row])
        target_diff = (u_center - 64) / 64
        shift = (target_diff - base_diff) * 0.5
        cx, cy = base_x + shift, base_y - shift
        # Pleats grow toward the skirt and remain nearly absent on the bodice.
        fold_strength = 0.024 * max(0.0, min(1.0, (t - 0.28) / 0.55))
        rings.append((cx, cy, z, radius, fold_strength, t))
    return rings, source_mask, (top, source_bottom)


def _loft(mesh, rings, front_key, rear_key, depth_factor, sides=32, folds=12):
    rows = []
    for cx, cy, z, radius, amplitude, t in rings:
        row = []
        for i in range(sides):
            angle = math.tau * i / sides
            pleat = 1 + amplitude * math.cos(
                folds * angle + 0.25 * math.sin(t * math.pi)
            )
            r = radius * pleat
            lateral = math.cos(angle) * r
            depth = math.sin(angle) * r * depth_factor
            row.append(
                (
                    cx + (lateral + depth) / math.sqrt(2),
                    cy + (-lateral + depth) / math.sqrt(2),
                    z,
                )
            )
        rows.append(row)
    for level, (lower, upper) in enumerate(zip(rows, rows[1:])):
        t0, t1 = rings[level][5], rings[level + 1][5]
        for i in range(sides):
            j = (i + 1) % sides
            points = [lower[i], lower[j], upper[j], upper[i]]
            _face(
                mesh,
                points,
                front_key,
                rear_key,
                [(i / sides, t0), (j / sides, t0), (j / sides, t1), (i / sides, t1)],
            )
    bottom, top = rows[0], rows[-1]
    bottom_center = tuple(
        sum(point[axis] for point in bottom) / sides for axis in range(3)
    )
    top_center = tuple(sum(point[axis] for point in top) / sides for axis in range(3))
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [bottom_center, bottom[j], bottom[i]], front_key, rear_key)
        _face(mesh, [top_center, top[i], top[j]], front_key, rear_key)


def _cylinder(mesh, cx, cy, z0, z1, r0, r1, front_key, rear_key, sides=12):
    low, high = [], []
    for i in range(sides):
        angle = math.tau * i / sides
        low.append((cx + r0 * math.cos(angle), cy + r0 * math.sin(angle), z0))
        high.append((cx + r1 * math.cos(angle), cy + r1 * math.sin(angle), z1))
    for i in range(sides):
        j = (i + 1) % sides
        points = [low[i], low[j], high[j], high[i]]
        _face(
            mesh,
            points,
            front_key,
            rear_key,
            [(i / sides, 0), (j / sides, 0), (j / sides, 1), (i / sides, 1)],
        )
    mesh.face(
        list(reversed(low)), rear_key, [(i / sides, 0) for i in reversed(range(sides))]
    )
    mesh.face(high, rear_key, [(i / sides, 1) for i in range(sides)])


def _box(mesh, cx, cy, half_x, half_y, z0, z1, front_key, rear_key):
    x0, x1, y0, y1 = cx - half_x, cx + half_x, cy - half_y, cy + half_y
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        [a, d, c, b],
        [e, f, g, h],
        [a, b, f, e],
        [d, h, g, c],
        [a, e, h, d],
        [b, c, g, f],
    ):
        _face(mesh, points, front_key, rear_key)


def _make_stand(mesh, name, center, front_key, rear_key, stand_bottom):
    cx, cy = center
    if name.endswith("_94"):
        _box(mesh, cx, cy, 0.19, 0.16, 0.0, 0.035, front_key, rear_key)
        _cylinder(
            mesh,
            cx,
            cy,
            0.025,
            stand_bottom + 0.12,
            0.018,
            0.018,
            front_key,
            rear_key,
            10,
        )
    else:
        radius = 0.22 if name.endswith("_100") else 0.26
        _cylinder(
            mesh, cx, cy, 0.0, 0.045, radius, radius * 0.94, front_key, rear_key, 16
        )
        _cylinder(
            mesh,
            cx,
            cy,
            0.035,
            stand_bottom + 0.12,
            0.018,
            0.015,
            front_key,
            rear_key,
            10,
        )


def _row_runs(mask, row):
    values = [index for index, value in enumerate(mask[row]) if value]
    runs = []
    for x in values:
        if not runs or x > runs[-1][1]:
            runs.append([int(x), int(x) + 1])
        else:
            runs[-1][1] = int(x) + 1
    return runs


def _panel_point(u, v, depth_sum):
    difference = (u - 64) / 64
    x = (depth_sum + difference) * 0.5
    y = (depth_sum - difference) * 0.5
    z = (224 + 32 * depth_sum - v) / K
    return x, y, z


def _add_panel_strip(mesh, rows, center, name, front_key, rear_key):
    base_sum = center[0] + center[1]
    front_rows = []
    back_rows = []
    for row, left, right, total_width, silhouette_center in rows:
        v = row + 0.5
        half_width = max(1.0, total_width * 0.5)
        front_points = []
        back_points = []
        for u in (left, right):
            lateral = max(-0.999, min(0.999, (u - silhouette_center) / half_width))
            shell_depth = (
                total_width * DEPTH[name] / 128 * math.sqrt(1 - lateral * lateral)
            )
            front = base_sum + shell_depth + 0.002
            back = front - 0.04
            front_points.append(_panel_point(u, v, front))
            back_points.append(_panel_point(u, v, back))
        front_rows.append(tuple(front_points))
        back_rows.append(tuple(back_points))
    for index in range(len(rows) - 1):
        fl, fr = front_rows[index]
        nl, nr = front_rows[index + 1]
        bl, br = back_rows[index]
        nbl, nbr = back_rows[index + 1]
        _quad(mesh, [fl, fr, nr, nl], front_key, rear_key)
        _quad(mesh, [br, bl, nbl, nbr], front_key, rear_key)
        _quad(mesh, [fl, nl, nbl, bl], front_key, rear_key)
        _quad(mesh, [fr, br, nbr, nr], front_key, rear_key)
    fl, fr = front_rows[0]
    bl, br = back_rows[0]
    _quad(mesh, [fl, bl, br, fr], front_key, rear_key)
    fl, fr = front_rows[-1]
    bl, br = back_rows[-1]
    _quad(mesh, [fl, fr, br, bl], front_key, rear_key)


def _add_visible_skirt_panels(mesh, mask, center, name, front_key, rear_key):
    for side in ("left", "right"):
        rows = []
        for row in range(176, 212):
            candidates = []
            for left, right in _row_runs(mask, row):
                if right - left < 3:
                    continue
                if side == "left" and right <= 60:
                    candidates.append((left, right))
                elif side == "right" and left >= 69:
                    candidates.append((left, right))
            if candidates:
                interval = max(candidates, key=lambda pair: pair[1] - pair[0])
                active = [x for x, value in enumerate(mask[row]) if value]
                rows.append(
                    (
                        row,
                        interval[0],
                        interval[1],
                        max(active) - min(active) + 1,
                        (min(active) + max(active) + 1) * 0.5,
                    )
                )
            elif rows and rows[-1][0] == row - 1:
                break
        if len(rows) < 3:
            continue
        _add_panel_strip(mesh, rows, center, name, front_key, rear_key)


def _add_sleeve_panels(mesh, mask, center, name, front_key, rear_key):
    start, end, left_seam, right_seam = SLEEVE_RANGES[name]
    for side in ("left", "right"):
        rows = []
        for row in range(start, end):
            active = [x for x, value in enumerate(mask[row]) if value]
            if len(active) < 5:
                continue
            left, right = min(active), max(active) + 1
            if side == "left":
                right = min(right, left_seam)
            else:
                left = max(left, right_seam)
            if right - left >= 3:
                rows.append(
                    (
                        row,
                        left,
                        right,
                        max(active) - min(active) + 1,
                        (min(active) + max(active) + 1) * 0.5,
                    )
                )
            elif rows and rows[-1][0] == row - 1:
                break
        if len(rows) >= 3:
            _add_panel_strip(mesh, rows, center, name, front_key, rear_key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    center = CENTERS[name]
    stand = STANDS.get(name)
    stand_bottom = stand[1] if stand else None
    rings, mask, (top, bottom) = _source_profile(name, canvas, center, stand_bottom)
    back_key = f"{PREFIX}_{name}_rear"
    front_key = f"{PREFIX}_{name}_front"
    if front_key not in images:
        images[front_key] = _opaque_edge_fill(canvas, mask)
        images[back_key] = _back_texture(canvas, mask, name, top, bottom)
    mesh = Mesh()
    _loft(mesh, rings, front_key, back_key, DEPTH[name])
    if name.endswith("_100"):
        _add_visible_skirt_panels(mesh, mask, center, name, front_key, back_key)
    if name in SLEEVE_RANGES:
        _add_sleeve_panels(mesh, mask, center, name, front_key, back_key)
    if stand:
        _make_stand(mesh, name, center, front_key, back_key, rings[0][2])
    mesh.smooth({front_key, back_key})
    for index, (points, material, _) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index)
        if normals is None:
            continue
        face_normal = _unit_normal(points)
        if any(sum(face_normal[i] * n[i] for i in range(3)) < 0.08 for n in normals):
            mesh.face_normals[index] = [face_normal] * len(points)
    return mesh, DESCRIPTIONS[name]
