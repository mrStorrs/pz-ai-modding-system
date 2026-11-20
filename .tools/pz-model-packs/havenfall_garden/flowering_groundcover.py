from __future__ import annotations

from collections import deque
from hashlib import sha256
import math
import random

import numpy as np
from PIL import Image

from model_geometry import Mesh

NAMES = {f"HavenFall-f_wallvines-01_{i}" for i in (75, 76, 77, 78, 79, 86, 87)}
PREFIX = "havenfall_f_wallvines01_75_"
K = 78.383666


def _canvas(values, crop):
    out = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    out.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return out


def _unit(v):
    a = np.asarray(v, dtype=float)
    n = float(np.linalg.norm(a))
    if n <= 1e-12:
        raise ValueError("zero-length model direction")
    return a / n


def _project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def _source_point(px, py, depth):
    d = (px - 64.0) / 64.0
    s = float(depth)
    z = (224.0 + 32.0 * s - py) / K
    return np.array(((s + d) * 0.5, (s - d) * 0.5, max(0.0, z)), dtype=float)


def _feature_point(px, py, seed):
    d = (px - 64.0) / 64.0
    s_min = (py - 224.0) / 32.0
    s_lo = max(-1.0 + abs(d), s_min)
    s_hi = 1.0 - abs(d)
    if s_lo > s_hi:
        s_lo = s_hi
    span = max(0.0, s_hi - s_lo)
    # Keep source pixels on the floor projection whenever the tile footprint permits it.
    s = s_lo + span * 0.025
    point = _source_point(px, py, s)
    point[2] = max(0.012, point[2])
    return point


def _mask(image, kind):
    p = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    r, g, b = [p[:, :, i].astype(float) for i in range(3)]
    valid = p[:, :, 3] >= 48
    if kind == "leaf":
        return valid & (g > r * 1.10) & (g > b * 1.06) & (g > 24) & (r < 180)
    if kind == "yellow":
        return valid & (r > 135) & (g > 110) & (b < g * 0.80) & (r > g * 0.80)
    if kind == "purple":
        return (
            valid
            & (b > 50)
            & (r > 35)
            & (b > r * 0.80)
            & (g < r * 0.92)
            & (g < b * 0.90)
        )
    if kind == "stem":
        return (
            valid
            & (r > 18)
            & (g > 18)
            & (r < 120)
            & (g < 115)
            & (b < 100)
            & (r >= g * 0.8)
        )
    raise ValueError(kind)


def _patch(image, mask, seed, size=12):
    pixels = np.asarray(image.convert("RGBA"))
    ys, xs = np.where(mask)
    if len(xs) < 8:
        visible = np.asarray(image.convert("RGBA"))[:, :, 3] >= 48
        ys, xs = np.where(visible)
    if len(xs) < 8:
        raise ValueError("source material mask has too few pixels")
    rng = random.Random(seed)
    out = np.empty((size, size, 4), dtype=np.uint8)
    for y in range(size):
        for x in range(size):
            i = rng.randrange(len(xs))
            out[y, x] = pixels[ys[i], xs[i]]
            out[y, x, 3] = 255
    return Image.fromarray(out, "RGBA")


def _distance_peaks(mask, minimum_distance, min_radius=2):
    h, w = mask.shape
    distance = np.full((h, w), 32767, dtype=np.int16)
    queue = deque()
    for y in range(h):
        for x in range(w):
            if not mask[y, x]:
                distance[y, x] = 0
                queue.append((y, x))
    while queue:
        y, x = queue.popleft()
        candidate = int(distance[y, x]) + 1
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and distance[yy, xx] > candidate:
                distance[yy, xx] = candidate
                queue.append((yy, xx))
    candidates = []
    for y, x in zip(*np.where(mask & (distance >= min_radius))):
        r = int(distance[y, x])
        y0, y1 = max(0, y - 3), min(h, y + 4)
        x0, x1 = max(0, x - 3), min(w, x + 4)
        if r == int(distance[y0:y1, x0:x1].max()):
            candidates.append((r, int(x), int(y)))
    kept = []
    for item in sorted(candidates, reverse=True):
        _, x, y = item
        if all(
            (x - xx) ** 2 + (y - yy) ** 2 >= minimum_distance**2 for _, xx, yy in kept
        ):
            kept.append(item)
    return [(x, y, r) for r, x, y in sorted(kept, key=lambda q: (q[2], q[1]))]


def _components(mask, min_size):
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    result = []
    for y, x in zip(*np.where(mask)):
        if seen[y, x]:
            continue
        stack = [(int(y), int(x))]
        seen[y, x] = True
        points = []
        while stack:
            yy, xx = stack.pop()
            points.append((xx, yy))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = yy + dy, xx + dx
                    if (
                        (dy or dx)
                        and 0 <= ny < h
                        and 0 <= nx < w
                        and mask[ny, nx]
                        and not seen[ny, nx]
                    ):
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        if len(points) >= min_size:
            result.append(np.asarray(points, dtype=float))
    return result


def _ellipse_params(mask, cx, cy, radius=5.5):
    yy, xx = np.where(mask)
    points = np.column_stack((xx + 0.5, yy + 0.5))
    center = np.array((cx + 0.5, cy + 0.5))
    local = points[np.linalg.norm(points - center, axis=1) <= radius]
    if len(local) < 5:
        local = np.array(
            ((cx - 2, cy), (cx, cy - 2), (cx + 2, cy), (cx, cy + 2)), dtype=float
        )
    cov = np.cov(local.T)
    values, vectors = np.linalg.eigh(cov)
    order = np.argsort(values)[::-1]
    values, vectors = values[order], vectors[:, order]
    major_screen = vectors[:, 0]
    minor_screen = vectors[:, 1]

    def inverse_axis(screen):
        d = screen[0] / 64.0
        s = screen[1] / 32.0
        return np.array(((s + d) * 0.5, (s - d) * 0.5, 0.0), dtype=float)

    u = _unit(inverse_axis(major_screen))
    v0 = inverse_axis(minor_screen)
    v0 -= u * float(v0 @ u)
    if np.linalg.norm(v0) < 1e-8:
        v0 = np.array((-u[1], u[0], 0.0))
    vxy = _unit(v0)
    width_px = max(3.2, min(10.0, 4.1 * math.sqrt(max(float(values[0]), 0.6))))
    breadth_px = max(2.8, min(7.0, 4.1 * math.sqrt(max(float(values[1]), 0.5))) * 0.9)
    ppu_u = math.hypot(64 * (u[0] - u[1]), 32 * (u[0] + u[1]))
    ppu_v = math.hypot(64 * (vxy[0] - vxy[1]), 32 * (vxy[0] + vxy[1]))
    length = max(0.045, min(0.16, width_px / max(ppu_u, 1e-4)))
    breadth = max(0.035, min(0.12, breadth_px / max(ppu_v, 1e-4)))
    return u, vxy, length * 0.86, breadth * 0.86


def _face(mesh, points, material, uv=None, target=None):
    points = [np.asarray(p, dtype=float) for p in points]
    if uv is None:
        uv = [(0.5, 0.5)] * len(points)
    if target is not None and len(points) >= 3:
        normal = np.cross(points[1] - points[0], points[2] - points[0])
        if float(normal @ np.asarray(target, dtype=float)) < 0:
            points.reverse()
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _tube(mesh, a, b, radius_a, radius_b, material, sides=5, grounded=False):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    axis = _unit(b - a)
    ref = np.array((1.0, 0.0, 0.0)) if abs(axis[0]) < 0.8 else np.array((0.0, 1.0, 0.0))
    u = _unit(np.cross(axis, ref))
    v = _unit(np.cross(axis, u))
    if grounded:
        u = _unit(np.array((u[0], u[1], 0.0)))
        v = _unit(np.cross(np.array((0.0, 0.0, 1.0)), u))
    start = [
        a
        + radius_a
        * (u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides))
        for i in range(sides)
    ]
    end = [
        b
        + radius_b
        * (u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides))
        for i in range(sides)
    ]
    _face(mesh, start, material, target=-axis)
    _face(mesh, end, material, target=axis)
    for i in range(sides):
        j = (i + 1) % sides
        quad = [start[i], start[j], end[j], end[i]]
        midpoint = (quad[0] + quad[1] + quad[2] + quad[3]) * 0.25
        _face(mesh, quad, material, target=midpoint - (a + b) * 0.5)


def _ellipsoid(mesh, center, axes, radii, material, sides=6, rings=2):
    center = np.asarray(center, dtype=float)
    u, v, w = [_unit(axis) for axis in axes]
    rx, ry, rz = radii
    angles = [-math.pi / 2 + i * math.pi / rings for i in range(1, rings)]
    rows = []
    for phi in angles:
        rows.append(
            [
                center
                + u * (rx * math.cos(phi) * math.cos(i * math.tau / sides))
                + v * (ry * math.cos(phi) * math.sin(i * math.tau / sides))
                + w * (rz * math.sin(phi))
                for i in range(sides)
            ]
        )
    south, north = center - w * rz, center + w * rz
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [south, rows[0][j], rows[0][i]], material, target=south - center)
        _face(mesh, [rows[-1][i], rows[-1][j], north], material, target=north - center)
    for lo, hi in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            quad = [lo[i], lo[j], hi[j], hi[i]]
            _face(mesh, quad, material, target=np.mean(quad, axis=0) - center)


def _leaf(mesh, center, u, vxy, length, breadth, tilt, material):
    u = _unit(u)
    v = _unit(vxy * math.cos(tilt) + np.array((0.0, 0.0, 1.0)) * math.sin(tilt))
    w = _unit(np.cross(u, v))
    _ellipsoid(
        mesh, center, (u, v, w), (length, breadth, 0.009), material, sides=6, rings=2
    )
    base = center - u * length * 0.82
    tip = center + u * length * 0.52
    return base, tip


def _flower(mesh, center, radius, petal_material, center_material, phase):
    center = np.asarray(center, dtype=float)
    count = 6
    for i in range(count):
        angle = phase + i * math.tau / count
        offset = np.array(
            (math.cos(angle) * radius * 0.45, math.sin(angle) * radius * 0.45, 0.004)
        )
        _ellipsoid(
            mesh,
            center + offset,
            (np.array((1, 0, 0)), np.array((0, 1, 0)), np.array((0, 0, 1))),
            (radius * 0.55, radius * 0.55, 0.008),
            petal_material,
            sides=6,
            rings=2,
        )
    _ellipsoid(
        mesh,
        center + np.array((0, 0, 0.008)),
        (np.array((1, 0, 0)), np.array((0, 1, 0)), np.array((0, 0, 1))),
        (radius * 0.28, radius * 0.28, 0.009),
        center_material,
        sides=6,
        rings=2,
    )


def _source_features(name, canvas):
    rgb = np.asarray(canvas.convert("RGBA"))[:, :, :3].astype(float)
    leaf_mask = _mask(canvas, "leaf")
    yellow_mask = _mask(canvas, "yellow")
    purple_mask = _mask(canvas, "purple")
    leaf_points = _distance_peaks(leaf_mask, 4, 3)
    yellow_points = _distance_peaks(yellow_mask, 10, 3)
    purple_components = [p for p in _components(purple_mask, 36) if len(p) >= 36]
    return (
        rgb,
        leaf_mask,
        yellow_mask,
        purple_mask,
        leaf_points,
        yellow_points,
        purple_components,
    )


def _material_images(name, canvas, images, masks):
    keys = {}
    for kind in ("leaf", "yellow", "purple", "stem"):
        key = PREFIX + name + "_source_" + kind
        if key not in images:
            images[key] = _patch(
                canvas,
                masks[kind],
                int.from_bytes(sha256((name + kind).encode()).digest()[:4], "little"),
            )
        keys[kind] = key
    return keys


def _build(name, values, crop, images):
    canvas = _canvas(values, crop)
    (
        _,
        leaf_mask,
        yellow_mask,
        purple_mask,
        leaf_points,
        yellow_points,
        purple_components,
    ) = _source_features(name, canvas)
    masks = {kind: _mask(canvas, kind) for kind in ("leaf", "yellow", "purple", "stem")}
    keys = _material_images(name, canvas, images, masks)
    mesh = Mesh()
    rng = random.Random(int.from_bytes(sha256(name.encode()).digest()[:8], "little"))

    features = []
    for x, y, radius in leaf_points:
        depth_seed = rng.random()
        point = _feature_point(x + 0.5, y + 0.5, depth_seed)
        u, vxy, length, breadth = _ellipse_params(leaf_mask, x, y)
        tilt = rng.uniform(0.06, 0.20)
        point[2] = max(point[2], breadth * math.sin(tilt) + 0.012)
        base, tip = _leaf(mesh, point, u, vxy, length, breadth, tilt, keys["leaf"])
        features.append((point, base, "leaf", max(0.01, length)))

    for x, y, radius in yellow_points:
        point = _feature_point(x + 0.5, y + 0.5, rng.random())
        flower_radius = max(0.055, min(0.13, 0.04 + 0.012 * radius))
        _flower(
            mesh,
            point,
            flower_radius,
            keys["yellow"],
            keys["yellow"],
            rng.random() * math.tau,
        )
        features.append(
            (
                point,
                point - np.array((0.0, 0.0, flower_radius * 0.9)),
                "flower",
                flower_radius,
            )
        )

    purple_nodes = []
    for component in purple_components:
        center = component.mean(axis=0)
        centered = component - center
        cov = centered.T @ centered / max(1, len(component) - 1)
        vals, vecs = np.linalg.eigh(cov)
        axis2 = vecs[:, int(np.argmax(vals))]
        projection = centered @ axis2
        low, high = float(projection.min()), float(projection.max())
        count = max(4, min(8, int(round((high - low) / 3.4)) + 1))
        chain = []
        for i in range(count):
            t = 0.12 + 0.76 * i / max(1, count - 1)
            pixel = center + axis2 * (low + t * (high - low))
            point = _feature_point(
                float(pixel[0] + 0.5), float(pixel[1] + 0.5), rng.random()
            )
            radius = max(0.012, min(0.032, 0.018 + 0.0014 * math.sqrt(len(component))))
            point[2] = max(point[2], radius * 1.3)
            _ellipsoid(
                mesh,
                point,
                (np.array((1, 0, 0)), np.array((0, 1, 0)), np.array((0, 0, 1))),
                (radius * 0.76, radius * 0.76, radius * 1.25),
                keys["purple"],
                sides=6,
                rings=2,
            )
            chain.append((point, radius))
            features.append((point, point - np.array((0, 0, radius)), "purple", radius))
        purple_nodes.append(chain)

    # Several rooted vines support the source-derived leaves and flower clusters.
    roots = [
        np.array((-0.30, 0.24, 0.0)),
        np.array((-0.10, 0.38, 0.0)),
        np.array((0.16, 0.38, 0.0)),
        np.array((0.34, 0.18, 0.0)),
    ]
    for root_index, root in enumerate(roots):
        _tube(
            mesh,
            root,
            root + np.array((0, 0, 0.07)),
            0.009,
            0.006,
            keys["stem"],
            grounded=True,
        )

    # Choose a root by projected locality, then join each feature through a real petiole/stalk.
    for index, (point, base, kind, scale) in enumerate(features):
        target = base if kind == "leaf" else point
        root = min(
            roots, key=lambda r: (target[0] - r[0]) ** 2 + (target[1] - r[1]) ** 2
        )
        trunk = root + np.array(
            (0.0, 0.0, min(0.07, max(0.035, float(target[2]) * 0.36)))
        )
        junction = np.array((target[0], target[1], max(trunk[2], target[2] * 0.58)))
        _tube(
            mesh,
            root + np.array((0, 0, 0.035)),
            junction,
            0.0045,
            0.0032,
            keys["stem"],
            sides=5,
        )
        if kind == "leaf":
            attach = target
            radius_a, radius_b = 0.0032, 0.0024
        else:
            attach = target
            radius_a, radius_b = 0.0042, 0.003
        _tube(mesh, junction, attach, radius_a, radius_b, keys["stem"], sides=5)

    # Purple flower chains hang from their upper node and remain connected to a grounded vine.
    for chain in purple_nodes:
        if len(chain) < 2:
            continue
        upper = max((p for p, _ in chain), key=lambda p: p[2])
        root = min(roots, key=lambda r: (upper[0] - r[0]) ** 2 + (upper[1] - r[1]) ** 2)
        start = root + np.array((0.0, 0.0, 0.06))
        _tube(mesh, start, upper, 0.0045, 0.0035, keys["stem"], sides=5)
        ordered = sorted((p for p, _ in chain), key=lambda p: p[2], reverse=True)
        for a, b in zip(ordered, ordered[1:]):
            _tube(mesh, a, b, 0.0038, 0.003, keys["stem"], sides=5)

    mesh.smooth({keys["leaf"], keys["yellow"], keys["purple"]})
    return (
        mesh,
        f"Ground-supported flowering vine patch with {len(leaf_points)} finite leaves, {len(yellow_points)} source-derived yellow flower heads, {len(purple_components)} purple racemes, and rooted branch supports",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "ESHF_flower floor"
        or "Facing" in props
        or "SpriteGridPos" in props
    ):
        raise ValueError(f"Unexpected flower-floor source metadata for {name}: {props}")
    if values[6:] != [128, 256]:
        raise ValueError(f"Unexpected canvas size for {name}: {values}")
    return _build(name, values, image, images)
