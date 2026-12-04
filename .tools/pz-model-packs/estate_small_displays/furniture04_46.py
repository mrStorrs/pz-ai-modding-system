"""Source-fitted finite Ro-Miku record-box still life."""

import itertools
import math

import numpy as np
from model_geometry import Mesh
from PIL import Image

PREFIX = "estate_record_box_"
K = 78.383666
SURFACE_Z = 34 / 96 * 2.4494896
MATERIALS = {key: PREFIX + key for key in ("vase", "wood", "red", "stack")}


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _uv(point):
    sx, sy = _project(point)
    return (
        min(1.0, max(0.0, sx / 127.0)),
        min(1.0, max(0.0, sy / 255.0)),
    )


def _source_point(sx, sy, z):
    d = (sx - 64.0) / 64.0
    s = (sy - 224.0 + K * z) / 32.0
    return ((s + d) / 2, (s - d) / 2, z)


def _face(mesh, points, material, expected=None):
    points = list(points)
    if expected is not None:
        a, b, c = points[:3]
        ab = np.asarray(b) - a
        ac = np.asarray(c) - a
        if np.cross(ab, ac) @ np.asarray(expected) < 0:
            points.reverse()
    if expected is None or abs(expected[2]) < 0.7:
        material += "_lit"
    mesh.face(points, material, [_uv(p) for p in points])


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    faces = [
        ((a, d, c, b), (0, 0, -1)),
        ((e, f, g, h), (0, 0, 1)),
        ((a, b, f, e), (0, -1, 0)),
        ((d, h, g, c), (0, 1, 0)),
        ((a, e, h, d), (-1, 0, 0)),
        ((b, c, g, f), (1, 0, 0)),
    ]
    for points, normal in faces:
        _face(mesh, points, material, normal)


def _tube(mesh, a, b, radius, material, sides=6):
    _tube_path(mesh, (a, b), radius, material, sides)


def _tube_path(mesh, path, radius, material, sides=6):
    centers = [np.asarray(point, dtype=float) for point in path]
    tangents = []
    for i, point in enumerate(centers):
        direction = (
            centers[1] - point
            if i == 0
            else point - centers[i - 1]
            if i == len(centers) - 1
            else centers[i + 1] - centers[i - 1]
        )
        direction /= np.linalg.norm(direction)
        tangents.append(direction)
    rings = []
    previous_u = None
    for center, tangent in zip(centers, tangents):
        reference = (
            np.array((0.0, 0.0, 1.0))
            if abs(tangent[2]) < 0.9
            else np.array((1.0, 0.0, 0.0))
        )
        u = np.cross(tangent, reference)
        if np.linalg.norm(u) < 1e-9 and previous_u is not None:
            u = previous_u - tangent * np.dot(previous_u, tangent)
        u /= np.linalg.norm(u)
        if previous_u is not None and np.dot(u, previous_u) < 0:
            u = -u
        previous_u = u
        v = np.cross(tangent, u)
        rings.append(
            [
                tuple(
                    center
                    + radius
                    * (
                        u * math.cos(i * math.tau / sides)
                        + v * math.sin(i * math.tau / sides)
                    )
                )
                for i in range(sides)
            ]
        )
    lo = rings[0]
    _face(mesh, lo[::-1], material, tuple(-tangents[0]))
    _face(mesh, rings[-1], material, tuple(tangents[-1]))
    for low, high, a, b in zip(rings, rings[1:], centers, centers[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            face_center = (np.asarray(low[i]) + low[j] + high[j] + high[i]) / 4
            outward = face_center - (a + b) / 2
            _face(mesh, (low[i], low[j], high[j], high[i]), material, outward)
            points, finish, uv = mesh.faces.pop()
            for ids in ((0, 1, 2), (0, 2, 3)):
                mesh.face([points[k] for k in ids], finish, [uv[k] for k in ids])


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
    bottom, top = (x, y, z - rz), (x, y, z + rz)
    for i in range(sides):
        j = (i + 1) % sides
        _face(mesh, (bottom, rows[0][j], rows[0][i]), material)
        _face(mesh, (rows[-1][i], rows[-1][j], top), material)
    for low, high in itertools.pairwise(rows):
        for i in range(sides):
            j = (i + 1) % sides
            _face(mesh, (low[i], low[j], high[j], high[i]), material)


def _vase(mesh):
    cx, cy = -0.1605, 0.3165
    profile = [
        (SURFACE_Z, 0.034),
        (SURFACE_Z + 0.025, 0.054),
        (SURFACE_Z + 0.085, 0.078),
        (SURFACE_Z + 0.18, 0.080),
        (SURFACE_Z + 0.275, 0.055),
        (SURFACE_Z + 0.355, 0.028),
        (SURFACE_Z + 0.385, 0.034),
    ]
    sides = 12
    outer = [
        [
            (
                cx + r * math.cos(i * math.tau / sides),
                cy + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, r in profile
    ]
    for low, high in itertools.pairwise(outer):
        for i in range(sides):
            j = (i + 1) % sides
            center = (np.asarray(low[i]) + low[j] + high[j] + high[i]) / 4
            _face(
                mesh,
                (low[i], low[j], high[j], high[i]),
                MATERIALS["vase"],
                center - (cx, cy, center[2]),
            )
    _face(mesh, outer[0][::-1], MATERIALS["wood"], (0, 0, -1))
    inner_top = []
    for i in range(sides):
        angle = i * math.tau / sides
        inner_top.append(
            (
                cx + 0.022 * math.cos(angle),
                cy + 0.022 * math.sin(angle),
                profile[-1][0] - 0.004,
            )
        )
    for i in range(sides):
        _face(
            mesh,
            (
                outer[-1][i],
                outer[-1][(i + 1) % sides],
                inner_top[(i + 1) % sides],
                inner_top[i],
            ),
            MATERIALS["wood"],
            (0, 0, 1),
        )
    inner_low = [
        (
            cx + 0.020 * math.cos(i * math.tau / sides),
            cy + 0.020 * math.sin(i * math.tau / sides),
            SURFACE_Z + 0.09,
        )
        for i in range(sides)
    ]
    for i in range(sides):
        j = (i + 1) % sides
        center = (
            np.asarray(inner_top[i]) + inner_top[j] + inner_low[j] + inner_low[i]
        ) / 4
        _face(
            mesh,
            (inner_top[i], inner_top[j], inner_low[j], inner_low[i]),
            MATERIALS["wood"],
            (cx - center[0], cy - center[1], 0),
        )
    _face(mesh, inner_low, MATERIALS["wood"], (0, 0, 1))


def _record_stack(mesh, image, values, images):
    field = np.asarray(image.convert("RGBA")).copy()
    yy, xx = np.indices(field.shape[:2])
    valid = (xx >= 35) & (yy >= 36) & (field[:, :, 3] >= 180)
    valid &= field[:, :, :3].max(axis=2) > 70
    valid &= ~((xx < 51) & (yy < 47))
    ys, xs = np.nonzero(valid)
    for y, x in zip(*np.nonzero(~valid)):
        nearest = np.argmin((xs - x) ** 2 + (ys - y) ** 2)
        field[y, x] = field[ys[nearest], xs[nearest]]
    field[:, :, 3] = 255
    material = MATERIALS["stack"]
    images[material] = Image.fromarray(field)
    cx, cy = 0.059, -0.141

    def face(points, mirror_x=False, mirror_y=False):
        uv = []
        for x, y, z in points:
            u, v = _project(
                (2 * cx - x if mirror_x else x, 2 * cy - y if mirror_y else y, z)
            )
            uv.append(
                (
                    (u - values[4] - 0.5) / (image.width - 1),
                    (v - values[5] - 0.5) / (image.height - 1),
                )
            )
        mesh.face(points, material, uv)

    z = SURFACE_Z
    for i, height in enumerate((0.039, 0.055, 0.047, 0.048, 0.062)):
        half_x, half_y = 0.222 + 0.003 * (i % 2), 0.210 - 0.003 * (i % 2)
        rings = []
        for inset, h in ((0.012, 0), (0, 0.009), (0, height - 0.012), (0.013, height)):
            a, b = half_x - inset, half_y - inset
            rings.append(
                [
                    (cx + x, cy + y, z + h)
                    for x, y in (
                        (-a + 0.013, -b),
                        (a - 0.013, -b),
                        (a, -b + 0.013),
                        (a, b - 0.013),
                        (a - 0.013, b),
                        (-a + 0.013, b),
                        (-a, b - 0.013),
                        (-a, -b + 0.013),
                    )
                ]
            )
        face(rings[0][::-1])
        for lower, upper in itertools.pairwise(rings):
            for j in range(8):
                k = (j + 1) % 8
                face(
                    [lower[j], lower[k], upper[k], upper[j]],
                    j in (5, 6, 7),
                    j in (7, 0, 1),
                )
        face(rings[-1])
        z += height

    # The folded collar rises at the back and closes into a V at the front.
    for direction in (-1, 1):
        local = [
            (-0.13, direction * 0.093, 0.008),
            (-0.12, direction * 0.050, 0.065),
            (0.135, 0, 0.012),
            (0.11, direction * 0.048, 0.005),
        ]
        corners = [(cx + x, cy + y, z + h) for x, y, h in local]
        if direction < 0:
            corners.reverse()
        upper = corners
        lower = [(x, y, zz - 0.008) for x, y, zz in upper]
        if (
            np.cross(np.subtract(upper[1], upper[0]), np.subtract(upper[2], upper[0]))[
                2
            ]
            < 0
        ):
            upper = upper[::-1]
            lower = lower[::-1]
        for tri in ((0, 1, 2), (0, 2, 3)):
            face([upper[k] for k in tri])
            face([lower[k] for k in reversed(tri)])
        for j in range(4):
            k = (j + 1) % 4
            face([lower[j], lower[k], upper[k], upper[j]])


def _plant(mesh, image, values):
    paths = [
        [(19, 51), (21, 43), (21, 39), (19, 30), (19, 22), (20, 17), (19, 8), (19, 3)],
        [(20, 19), (23, 16), (26, 13)],
        [(19, 31), (19, 18), (21, 10)],
        [(21, 43), (17, 38), (14, 35), (11, 31)],
        [(21, 47), (24, 37), (27, 31), (29, 25), (31, 19)],
        [(27, 31), (30, 29), (35, 27), (39, 24)],
        [(21, 46), (27, 43), (31, 39), (34, 34)],
        [(30, 40), (35, 36), (40, 33)],
        [(20, 48), (26, 45), (33, 43), (40, 41), (46, 40), (52, 40)],
    ]

    def point(x, y, depth):
        sx, sy = x + values[4] + 0.5, y + values[5] + 0.5
        return _source_point(sx, sy, (224 + 32 * depth - sy) / K)

    supported = []
    root = (-0.1605, 0.3165, SURFACE_Z + 0.34)
    for index, path in enumerate(paths):
        guess = point(*path[0], sum(root[:2]))
        anchor = _nearest_path_point(guess, supported) if supported else root
        points = [anchor]
        for j, (x, y) in enumerate(path):
            depth = sum(anchor[:2]) + 0.13 * math.sin(1.8 * index + 0.5) * j / (
                len(path) - 1
            )
            q = point(x, y, depth)
            if math.dist(q, points[-1]) > 0.001:
                points.append(q)
        _tube_path(mesh, points, 0.012 if index == 0 else 0.008, MATERIALS["wood"], 6)
        supported.extend(itertools.pairwise(points))

    buds = set()
    for y in range(48):
        for x in range(54):
            red, green, blue, alpha = image.getpixel((x, y))
            if alpha >= 128 and red > green * 1.5 and blue > green * 1.02:
                buds.add((x, y))
    while buds:
        component = {min(buds)}
        pending = list(component)
        buds -= component
        while pending:
            x, y = pending.pop()
            adjacent = {
                (x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            } & buds
            buds -= adjacent
            component.update(adjacent)
            pending.extend(adjacent)
        xs, ys = zip(*component)
        x, y = sum(xs) / len(xs), sum(ys) / len(ys)
        nearest = _nearest_path_point(point(x, y, sum(root[:2])), supported)
        tip = point(x, y, sum(nearest[:2]) + 0.015)
        if math.dist(nearest, tip) > 0.002:
            _tube(mesh, nearest, tip, 0.004, MATERIALS["wood"], 5)
        radius = max(0.012, (max(xs) - min(xs) + 1) / 175)
        height = max(0.014, (max(ys) - min(ys) + 1) / 152)
        _ellipsoid(mesh, tip, (radius, radius * 0.78, height), MATERIALS["red"], 8, 3)


def _nearest_path_point(target, segments):
    nearest = None
    distance = math.inf
    for a, b in segments:
        vector = np.subtract(b, a)
        center = np.asarray(a)
        t = float(
            np.clip(
                np.dot(np.subtract(target, a), vector) / np.dot(vector, vector), 0, 1
            )
        )
        point = center + t * vector
        gap = math.dist(point, target)
        if gap < distance:
            nearest, distance = tuple(point), gap
    return nearest


def _petals(mesh):
    for sx, sy, angle in (
        (20.8, 159.9, 0.84),
        (17.2, 156.9, -0.35),
        (50.6, 157.1, -0.92),
        (59.2, 161.2, 0.60),
        (54.5, 163.0, -0.18),
        (44.9, 148.5, 1.15),
    ):
        footprint = []
        for i in range(6):
            u = 2.0 * math.cos(i * math.tau / 6)
            v = 1.1 * math.sin(i * math.tau / 6)
            footprint.append(
                _source_point(
                    sx + u * math.cos(angle) - v * math.sin(angle),
                    sy + u * math.sin(angle) + v * math.cos(angle),
                    SURFACE_Z,
                )
            )
        upper = [(x, y, z + 0.006) for x, y, z in footprint]
        _face(mesh, footprint, MATERIALS["red"], (0, 0, -1))
        _face(mesh, upper, MATERIALS["red"], (0, 0, 1))
        for i in range(6):
            j = (i + 1) % 6
            _face(
                mesh, [footprint[i], footprint[j], upper[j], upper[i]], MATERIALS["red"]
            )


def _finish_images(image, values):
    rgba = np.asarray(image.convert("RGBA"))
    ox, oy = values[4], values[5]
    regions = {
        "vase": (12, 43, 33, 88),
        "wood": (0, 0, 64, 63),
        "red": (0, 0, 64, 88),
    }
    textures = {}
    for key, (x0, y0, x1, y1) in regions.items():
        full = np.zeros((256, 128, 4), dtype=np.uint8)
        full[:, :, 3] = 255
        valid = np.zeros(rgba.shape[:2], dtype=bool)
        region = rgba[y0:y1, x0:x1]
        opaque = region[:, :, 3] >= 180
        red_dominant = (region[:, :, 0] > region[:, :, 1] * 1.4) & (
            region[:, :, 1] < region[:, :, 2] * 0.9
        )
        warm_dark = (
            (region[:, :, 0] > region[:, :, 1] * 1.15)
            & (region[:, :, 1] > region[:, :, 2] * 1.15)
            & (region[:, :, 0] < 140)
        )
        if key in ("wood", "vase"):
            opaque &= ~red_dominant
        if key == "vase":
            opaque &= ~warm_dark
        if key == "wood":
            opaque &= np.max(region[:, :, :3], axis=2) < 145
        if key == "red":
            opaque &= red_dominant
        valid[y0:y1, x0:x1] = opaque
        yy, xx = np.nonzero(valid)
        if not len(xx):
            raise ValueError(f"No opaque source samples for {key}")
        # Fill only from this object's own source region so transparency cannot
        # stamp neighboring petals, vase paint or sleeve art onto another part.
        samples = rgba[yy, xx, :3].astype(np.float32)
        exposure = 1.0
        lit_exposure = {"vase": 1.12, "wood": 1.30, "red": 1.24}[key]
        base = np.median(samples, axis=0)
        full[:, :, :3] = np.clip(base * exposure, 0, 255)
        for y in range(y0, y1):
            for x in range(x0, x1):
                if valid[y, x]:
                    color = rgba[y, x, :3]
                else:
                    distance = (xx - x) ** 2 + (yy - y) ** 2
                    color = samples[int(np.argmin(distance))]
                full[y + oy, x + ox, :3] = np.clip(np.asarray(color) * exposure, 0, 255)
        full[y0 + oy : y1 + oy, x0 + ox : x1 + ox, 3] = 255
        textures[MATERIALS[key]] = Image.fromarray(full, "RGBA")
        lit = full.copy()
        lit[:, :, :3] = np.clip(lit[:, :, :3] * lit_exposure, 0, 255)
        textures[MATERIALS[key] + "_lit"] = Image.fromarray(lit, "RGBA")
    return textures


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != "robin_furniture04_46":
        return None
    if props.get("Facing") != "E" or props.get("Surface") != "34":
        raise ValueError("Record Box placement metadata changed")
    if not {"IsTableTop", "IsSurfaceOffset", "IsMoveAble"}.issubset(props):
        raise ValueError("Record Box table placement flags changed")
    for key, texture in _finish_images(image, values).items():
        images.setdefault(key, texture)
    mesh = Mesh()
    _record_stack(mesh, image, values, images)
    _vase(mesh)
    _plant(mesh, image, values)
    _petals(mesh)
    return (
        mesh,
        "Estate Ro-Miku record-box still life: layered folded linens with raised collar, hollow supported vase, joined branching stems, finite red blossoms and floor-resting petals",
    )
