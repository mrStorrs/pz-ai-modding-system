"""Source-fitted finite Ro-Miku record-box still life."""

import math

import numpy as np
from PIL import Image

from model_geometry import Mesh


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
    for low, high in zip(rows, rows[1:]):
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
    for low, high in zip(outer, outer[1:]):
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


def _record_stack(mesh):
    cx, cy = 0.0625, -0.1575
    dx, dy = 0.48, 0.30
    x0, x1, y0, y1 = cx - dx / 2, cx + dx / 2, cy - dy / 2, cy + dy / 2
    levels = [
        SURFACE_Z,
        SURFACE_Z + 0.040,
        SURFACE_Z + 0.095,
        SURFACE_Z + 0.150,
        SURFACE_Z + 0.210,
        SURFACE_Z + 0.265,
    ]
    top_z = levels[-1]
    rim = 0.030
    floor_z = top_z - 0.050
    ix0, ix1, iy0, iy1 = x0 + rim, x1 - rim, y0 + rim, y1 - rim
    _face(
        mesh,
        (
            (x0, y0, levels[0]),
            (x0, y1, levels[0]),
            (x1, y1, levels[0]),
            (x1, y0, levels[0]),
        ),
        MATERIALS["stack"],
        (0, 0, -1),
    )
    for low, high in zip(levels, levels[1:]):
        for points, normal in (
            (
                ((x0, y0, low), (x1, y0, low), (x1, y0, high), (x0, y0, high)),
                (0, -1, 0),
            ),
            (((x1, y1, low), (x0, y1, low), (x0, y1, high), (x1, y1, high)), (0, 1, 0)),
            (
                ((x0, y1, low), (x0, y0, low), (x0, y0, high), (x0, y1, high)),
                (-1, 0, 0),
            ),
            (((x1, y0, low), (x1, y1, low), (x1, y1, high), (x1, y0, high)), (1, 0, 0)),
        ):
            _face(mesh, points, MATERIALS["stack"], normal)
    for points in (
        ((x0, y0, top_z), (x1, y0, top_z), (ix1, iy0, top_z), (ix0, iy0, top_z)),
        ((ix0, iy1, top_z), (ix1, iy1, top_z), (x1, y1, top_z), (x0, y1, top_z)),
        ((x0, y0, top_z), (ix0, iy0, top_z), (ix0, iy1, top_z), (x0, y1, top_z)),
        ((ix1, iy0, top_z), (x1, y0, top_z), (x1, y1, top_z), (ix1, iy1, top_z)),
    ):
        _face(mesh, points, MATERIALS["stack"], (0, 0, 1))
    for points, normal in (
        (
            (
                (ix0, iy0, floor_z),
                (ix1, iy0, floor_z),
                (ix1, iy0, top_z),
                (ix0, iy0, top_z),
            ),
            (0, 1, 0),
        ),
        (
            (
                (ix1, iy1, floor_z),
                (ix0, iy1, floor_z),
                (ix0, iy1, top_z),
                (ix1, iy1, top_z),
            ),
            (0, -1, 0),
        ),
        (
            (
                (ix0, iy1, floor_z),
                (ix0, iy0, floor_z),
                (ix0, iy0, top_z),
                (ix0, iy1, top_z),
            ),
            (1, 0, 0),
        ),
        (
            (
                (ix1, iy0, floor_z),
                (ix1, iy1, floor_z),
                (ix1, iy1, top_z),
                (ix1, iy0, top_z),
            ),
            (-1, 0, 0),
        ),
    ):
        _face(mesh, points, MATERIALS["stack"], normal)
    _face(
        mesh,
        (
            (ix0, iy0, floor_z),
            (ix0, iy1, floor_z),
            (ix1, iy1, floor_z),
            (ix1, iy0, floor_z),
        ),
        MATERIALS["stack"],
        (0, 0, 1),
    )


def _plant(mesh):
    # Branch control points are measured in the source projection, then solved at
    # explicit elevations so every stem remains a true, joined 3-D tube.
    paths = [
        [(34, 131, 1.252), (35, 117, 1.40), (36, 102, 1.55), (35, 84, 1.76)],
        [(35, 119, 1.39), (31, 112, 1.47), (26, 101, 1.55), (22, 94, 1.63)],
        [(35, 113, 1.49), (46, 106, 1.54), (58, 103, 1.60), (65, 101, 1.62)],
        [(35, 108, 1.52), (45, 99, 1.62), (52, 93, 1.68)],
        [(35, 106, 1.55), (30, 97, 1.62), (27, 91, 1.68)],
        [(36, 95, 1.66), (45, 94, 1.69), (52, 94, 1.69)],
        [(26, 101, 1.54), (22, 100, 1.57), (21, 97, 1.60)],
        [
            (35, 117, 1.40),
            (42, 117, 1.40),
            (50, 118, 1.39),
            (58, 118, 1.385),
            (66, 119, 1.375),
        ],
        [(36, 102, 1.55), (41, 105, 1.512), (45, 104, 1.522), (51, 104, 1.527)],
    ]
    supported = []
    root = (-0.1605, 0.3165, SURFACE_Z + 0.082)
    for index, path in enumerate(paths):
        points = [_source_point(x, y, z) for x, y, z in path]
        anchor = root if not supported else _nearest_path_point(points[0], supported)
        if math.dist(anchor, points[0]) > 0.002:
            points.insert(0, anchor)
        _tube_path(mesh, points, 0.0074 if index == 0 else 0.0055, MATERIALS["wood"], 5)
        supported.extend(zip(points, points[1:]))
    leaves = [
        (41.5, 117.1, 15),
        (58.6, 118.3, 10),
        (29.5, 118.0, 10),
        (39.1, 121.1, 9),
        (48.1, 112.8, 8),
        (44.5, 98.5, 8),
        (25.5, 110.5, 8),
        (33.4, 82.9, 7),
        (29.6, 113.3, 7),
        (64.8, 119.2, 6),
        (51.5, 104.0, 6),
        (46.2, 125.2, 6),
        (44.7, 103.7, 6),
        (41.3, 105.5, 6),
        (34.5, 89.5, 6),
        (54.0, 122.0, 5),
        (53.2, 113.2, 5),
        (46.8, 108.4, 5),
        (40.2, 91.6, 5),
        (31.6, 95.8, 5),
        (39.0, 110.5, 4),
    ]
    for index, (sx, sy, area) in enumerate(leaves):
        z = 1.252 + (131 - sy) * 0.0102
        center = _source_point(sx, sy, z)
        nearest = _nearest_path_point(center, supported)
        if math.dist(nearest, center) > 0.002:
            _tube(mesh, nearest, center, 0.0045, MATERIALS["wood"], 4)
        radius = 0.019 + 0.0014 * math.sqrt(area)
        _ellipsoid(mesh, center, (radius, radius * 0.63, 0.010), MATERIALS["red"], 5, 2)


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
    for sx, sy, radius in (
        (20.3, 159.4, 0.006),
        (16.8, 156.4, 0.005),
        (50.0, 157.0, 0.005),
        (58.8, 160.8, 0.005),
        (54.2, 162.4, 0.005),
        (44.5, 148.0, 0.004),
    ):
        x, y, _ = _source_point(sx, sy, SURFACE_Z)
        mesh.box(
            x - radius * 1.35,
            x + radius * 1.30,
            y - radius * 0.72,
            y + radius * 0.68,
            SURFACE_Z,
            SURFACE_Z + radius * 0.53,
            MATERIALS["red"],
        )


def _finish_images(image, values):
    rgba = np.asarray(image.convert("RGBA"))
    ox, oy = values[4], values[5]
    regions = {
        "vase": (12, 43, 33, 88),
        "wood": (0, 0, 64, 63),
        "red": (0, 0, 64, 88),
        "stack": (34, 17, 92, 88),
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
        if key in ("vase", "stack"):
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
        lit_exposure = {"vase": 1.12, "wood": 1.30, "red": 1.24, "stack": 1.34}[key]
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
    _record_stack(mesh)
    _vase(mesh)
    _plant(mesh)
    _petals(mesh)
    return (
        mesh,
        "Estate Ro-Miku record-box still life: layered open sleeves, hollow supported vase, joined branching stems, finite red blossoms and floor-resting petals",
    )
