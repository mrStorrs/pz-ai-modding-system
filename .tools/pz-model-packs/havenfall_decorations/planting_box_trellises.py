"""Source-fitted raised garden beds and trellised vines for HavenFall."""

import itertools
import math
import statistics

import numpy as np
from model_geometry import Mesh
from PIL import Image

NAMES = tuple(f"HavenFall-decorate-01_{i}" for i in (59, 60, 61))
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
BUCKETS = {
    "cam": (0.6123724357, 0.6123724357, 0.5),
    "x": (1.0, 0.0, 0.0),
    "y": (0.0, 1.0, 0.0),
    "z": (0.0, 0.0, 1.0),
    "xy": (0.70710678, 0.70710678, 0.0),
}
K = 78.383666
TRIANGLE_BUDGET = 5000


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(_dot(n, n))
    if length < 1e-12:
        raise ValueError("Degenerate garden-bed face")
    return tuple(value / length for value in n)


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _rgba_median(pixels, fallback):
    if len(pixels) == 0:
        return fallback
    return tuple(round(statistics.median(pixels[:, i])) for i in range(3))


def _source_images(values, crop, name, images):
    original = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    original.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    alpha = np.asarray(original)[:, :, 3] >= 128
    source = Image.new("RGBA", (values[6], values[7]), (52, 38, 22, 255))
    source.alpha_composite(original)
    pixels = np.asarray(source, dtype=np.uint8)
    rgb = pixels[:, :, :3].astype(np.float32)
    r, g, b = rgb.transpose(2, 0, 1)
    yy, _xx = np.indices(alpha.shape)
    masks = {
        "wood": alpha & (r > g * 1.14) & (g > b * 1.05) & (yy > 205),
        "soil": alpha & (r < 90) & (g < 76) & (b < 62) & (yy > 170),
        "leaf": alpha & (g > r * 1.06) & (g > b * 1.03) & (g > 35),
        "flower": alpha
        & (r > 135)
        & (g > 135)
        & (b > 120)
        & (np.maximum.reduce((r, g, b)) - np.minimum.reduce((r, g, b)) < 55),
        "dark": alpha & (r < 75) & (g < 56) & (b < 38),
    }
    fallback = {
        "wood": (117, 84, 47),
        "soil": (55, 39, 22),
        "leaf": (88, 112, 84),
        "flower": (202, 195, 159),
        "dark": (43, 30, 19),
    }
    base = _rgba_median(rgb[alpha & (yy > 180)], (52, 38, 22))
    for role, mask in masks.items():
        color = _rgba_median(rgb[mask], fallback[role])
        images[f"hf_box_{name.rsplit('_', 1)[1]}_{role}"] = Image.new(
            "RGBA", (8, 8), color + (255,)
        )

    prefix = "hf_box_" + name.rsplit("_", 1)[1]
    opaque = Image.new("RGBA", source.size, base + (255,))
    opaque.alpha_composite(source)
    for bucket, normal in BUCKETS.items():
        shade = 0.65 + 0.35 * max(0.0, _dot(normal, LIGHT))
        array = np.asarray(opaque, dtype=np.uint8).copy()
        array[:, :, :3] = np.minimum(
            255, np.rint(array[:, :, :3].astype(np.float32) / shade)
        ).astype(np.uint8)
        images[prefix + "_source_" + bucket] = Image.fromarray(array, "RGBA")
    return prefix


def _box(mesh, x0, x1, y0, y1, z0, z1, material):
    if x1 <= x0 or y1 <= y0 or z1 <= z0:
        raise ValueError("Invalid garden-bed box")
    mesh.box(x0, x1, y0, y1, z0, z1, material)


def _container(mesh):
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    levels = (
        (0.0, 0.49),
        (0.103, 0.49),
        (0.109, 0.485),
        (0.115, 0.49),
        (0.214, 0.49),
        (0.220, 0.485),
        (0.226, 0.49),
        (0.327, 0.49),
        (0.36, 0.49),
    )
    outer = [[(sx * radius, sy * radius, z) for sx, sy in ring] for z, radius in levels]
    inner_xy = [(-0.405, -0.405), (0.405, -0.405), (0.405, 0.405), (-0.405, 0.405)]
    inner_bottom = [(x, y, 0.12) for x, y in inner_xy]
    inner_top = [(x, y, 0.36) for x, y in inner_xy]
    mesh.face(list(reversed(outer[0])), "wood")
    for low, high in zip(outer, outer[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh.face((low[i], low[j], high[j], high[i]), "wood")
    for i in range(4):
        j = (i + 1) % 4
        mesh.face((outer[-1][i], outer[-1][j], inner_top[j], inner_top[i]), "wood")
        mesh.face(
            (inner_top[i], inner_top[j], inner_bottom[j], inner_bottom[i]), "wood"
        )
    mesh.face(inner_bottom, "wood")
    _box(mesh, -0.465, 0.465, -0.465, 0.465, 0.035, 0.105, "wood")


def _soil(mesh):
    _box(mesh, -0.39, 0.39, -0.39, 0.39, 0.105, 0.31, "soil")


def _log(mesh, a, b, radius, material="wood", sides=8):
    mesh.segment(a, b, radius, material, sides=sides)


def _leaf(mesh, center, axis, length, width, thickness, material="leaf"):
    alen = math.sqrt(_dot(axis, axis))
    a = tuple(v / alen for v in axis)
    up = (0.0, 0.0, 1.0)
    n = (
        a[1] * up[2] - a[2] * up[1],
        a[2] * up[0] - a[0] * up[2],
        a[0] * up[1] - a[1] * up[0],
    )
    nlen = math.sqrt(_dot(n, n))
    if nlen < 1e-8:
        n = (0.0, 1.0, 0.0)
        nlen = 1.0
    n = tuple(v / nlen for v in n)
    b = (
        n[1] * a[2] - n[2] * a[1],
        n[2] * a[0] - n[0] * a[2],
        n[0] * a[1] - n[1] * a[0],
    )
    b = tuple(v / math.sqrt(_dot(b, b)) for v in b)
    directions = (
        a,
        tuple(-v for v in a),
        b,
        tuple(-v for v in b),
        n,
        tuple(-v for v in n),
    )
    scales = (
        length * 0.5,
        length * 0.5,
        width * 0.5,
        width * 0.5,
        thickness * 0.5,
        thickness * 0.5,
    )
    vertices = [
        tuple(center[j] + directions[i][j] * scales[i] for j in range(3))
        for i in range(6)
    ]
    triangles = (
        (0, 2, 4),
        (2, 1, 4),
        (1, 3, 4),
        (3, 0, 4),
        (2, 0, 5),
        (1, 2, 5),
        (3, 1, 5),
        (0, 3, 5),
    )
    for tri in triangles:
        points = [vertices[i] for i in tri]
        normal = _normal(points)
        centroid = tuple(sum(p[j] for p in points) / 3 for j in range(3))
        outward = tuple(centroid[j] - center[j] for j in range(3))
        if _dot(normal, outward) < 0:
            points.reverse()
        mesh.face(points, material)


def _flower(mesh, center):
    x, y, z = center
    for i in range(5):
        angle = i * math.tau / 5
        direction = (math.cos(angle), math.sin(angle), 0.22)
        _leaf(
            mesh,
            (x + 0.008 * direction[0], y + 0.008 * direction[1], z),
            direction,
            0.052,
            0.029,
            0.012,
            "flower",
        )
    mesh.ellipsoid(x, y, z + 0.004, 0.018, 0.018, 0.014, "dark", sides=8, rings=4)


def _trellis(mesh, number, name):
    if number == 1:
        posts = [(-0.08, 0.0, 1.58)]
        rails = [(-0.08, 0.0, 1.24, 0.35)]
    elif number == 2:
        posts = [(-0.58, 0.0, 1.95), (-0.41, 0.0, 1.68), (0.02, 0.0, 1.90)]
        rails = [(-0.58, 0.0, z, 0.02) for z in (0.72, 1.12, 1.50)]
    else:
        posts = [(-0.73, 0.0, 1.78), (-0.23, 0.0, 2.08), (0.36, 0.0, 1.90)]
        rails = [(-0.73, 0.0, z, 0.36) for z in (0.78, 1.22, 1.58)]
    for x, y, top in posts:
        _box(mesh, x - 0.018, x + 0.018, y - 0.025, y + 0.025, 0.255, top, "wood")
    for x0, y, z, x1 in rails:
        _log(mesh, (x0, y, z), (x1, y, z), 0.018, "wood", 8)
    return posts, rails


def _leaf_samples(values, crop):
    source = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    source.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    rgba = np.asarray(source)
    red, green, blue, alpha = rgba.transpose(2, 0, 1)
    mask = (
        (alpha >= 48)
        & (green.astype(np.int16) > red.astype(np.int16) * 1.04)
        & (green.astype(np.int16) > blue.astype(np.int16) * 1.02)
        & (green > 30)
    )
    samples = []
    bin_size = 8
    for y0 in range(0, values[7], bin_size):
        for x0 in range(0, values[6], bin_size):
            ys, xs = np.where(mask[y0 : y0 + bin_size, x0 : x0 + bin_size])
            if len(xs) < 8:
                continue
            pixels = np.column_stack((xs + x0 + 0.5, ys + y0 + 0.5)).astype(float)
            center = pixels.mean(axis=0)
            covariance = np.cov(pixels.T)
            eigenvalues, eigenvectors = np.linalg.eigh(covariance)
            direction = eigenvectors[:, int(np.argmax(eigenvalues))]
            du, dv = direction
            dx = du / 64.0
            dz = (32.0 * dx - dv) / K
            length = math.sqrt(dx * dx + dz * dz)
            if length < 1e-8:
                axis = (1.0, 0.0, 0.0)
            else:
                axis = (dx / length, 0.0, dz / length)
            u, v = center
            x = (u - 64.0) / 64.0
            z = (224.0 + 32.0 * x - v) / K
            if 0.30 <= z <= 2.15:
                samples.append(((x, 0.0, z), axis))
    return samples


def _plants(mesh, posts, name, values, crop):
    variant = int(name.rsplit("_", 1)[1])
    flowers = {59: 0, 60: 2, 61: 7}[variant]
    leaf_size = {59: (0.15, 0.084), 60: (0.17, 0.092), 61: (0.175, 0.095)}[variant]
    points = []
    for post_index, (px, py, top) in enumerate(posts):
        z0 = 0.29
        z1 = min(top - 0.06, 1.68 if variant == 61 else top - 0.06)
        count = max(6, int((z1 - z0) / 0.105))
        stem_points = []
        for step in range(count + 1):
            t = step / count
            z = z0 + (z1 - z0) * t
            x = px + 0.045 * math.sin(t * math.tau * 1.2 + post_index * 0.8)
            y = py + 0.07 * math.sin(t * math.tau * 0.9 + post_index)
            stem_points.append((x, y, z))
        for a, b in itertools.pairwise(stem_points):
            _log(mesh, a, b, 0.0055, "leaf", 6)
        points.extend(stem_points[1:-1])
    for center, axis in _leaf_samples(values, crop):
        start = min(
            points, key=lambda point: sum((point[i] - center[i]) ** 2 for i in range(3))
        )
        distance = math.sqrt(sum((start[i] - center[i]) ** 2 for i in range(3)))
        if distance > 0.005:
            _log(mesh, center, start, 0.0035, "leaf", 4)
        _leaf(mesh, center, axis, leaf_size[0], leaf_size[1], 0.020, "leaf")
    if variant >= 60:
        for i in range(flowers):
            p = points[(i * 7 + 5) % len(points)]
            _flower(mesh, (p[0] + 0.02 * (-1 if i % 2 else 1), p[1], p[2] + 0.005))


def _texture(mesh, prefix, width, height):
    mesh.smooth({"leaf"})
    for index, (points, role, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index, [_normal(points)] * len(points))
        average = tuple(sum(n[j] for n in normals) / len(normals) for j in range(3))
        length = math.sqrt(_dot(average, average))
        average = tuple(value / length for value in average)
        normal = _normal(points)
        if _dot(normal, CAMERA) > 0.03:
            bucket = max(BUCKETS, key=lambda key: _dot(average, BUCKETS[key]))
            material = prefix + "_source_" + bucket
            projected = [_project(point) for point in points]
            uvs = [
                (
                    max(0.0, min(1.0, (x - 0.5) / (width - 1))),
                    max(0.0, min(1.0, (y - 0.5) / (height - 1))),
                )
                for x, y in projected
            ]
            mesh.faces[index] = (points, material, uvs)
        else:
            mesh.faces[index] = (points, prefix + "_" + role, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    expected = {"Facing": "S", "CustomName": "case", "GroupName": "ESHF_farming box05"}
    if any(props.get(key) != value for key, value in expected.items()):
        raise ValueError(f"Unexpected source placement for {name}: {props}")
    grid = tuple(map(int, props["SpriteGridPos"].split(",")))
    if grid[1] != 0 or grid[0] not in (0, 1, 2):
        raise ValueError(f"Unexpected source grid position for {name}: {grid}")
    prefix = _source_images(values, image, name, images)
    mesh = Mesh()
    _container(mesh)
    _soil(mesh)
    for x, y in ((-0.45, -0.45), (0.45, -0.45), (0.45, 0.45), (-0.45, 0.45)):
        mesh.ellipsoid(x, y, 0.36, 0.045, 0.045, 0.035, "soil", sides=10, rings=4)
    _log(mesh, (-0.43, -0.45, 0.35), (0.43, -0.45, 0.35), 0.035, "wood", 8)
    _log(mesh, (-0.43, 0.45, 0.35), (0.43, 0.45, 0.35), 0.035, "wood", 8)
    _log(mesh, (-0.45, -0.39, 0.35), (-0.45, 0.39, 0.35), 0.035, "wood", 8)
    _log(mesh, (0.45, -0.39, 0.35), (0.45, 0.39, 0.35), 0.035, "wood", 8)
    variant = int(name.rsplit("_", 1)[1])
    posts, _rails = _trellis(mesh, {59: 1, 60: 2, 61: 3}[variant], name)
    _plants(mesh, posts, name, values, image)
    _texture(mesh, prefix, values[6], values[7])
    if mesh.triangles() > TRIANGLE_BUDGET:
        raise ValueError(f"{name} exceeds {TRIANGLE_BUDGET} triangles")
    description = (
        f"Source-fitted open-top raised planter cell {grid[0] + 1}/3: closed wooden trough with visible inner walls, "
        f"soil bed, {len(posts)} supported trellis posts, joined cross rails, and finite climbing vines/leaves; "
        f"opaque source-sampled wood, soil and plant finishes; floor-bearing bottom at Z=0; {mesh.triangles()} triangles."
    )
    return mesh, description
