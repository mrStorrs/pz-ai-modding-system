"""Two-course concrete discard barricade with top rubble and embedded rebar."""

import math
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_wasteland_{i}" for i in range(32, 40)}
GROUPS = {
    "S": tuple(f"shisan_wasteland_{i}" for i in range(32, 36)),
    "E": tuple(f"shisan_wasteland_{i}" for i in range(36, 40)),
}
GRID = {
    **{f"shisan_wasteland_{i}": (i - 32, 0) for i in range(32, 36)},
    "shisan_wasteland_36": (0, 3),
    "shisan_wasteland_37": (0, 2),
    "shisan_wasteland_38": (0, 1),
    "shisan_wasteland_39": (0, 0),
}
PREFIX = "wasteland_discard_obstacle2_"
BASE_X, BASE_Y = 256, 64
K = 78.383666


def _reference_bounds(facing, source_art):
    canvas = Image.new("RGBA", (768, 512))
    alpha = Image.new("L", canvas.size)
    for name in sorted(GROUPS[facing], key=lambda n: GRID[n]):
        values, image = source_art[name]
        gx, gy = GRID[name]
        x = BASE_X + values[4] + 64 * (gx - gy)
        y = BASE_Y + values[5] + 32 * (gx + gy)
        canvas.alpha_composite(image, (x, y))
        mask = image.getchannel("A")
        alpha.paste(mask, (x, y), mask)
    bounds = alpha.point(lambda a: 255 if a >= 128 else 0).getbbox()
    if not bounds:
        raise ValueError("Empty source alpha for complete obstacle assembly")
    return bounds


def _projection(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


SAMPLES = {
    32: ((6, 35, 22, 52), (12, 12, 30, 28)),
    33: ((16, 48, 38, 72), (34, 35, 54, 52)),
    34: ((10, 50, 34, 72), (5, 26, 27, 46)),
    35: ((24, 40, 45, 63), (18, 46, 42, 70)),
    36: ((18, 48, 41, 70), (30, 40, 48, 58)),
    37: ((10, 56, 36, 80), (42, 40, 60, 58)),
    38: ((15, 60, 39, 84), (39, 38, 57, 57)),
    39: ((8, 40, 28, 63), (27, 24, 45, 43)),
}


def _materials(facing, images, source_art):
    cell_to_source = {
        grid[0] if facing == "S" else grid[1]: name
        for name, grid in GRID.items()
        if (name in GROUPS[facing])
    }
    sides, tops = [], []
    for cell in range(4):
        source_name = cell_to_source[cell]
        source_id = int(source_name.rsplit("_", 1)[1])
        values, source = source_art[source_name]
        side_rect, top_rect = SAMPLES[source_id]
        for role, rect, outputs in (
            ("concrete_side", side_rect, sides),
            ("concrete_top", top_rect, tops),
        ):
            key = PREFIX + facing + f"_{role}_{cell}"
            if key not in images:
                crop = source.crop(rect).convert("RGBA")
                if crop.getchannel("A").getextrema()[0] < 128:
                    raise ValueError(
                        f"Source {role} sample crosses transparent pixels: {source_name}"
                    )
                crop.putalpha(255)
                images[key] = crop
            outputs.append(key)
    rubble = []
    for key, source_name, rect in (
        (PREFIX + "rubble_tan", "shisan_wasteland_33", (8, 8, 20, 18)),
        (PREFIX + "rubble_brown", "shisan_wasteland_38", (8, 15, 20, 25)),
    ):
        if key not in images:
            crop = source_art[source_name][1].crop(rect).convert("RGBA")
            if crop.getchannel("A").getextrema()[0] < 128:
                raise ValueError("Rubble finish sample includes transparent margin")
            crop.putalpha(255)
            images[key] = crop
        rubble.append(key)
    iron = PREFIX + "rusted_rebar"
    if iron not in images:
        crop = (
            source_art["shisan_wasteland_32"][1].crop((31, 8, 38, 17)).convert("RGBA")
        )
        crop.putalpha(255)
        images[iron] = crop
    return sides, tops, rubble, iron


def _projected_finish(mesh, material, crop_origin, texture_size, base, grid):
    left, top = crop_origin
    width, height = texture_size
    camera = (0.6123724357, 0.6123724357, 0.5)
    for index, (points, key, uv) in enumerate(mesh.faces):
        if len(points) < 3:
            continue
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[2][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if sum(normal[j] * camera[j] for j in range(3)) <= 1e-8:
            continue
        mapped = []
        for x, y, z in points:
            u, v = _projection((x + grid[0], y + grid[1], z))
            mapped.append(
                (
                    (base[0] + u - left - 0.5) / (width - 1),
                    (base[1] + v - top - 0.5) / (height - 1),
                )
            )
        if all(0.0 <= u <= 1.0 and 0.0 <= v <= 1.0 for u, v in mapped):
            mesh.faces[index] = (points, material, mapped)


def _fit_section(mesh, values, image):
    alpha = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
    bounds = alpha.getbbox()
    x0, y0, x1, y1 = (
        bounds[0] + values[4] + 0.5,
        bounds[1] + values[5] + 0.5,
        bounds[2] + values[4] - 0.5,
        bounds[3] + values[5] - 0.5,
    )

    def projected(faces):
        points = [_projection(p) for ps, _, _ in faces for p in ps]
        return (
            min(p[0] for p in points),
            min(p[1] for p in points),
            max(p[0] for p in points),
            max(p[1] for p in points),
        )

    a, b, c, d = projected(mesh.faces)
    scale_xy = (x1 - x0) / (c - a)
    scaled = [
        ([(x * scale_xy, y * scale_xy, z) for x, y, z in ps], key, uv)
        for ps, key, uv in mesh.faces
    ]
    lo, hi = 0.35, 2.2
    for _ in range(48):
        scale_z = (lo + hi) / 2
        trial = [
            ([(x, y, z * scale_z) for x, y, z in ps], key, uv) for ps, key, uv in scaled
        ]
        aa, bb, cc, dd = projected(trial)
        if dd - bb < y1 - y0:
            lo = scale_z
        else:
            hi = scale_z
    aa, bb, cc, dd = projected(trial)
    du = (x0 + x1 - aa - cc) / 2
    dv = (y0 + y1 - bb - dd) / 2
    dx = (du / 64 + dv / 32) / 2
    dy = (dv / 32 - du / 64) / 2
    result = Mesh()
    for ps, key, uv in trial:
        result.face([(x + dx, y + dy, z) for x, y, z in ps], key, uv)
    return result


def _section_finish(mesh, name, values, image, images):
    key = PREFIX + name + "_source_surface"
    if key not in images:
        backing = Image.new("RGBA", image.size, (122, 123, 115, 255))
        backing.alpha_composite(image)
        images[key] = backing
    crop_origin = values[4], values[5]
    width, height = image.size
    _projected_finish(mesh, key, crop_origin, image.size, (0, 0), (0, 0))


def _octagon(x0, x1, y0, y1, cut):
    return [
        (x0 + cut, y0),
        (x1 - cut, y0),
        (x1, y0 + cut),
        (x1, y1 - cut),
        (x1 - cut, y1),
        (x0 + cut, y1),
        (x0, y1 - cut),
        (x0, y0 + cut),
    ]


def _uv(points):
    spans = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    axes = sorted(range(3), key=lambda i: spans[i], reverse=True)[:2]
    lo = [min(p[i] for p in points) for i in range(3)]
    return [
        (
            (p[axes[0]] - lo[axes[0]]) / max(spans[axes[0]], 1e-8),
            (p[axes[1]] - lo[axes[1]]) / max(spans[axes[1]], 1e-8),
        )
        for p in points
    ]


def _block(side_material, top_material, x0, x1, y0, y1, z0, z1):
    m = Mesh()
    cut = min(0.035, (x1 - x0) * 0.07, (y1 - y0) * 0.10)
    bottom = _octagon(x0 + 0.012, x1 - 0.012, y0 + 0.012, y1 - 0.012, cut)
    lower = _octagon(x0, x1, y0, y1, cut)
    upper = _octagon(x0, x1, y0, y1, cut)
    top = _octagon(x0 + 0.016, x1 - 0.016, y0 + 0.016, y1 - 0.016, cut)
    rows = [
        [(x, y, z0) for x, y in bottom],
        [(x, y, z0 + 0.022) for x, y in lower],
        [(x, y, z1 - 0.025) for x, y in upper],
        [(x, y, z1) for x, y in top],
    ]
    m.face(rows[0][::-1], side_material, _uv(rows[0][::-1]))
    m.face(rows[-1], top_material, _uv(rows[-1]))
    for a, b in zip(rows, rows[1:]):
        for j in range(8):
            k = (j + 1) % 8
            points = [a[j], a[k], b[k], b[j]]
            m.face(points, side_material, _uv(points))
    center = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    return m, center


def _lump(material, x, y, z, rx, ry, rz, seed):
    m = Mesh()
    sides = 10
    rows = []
    for row, (h, scale) in enumerate(
        ((-0.78, 0.48), (-0.30, 0.94), (0.34, 1.0), (0.82, 0.50))
    ):
        points = []
        for i in range(sides):
            a = i * math.tau / sides
            wobble = 1 + 0.08 * math.sin(a * 3 + seed) + 0.035 * math.cos(a * 5 - seed)
            points.append(
                (
                    x + rx * scale * wobble * math.cos(a),
                    y + ry * scale * wobble * math.sin(a),
                    z + rz * h,
                )
            )
        rows.append(points)
    lower = [(x, y, z - rz * 0.80)]
    upper = [(x + 0.01 * math.sin(seed), y, z + rz * 0.75)]
    for i in range(sides):
        j = (i + 1) % sides
        m.face([lower[0], rows[0][j], rows[0][i]], material)
        m.face([rows[-1][i], rows[-1][j], upper[0]], material)
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], material)
    return m, (x, y, z)


def _tube_path(path, radius, material, sides=8):
    mesh = Mesh()
    rings = []
    for i, point in enumerate(path):
        before = path[max(0, i - 1)]
        after = path[min(len(path) - 1, i + 1)]
        tx, tz = after[0] - before[0], after[2] - before[2]
        length = math.hypot(tx, tz)
        tangent = (tx / length, 0, tz / length)
        across = (-tangent[2], 0, tangent[0])
        rings.append(
            [
                (
                    point[0] + radius * across[0] * math.sin(j * math.tau / sides),
                    point[1] + radius * math.cos(j * math.tau / sides),
                    point[2] + radius * across[2] * math.sin(j * math.tau / sides),
                )
                for j in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)
    for a, b in zip(rings, rings[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            mesh.face([a[j], a[k], b[k], b[j]], material)
    return mesh


def _components(side_materials, top_materials, rubble_materials, iron_material):
    wall, wall_center = _block(
        side_materials[0],
        top_materials[0],
        -0.5,
        3.5,
        -0.355,
        0.355,
        0.0,
        0.96,
    )
    parts = []
    for sign in (-1, 1):
        depth = (-0.381, -0.327) if sign < 0 else (0.327, 0.381)
        for course in range(2):
            z = 0.025 + 0.47 * course
            joints = [-0.492]
            joint = -0.07 if course else 0.18
            while joint < 3.42:
                joints.append(joint)
                joint += 0.67
            joints.append(3.491)
            for index, (start, end) in enumerate(zip(joints, joints[1:])):
                part, center = _block(
                    side_materials[(index + course) % len(side_materials)],
                    top_materials[0],
                    start + 0.009,
                    end - 0.009,
                    *depth,
                    z,
                    z + 0.444,
                )
                parts.append((part, center))
    # The source shows two groups of irregular brown debris resting on the cap.
    for pile_index, center in enumerate((0.42, 2.42)):
        for i, (dx, dy, scale) in enumerate(
            (
                (-0.12, -0.09, 1.0),
                (0.10, -0.08, 0.92),
                (-0.01, 0.10, 0.90),
                (0.12, 0.09, 0.72),
            )
        ):
            rx, ry, rz = 0.16 * scale, 0.105 * scale, 0.105 * scale
            z = 0.94 + rz * 0.72
            part, center3 = _lump(
                rubble_materials[(pile_index + i) % len(rubble_materials)],
                center + dx,
                dy,
                z,
                rx,
                ry,
                rz,
                pile_index * 7 + i,
            )
            parts.append((part, center3))
    # Rusted U-shaped reinforcing loops emerge from the concrete cap and remain anchored.
    for index, x in enumerate((0.28, 1.28, 2.28, 3.28)):
        y = 0.20
        points = [
            (x - 0.040, y, 0.84),
            (x - 0.040, y, 1.00),
            (x - 0.034, y, 1.025),
            (x - 0.020, y, 1.043),
            (x, y, 1.050),
            (x + 0.020, y, 1.043),
            (x + 0.034, y, 1.025),
            (x + 0.040, y, 1.00),
            (x + 0.040, y, 0.84),
        ]
        part = _tube_path(points, 0.008, iron_material, 8)
        parts.append((part, (x, y, 0.95)))
    return wall, wall_center, parts


def _fit(parts, bounds, base):
    whole = Mesh()
    for component, _ in parts:
        whole.add(component)
    left, top, right, bottom = bounds
    target = (
        left + 0.5 - base[0],
        top + 0.5 - base[1],
        right - 0.5 - base[0],
        bottom - 0.5 - base[1],
    )

    def projected(faces):
        pts = [_projection(p) for ps, _, _ in faces for p in ps]
        return (
            min(p[0] for p in pts),
            min(p[1] for p in pts),
            max(p[0] for p in pts),
            max(p[1] for p in pts),
        )

    a, b, c, d = projected(whole.faces)
    scale_xy = (target[2] - target[0]) / (c - a)
    original = whole.faces
    xy_scaled = [
        ([(x * scale_xy, y * scale_xy, z) for x, y, z in ps], mat, uv)
        for ps, mat, uv in original
    ]
    lo, hi = 0.45, 1.6
    for _ in range(48):
        scale_z = (lo + hi) / 2
        trial = [
            ([(x, y, z * scale_z) for x, y, z in ps], mat, uv)
            for ps, mat, uv in xy_scaled
        ]
        aa, bb, cc, dd = projected(trial)
        if dd - bb < target[3] - target[1]:
            lo = scale_z
        else:
            hi = scale_z
    aa, bb, cc, dd = projected(trial)
    du = ((target[0] + target[2]) - (aa + cc)) / 2
    dv = ((target[1] + target[3]) - (bb + dd)) / 2
    dx = (du / 64 + dv / 32) / 2
    dy = (dv / 32 - du / 64) / 2
    fitted = Mesh()
    for ps, mat, uv in trial:
        fitted.face([(x + dx, y + dy, z) for x, y, z in ps], mat, uv)

    transformed = []
    for component, (x, y, z) in parts:
        center = (x * scale_xy + dx, y * scale_xy + dy, z * scale_z)
        transformed.append((center, component))
    return fitted, transformed, (scale_xy, scale_z, dx, dy)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All eight original obstacle sections are required")
    facing = props["Facing"]
    side_materials, top_materials, rubble_materials, iron_material = _materials(
        facing, images, source_art
    )
    bounds = _reference_bounds(facing, source_art)
    wall, wall_center, attachments = _components(
        side_materials, top_materials, rubble_materials, iron_material
    )
    components = [(wall, wall_center), *attachments]
    if facing == "E":
        components = [
            (part.transformed(90), (center[0] * 0 - center[1], center[0], center[2]))
            for part, center in components
        ]
    whole, fitted_parts, transform = _fit(components, bounds, (BASE_X, BASE_Y))
    scale_xy, scale_z, dx, dy = transform
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    wanted = gx if facing == "S" else gy
    cells = [(i, 0) for i in range(4)] if facing == "S" else [(0, i) for i in range(4)]
    cell_props = dict(props, _GridCells=cells)
    wall_fitted = Mesh()
    wall_fitted.faces = whole.faces[: len(components[0][0].faces)]
    section = partition(wall_fitted.transformed(dx=-gx, dy=-gy), cell_props)
    out = section
    for center, component in fitted_parts[1:]:
        owner_cell = min(3, max(0, math.floor(center[0 if facing == "S" else 1] + 0.5)))
        if owner_cell != wanted:
            continue
        for points, key, uv in component.faces:
            out.face(
                [
                    (x * scale_xy + dx - gx, y * scale_xy + dy - gy, z * scale_z)
                    for x, y, z in points
                ],
                key,
                uv,
            )
    _section_finish(out, name, values, image, images)
    return (
        out,
        "Four-cell, two-course weathered concrete barricade with staggered full block shells, two supported brown rubble clusters and three embedded rusted rebar loops; each closed component has one nearest-center grid-cell owner",
    )
