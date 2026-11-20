"""Finite three-cell raised planter with source-projected soil, rim and wood."""

from collections import deque
import math

from PIL import Image

from model_geometry import Mesh


NAMES = {
    "HavenFall-decorate-01_46": (0, "start"),
    "HavenFall-decorate-01_55": (1, "middle"),
    "HavenFall-decorate-01_54": (2, "end"),
}
CAMERA = (0.6123724357, 0.6123724357, 0.5)
CAMERA_Z = 78.383666
PREFIX = "hf_farmbox03_"
WIDTHS = {name: 0.75 for name in NAMES}
CENTERS = {name: 0.0 for name in NAMES}
HEIGHTS = {name: 0.485 for name in NAMES}
BASE_WIDTH = 0.82
BASE_HEIGHT = 0.485
ANCHOR_X = -0.016
ANCHOR_DIAGONAL = 0.05


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - CAMERA_Z * z


def _camera_uv(points):
    result = []
    for point in points:
        u, v = _project(point)
        u = max(0.0, min(127.0, u)) / 127.0
        v = max(0.0, min(255.0, v)) / 255.0
        result.append((u, v))
    return result


def _planar_uv(points):
    spans = [max(p[i] for p in points) - min(p[i] for p in points) for i in range(3)]
    axes = sorted(range(3), key=lambda axis: spans[axis], reverse=True)[:2]
    limits = [
        (min(p[axis] for p in points), max(p[axis] for p in points)) for axis in axes
    ]
    uv = []
    for point in points:
        uv.append(
            tuple(
                (point[axis] - low) / max(high - low, 1e-9)
                for axis, (low, high) in zip(axes, limits)
            )
        )
    return uv


def _normal(points):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _face(mesh, points, outward, source_key, hidden_key):
    points = list(points)
    normal = _normal(points)
    if sum(normal[i] * outward[i] for i in range(3)) < 0:
        points.reverse()
        normal = tuple(-value for value in normal)
    source_facing = sum(normal[i] * CAMERA[i] for i in range(3)) > 1e-7
    material = source_key if source_facing else hidden_key
    uv = _camera_uv(points) if source_facing else _planar_uv(points)
    if len(points) <= 3:
        mesh.face(points, material, uv)
        return
    triangulations = (
        ((0, 1, 2), (0, 2, 3)),
        ((0, 1, 3), (1, 2, 3)),
    )
    for triangulation in triangulations:
        candidates = []
        for ids in triangulation:
            triangle = [points[i] for i in ids]
            triangle_normal = _normal(triangle)
            candidates.append(
                (
                    triangle,
                    [uv[i] for i in ids],
                    sum(triangle_normal[k] * outward[k] for k in range(3)),
                )
            )
        if all(dot > 1e-12 for _, _, dot in candidates):
            for triangle, triangle_uv, _ in candidates:
                mesh.face(triangle, material, triangle_uv)
            return
    raise ValueError(f"nonconvex or misoriented face cannot be triangulated: {points}")


def _opaque_source(name, values, image, images):
    key = PREFIX + "source_" + name
    if key in images:
        return key
    canvas = Image.new("RGBA", (values[6], values[7]), (72, 52, 27, 255))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    pixels = canvas.load()
    queue = deque()
    for y in range(canvas.height):
        for x in range(canvas.width):
            if pixels[x, y][3] >= 128:
                queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        color = pixels[x, y]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= nx < canvas.width
                and 0 <= ny < canvas.height
                and pixels[nx, ny][3] < 128
            ):
                pixels[nx, ny] = (color[0], color[1], color[2], 255)
                queue.append((nx, ny))
    images[key] = canvas
    return key


def _sample_hidden(name, image, values, images, part, sample):
    key = PREFIX + f"hidden_{name}_{part}"
    if key in images:
        return key
    x0, y0, width, height = values[4], values[5], values[2], values[3]
    x, y = x0 + round(width * sample[0]), y0 + round(height * sample[1])
    rgba = image.convert("RGBA")
    pixels = [
        rgba.getpixel((cx, cy))[:3]
        for cy in range(max(0, y - 4), min(rgba.height, y + 5))
        for cx in range(max(0, x - 4), min(rgba.width, x + 5))
        if rgba.getpixel((cx, cy))[3] >= 128
    ]
    if not pixels:
        pixels = [(86, 60, 28)]
    color = tuple(
        sorted(pixel[channel] for pixel in pixels)[len(pixels) // 2]
        for channel in range(3)
    )
    images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return key


def _profile(y):
    return max(0.0, 1.0 - (2.0 * y) ** 2)


def _top_rim(y, cell, height, delta):
    global_y = cell + y
    smooth = _profile(y)
    return (
        height
        + delta * smooth
        - 0.018
        + 0.018 * math.sin(global_y * math.tau * 5.0 + 0.3)
        + 0.009 * math.sin(global_y * math.tau * 11.0)
    )


def _add_section(mesh, name, cell, end_kind, values, image, source_key, hidden):
    width_delta = WIDTHS[name] - BASE_WIDTH
    center_delta = CENTERS[name]
    height_delta = HEIGHTS[name] - 0.52
    base_width, wall, base_height, soil_z = BASE_WIDTH, 0.075, BASE_HEIGHT, 0.390
    y0, y1 = -0.5, 0.5
    hidden_wood, hidden_rim, hidden_soil = hidden["wood"], hidden["rim"], hidden["soil"]

    def section(y):
        factor = _profile(y)
        center = ANCHOR_X + ANCHOR_DIAGONAL + center_delta * factor
        outer = (base_width + width_delta * factor) * 0.5
        inner = outer - wall
        ztop = _top_rim(y, cell, base_height, height_delta)
        zinner = max(soil_z + 0.012, ztop - 0.035)
        return [
            (center - outer, y + ANCHOR_DIAGONAL, 0.0),
            (center + outer, y + ANCHOR_DIAGONAL, 0.0),
            (center + outer, y + ANCHOR_DIAGONAL, ztop),
            (center + inner, y + ANCHOR_DIAGONAL, zinner),
            (center + inner, y + ANCHOR_DIAGONAL, soil_z),
            (center - inner, y + ANCHOR_DIAGONAL, soil_z),
            (center - inner, y + ANCHOR_DIAGONAL, zinner),
            (center - outer, y + ANCHOR_DIAGONAL, ztop),
        ]

    steps = 24
    ys = [y0 + (y1 - y0) * i / steps for i in range(steps + 1)]
    edge_data = (
        ((0, 1), (0, 0, -1), hidden_wood),
        ((1, 2), (1, 0, 0), hidden_wood),
        ((2, 3), (0, 0, 1), hidden_rim),
        ((3, 4), (-1, 0, 0), hidden_wood),
        ((4, 5), (0, 0, 1), hidden_soil),
        ((5, 6), (1, 0, 0), hidden_wood),
        ((6, 7), (0, 0, 1), hidden_rim),
        ((7, 0), (-1, 0, 0), hidden_wood),
    )
    for ya, yb in zip(ys, ys[1:]):
        low, high = section(ya), section(yb)
        for (a, b), outward, hidden_key in edge_data:
            _face(
                mesh,
                [low[a], low[b], high[b], high[a]],
                outward,
                source_key,
                hidden_key,
            )

    # The three convex patches close only the two external ends; neighboring cells own the internal seams.
    if end_kind in ("start", "end"):
        y = y0 if end_kind == "start" else y1
        sign = -1 if end_kind == "start" else 1
        points = section(y)
        end_patches = (
            ([points[0], points[1], points[4], points[5]], hidden_soil),
            ([points[1], points[2], points[3], points[4]], hidden_wood),
            ([points[0], points[5], points[6], points[7]], hidden_wood),
        )
        for polygon, hidden_key in end_patches:
            _face(mesh, polygon, (0, sign, 0), source_key, hidden_key)

    # Tiny dark nail heads at observed lower panel corners, flattened into each visible outer wall.
    # They are explicit finite geometry rather than painted shadow dots.
    for y in (y0 + 0.035, y1 - 0.035):
        for sign in (-1, 1):
            factor = _profile(y)
            x = (
                ANCHOR_X
                + ANCHOR_DIAGONAL
                + sign * (BASE_WIDTH + width_delta * factor) * 0.5
            )
            z = 0.075
            radius = 0.009
            point = (x + sign * 0.0008, y + ANCHOR_DIAGONAL, z)
            axis = (sign, 0, 0)
            _disk(mesh, point, axis, radius, hidden["nail"])


def _disk(mesh, center, normal, radius, material):
    nx, ny, nz = normal
    reference = (0, 1, 0) if abs(ny) < 0.8 else (1, 0, 0)
    u = (
        ny * reference[2] - nz * reference[1],
        nz * reference[0] - nx * reference[2],
        nx * reference[1] - ny * reference[0],
    )
    length = math.sqrt(sum(value * value for value in u))
    u = tuple(value / length for value in u)
    v = (ny * u[2] - nz * u[1], nz * u[0] - nx * u[2], nx * u[1] - ny * u[0])
    sides = 8
    points = [
        tuple(
            center[k]
            + radius
            * (
                u[k] * math.cos(i * math.tau / sides)
                + v[k] * math.sin(i * math.tau / sides)
            )
            for k in range(3)
        )
        for i in range(sides)
    ]
    # A shallow closed octagonal nail head with its outer side wall.
    back = [tuple(p[k] - normal[k] * 0.003 for k in range(3)) for p in points]
    mesh.face(
        points,
        material,
        [
            (
                0.5 + 0.45 * math.cos(i * math.tau / sides),
                0.5 + 0.45 * math.sin(i * math.tau / sides),
            )
            for i in range(sides)
        ],
    )
    mesh.face(back[::-1], material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([back[i], back[j], points[j], points[i]], material)


def make(owner, name, props, values, image, images, source_art=None):
    if (
        owner != "HavenFall"
        or name not in NAMES
        or props.get("GroupName") != "ESHF_farming box03"
    ):
        return None
    cell, end_kind = NAMES[name]
    source_key = _opaque_source(name, values, image, images)
    hidden = {
        "wood": _sample_hidden(name, image, values, images, "wood", (0.82, 0.84)),
        "rim": _sample_hidden(name, image, values, images, "rim", (0.50, 0.12)),
        "soil": _sample_hidden(name, image, values, images, "soil", (0.52, 0.58)),
        "nail": _sample_hidden(name, image, values, images, "nail", (0.9, 0.94)),
    }
    mesh = Mesh()
    _add_section(mesh, name, cell, end_kind, values, image, source_key, hidden)
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded: {name} has {mesh.triangles()}")
    return (
        mesh,
        "One source-owned segment of a three-cell raised soil planter with closed outward wood walls, a real depressed soil opening, and uneven supported top edging",
    )
