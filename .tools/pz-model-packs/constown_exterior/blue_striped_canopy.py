"""Finite striped awning shells and paired wall braces from Constown source art."""

import math
import statistics
from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = ("pineville_tiles_03_11", "pineville_tiles_03_21")
FACING = {NAMES[0]: "S", NAMES[1]: "E"}
THICK = 0.04
DROP = 0.38
SCREEN_CORNERS = {
    NAMES[0]: ((60.0, 0.0), (127.0, 34.0), (78.0, 68.0), (12.0, 42.0)),
    NAMES[1]: ((0.0, 35.0), (68.0, 0.0), (127.0, 51.0), (60.0, 67.0)),
}


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _unit(a):
    length = math.sqrt(_dot(a, a))
    if length < 1e-12:
        raise ValueError("degenerate source canopy surface")
    return tuple(x / length for x in a)


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _uv(point):
    u, v = _project(point)
    return u / 128, v / 256


def _face(mesh, points, material, expected, uv=None):
    points = list(points)
    if uv is None:
        uv = (
            [(0.5, 0.5)] * len(points)
            if material.endswith("_metal")
            else [_uv(point) for point in points]
        )
    normal = _unit(
        _cross(
            tuple(points[1][k] - points[0][k] for k in range(3)),
            tuple(points[2][k] - points[0][k] for k in range(3)),
        )
    )
    if _dot(normal, expected) < 0:
        points.reverse()
        uv = list(reversed(uv))
        normal = tuple(-v for v in normal)
    mesh.face(points, material, uv, [normal] * len(points))


def _solid_color(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(int(v) for v in rgb) + (255,))
    return key


def _surface_texture(name, image, images):
    key = "constown_blue_striped_canopy_" + name.rsplit("_", 1)[-1] + "_surface"
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256), (25, 45, 55, 255))
    source = image.convert("RGBA")
    pixels = source.load()
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = pixels[x, y]
            if a >= 128:
                canvas.putpixel((x, y), (r, g, b, 255))
            elif a > 0:
                base = canvas.getpixel((x, y))
                inv = 255 - a
                canvas.putpixel(
                    (x, y),
                    (
                        int((r * a + base[0] * inv) / 255),
                        int((g * a + base[1] * inv) / 255),
                        int((b * a + base[2] * inv) / 255),
                        255,
                    ),
                )
    images[key] = canvas
    return key


def _metal_color(name, image):
    box = (96, 66, 128, 84) if FACING[name] == "S" else (0, 64, 50, 99)
    pixels = image.convert("RGBA").load()
    values = [
        pixels[x, y][:3]
        for y in range(max(0, box[1]), min(image.height, box[3]))
        for x in range(max(0, box[0]), min(image.width, box[2]))
        if pixels[x, y][3] > 96 and max(pixels[x, y][:3]) - min(pixels[x, y][:3]) < 60
    ]
    if not values:
        return (148, 141, 125)
    return tuple(round(statistics.median(p[i] for p in values)) for i in range(3))


def _corners(name):
    a, b, c, d = SCREEN_CORNERS[name]
    if FACING[name] == "S":
        x0, x1 = (a[0] - 96) / 64, (b[0] - 96) / 64
        yback = -0.5
        yfront_left = x0 - (d[0] - 64) / 64
        yfront_right = x1 - (c[0] - 64) / 64
        points = (
            (x0, yback, 0),
            (x1, yback, 0),
            (x1, yfront_right, 0),
            (x0, yfront_left, 0),
        )
    else:
        xback, xfront = -0.5, 0.5
        y0 = xback - (b[0] - 64) / 64
        y1 = xback - (a[0] - 64) / 64
        yfront_right = xfront - (c[0] - 64) / 64
        yfront_left = xfront - (d[0] - 64) / 64
        points = (
            (xback, y1, 0),
            (xback, y0, 0),
            (xfront, yfront_right, 0),
            (xfront, yfront_left, 0),
        )
    out = []
    for point, (u, v) in zip(points, (a, b, c, d)):
        x, y, _ = point
        z = (224 + 32 * (x + y) - v) / 78.383666
        out.append((x, y, z))
    return out


def _mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _simplify_profile(profile, tolerance=1.0):
    keep = {0, len(profile) - 1}
    stack = [(0, len(profile) - 1)]
    while stack:
        start, end = stack.pop()
        u0, v0 = profile[start]
        u1, v1 = profile[end]
        span = u1 - u0
        if span <= 0:
            continue
        error, split = tolerance, None
        for i in range(start + 1, end):
            u, v = profile[i]
            estimate = v0 + (v1 - v0) * (u - u0) / span
            if abs(v - estimate) > error:
                error, split = abs(v - estimate), i
        if split is not None:
            keep.add(split)
            stack.extend(((start, split), (split, end)))
    return [profile[i] for i in sorted(keep)]


def _roof_grid(corners):
    bl, br, fr, fl = corners
    grid = []
    for t in (0, 0.5, 1):
        row = []
        for s in (0, 0.5, 1):
            left = _mix(bl, fl, t)
            right = _mix(br, fr, t)
            p = _mix(left, right, s)
            sag = 0.006 * math.sin(math.pi * s) * math.sin(math.pi * t)
            row.append((p[0], p[1], p[2] - sag))
        grid.append(row)
    return grid


def _roof_shell(mesh, grid, top, underside, edge, facing):
    bottom = [[(p[0], p[1], p[2] - THICK) for p in row] for row in grid]
    for j in range(2):
        for i in range(2):
            _face(
                mesh,
                [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]],
                top,
                (0, 0, 1),
            )
            _face(
                mesh,
                [
                    bottom[j][i],
                    bottom[j + 1][i],
                    bottom[j + 1][i + 1],
                    bottom[j][i + 1],
                ],
                underside,
                (0, 0, -1),
            )
    if facing == "S":
        back, front, left, right = (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0)
    else:
        back, front, left, right = (-1, 0, 0), (1, 0, 0), (0, 1, 0), (0, -1, 0)
    for i in range(2):
        _face(
            mesh,
            [grid[0][i + 1], grid[0][i], bottom[0][i], bottom[0][i + 1]],
            edge,
            back,
        )
        _face(
            mesh,
            [grid[2][i], grid[2][i + 1], bottom[2][i + 1], bottom[2][i]],
            edge,
            front,
        )
    for j in range(2):
        _face(
            mesh,
            [grid[j + 1][0], grid[j][0], bottom[j][0], bottom[j + 1][0]],
            edge,
            left,
        )
        _face(
            mesh,
            [grid[j + 1][2], grid[j][2], bottom[j][2], bottom[j + 1][2]],
            edge,
            right,
        )


def _skirt_shell(mesh, corners, front, back, edge, facing, source):
    _, _, fr, fl = corners
    left_u, _ = _project(fl)
    right_u, _ = _project(fr)
    source_alpha = source.getchannel("A")
    alpha_columns = [
        x
        for x in range(source.width)
        if any(source_alpha.getpixel((x, y)) >= 32 for y in range(source.height))
    ]
    profile = []
    for u in range(round(left_u), round(right_u) + 1):
        source_x = max(0, min(source.width - 1, round(u)))
        samples = [
            y
            for y in range(source.height)
            if source_alpha.getpixel((source_x, y)) >= 32
        ]
        if not samples:
            source_x = min(alpha_columns, key=lambda x: abs(x - source_x))
            samples = [
                y
                for y in range(source.height)
                if source_alpha.getpixel((source_x, y)) >= 32
            ]
        if not samples:
            raise ValueError(
                "source canopy hem has no opaque support at U=" + str(round(u, 2))
            )
        profile.append((float(u), float(max(samples))))
    simplified_profile = _simplify_profile(profile)
    stations = [
        _mix(fl, fr, (u - left_u) / (right_u - left_u)) for u, _ in simplified_profile
    ]
    bottom_rows = [v for _, v in simplified_profile]
    depth = 0.012
    if facing == "S":
        fdir = (0, 1, 0)

        def extrude(p, offset):
            return (p[0], p[1] + offset, p[2])
    else:
        fdir = (1, 0, 0)

        def extrude(p, offset):
            return (p[0] + offset, p[1], p[2])

    top_front = [extrude((p[0], p[1], p[2] - THICK * 0.25), 0) for p in stations]
    top_back = [extrude((p[0], p[1], p[2] - THICK * 0.25), -depth) for p in stations]
    low_points = []
    for p, target_v in zip(stations, bottom_rows):
        z = (224 + 32 * (p[0] + p[1]) - target_v) / 78.383666
        low_points.append((p[0], p[1], z))
    low_front = [extrude(p, 0) for p in low_points]
    low_back = [extrude(p, -depth) for p in low_points]
    for i in range(len(stations) - 1):
        _face(
            mesh,
            [top_front[i], top_front[i + 1], low_front[i + 1], low_front[i]],
            front,
            fdir,
        )
        _face(
            mesh,
            [top_back[i + 1], top_back[i], low_back[i], low_back[i + 1]],
            back,
            tuple(-v for v in fdir),
        )
        if i == 0:
            _face(
                mesh,
                [top_back[i], top_front[i], low_front[i], low_back[i]],
                edge,
                (-1, 0, 0) if facing == "S" else (0, 1, 0),
            )
        if i == len(stations) - 2:
            _face(
                mesh,
                [top_front[i + 1], top_back[i + 1], low_back[i + 1], low_front[i + 1]],
                edge,
                (1, 0, 0) if facing == "S" else (0, -1, 0),
            )
        _face(
            mesh,
            [low_front[i], low_front[i + 1], low_back[i + 1], low_back[i]],
            edge,
            (0, 0, -1),
        )
        _face(
            mesh,
            [top_front[i], top_front[i + 1], top_back[i + 1], top_back[i]],
            edge,
            (0, 0, 1),
        )


def _tube(mesh, a, b, radius, material, sides=10):
    axis = _unit(tuple(b[i] - a[i] for i in range(3)))
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = _unit(_cross(axis, ref))
    v = _cross(axis, u)
    rings = []
    for center in (a, b):
        rings.append(
            [
                tuple(
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(2 * math.pi * j / sides)
                        + v[k] * math.sin(2 * math.pi * j / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    for j in range(sides):
        k = (j + 1) % sides
        radial = _unit(
            tuple(
                (rings[0][j][i] + rings[0][k][i] + rings[1][j][i] + rings[1][k][i]) / 4
                - (a[i] + b[i]) / 2
                for i in range(3)
            )
        )
        _face(
            mesh, [rings[0][j], rings[1][j], rings[1][k], rings[0][k]], material, radial
        )
    _face(mesh, list(reversed(rings[0])), material, tuple(-x for x in axis))
    _face(mesh, rings[1], material, axis)


def _box(mesh, low, high, material):
    x0, y0, z0 = low
    x1, y1, z1 = high
    a = (x0, y0, z0)
    b = (x1, y0, z0)
    c = (x1, y1, z0)
    d = (x0, y1, z0)
    e = (x0, y0, z1)
    f = (x1, y0, z1)
    g = (x1, y1, z1)
    h = (x0, y1, z1)
    for pts, normal in (
        ([a, d, c, b], (0, 0, -1)),
        ([e, f, g, h], (0, 0, 1)),
        ([a, b, f, e], (0, -1, 0)),
        ([d, h, g, c], (0, 1, 0)),
        ([a, e, h, d], (-1, 0, 0)),
        ([b, c, g, f], (1, 0, 0)),
    ):
        _face(mesh, pts, material, normal)


def _s_left_wing(mesh, name, material):
    x = _corners(name)[0][0]

    def point(u, v, dx=0):
        px = x + dx
        py = px - (u - 64) / 64
        pz = (224 + 32 * (px + py) - v) / 78.383666
        return px, py, pz

    front = [
        point(18, 35, 0.01),
        point(12, 42, 0.01),
        point(1, 51, 0.01),
        point(1, 66, 0.01),
        point(12, 77, 0.01),
    ]
    back = [
        point(18, 35, -0.01),
        point(12, 42, -0.01),
        point(1, 51, -0.01),
        point(1, 66, -0.01),
        point(12, 77, -0.01),
    ]
    center = tuple(sum(p[k] for p in front + back) / 10 for k in range(3))

    def face(points):
        target = tuple(
            sum(p[k] for p in points) / len(points) - center[k] for k in range(3)
        )
        _face(mesh, points, material, target)

    for indices in ((4, 0, 1), (1, 2, 3), (1, 3, 4)):
        face(tuple(front[i] for i in indices))
        face(tuple(back[i] for i in reversed(indices)))
    for i in range(len(front)):
        j = (i + 1) % len(front)
        face((back[i], back[j], front[j], front[i]))


def _wall_point(name, x_or_y, v):
    if FACING[name] == "S":
        x = x_or_y
        y = -0.5
    else:
        x = -0.5
        y = x_or_y
    z = (224 + 32 * (x + y) - v) / 78.383666
    return x, y, z


def _supports(mesh, name, corners, metal):
    bl, br, fr, fl = corners
    posts = []
    if FACING[name] == "S":
        # The source shows the bracket pair emerging under the east end of the front hem.
        for s, target_v in ((0.78, 69.0), (0.98, 72.0)):
            canopy = _mix(fl, fr, s)
            x = canopy[0]
            wall = _wall_point(name, x, target_v)
            start = (canopy[0], canopy[1] - 0.012, canopy[2] - THICK + 0.006)
            end = (wall[0], wall[1] + 0.010, wall[2])
            _tube(mesh, start, end, 0.0065, metal, 10)
            posts.append((x, target_v, start, end))
            _box(
                mesh,
                (x - 0.012, -0.5, wall[2] - 0.025),
                (x + 0.012, -0.482, wall[2] + 0.025),
                metal,
            )
    else:
        # The west-facing view carries the same paired supports around the opposite corner.
        for s, target_v in ((0.09, 69.0), (0.38, 69.0)):
            canopy = _mix(fl, fr, s)
            y = canopy[1]
            wall = _wall_point(name, y, target_v)
            start = (canopy[0] - 0.012, canopy[1], canopy[2] - THICK + 0.006)
            end = (wall[0] + 0.010, wall[1], wall[2])
            _tube(mesh, start, end, 0.0065, metal, 10)
            posts.append((y, target_v, start, end))
            _box(
                mesh,
                (-0.5, y - 0.012, wall[2] - 0.025),
                (-0.482, y + 0.012, wall[2] + 0.025),
                metal,
            )
    return posts


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = FACING[name]
    expected_attachment = "attachedN" if facing == "S" else "attachedW"
    if (
        props.get("Facing") != facing
        or props.get("MoveType") != "WallObject"
        or props.get("Material") != "Fabric"
        or expected_attachment not in props
    ):
        raise ValueError("source canopy facing/type/attachment changed: " + name)
    if tuple(values[-2:]) != (128, 256) or tuple(values[2:4]) != (
        128,
        251 if facing == "S" else 99,
    ):
        raise ValueError("source canopy canvas changed: " + name)
    prefix = "constown_blue_striped_canopy_" + name.rsplit("_", 1)[-1]
    top = _surface_texture(name, image, images)
    colors = [[], [], []]
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = image.getpixel((x, y))
            if a < 128:
                continue
            if b > r * 1.10 and b > g * 1.02:
                colors[0].append((r, g, b))
            elif min(r, g, b) > 118 and max(r, g, b) - min(r, g, b) < 40:
                colors[1].append((r, g, b))
            elif max(r, g, b) < 105 and b > r * 1.1:
                colors[2].append((r, g, b))

    def median(ps, fallback):
        if not ps:
            return fallback
        return tuple(round(statistics.median(p[i] for p in ps)) for i in range(3))

    blue = median(colors[0], (34, 58, 72))
    median(colors[1], (188, 186, 181))
    navy = median(colors[2], (23, 41, 50))
    underside = _solid_color(
        images, prefix + "_underside", tuple(int(v * 0.72) for v in navy)
    )
    edge = _solid_color(images, prefix + "_edge", tuple(int(v * 0.85) for v in blue))
    metal = _solid_color(images, prefix + "_metal", _metal_color(name, image))
    mesh = Mesh()
    corners = _corners(name)
    grid = _roof_grid(corners)
    _roof_shell(mesh, grid, top, underside, edge, facing)
    _skirt_shell(mesh, corners, top, underside, edge, facing, image)
    if facing == "S":
        _s_left_wing(mesh, name, top)
    _supports(mesh, name, corners, metal)
    description = (
        f"{facing}-facing blue-and-white six-band fabric awning, finite sloped roof and attached striped valance, "
        "paired closed metal braces and wall-contact plates; source sampled cloth and metal finishes"
    )
    return mesh, description
