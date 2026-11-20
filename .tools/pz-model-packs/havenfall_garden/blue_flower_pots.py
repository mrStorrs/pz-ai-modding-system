"""Five-potted blue flower display for the HavenFall flowershop sprites."""

import hashlib
import math
import random
from collections import deque

import numpy as np
from PIL import Image

from model_geometry import Mesh

PREFIX = "havenfall_f_wallvines02_98"
NAMES = {f"HavenFall-f_wallvines-02_{i}" for i in (98, 99, 100, 101)}
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
SOURCE_EXPOSURE = 1.2


def _solid(mesh, material, points):
    mesh.face(points, material)


def _pot(mesh, center, materials):
    x, y = center
    outer = [(0.0, 0.066), (0.012, 0.071), (0.132, 0.086), (0.15, 0.089)]
    inner = []
    sides = 12
    rings = []
    for z, radius in outer:
        rings.append(
            [
                (
                    x + radius * math.cos(i * math.tau / sides),
                    y + radius * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
        inner.append(
            [
                (
                    x + max(0.006, radius - 0.011) * math.cos(i * math.tau / sides),
                    y + max(0.006, radius - 0.011) * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    for level in range(len(rings) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            _solid(
                mesh,
                materials["clay"],
                [
                    rings[level][i],
                    rings[level][j],
                    rings[level + 1][j],
                    rings[level + 1][i],
                ],
            )
    for i in range(sides):
        j = (i + 1) % sides
        _solid(
            mesh,
            materials["clay_lip"],
            [rings[-1][i], rings[-1][j], inner[-1][j], inner[-1][i]],
        )
        for level in range(len(inner) - 1, 0, -1):
            _solid(
                mesh,
                materials["clay_inner"],
                [
                    inner[level][i],
                    inner[level][j],
                    inner[level - 1][j],
                    inner[level - 1][i],
                ],
            )
    _solid(mesh, materials["clay"], list(reversed(rings[0])))
    _solid(mesh, materials["clay_inner"], inner[0])


def _capped_disk(mesh, x, y, z0, z1, radius, material, sides=10):
    low = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    high = [(px, py, z1) for px, py, _ in low]
    _solid(mesh, material, list(reversed(low)))
    _solid(mesh, material, high)
    for i in range(sides):
        j = (i + 1) % sides
        _solid(mesh, material, [low[i], low[j], high[j], high[i]])


def _oriented_ellipsoid(mesh, center, radii, yaw, material, sides=6, rings=3):
    temporary = Mesh()
    temporary.ellipsoid(0, 0, 0, *radii, material, sides, rings)
    mesh.add(
        temporary.transformed(degrees=yaw, dx=center[0], dy=center[1], dz=center[2])
    )


def _petal(mesh, center, angle, material):
    radial = 0.014
    c = (
        center[0] + math.cos(angle) * radial,
        center[1] + math.sin(angle) * radial,
        center[2],
    )
    _oriented_ellipsoid(
        mesh, c, (0.019, 0.010, 0.006), math.degrees(angle), material, 5, 2
    )


def _floret(mesh, x, y, z, materials, salt):
    rng = random.Random(salt)
    start = rng.random() * math.tau
    for i in range(4):
        angle = start + i * math.tau / 4
        _petal(
            mesh, (x, y, z), angle, materials["blue_light" if i in (0, 3) else "blue"]
        )
    mesh.ellipsoid(x, y, z + 0.002, 0.006, 0.006, 0.004, materials["blue_center"], 5, 2)


def _leaf(mesh, start, end, material, width=0.018):
    delta = [end[i] - start[i] for i in range(3)]
    length = math.sqrt(sum(q * q for q in delta))
    if length < 1e-8:
        return
    axis = [q / length for q in delta]
    ref = [0.0, 0.0, 1.0] if abs(axis[2]) < 0.9 else [1.0, 0.0, 0.0]
    side = [
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    ]
    norm = math.sqrt(sum(q * q for q in side))
    side = [q / norm for q in side]
    up = [
        axis[1] * side[2] - axis[2] * side[1],
        axis[2] * side[0] - axis[0] * side[2],
        axis[0] * side[1] - axis[1] * side[0],
    ]
    mid = [(start[i] + end[i]) * 0.5 for i in range(3)]
    ring = []
    for i in range(6):
        angle = i * math.tau / 6
        ring.append(
            tuple(
                mid[k]
                + width * math.cos(angle) * side[k]
                + width * 0.35 * math.sin(angle) * up[k]
                for k in range(3)
            )
        )
    a, b = tuple(start), tuple(end)
    for i in range(6):
        j = (i + 1) % 6
        _solid(mesh, material, [a, ring[j], ring[i]])
        _solid(mesh, material, [b, ring[i], ring[j]])
    # The two ends taper to the stem and tip; each prism remains a closed solid.


def _plant(mesh, center, materials, plant_index):
    x, y = center
    _pot(mesh, center, materials)
    soil = materials["soil"]
    green = materials["leaf"]
    stem = materials["stem"]
    _capped_disk(mesh, x, y, 0.09, 0.153, 0.069, soil, 10)

    crown = (x, y, 0.221)
    mesh.ellipsoid(*crown, 0.119, 0.119, 0.083, materials["flower_mass"], 10, 4)
    for i in range(4):
        angle = 0.5 + i * math.tau / 4
        tip = (
            x + 0.025 * math.cos(angle),
            y + 0.025 * math.sin(angle),
            0.195 + 0.008 * (i % 2),
        )
        mesh.segment(
            (x + 0.012 * math.cos(angle), y + 0.012 * math.sin(angle), 0.112),
            tip,
            0.0031,
            stem,
            6,
        )
        leaf_start = (x + 0.014 * math.cos(angle), y + 0.014 * math.sin(angle), 0.135)
        leaf_end = (
            x + 0.091 * math.cos(angle),
            y + 0.091 * math.sin(angle),
            0.205 + 0.008 * (i % 2),
        )
        _leaf(mesh, leaf_start, leaf_end, green, 0.018)

    florets = [(0.0, 0.0, 0.294)]
    for i in range(5):
        angle = i * math.tau / 5 + 0.17
        florets.append(
            (0.067 * math.cos(angle), 0.067 * math.sin(angle), 0.272 + 0.006 * (i % 2))
        )
    for i in range(4):
        angle = i * math.tau / 4 + 0.52
        florets.append(
            (0.105 * math.cos(angle), 0.105 * math.sin(angle), 0.229 + 0.004 * (i % 2))
        )
    for fi, (dx, dy, z) in enumerate(florets):
        _floret(mesh, x + dx, y + dy, z, materials, plant_index * 101 + fi)


def _palette_material(image, images, name, category, fallback):
    key = f"{PREFIX}_{name}_{category}"
    if key in images:
        return key
    pixels = np.asarray(image.convert("RGBA"), dtype=np.uint8)
    rgb = pixels[:, :, :3].astype(np.int16)
    visible = pixels[:, :, 3] >= 96
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    if category.startswith("clay"):
        selected = visible & (r > g * 1.32) & (r > b * 1.38) & (g > 18)
    elif category.startswith("blue") or category == "flower_mass":
        selected = visible & (b > r * 1.06) & (g > r * 1.04) & (b > 45)
    elif category in ("leaf", "stem"):
        selected = visible & (g > r * 1.14) & (g > b * 1.04) & (g > 25)
    else:
        selected = visible & (rgb.mean(axis=2) < 75)
    colors = rgb[selected].astype(np.float32)
    if len(colors) < 4:
        colors = np.asarray([fallback], dtype=np.float32)
    if category.endswith("_inner") or category in (
        "soil",
        "stem",
        "blue_center",
        "flower_mass",
    ):
        quantile = 0.28
    elif category.endswith("_lip") or category == "blue_light":
        quantile = 0.72
    else:
        quantile = 0.5
    base = np.percentile(colors, quantile * 100, axis=0)
    rng = random.Random(
        int.from_bytes(
            hashlib.sha256(f"{name}:{category}".encode()).digest()[:8], "little"
        )
    )
    tex = Image.new("RGBA", (16, 16))
    for py in range(16):
        for px in range(16):
            grain = rng.randint(-3, 3)
            tex.putpixel(
                (px, py),
                tuple(min(255, max(0, round(v * 1.2) + grain)) for v in base) + (255,),
            )
    images[key] = tex
    return key


def _nearest_opaque(canvas, name):
    data = np.asarray(canvas.convert("RGBA"), dtype=np.uint8)
    alpha = data[:, :, 3]
    height, width = alpha.shape
    owners = np.full((height, width, 2), -1, dtype=np.int16)
    queue = deque()
    for y, x in zip(*np.where(alpha >= 200)):
        owners[y, x] = (y, x)
        queue.append((y, x))
    if not queue:
        raise ValueError(f"No opaque source pixels for {name}")
    while queue:
        y, x = queue.popleft()
        owner = owners[y, x]
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < height and 0 <= nx < width and owners[ny, nx, 0] < 0:
                owners[ny, nx] = owner
                queue.append((ny, nx))
    out = np.empty((height, width, 4), dtype=np.uint8)
    for y in range(height):
        for x in range(width):
            if alpha[y, x] >= 200:
                pixel = data[y, x, :3].astype(np.float32)
            else:
                sy, sx = owners[y, x]
                pixel = data[sy, sx, :3].astype(np.float32)
                if alpha[y, x] > 0:
                    a = alpha[y, x] / 255.0
                    pixel = pixel * a + 64.0 * (1.0 - a)
            out[y, x, :3] = np.clip(np.rint(pixel * SOURCE_EXPOSURE), 0, 255).astype(
                np.uint8
            )
            out[y, x, 3] = 255
    return Image.fromarray(out, "RGBA")


def _source_texture(mesh, crop, values, images, name):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(crop, (values[4], values[5]))
    key = f"{PREFIX}_{name}_source"
    if key not in images:
        images[key] = _nearest_opaque(canvas, name)
    for face, (points, material, old_uv) in enumerate(mesh.faces):
        a, b, c = points[:3]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        n = (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )
        length = math.sqrt(sum(v * v for v in n))
        if length < 1e-12:
            raise ValueError(f"Degenerate face {face} in {name}")
        facing = sum(n[i] * CAMERA[i] for i in range(3)) / length
        if facing <= 0.03:
            continue
        uv = []
        for x, y, z in points:
            u = 64 + 64 * (x - y)
            v = 224 + 32 * (x + y) - 78.383666 * z
            pair = ((u - 0.5) / 127, (v - 0.5) / 255)
            if not all(0.0 <= q <= 1.0 for q in pair):
                raise ValueError(f"Projected source UV out of range for {name}: {pair}")
            uv.append(pair)
        mesh.faces[face] = (points, key, uv)


def _fit(mesh, crop, values, facing):
    alpha = crop.getchannel("A").point(lambda p: 255 if p >= 128 else 0)
    bounds = alpha.getbbox()
    if bounds is None:
        raise ValueError("Source art has no alpha-visible pixels")
    target = (
        values[4] + bounds[0],
        values[5] + bounds[1],
        values[4] + bounds[2],
        values[5] + bounds[3],
    )
    yaw = {"N": 0, "S": 180, "W": 90, "E": -90}.get(facing)
    if yaw is None:
        raise ValueError(f"Unexpected Facing={facing!r}")
    mesh = mesh.transformed(degrees=yaw)
    points = [p for face, _, _ in mesh.faces for p in face]
    if not points:
        raise ValueError("Empty model")
    u = [64 + 64 * (p[0] - p[1]) for p in points]
    source_w, source_h = target[2] - target[0], target[3] - target[1]
    model_w = max(u) - min(u)
    scale_xy = source_w / model_w
    scale_z = min(
        (0.35 + i * (1.6 / 320) for i in range(321)),
        key=lambda candidate: abs(
            max(
                224 + 32 * scale_xy * (p[0] + p[1]) - 78.383666 * candidate * p[2]
                for p in points
            )
            - min(
                224 + 32 * scale_xy * (p[0] + p[1]) - 78.383666 * candidate * p[2]
                for p in points
            )
            - source_h
        ),
    )
    v = [
        224 + 32 * scale_xy * (p[0] + p[1]) - 78.383666 * scale_z * p[2] for p in points
    ]
    uc, vc = (min(u) + max(u)) * 0.5, (min(v) + max(v)) * 0.5
    su, sv = (target[0] + target[2]) * 0.5, (target[1] + target[3]) * 0.5
    du, dv = su - uc, sv - vc
    dx = 0.5 * (du / 64 + dv / 32)
    dy = 0.5 * (dv / 32 - du / 64)
    return (
        mesh,
        dx,
        dy,
        scale_xy,
        scale_z,
        {
            "source_bbox": target,
            "model_bbox_before_fit": [min(u), min(v), max(u), max(v)],
            "scale_xy": scale_xy,
            "scale_z": scale_z,
            "translation_xy": [dx, dy],
        },
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    facing = props.get("Facing")
    materials = {
        category: _palette_material(image, images, name, category, fallback)
        for category, fallback in {
            "clay": (113, 54, 24),
            "clay_lip": (137, 66, 28),
            "clay_inner": (79, 37, 17),
            "soil": (50, 43, 29),
            "flower_mass": (76, 99, 125),
            "blue": (116, 135, 158),
            "blue_light": (154, 174, 199),
            "blue_center": (102, 120, 140),
            "leaf": (43, 58, 41),
            "stem": (48, 55, 38),
        }.items()
    }
    mesh = Mesh()
    centers = [-0.42, -0.21, 0.0, 0.21, 0.42]
    for index, x in enumerate(centers):
        _plant(mesh, (x, 0.0), materials, index)
    mesh, dx, dy, scale_xy, scale_z, fit = _fit(mesh, image, values, facing)
    mesh.faces = [
        (
            [(dx + scale_xy * x, dy + scale_xy * y, scale_z * z) for x, y, z in points],
            material,
            uv,
        )
        for points, material, uv in mesh.faces
    ]
    for face, normals in mesh.face_normals.items():
        adjusted = [
            (nx / scale_xy, ny / scale_xy, nz / scale_z) for nx, ny, nz in normals
        ]
        mesh.face_normals[face] = [
            tuple(v / math.sqrt(sum(q * q for q in n)) for v in n) for n in adjusted
        ]
    smooth_materials = [
        materials[k]
        for k in (
            "clay",
            "flower_mass",
            "blue",
            "blue_light",
            "blue_center",
            "leaf",
            "stem",
        )
    ]
    mesh.smooth(smooth_materials)
    _source_texture(mesh, image, values, images, name)
    return (
        mesh,
        f"Five separate grounded terracotta pots with soil, foliage and blue flowering clusters; Facing {facing}; source bounds fit {fit}",
    )
