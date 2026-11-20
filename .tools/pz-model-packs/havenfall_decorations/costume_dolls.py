"""Source-textured, volumetric Lolita doll with a finite dress and supported feet."""

from collections import deque
import math

from PIL import Image

from model_geometry import Mesh


NAMES = {"HavenFall-decorate-01_102": "E", "HavenFall-decorate-01_103": "S"}
CAMERA = (0.6123724357, 0.6123724357, 0.5)
CAMERA_Z = 78.383666
SQRT2 = math.sqrt(2.0)
PREFIX = "hf_lolita_doll_"


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - CAMERA_Z * z


def _camera_uv(points):
    result = []
    for point in points:
        u, v = _project(point)
        result.append(
            (max(0.0, min(127.0, u)) / 127.0, max(0.0, min(255.0, v)) / 255.0)
        )
    return result


def _flat_uv(points):
    spans = [
        max(point[i] for point in points) - min(point[i] for point in points)
        for i in range(3)
    ]
    axes = sorted(range(3), key=lambda axis: spans[axis], reverse=True)[:2]
    bounds = [
        (min(p[axis] for p in points), max(p[axis] for p in points)) for axis in axes
    ]
    return [
        tuple(
            (p[axis] - lo) / max(hi - lo, 1e-8) for axis, (lo, hi) in zip(axes, bounds)
        )
        for p in points
    ]


def _cross(a, b, c):
    ab = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    ac = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def _face(mesh, points, outside, source_key, hidden_key):
    points = list(points)
    normal = _cross(*points[:3])
    if _dot(normal, outside) < 0:
        points.reverse()
        normal = tuple(-value for value in normal)
    front = _dot(normal, CAMERA) > 1e-6
    material = source_key if front else hidden_key
    if len(points) == 4:
        for split in (((0, 1, 2), (0, 2, 3)), ((0, 1, 3), (1, 2, 3))):
            triangles = [[points[i] for i in ids] for ids in split]
            if all(_dot(_cross(*triangle), outside) > 1e-12 for triangle in triangles):
                for triangle in triangles:
                    uv = _camera_uv(triangle) if front else _flat_uv(triangle)
                    mesh.face(triangle, material, uv)
                return
        raise ValueError(f"Cannot triangulate outward quad: {points}")
    uv = _camera_uv(points) if front else _flat_uv(points)
    mesh.face(points, material, uv)


def _point(u, v, depth):
    screen_axis = (u - 64.0) / (64.0 * SQRT2)
    world_x = (depth + screen_axis) / SQRT2
    world_y = (depth - screen_axis) / SQRT2
    z = (224.0 + 32.0 * (world_x + world_y) - v) / CAMERA_Z
    return world_x, world_y, z


def _basis(s, d, z):
    return ((d + s) / SQRT2, (d - s) / SQRT2, z)


def _source_image(name, values, image, images):
    key = PREFIX + "source_" + name
    if key in images:
        return key
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    px = canvas.load()
    queue = deque()
    for y in range(canvas.height):
        for x in range(canvas.width):
            if px[x, y][3] >= 200:
                queue.append((x, y))
                px[x, y] = (*px[x, y][:3], 255)
    while queue:
        x, y = queue.popleft()
        color = px[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= nx < canvas.width
                and 0 <= ny < canvas.height
                and px[nx, ny][3] < 200
            ):
                px[nx, ny] = color
                queue.append((nx, ny))
    images[key] = canvas
    return key


def _sample_color(canvas, u, v, radius=4):
    pixels = canvas.load()
    colors = [
        pixels[x, y][:3]
        for y in range(
            max(0, round(v) - radius), min(canvas.height, round(v) + radius + 1)
        )
        for x in range(
            max(0, round(u) - radius), min(canvas.width, round(u) + radius + 1)
        )
        if pixels[x, y][3] >= 200
    ]
    if not colors:
        return None
    return tuple(
        sorted(color[channel] for color in colors)[len(colors) // 2]
        for channel in range(3)
    )


def _color(images, name, part, canvas, sample, fallback):
    key = PREFIX + name + "_" + part
    if key not in images:
        rgb = _sample_color(canvas, *sample) or fallback
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _surface_material(mesh, points, outside, source_key, hidden_key):
    _face(mesh, points, outside, source_key, hidden_key)


def _ellipsoid(
    mesh, name, center_uv, depth, radii, source_key, hidden_key, sides=16, rings=8
):
    u0, v0 = center_uv
    s0 = (u0 - 64.0) / (64.0 * SQRT2)
    z0 = _point(u0, v0, depth)[2]
    rs, rd, rz = radii
    rows = []
    for ri in range(1, rings):
        phi = -math.pi / 2 + math.pi * ri / rings
        rows.append(
            [
                _basis(
                    s0 + rs * math.cos(phi) * math.cos(i * math.tau / sides),
                    depth + rd * math.cos(phi) * math.sin(i * math.tau / sides),
                    z0 + rz * math.sin(phi),
                )
                for i in range(sides)
            ]
        )
    south = _basis(s0, depth, z0 - rz)
    north = _basis(s0, depth, z0 + rz)

    def outside(points):
        p = tuple(sum(q[k] for q in points) / len(points) for k in range(3))
        ds = (p[0] - p[1]) / SQRT2 - s0
        dd = (p[0] + p[1] - 2 * depth / SQRT2) / SQRT2
        dz = p[2] - z0
        return (
            (ds / max(rs * rs, 1e-8) + dd / max(rd * rd, 1e-8)) / SQRT2,
            (-ds / max(rs * rs, 1e-8) + dd / max(rd * rd, 1e-8)) / SQRT2,
            dz / max(rz * rz, 1e-8),
        )

    for i in range(sides):
        j = (i + 1) % sides
        _surface_material(
            mesh,
            [south, rows[0][j], rows[0][i]],
            outside([south, rows[0][j], rows[0][i]]),
            source_key,
            hidden_key,
        )
        _surface_material(
            mesh,
            [rows[-1][i], rows[-1][j], north],
            outside([rows[-1][i], rows[-1][j], north]),
            source_key,
            hidden_key,
        )
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            points = [low[i], low[j], high[j], high[i]]
            _surface_material(mesh, points, outside(points), source_key, hidden_key)


def _arm_tube(mesh, path, radii, source_key, hidden_key, sides=12):
    centers = [_point(u, v, depth) for u, v, depth in path]
    view_length = math.sqrt(_dot(CAMERA, CAMERA))
    view = tuple(value / view_length for value in CAMERA)
    rings = []
    for index, center in enumerate(centers):
        before = centers[max(0, index - 1)]
        after = centers[min(len(centers) - 1, index + 1)]
        tangent = tuple(after[k] - before[k] for k in range(3))
        length = math.sqrt(_dot(tangent, tangent))
        tangent = tuple(value / length for value in tangent)
        side = _cross((0, 0, 0), tangent, view)
        side_length = math.sqrt(_dot(side, side))
        side = tuple(value / side_length for value in side)
        depth_axis = _cross((0, 0, 0), tangent, side)
        width, depth_radius = radii[index]
        ring = []
        for segment in range(sides):
            angle = segment * math.tau / sides
            ring.append(
                tuple(
                    center[k]
                    + side[k] * width * math.cos(angle)
                    + depth_axis[k] * depth_radius * math.sin(angle)
                    for k in range(3)
                )
            )
        rings.append(ring)

    for low_index in range(len(rings) - 1):
        for segment in range(sides):
            following = (segment + 1) % sides
            points = [
                rings[low_index][segment],
                rings[low_index][following],
                rings[low_index + 1][following],
                rings[low_index + 1][segment],
            ]
            radial = tuple(
                sum(
                    point[k] - (centers[low_index][k] + centers[low_index + 1][k]) / 2
                    for point in points
                )
                / 4
                for k in range(3)
            )
            _face(mesh, points, radial, source_key, hidden_key)

    for end_index, sign in ((0, -1), (-1, 1)):
        center = centers[end_index]
        ring = rings[end_index]
        outside = tuple((centers[1][k] - centers[0][k]) * sign for k in range(3))
        for segment in range(sides):
            following = (segment + 1) % sides
            _face(
                mesh,
                [center, ring[following], ring[segment]],
                outside,
                source_key,
                hidden_key,
            )


def _loft(
    mesh,
    name,
    center_u,
    rows,
    depth,
    source_key,
    hidden_key,
    sides=20,
    phase=0.0,
    scallop=0.0,
):
    rows = sorted(rows, key=lambda row: _point(center_u, row[0], depth)[2])
    rings = []
    for v, radius_s, radius_d in rows:
        z = _point(center_u, v, depth)[2]
        s0 = (center_u - 64.0) / (64.0 * SQRT2)
        row = []
        for i in range(sides):
            angle = i * math.tau / sides
            wave = 1 + scallop * math.sin(8 * angle + phase)
            row.append(
                _basis(
                    s0 + radius_s * wave * math.cos(angle),
                    depth + radius_d * wave * math.sin(angle),
                    z,
                )
            )
        rings.append(row)
    s0 = (center_u - 64.0) / (64.0 * SQRT2)
    bottom = _basis(s0, depth, _point(center_u, rows[0][0], depth)[2])
    top = _basis(s0, depth, _point(center_u, rows[-1][0], depth)[2])

    for i in range(sides):
        j = (i + 1) % sides
        p = [bottom, rings[0][j], rings[0][i]]
        _face(mesh, p, (0, 0, -1), source_key, hidden_key)
        p = [rings[-1][i], rings[-1][j], top]
        _face(mesh, p, (0, 0, 1), source_key, hidden_key)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            points = [lower[i], lower[j], upper[j], upper[i]]
            center = tuple(sum(p[k] for p in points) / 4 for k in range(3))
            outside = (
                center[0] - (depth / SQRT2 + s0 / SQRT2),
                center[1] - (depth / SQRT2 - s0 / SQRT2),
                0,
            )
            _face(mesh, points, outside, source_key, hidden_key)


def _open_hem(
    mesh,
    center_u,
    rows,
    inner_scale,
    depth,
    source_key,
    hidden_key,
    sides=24,
    scallop=0.06,
):
    rows = sorted(rows, key=lambda row: _point(center_u, row[0], depth)[2])
    s0 = (center_u - 64.0) / (64.0 * SQRT2)
    outer, inner = [], []
    for row_index, (v, radius_s, radius_d) in enumerate(rows):
        z = _point(center_u, v, depth)[2]
        outer_row, inner_row = [], []
        for segment in range(sides):
            angle = segment * math.tau / sides
            wave = 1 + scallop * math.sin(8 * angle + 0.1)
            outer_row.append(
                _basis(
                    s0 + radius_s * wave * math.cos(angle),
                    depth + radius_d * wave * math.sin(angle),
                    z,
                )
            )
            inner_row.append(
                _basis(
                    s0 + radius_s * inner_scale[row_index] * math.cos(angle),
                    depth + radius_d * inner_scale[row_index] * math.sin(angle),
                    z,
                )
            )
        outer.append(outer_row)
        inner.append(inner_row)

    for outer_rows, inward in ((outer, False), (inner, True)):
        for lower, upper in zip(outer_rows, outer_rows[1:]):
            for segment in range(sides):
                following = (segment + 1) % sides
                points = [
                    lower[segment],
                    lower[following],
                    upper[following],
                    upper[segment],
                ]
                center = tuple(sum(point[k] for point in points) / 4 for k in range(3))
                radial = (
                    center[0] - (depth + s0) / SQRT2,
                    center[1] - (depth - s0) / SQRT2,
                    0,
                )
                outside = tuple(-value for value in radial) if inward else radial
                _face(mesh, points, outside, source_key, hidden_key)

    for segment in range(sides):
        following = (segment + 1) % sides
        top = [
            outer[-1][segment],
            outer[-1][following],
            inner[-1][following],
            inner[-1][segment],
        ]
        bottom = [
            outer[0][segment],
            outer[0][following],
            inner[0][following],
            inner[0][segment],
        ]
        _face(mesh, top, (0, 0, 1), source_key, hidden_key)
        _face(mesh, bottom, (0, 0, -1), source_key, hidden_key)


def _shoe(mesh, center_u, source_key, shoe_key):
    s0 = (center_u - 64.0) / (64.0 * SQRT2)
    depth = 0.05
    sides = 12
    rings = []
    for z, scale in ((0.0, 0.86), (0.035, 1.0), (0.10, 0.78)):
        rings.append(
            [
                _basis(
                    s0 + 0.044 * scale * math.cos(i * math.tau / sides),
                    depth + 0.040 * scale * math.sin(i * math.tau / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    bottom = _basis(s0, depth, 0.0)
    top = _basis(s0, depth, 0.10)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh, [bottom, rings[0][j], rings[0][i]], (0, 0, -1), source_key, shoe_key
        )
        _face(mesh, [rings[-1][i], rings[-1][j], top], (0, 0, 1), source_key, shoe_key)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            points = [lower[i], lower[j], upper[j], upper[i]]
            center = tuple(sum(p[k] for p in points) / 4 for k in range(3))
            axis_s = s0
            outside = (
                center[0] - (depth + axis_s) / SQRT2,
                center[1] - (depth - axis_s) / SQRT2,
                0,
            )
            _face(mesh, points, outside, source_key, shoe_key)


def _apron_panel(mesh, source_key, white_key, center_u=60.5):
    # A narrow, curved cloth layer lies over the front of the flared skirt.
    rows = [(166, 6), (177, 9), (190, 13), (200, 10), (206, 6), (210, 5)]
    front, back = [], []
    for v, half_width in rows:
        frow, brow = [], []
        for u in (center_u - half_width, center_u, center_u + half_width):
            radial = math.sqrt(max(0.0, 1 - ((u - center_u) / 29.0) ** 2))
            d = 0.13 + 0.055 * radial
            frow.append(_point(u, v, d))
            brow.append(_point(u, v, d - 0.012))
        front.append(frow)
        back.append(brow)
    for ri in range(len(rows) - 1):
        for ci in range(2):
            quad = [
                front[ri][ci],
                front[ri][ci + 1],
                front[ri + 1][ci + 1],
                front[ri + 1][ci],
            ]
            _face(mesh, quad, (0.2, 0.85, 0.45), source_key, white_key)
            quad = [
                back[ri][ci + 1],
                back[ri][ci],
                back[ri + 1][ci],
                back[ri + 1][ci + 1],
            ]
            _face(mesh, quad, (-0.2, -0.85, -0.45), source_key, white_key)
    perimeter = (
        [front[0][0], front[0][1], front[0][2]]
        + [front[r][-1] for r in range(1, len(rows))]
        + [front[-1][1], front[-1][0]]
        + [front[r][0] for r in range(len(rows) - 2, 0, -1)]
    )
    reverse = (
        [back[0][0], back[0][1], back[0][2]]
        + [back[r][-1] for r in range(1, len(rows))]
        + [back[-1][1], back[-1][0]]
        + [back[r][0] for r in range(len(rows) - 2, 0, -1)]
    )
    for i in range(len(perimeter)):
        j = (i + 1) % len(perimeter)
        points = [perimeter[i], perimeter[j], reverse[j], reverse[i]]
        center = tuple(sum(p[k] for p in points) / 4 for k in range(3))
        outside = (center[0] - 0.1, center[1] - 0.1, center[2] - 0.7)
        _face(mesh, points, outside, source_key, white_key)


def make(owner, name, props, values, image, images, source_art=None):
    if (
        owner != "HavenFall"
        or name not in NAMES
        or props.get("GroupName") != "ESHF_toy doll"
    ):
        return None
    source_key = _source_image(name, values, image, images)
    # Source alpha above 200 defines the doll; the surrounding alpha-77 oval is a cast shadow.
    alpha = image.convert("RGBA").getchannel("A")
    mask = Image.new("L", (values[6], values[7]), 0)
    mask.paste(alpha, (values[4], values[5]))
    bbox = mask.point(lambda value: 255 if value >= 200 else 0).getbbox()
    if bbox is None:
        raise ValueError(f"No opaque doll pixels in {name}")
    center_u = (bbox[0] + bbox[2] - 1) / 2
    source_canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    source_canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    black = _color(
        images, name, "dress", source_canvas, (center_u - 18, 187), (18, 16, 18)
    )
    hair = _color(
        images, name, "hair", source_canvas, (center_u - 19, 153), (102, 72, 69)
    )
    skin = _color(images, name, "skin", source_canvas, (center_u, 139), (238, 184, 165))
    white = _color(
        images, name, "lace", source_canvas, (center_u, 122), (231, 227, 226)
    )
    stocking = _color(
        images, name, "stocking", source_canvas, (center_u - 4, 215), (218, 214, 226)
    )
    gold = _color(
        images, name, "gold", source_canvas, (center_u - 5, 182), (143, 111, 52)
    )
    shoe = _color(
        images, name, "shoe", source_canvas, (center_u - 4, 225), (14, 13, 15)
    )
    base_depth = 0.04

    mesh = Mesh()
    _loft(
        mesh,
        name,
        center_u,
        [
            (196, 0.21, 0.08),
            (192, 0.285, 0.12),
            (188, 0.27, 0.12),
            (179, 0.21, 0.105),
            (169, 0.13, 0.08),
        ],
        base_depth,
        source_key,
        black,
        sides=24,
        phase=0.2,
        scallop=0.045,
    )
    _open_hem(
        mesh,
        center_u,
        [(193, 0.285, 0.12), (196, 0.21, 0.08), (199, 0.17, 0.075)],
        [0.32, 0.36, 0.4],
        0.03,
        source_key,
        white,
        sides=24,
        scallop=0.08,
    )
    _apron_panel(mesh, source_key, white, center_u)

    _ellipsoid(mesh, name, (center_u, 168), 0.08, (0.13, 0.10, 0.13), source_key, black)
    _ellipsoid(
        mesh,
        name,
        (center_u, 145),
        0.02,
        (0.12, 0.08, 0.18),
        source_key,
        hair,
        sides=24,
        rings=12,
    )
    _ellipsoid(
        mesh, name, (center_u, 141), 0.11, (0.105, 0.035, 0.10), source_key, skin
    )
    _ellipsoid(mesh, name, (center_u, 134), 0.02, (0.16, 0.08, 0.16), source_key, hair)
    for sign in (-1, 1):
        u = center_u + sign * 11
        _ellipsoid(
            mesh,
            name,
            (u, 155),
            -0.03,
            (0.045, 0.05, 0.16),
            source_key,
            hair,
            sides=12,
            rings=8,
        )
        _arm_tube(
            mesh,
            [
                (center_u + sign * 10, 170, 0.06),
                (center_u + sign * 17, 175, 0.06),
                (center_u + sign * 21, 181, 0.075),
                (center_u + sign * 25, 185, 0.085),
            ],
            [(0.065, 0.05), (0.08, 0.055), (0.062, 0.05), (0.04, 0.035)],
            source_key,
            black,
        )
        _ellipsoid(
            mesh,
            name,
            (center_u + sign * 25, 185),
            0.085,
            (0.045, 0.04, 0.052),
            source_key,
            skin,
            sides=12,
            rings=8,
        )
        _ellipsoid(
            mesh,
            name,
            (center_u + sign * 4.5, 212),
            0.04,
            (0.031, 0.03, 0.095),
            source_key,
            stocking,
            sides=12,
            rings=6,
        )
        _ellipsoid(
            mesh,
            name,
            (center_u + sign * 4.5, 204),
            0.045,
            (0.036, 0.035, 0.11),
            source_key,
            skin,
            sides=12,
            rings=8,
        )
        _shoe(mesh, center_u + sign * 4.5, source_key, shoe)

    # White headband, throat ruffle and black bow are supported by the head and bodice.
    _ellipsoid(
        mesh,
        name,
        (center_u, 125),
        0.065,
        (0.12, 0.065, 0.07),
        source_key,
        white,
        sides=20,
        rings=10,
    )
    _ellipsoid(
        mesh,
        name,
        (center_u, 163),
        0.14,
        (0.10, 0.03, 0.045),
        source_key,
        white,
        sides=12,
        rings=6,
    )
    _ellipsoid(
        mesh,
        name,
        (center_u, 164),
        0.17,
        (0.035, 0.02, 0.026),
        source_key,
        black,
        sides=10,
        rings=6,
    )
    for sign in (-1, 1):
        _ellipsoid(
            mesh,
            name,
            (center_u + sign * 4, 173),
            0.19,
            (0.023, 0.016, 0.05),
            source_key,
            gold,
            sides=10,
            rings=6,
        )

    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} has {mesh.triangles()}")
    return (
        mesh,
        "Volumetric Lolita maid doll with flared layered dress, puff sleeves, twin-tail hair, headband, stockings and floor-supported shoes",
    )
