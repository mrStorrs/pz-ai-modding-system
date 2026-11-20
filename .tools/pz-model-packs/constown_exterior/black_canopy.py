"""Source-fit finite canopy and wall support for Constown's Black group."""

import math
import statistics
from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = ("pineville_tiles_01_8", "pineville_tiles_01_9")
FACING = {NAMES[0]: "S", NAMES[1]: "E"}
DEPTH = 0.018
THICK = 0.050
SCREEN_QUADS = {
    NAMES[0]: ((62.0, 4.0), (127.0, 38.0), (80.0, 70.0), (15.0, 38.0)),
    NAMES[1]: ((0.0, 38.0), (62.0, 4.0), (111.0, 38.0), (46.0, 69.0)),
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
    n = math.sqrt(_dot(a, a))
    if n < 1e-12:
        raise ValueError("degenerate canopy face")
    return tuple(x / n for x in a)


def _face(mesh, points, expected, material, uv=None):
    points = list(points)
    n = _unit(
        _cross(
            tuple(points[1][k] - points[0][k] for k in range(3)),
            tuple(points[2][k] - points[0][k] for k in range(3)),
        )
    )
    if _dot(n, expected) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
    n = _unit(
        _cross(
            tuple(points[1][k] - points[0][k] for k in range(3)),
            tuple(points[2][k] - points[0][k] for k in range(3)),
        )
    )
    mesh.face(points, material, uv, [n] * len(points))


def _color(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _surface_palette(image):
    px = image.convert("RGBA").load()
    w, h = image.size
    dark = []
    bright = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 160:
                continue
            if max(r, g, b) < 105:
                dark.append((r, g, b))
            if min(r, g, b) > 100 and max(r, g, b) - min(r, g, b) < 70:
                bright.append((r, g, b))
    if not dark:
        raise ValueError("canopy cloth pixels missing")
    if not bright:
        bright = [(142, 132, 113)]
    median = lambda ps: tuple(
        round(statistics.median(p[i] for p in ps)) for i in range(3)
    )
    dark_sorted = sorted(dark, key=lambda p: sum(p) / 3)
    return (
        median(dark),
        median(bright),
        dark_sorted[round(0.8 * (len(dark_sorted) - 1))],
    )


def _texture(image, name, images):
    key = "constown_black_canopy_" + name.rsplit("_", 1)[-1] + "_cloth"
    if key in images:
        return key
    w, h = image.size
    ox, oy = (14, 4) if name == NAMES[0] else (0, 4)
    screen = SCREEN_QUADS[name]
    q = tuple(
        v
        for p in (screen[0], screen[3], screen[2], screen[1])
        for v in (p[0] - ox, p[1] - oy)
    )
    # Pixel resolution follows the measured object-space width/depth ratio.
    out_size = (256, 188 if name == NAMES[0] else 194)
    tex = image.convert("RGBA").transform(
        out_size, Image.Transform.QUAD, q, resample=Image.Resampling.NEAREST
    )
    px = tex.load()
    for y in range(tex.height):
        for x in range(tex.width):
            r, g, b, a = px[x, y]
            if a < 128:
                px[x, y] = (28, 28, 29, 255)
            else:
                px[x, y] = (r, g, b, 255)
    tex.putalpha(255)
    images[key] = tex
    return key


def _corners(name):
    a, b, c, d = SCREEN_QUADS[name]
    if FACING[name] == "S":
        x0 = (a[0] - 96) / 64
        x1 = (b[0] - 96) / 64
        y0 = y1 = -0.5

        def z(u, v, x, y, shift=0):
            return (224 + 32 * (x + y) - (v + shift)) / 78.383666

        bl = (x0, y0, z(*a, x0, y0, 0.5))
        br = (x1, y1, z(*b, x1, y1, 0.5))
        yf0 = x0 - (d[0] - 64) / 64
        yf1 = x1 - (c[0] - 64) / 64
        fl = (x0, yf0, z(*d, x0, yf0))
        fr = (x1, yf1, z(*c, x1, yf1))
        return [bl, br, fr, fl]
    # E-facing source has its back rail on the west wall, extending east.
    x0 = x1 = -0.5
    y0 = (32 - a[0]) / 64
    y1 = (32 - b[0]) / 64

    def z(u, v, x, y, shift=0):
        return (224 + 32 * (x + y) - (v + shift)) / 78.383666

    bl = (x0, y0, z(*a, x0, y0, 0.5))
    br = (x1, y1, z(*b, x1, y1, 0.5))
    xf1 = (c[0] - 64) / 64 + y1
    xf0 = (d[0] - 64) / 64 + y0
    fr = (xf1, y1, z(*c, xf1, y1))
    fl = (xf0, y0, z(*d, xf0, y0))
    return [bl, br, fr, fl]


def _mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def _grid(corners, sag=0.012):
    bl, br, fr, fl = corners
    grid = []
    for j, t in enumerate((0, 0.5, 1)):
        row = []
        for i, s in enumerate((0, 0.5, 1)):
            left = _mix(bl, fl, t)
            right = _mix(br, fr, t)
            p = _mix(left, right, s)
            p = (p[0], p[1], p[2] - sag * math.sin(math.pi * s) * math.sin(math.pi * t))
            row.append(p)
        grid.append(row)
    return grid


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
            mesh, [rings[0][j], rings[1][j], rings[1][k], rings[0][k]], radial, material
        )
    _face(mesh, list(reversed(rings[0])), tuple(-x for x in axis), material)
    _face(mesh, rings[1], axis, material)


def _box(mesh, lo, hi, material):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    a = (x0, y0, z0)
    b = (x1, y0, z0)
    c = (x1, y1, z0)
    d = (x0, y1, z0)
    e = (x0, y0, z1)
    f = (x1, y0, z1)
    g = (x1, y1, z1)
    h = (x0, y1, z1)
    for pts, n in [
        ([a, d, c, b], (0, 0, -1)),
        ([e, f, g, h], (0, 0, 1)),
        ([a, b, f, e], (0, -1, 0)),
        ([d, h, g, c], (0, 1, 0)),
        ([a, e, h, d], (-1, 0, 0)),
        ([b, c, g, f], (1, 0, 0)),
    ]:
        _face(mesh, pts, n, material)


def _canopy_shell(mesh, grid, cloth, underside, edge, facing):
    bottom = [
        [tuple(p[i] if i != 2 else p[i] - THICK for i in range(3)) for p in row]
        for row in grid
    ]
    for j in range(2):
        for i in range(2):
            t0 = j / 2
            t1 = (j + 1) / 2
            s0 = i / 2
            s1 = (i + 1) / 2
            uv = [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]
            _face(
                mesh,
                [grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]],
                (0, 0, 1),
                cloth,
                uv,
            )
            _face(
                mesh,
                [
                    bottom[j][i],
                    bottom[j + 1][i],
                    bottom[j + 1][i + 1],
                    bottom[j][i + 1],
                ],
                (0, 0, -1),
                underside,
                [(s0, t0), (s0, t1), (s1, t1), (s1, t0)],
            )
    if facing == "S":
        back_n = (0, -1, 0)
        front_n = (0, 1, 0)
        left_n = (-1, 0, 0)
        right_n = (1, 0, 0)
    else:
        back_n = (-1, 0, 0)
        front_n = (1, 0, 0)
        left_n = (0, 1, 0)
        right_n = (0, -1, 0)
    for i in range(2):
        _face(
            mesh,
            [grid[0][i + 1], grid[0][i], bottom[0][i], bottom[0][i + 1]],
            back_n,
            edge,
        )
        _face(
            mesh,
            [grid[2][i], grid[2][i + 1], bottom[2][i + 1], bottom[2][i]],
            front_n,
            edge,
        )
    for j in range(2):
        _face(
            mesh,
            [grid[j + 1][0], grid[j][0], bottom[j][0], bottom[j + 1][0]],
            left_n,
            edge,
        )
        _face(
            mesh,
            [grid[j + 1][2], grid[j][2], bottom[j][2], bottom[j + 1][2]],
            right_n,
            edge,
        )


def _wall_point(name, u, v):
    if FACING[name] == "S":
        x = (u - 96) / 64
        y = -0.5
        z = (224 + 32 * (x + y) - v) / 78.383666
    else:
        x = -0.5
        y = (32 - u) / 64
        z = (224 + 32 * (x + y) - v) / 78.383666
    return (x, y, z)


def _mount_points(name, corners):
    bl, br, fr, fl = corners
    if FACING[name] == "S":
        wall_u = 126.5
        canopy_edge = _mix(br, fr, 0.58)
        canopy_in = (0, 0.014, 0)
        post_in = (0, 0.006, 0)
        arm_in = (0, 0.010, 0)
        plate_in = (0, 0.007, 0)
        plate_center = _wall_point(name, wall_u, 73.0)
        post_top = _wall_point(name, wall_u, 70.0)
        post_bottom = _wall_point(name, wall_u, 76.7)
        arm_end = _wall_point(name, wall_u, 71.0)
    else:
        wall_u = 0.5
        canopy_edge = _mix(bl, fl, 0.58)
        canopy_in = (0.014, 0, 0)
        post_in = (0.006, 0, 0)
        arm_in = (0.010, 0, 0)
        plate_in = (0.007, 0, 0)
        plate_center = _wall_point(name, wall_u, 73.0)
        post_top = _wall_point(name, wall_u, 70.0)
        post_bottom = _wall_point(name, wall_u, 76.7)
        arm_end = _wall_point(name, wall_u, 71.0)
    arm_start = (
        canopy_edge[0] + canopy_in[0],
        canopy_edge[1] + canopy_in[1],
        canopy_edge[2] - THICK + 0.005,
    )
    arm_end = (arm_end[0] + arm_in[0], arm_end[1] + arm_in[1], arm_end[2])
    post_top = (post_top[0] + post_in[0], post_top[1] + post_in[1], post_top[2])
    post_bottom = (
        post_bottom[0] + post_in[0],
        post_bottom[1] + post_in[1],
        post_bottom[2],
    )
    plate_center = (
        plate_center[0] + plate_in[0],
        plate_center[1] + plate_in[1],
        plate_center[2],
    )
    return plate_center, post_top, post_bottom, arm_start, arm_end


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = FACING[name]
    if (
        props.get("Facing") != facing
        or props.get("MoveType") != "WallObject"
        or props.get("Material") != "Fabric"
    ):
        raise ValueError("source facing/type changed: " + name)
    if tuple(values[-2:]) != (128, 256):
        raise ValueError("unexpected source canvas: " + name)
    clothrgb, metalrgb, underrgb = _surface_palette(image)
    prefix = "constown_black_canopy_" + name.rsplit("_", 1)[-1]
    if image.size != ((114, 92) if name == NAMES[0] else (112, 92)):
        raise ValueError("packed canopy art changed: " + name)
    cloth = _texture(image, name, images)
    underside = _color(
        images, prefix + "_under", tuple(max(0, int(c * 0.74)) for c in underrgb)
    )
    edge = _color(
        images, prefix + "_edge", tuple(max(0, int(c * 0.78)) for c in clothrgb)
    )
    metal = _color(images, prefix + "_metal", metalrgb)
    mesh = Mesh()
    corners = _corners(name)
    grid = _grid(corners)
    _canopy_shell(mesh, grid, cloth, underside, edge, facing)
    platecenter, posttop, postlow, armstart, armend = _mount_points(name, corners)
    if facing == "S":
        cx = platecenter[0]
        _box(
            mesh,
            (cx - 0.018, -0.5, postlow[2] - 0.010),
            (cx + 0.018, -0.486, postlow[2] + 0.075),
            metal,
        )
    else:
        cy = platecenter[1]
        _box(
            mesh,
            (-0.5, cy - 0.018, postlow[2] - 0.010),
            (-0.486, cy + 0.018, postlow[2] + 0.075),
            metal,
        )
    _tube(mesh, postlow, posttop, 0.008, metal, 10)
    _tube(mesh, armstart, armend, 0.008, metal, 10)
    shape = f"{facing}-facing black fabric canopy with a source-fitted sloped roof, finite cloth edges, wall plate and single connected diagonal support arm"
    return mesh, shape
