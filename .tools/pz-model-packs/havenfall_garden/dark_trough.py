from __future__ import annotations

from collections import deque
from hashlib import sha256
import math
import random

import numpy as np
from PIL import Image

from model_geometry import Mesh

NAMES = {f"HavenFall-f_wallvines-02_{i}" for i in (64, 65, 66, 67)}
PREFIX = "havenfall_f_wallvines02_64_"
K = 78.383666


def _unit(v):
    a = np.asarray(v, dtype=float)
    n = float(np.linalg.norm(a))
    if n <= 1e-12:
        raise ValueError("zero-length direction")
    return a / n


def _face(mesh, points, material, uv=None, target=None):
    points = [np.asarray(p, dtype=float) for p in points]
    if uv is None:
        uv = [
            (
                0.5 + 0.46 * math.cos(i * math.tau / len(points)),
                0.5 + 0.46 * math.sin(i * math.tau / len(points)),
            )
            for i in range(len(points))
        ]
    if target is not None and len(points) >= 3:
        normal = np.cross(points[1] - points[0], points[2] - points[0])
        if float(normal @ np.asarray(target, dtype=float)) < 0:
            points.reverse()
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _oriented_box(mesh, a0, a1, b0, b1, z0, z1, axis, material):
    if axis == "S":
        mesh.box(a0, a1, b0, b1, z0, z1, material)
    else:
        mesh.box(b0, b1, a0, a1, z0, z1, material)


def _tube(mesh, a, b, r0, r1, material, sides=6):
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    axis = _unit(b - a)
    ref = np.array((1.0, 0.0, 0.0)) if abs(axis[0]) < 0.8 else np.array((0.0, 1.0, 0.0))
    u = _unit(np.cross(axis, ref))
    v = _unit(np.cross(axis, u))
    lo = [
        a
        + r0 * (u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides))
        for i in range(sides)
    ]
    hi = [
        b
        + r1 * (u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides))
        for i in range(sides)
    ]
    _face(mesh, lo, material, target=-axis)
    _face(mesh, hi, material, target=axis)
    for i in range(sides):
        j = (i + 1) % sides
        quad = [lo[i], lo[j], hi[j], hi[i]]
        _face(mesh, quad, material, target=np.mean(quad, axis=0) - (a + b) * 0.5)


def _leg(mesh, a0, b0, a1, b1, height, r0, r1, axis, material, sides=6):
    def point(a, b, z, angle, radius):
        da, db = radius * math.cos(angle), radius * math.sin(angle)
        a, b = a + da, b + db
        return np.array((a, b, z)) if axis == "S" else np.array((b, a, z))

    lower = [point(a0, b0, 0.0, i * math.tau / sides, r0) for i in range(sides)]
    upper = [point(a1, b1, height, i * math.tau / sides, r1) for i in range(sides)]
    _face(mesh, lower, material, target=(0, 0, -1))
    _face(mesh, upper, material, target=(0, 0, 1))
    middle = np.array(((a0 + a1) * 0.5, (b0 + b1) * 0.5, height * 0.5))
    if axis != "S":
        middle = middle[[1, 0, 2]]
    for i in range(sides):
        j = (i + 1) % sides
        quad = [lower[i], lower[j], upper[j], upper[i]]
        _face(mesh, quad, material, target=np.mean(quad, axis=0) - middle)


def _ellipsoid(mesh, center, axes, radii, material, sides=6, rings=2):
    center = np.asarray(center, dtype=float)
    u, v, w = [_unit(axis) for axis in axes]
    rx, ry, rz = radii
    angles = [-math.pi / 2 + i * math.pi / rings for i in range(1, rings)]
    rows = [
        [
            center
            + u * (rx * math.cos(phi) * math.cos(i * math.tau / sides))
            + v * (ry * math.cos(phi) * math.sin(i * math.tau / sides))
            + w * (rz * math.sin(phi))
            for i in range(sides)
        ]
        for phi in angles
    ]
    south, north = center - w * rz, center + w * rz
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, [south, rows[0][j], rows[0][i]], material, target=south - center)
        _face(mesh, [rows[-1][i], rows[-1][j], north], material, target=north - center)
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            quad = [low[i], low[j], high[j], high[i]]
            _face(mesh, quad, material, target=np.mean(quad, axis=0) - center)


def _canvas(values, crop):
    image = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    image.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return image


def _masks(image):
    p = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    r, g, b = [p[:, :, i].astype(float) for i in range(3)]
    a = p[:, :, 3] >= 48
    return {
        "wood": a
        & (r > 25)
        & (g > 25)
        & (b > 20)
        & (np.abs(r - g) < 28)
        & (np.abs(g - b) < 25)
        & (r < 130),
        "wood_trim": a
        & (r > 45)
        & (g > 42)
        & (b > 35)
        & (np.abs(r - g) < 30)
        & (np.abs(g - b) < 30)
        & (r < 160),
        "soil": a
        & (r > 28)
        & (r < 140)
        & (g > 12)
        & (g < 105)
        & (r > g * 1.05)
        & (b < g * 1.15),
        "leaf": a & (g > r * 0.96) & (g > b * 1.16) & (g > 22) & (r < 185),
        "red": a & (r > 80) & (r > g * 1.32) & (r > b * 1.2) & (g < 120),
        "pale": a
        & (r > 135)
        & (g > 135)
        & (b > 120)
        & (np.maximum.reduce((r, g, b)) - np.minimum.reduce((r, g, b)) < 70),
        "stem": a
        & (r > 20)
        & (g > 22)
        & (r < 140)
        & (g < 145)
        & (b < 110)
        & (np.abs(r - g) < 55),
    }


def _sample_patch(image, mask, seed, size=12):
    pixels = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    ys, xs = np.where(mask)
    if len(xs) < 12:
        ys, xs = np.where(pixels[:, :, 3] >= 64)
    rng = random.Random(seed)
    out = np.empty((size, size, 4), dtype=np.uint8)
    median = np.median(pixels[ys, xs, :3], axis=0)
    for y in range(size):
        for x in range(size):
            i = rng.randrange(len(xs))
            jitter = np.array([rng.randrange(-3, 4) for _ in range(3)])
            out[y, x, :3] = np.clip(
                median * 0.78 + pixels[ys[i], xs[i], :3] * 0.22 + jitter, 0, 255
            )
            out[y, x, 3] = 255
    return Image.fromarray(out, "RGBA")


def _peaks(mask, min_distance=5, min_radius=2):
    h, w = mask.shape
    dist = np.full((h, w), 32767, dtype=np.int16)
    queue = deque()
    for y in range(h):
        for x in range(w):
            if not mask[y, x]:
                dist[y, x] = 0
                queue.append((y, x))
    while queue:
        y, x = queue.popleft()
        cand = int(dist[y, x]) + 1
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and dist[yy, xx] > cand:
                dist[yy, xx] = cand
                queue.append((yy, xx))
    cand = []
    for y, x in zip(*np.where(mask & (dist >= min_radius))):
        r = int(dist[y, x])
        y0, y1 = max(0, y - 2), min(h, y + 3)
        x0, x1 = max(0, x - 2), min(w, x + 3)
        if r == int(dist[y0:y1, x0:x1].max()):
            cand.append((r, int(x), int(y)))
    kept = []
    for item in sorted(cand, reverse=True):
        _, x, y = item
        if all((x - xx) ** 2 + (y - yy) ** 2 >= min_distance**2 for _, xx, yy in kept):
            kept.append(item)
    return [(x, y, r) for r, x, y in sorted(kept, key=lambda q: (q[2], q[1]))]


def _components(mask, min_size):
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    output = []
    for y, x in zip(*np.where(mask)):
        if seen[y, x]:
            continue
        seen[y, x] = True
        stack = [(int(y), int(x))]
        points = []
        while stack:
            yy, xx = stack.pop()
            points.append((xx, yy))
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = yy + dy, xx + dx
                    if (
                        (dx or dy)
                        and 0 <= ny < h
                        and 0 <= nx < w
                        and mask[ny, nx]
                        and not seen[ny, nx]
                    ):
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        if len(points) >= min_size:
            output.append(np.asarray(points, dtype=float))
    return output


def _feature_world(px, py, target_z, axis):
    d = (float(px) - 64.0) / 64.0
    # Solve on the real top footprint; pick the position nearest the visible feature height.
    candidates = []
    for s in np.linspace(-1.0, 1.0, 401):
        x, y = (s + d) * 0.5, (s - d) * 0.5
        a, b = (x, y) if axis == "S" else (y, x)
        z = (224.0 + 32.0 * s - float(py)) / K
        if -0.42 <= a <= 0.42 and -0.17 <= b <= 0.17 and z >= 0.185:
            candidates.append((abs(z - target_z), np.array((x, y, z)), a, b))
    if not candidates:
        s = float(np.clip((float(py) + K * target_z - 224.0) / 32.0, -1.0, 1.0))
        x, y = (s + d) * 0.5, (s - d) * 0.5
        a, b = (x, y) if axis == "S" else (y, x)
        a, b = float(np.clip(a, -0.40, 0.40)), float(np.clip(b, -0.16, 0.16))
        x, y = (a, b) if axis == "S" else (b, a)
        z = max(0.185, (224.0 + 32.0 * (x + y) - float(py)) / K)
        return np.array((x, y, z))
    return min(candidates, key=lambda q: q[0])[1]


def _build(name, values, crop, images, props):
    canvas = _canvas(values, crop)
    masks = _masks(canvas)
    facing = props["Facing"]
    axis = "S" if facing == "S" else "E"
    keys = {}
    for kind in ("wood", "wood_trim", "soil", "leaf", "red", "pale", "stem"):
        key = PREFIX + name + "_src_" + kind
        if key not in images:
            seed = int.from_bytes(sha256((name + kind).encode()).digest()[:4], "little")
            images[key] = _sample_patch(canvas, masks[kind], seed)
        keys[kind] = key
    mesh = Mesh()
    # A one-cell trough segment; the neighboring SpriteGridPos section completes the 2-cell case.
    a0, a1, b0, b1 = -0.47, 0.47, -0.23, 0.23
    z_bottom, z_soil, z_rim = 0.085, 0.16, 0.21
    # Four angled legs end in finite floor caps and enter the trough underside.
    for a in (-0.385, 0.385):
        for b in (-0.175, 0.175):
            _leg(
                mesh,
                a,
                b,
                a * 0.91,
                b * 0.90,
                z_bottom + 0.025,
                0.032,
                0.025,
                axis,
                keys["wood"],
                sides=6,
            )
    # Solid bottom panel, four structural walls, and separate raised rim rails leave a real open trough.
    _oriented_box(
        mesh,
        a0 + 0.02,
        a1 - 0.02,
        b0 + 0.02,
        b1 - 0.02,
        z_bottom,
        z_bottom + 0.055,
        axis,
        keys["wood"],
    )
    wall_bottom, wall_top, wall_t = z_bottom + 0.035, z_rim - 0.012, 0.035
    wall_upper = wall_top - 0.002
    _oriented_box(
        mesh,
        a0 + 0.02,
        a1 - 0.02,
        b0,
        b0 + wall_t,
        wall_bottom,
        wall_upper,
        axis,
        keys["wood"],
    )
    _oriented_box(
        mesh,
        a0 + 0.02,
        a1 - 0.02,
        b1 - wall_t,
        b1,
        wall_bottom,
        wall_upper,
        axis,
        keys["wood"],
    )
    _oriented_box(
        mesh,
        a0,
        a0 + wall_t,
        b0 + wall_t - 0.002,
        b1 - wall_t + 0.002,
        wall_bottom,
        wall_upper,
        axis,
        keys["wood"],
    )
    _oriented_box(
        mesh,
        a1 - wall_t,
        a1,
        b0 + wall_t - 0.002,
        b1 - wall_t + 0.002,
        wall_bottom,
        wall_upper,
        axis,
        keys["wood"],
    )
    _oriented_box(
        mesh, a0, a1, b0, b0 + 0.028, wall_top, z_rim, axis, keys["wood_trim"]
    )
    _oriented_box(
        mesh, a0, a1, b1 - 0.028, b1, wall_top, z_rim, axis, keys["wood_trim"]
    )
    _oriented_box(
        mesh,
        a0,
        a0 + 0.028,
        b0 + 0.026,
        b1 - 0.026,
        wall_top - 0.002,
        z_rim,
        axis,
        keys["wood_trim"],
    )
    _oriented_box(
        mesh,
        a1 - 0.028,
        a1,
        b0 + 0.026,
        b1 - 0.026,
        wall_top - 0.002,
        z_rim,
        axis,
        keys["wood_trim"],
    )
    # Soil is a closed shallow volume below the rim, not a one-sided plane.
    _oriented_box(
        mesh,
        a0 + 0.025,
        a1 - 0.025,
        b0 + 0.04,
        b1 - 0.04,
        z_bottom + 0.04,
        z_soil,
        axis,
        keys["soil"],
    )

    rng = random.Random(int.from_bytes(sha256(name.encode()).digest()[:8], "little"))
    leaves = _peaks(masks["leaf"], 4, 2)
    for px, py, radius in leaves:
        center = _feature_world(px + 0.5, py + 0.5, 0.22 + rng.random() * 0.08, axis)
        length = min(0.15, 0.07 + radius * 0.012)
        width = min(0.065, 0.03 + radius * 0.005)
        angle = rng.random() * math.tau
        u = np.array((math.cos(angle), math.sin(angle), 0.08))
        v = np.array((-math.sin(angle), math.cos(angle), 0.24))
        normal = _unit(np.cross(u, v))
        u = _unit(u)
        v = _unit(v)
        _ellipsoid(
            mesh,
            center,
            (u, v, normal),
            (length, width, 0.009),
            keys["leaf"],
            sides=6,
            rings=2,
        )
        base = center - u * length * 0.15
        soil_point = np.array((base[0], base[1], z_soil - 0.004))
        _tube(mesh, soil_point, base, 0.005, 0.003, keys["stem"], sides=5)

    red_components = [c for c in _components(masks["red"], 4) if len(c) >= 4]
    for component in red_components:
        cx, cy = component.mean(axis=0)
        head = _feature_world(cx + 0.5, cy + 0.5, 0.55, axis)
        r = min(0.034, max(0.018, math.sqrt(len(component)) * 0.0038))
        stem_base = np.array((head[0], head[1], z_soil - 0.004))
        neck = head - np.array((0.0, 0.0, r * 0.8))
        _tube(mesh, stem_base, neck, 0.006, 0.004, keys["stem"], sides=5)
        _ellipsoid(
            mesh,
            head,
            (np.array((1, 0, 0)), np.array((0, 1, 0)), np.array((0, 0, 1))),
            (r * 0.72, r * 0.72, r),
            keys["red"],
            sides=6,
            rings=2,
        )

    pale_components = [c for c in _components(masks["pale"], 3) if len(c) >= 3]
    for component in pale_components:
        cx, cy = component.mean(axis=0)
        flower = _feature_world(cx + 0.5, cy + 0.5, 0.68, axis)
        base = np.array((flower[0], flower[1], z_soil - 0.004))
        _tube(
            mesh,
            base,
            flower - np.array((0, 0, 0.008)),
            0.0045,
            0.003,
            keys["stem"],
            sides=5,
        )
        _ellipsoid(
            mesh,
            flower,
            (np.array((1, 0, 0)), np.array((0, 1, 0)), np.array((0, 0, 1))),
            (0.014, 0.014, 0.012),
            keys["pale"],
            sides=5,
            rings=2,
        )
        count = max(4, min(8, len(component) // 4))
        petal_r = 0.009
        for i in range(count):
            a = i * math.tau / count
            c = flower + np.array((math.cos(a) * 0.012, math.sin(a) * 0.012, 0.0))
            _ellipsoid(
                mesh,
                c,
                (np.array((1, 0, 0)), np.array((0, 1, 0)), np.array((0, 0, 1))),
                (petal_r, petal_r, petal_r),
                keys["pale"],
                sides=5,
                rings=2,
            )
    return (
        mesh,
        f"One open wooden planter-case section with four grounded legs, soil volume, {len(leaves)} source-shaped leaves, {len(red_components)} red buds and {len(pale_components)} pale flower clusters",
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "case"
        or props.get("Facing") not in {"E", "S"}
        or props.get("IsLow") != ""
        or "SpriteGridPos" not in props
    ):
        raise ValueError(f"Unexpected planter metadata for {name}: {props}")
    if values[6:] != [128, 256]:
        raise ValueError(f"Unexpected source canvas {values}")
    return _build(name, values, image, images, props)
