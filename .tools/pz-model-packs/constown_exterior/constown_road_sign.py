"""Finite two-panel freestanding Constown road sign from original source art."""

import math
import statistics

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = ("pineville_signs_04_24", "pineville_signs_04_25")
GRID = {"pineville_signs_04_24": (0, 1), "pineville_signs_04_25": (0, 0)}
POST_U = {"pineville_signs_04_24": (24, 34), "pineville_signs_04_25": (50, 60)}
PREFIX = "constown_constown_road_sign_"
FRONT_X = 0.164
BACK_X = 0.134
K = 78.383666
CORNER_RADIUS = 0.058
SEAM_CLEARANCE = 0.00025


def _restore(values, image):
    if tuple(image.size) == (128, 256):
        return image.convert("RGBA")
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return full


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _uv(point):
    u, v = _project(point)
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def _sample(pixels):
    channels = [[] for _ in range(3)]
    for r, g, b, alpha in pixels:
        if alpha >= 128:
            for values, value in zip(channels, (r, g, b)):
                values.append(value)
    if not channels[0]:
        raise ValueError("empty source finish sample")
    return tuple(round(statistics.median(values)) for values in channels)


def _face(mesh, points, material, expected, uv=None):
    points = list(points)
    normal = (0.0, 0.0, 0.0)
    for index in range(2, len(points)):
        a = tuple(points[1][i] - points[0][i] for i in range(3))
        b = tuple(points[index][i] - points[0][i] for i in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        if math.sqrt(sum(value * value for value in normal)) >= 1e-10:
            break
    length = math.sqrt(sum(value * value for value in normal))
    if length < 1e-10:
        raise ValueError("degenerate Constown road-sign face")
    normal = tuple(value / length for value in normal)
    if sum(normal[i] * expected[i] for i in range(3)) < 0:
        points.reverse()
        if uv is not None:
            uv = list(reversed(uv))
        normal = tuple(-value for value in normal)
    mesh.face(points, material, uv, [normal] * len(points))


def _triangulated_face(mesh, points, material, expected, uv=None, anchor=None):
    points = list(points)
    uv = list(uv) if uv is not None else None
    if anchor is None:
        anchor = max(range(len(points)), key=lambda index: points[index][2])
    points = points[anchor:] + points[:anchor]
    if uv is not None:
        uv = uv[anchor:] + uv[:anchor]
    for index in range(1, len(points) - 1):
        triangle = [points[0], points[index], points[index + 1]]
        triangle_uv = [uv[0], uv[index], uv[index + 1]] if uv is not None else None
        _face(mesh, triangle, material, expected, triangle_uv)


def _panel_outline(y0, y1, z0, z1, outer_y, radius, support_y):
    radius = min(radius, (y1 - y0) * 0.3, (z1 - z0) * 0.2)
    points = []
    if outer_y == "min":
        points.append((y0 + radius, z0))
        points.extend(
            (value, z0) for value in sorted(support_y) if y0 + radius < value < y1
        )
        points.append((y1, z0))
        points.append((y1, z1))
        points.append((y0 + radius, z1))
        for index in range(1, 5):
            angle = math.pi / 2 + index * math.pi / 8
            points.append(
                (
                    y0 + radius + radius * math.cos(angle),
                    z1 - radius + radius * math.sin(angle),
                )
            )
        points.append((y0, z0 + radius))
        for index in range(1, 4):
            angle = math.pi + index * math.pi / 8
            points.append(
                (
                    y0 + radius + radius * math.cos(angle),
                    z0 + radius + radius * math.sin(angle),
                )
            )
    else:
        points.append((y0, z0))
        points.extend(
            (value, z0) for value in sorted(support_y) if y0 < value < y1 - radius
        )
        points.append((y1 - radius, z0))
        for index in range(1, 5):
            angle = -math.pi / 2 + index * math.pi / 8
            points.append(
                (
                    y1 - radius + radius * math.cos(angle),
                    z0 + radius + radius * math.sin(angle),
                )
            )
        points.append((y1, z1 - radius))
        for index in range(1, 5):
            angle = index * math.pi / 8
            points.append(
                (
                    y1 - radius + radius * math.cos(angle),
                    z1 - radius + radius * math.sin(angle),
                )
            )
        points.append((y0, z1))
    return points


def _board(mesh, y0, y1, z0, z1, outer_y, support_y, art_key, edge_key, back_key):
    outline = _panel_outline(y0, y1, z0, z1, outer_y, CORNER_RADIUS, support_y)
    front = [(FRONT_X, y, z) for y, z in outline]
    back = [(BACK_X, y, z) for y, z in outline]
    center_y = (y0 + y1) / 2
    center_z = (z0 + z1) / 2
    _triangulated_face(mesh, front, art_key, (1, 0, 0), [_uv(point) for point in front])
    _triangulated_face(mesh, back, back_key, (-1, 0, 0))
    for index in range(len(outline)):
        nxt = (index + 1) % len(outline)
        a = outline[index]
        b = outline[nxt]
        if abs(a[1] - z0) < 1e-8 and abs(b[1] - z0) < 1e-8:
            midpoint = (a[0] + b[0]) / 2
            if support_y[0] < midpoint < support_y[1]:
                continue
        expected = (0, (a[0] + b[0]) / 2 - center_y, (a[1] + b[1]) / 2 - center_z)
        _face(
            mesh, [front[index], front[nxt], back[nxt], back[index]], edge_key, expected
        )


def _post(mesh, name, art_key, side_key, board_bottom):
    u0, u1 = POST_U[name]
    y0 = 1 + FRONT_X - u1 / 64
    y1 = 1 + FRONT_X - u0 / 64
    z0, z1 = 0.0, board_bottom
    x0, x1 = BACK_X, FRONT_X
    a = (x0, y0, z0)
    b = (x1, y0, z0)
    c = (x1, y1, z0)
    d = (x0, y1, z0)
    e = (x0, y0, z1)
    f = (x1, y0, z1)
    g = (x1, y1, z1)
    h = (x0, y1, z1)
    _face(mesh, [a, d, c, b], side_key, (0, 0, -1))
    _face(mesh, [a, b, f, e], side_key, (0, -1, 0))
    _face(mesh, [d, h, g, c], side_key, (0, 1, 0))
    _face(mesh, [a, e, h, d], side_key, (-1, 0, 0))
    _face(
        mesh, [b, c, g, f], art_key, (1, 0, 0), [_uv(point) for point in (b, c, g, f)]
    )


def _board_bounds(full, name):
    alpha = full.getchannel("A")
    board_band = alpha.crop((0, 0, 128, 154))
    bbox = board_band.getbbox()
    if bbox is None:
        raise ValueError("road sign board not found: " + name)
    u0, _v0, u1, _v1 = bbox
    post0, post1 = POST_U[name]
    top_samples, bottom_samples = [], []
    for u in range(u0 + 3, u1 - 2):
        if post0 - 2 <= u <= post1 + 2:
            continue
        occupied = [v for v in range(154) if alpha.getpixel((u, v)) >= 128]
        if len(occupied) < 30:
            continue
        y = 1 + FRONT_X - (u + 0.5) / 64
        top_samples.append((224 + 32 * (FRONT_X + y) - (min(occupied) + 0.5)) / K)
        bottom_samples.append((224 + 32 * (FRONT_X + y) - (max(occupied) + 0.5)) / K)
    if not top_samples or not bottom_samples:
        raise ValueError("road sign board edge samples are incomplete: " + name)
    return (
        1 + FRONT_X - u1 / 64,
        1 + FRONT_X - u0 / 64,
        statistics.median(bottom_samples),
        statistics.median(top_samples),
        bbox,
    )


def _materials(name, values, image, images, source_art):
    key = name.rsplit("_", 1)[1]
    art_key = PREFIX + key + "_source"
    full = _restore(values, image)
    previous = images.setdefault(art_key, full.copy())
    if previous.tobytes() != full.tobytes():
        raise ValueError("road sign source texture cache collision: " + name)

    edge_key = PREFIX + "edge"
    back_key = PREFIX + "back"
    post_key = PREFIX + "postside"
    if any(key not in images for key in (edge_key, back_key, post_key)):
        post_pixels = []
        board_edge_pixels = []
        for source_name in NAMES:
            source_values, source_image = source_art[source_name]
            source = _restore(source_values, source_image)
            post0, post1 = POST_U[source_name]
            for y in range(170, source.height - 1):
                for x in range(post0, post1):
                    pixel = source.getpixel((x, y))
                    if (
                        pixel[3] >= 128
                        and max(pixel[:3]) - min(pixel[:3]) < 65
                        and min(pixel[:3]) > 80
                    ):
                        post_pixels.append(pixel)

            alpha = source.getchannel("A")
            for y in range(1, 154):
                for x in range(1, source.width - 1):
                    if post0 - 2 <= x <= post1 + 2 or alpha.getpixel((x, y)) < 128:
                        continue
                    if any(
                        alpha.getpixel((nx, ny)) < 128
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    ):
                        pixel = source.getpixel((x, y))
                        if (
                            max(pixel[:3]) - min(pixel[:3]) < 42
                            and min(pixel[:3]) > 100
                        ):
                            board_edge_pixels.append(pixel)
        post_color = _sample(post_pixels)
        edge_color = _sample(board_edge_pixels)
        for material, color in (
            (edge_key, edge_color),
            (back_key, tuple(round(channel * 0.82) for channel in post_color)),
            (post_key, tuple(round(channel * 0.92) for channel in post_color)),
        ):
            texture = Image.new("RGBA", (8, 8), color + (255,))
            old = images.setdefault(material, texture)
            if old.tobytes() != texture.tobytes():
                raise ValueError("road sign material cache collision: " + material)
    return art_key, edge_key, back_key, post_key, full


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("both Constown road sign grid sections are required")
    expected_grid = GRID[name]
    actual_grid = tuple(map(int, props.get("SpriteGridPos", "-9,-9").split(",")))
    if props.get("Facing") != "E" or actual_grid != expected_grid:
        raise ValueError("unexpected Constown road sign placement: " + name)
    if props.get("CustomName") != "roadsign" or tuple(values[-2:]) != (128, 256):
        raise ValueError(
            "unexpected Constown road sign identity or source canvas: " + name
        )
    if not all(key in props for key in ("BlocksPlacement", "Material", "Material2")):
        raise ValueError("road sign collision/material properties missing: " + name)

    art_key, edge_key, back_key, post_key, full = _materials(
        name, values, image, images, source_art
    )
    y0, y1, board_bottom, board_top, source_bbox = _board_bounds(full, name)
    gx, gy = expected_grid
    outer = "max" if gy == 1 else "min"
    post_u0, post_u1 = POST_U[name]
    support_y = (1 + FRONT_X - post_u1 / 64, 1 + FRONT_X - post_u0 / 64)
    if gy == 0:
        y1 -= SEAM_CLEARANCE
    else:
        y0 += SEAM_CLEARANCE

    mesh = Mesh()
    _board(
        mesh,
        y0,
        y1,
        board_bottom,
        board_top,
        outer,
        support_y,
        art_key,
        edge_key,
        back_key,
    )
    _post(mesh, name, art_key, post_key, board_bottom)
    if mesh.triangles() > 5000:
        raise ValueError("Constown road sign section exceeds 5,000 triangles: " + name)
    return mesh, (
        "Freestanding E-facing Constown sign half with source-mapped rounded metal board, "
        "one original-textured galvanized support contacting the floor, "
        f"grid={expected_grid}, boardY={[y0, y1]}, boardZ={[board_bottom, board_top]}"
    )
