"""Measured four-cell HavenFall teapot case with source-projected finishes."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "havenfall_storage01_72_"
NAMES = {f"HavenFall-Storage-01_{i}" for i in range(72, 80)}
K = 78.383666
EXPOSURE = 1.18
HEIGHT = 3.05
DEPTH0, DEPTH1 = 0.05, 0.55
SX0, SX1 = 0.05, 0.95
SHELVES = (1.20, 1.59, 1.98, 2.39)

# Pixel-center marks are measured on the restored S sources. Each small item is
# built as a finite solid and sampled from its own original facing on export.
ITEMS = {
    0: [
        (55, 53, 7, 22, "bottle", 2.39),
        (72, 54, 16, 24, "book", 2.39),
        (61, 99, 8, 6, "cup", 1.98),
        (84, 101, 10, 7, "bowl", 1.98),
        (59, 129, 8, 18, "vase", 1.59),
        (82, 132, 17, 13, "kettle", 1.59),
        (53, 174, 16, 26, "flowerpot", 1.20),
    ],
    1: [
        (53, 65, 10, 8, "bowl", 2.39),
        (77, 65, 8, 8, "cup", 2.39),
        (100, 70, 8, 7, "cup", 2.39),
        (105, 91, 8, 8, "cup", 1.98),
        (91, 115, 9, 8, "cup", 1.59),
        (69, 120, 10, 10, "bowl", 1.59),
        (57, 138, 11, 23, "vase", 1.20),
        (91, 158, 8, 8, "cup", 1.20),
    ],
    2: [
        (56, 63, 9, 7, "cup", 2.39),
        (82, 60, 8, 21, "vase", 2.39),
        (108, 77, 9, 18, "bottle", 2.39),
        (56, 98, 9, 7, "cup", 1.98),
        (94, 107, 12, 12, "plant", 1.98),
        (58, 128, 9, 8, "cup", 1.59),
        (83, 146, 10, 25, "vase", 1.20),
        (109, 179, 13, 15, "flowerpot", 1.20),
    ],
    3: [
        (65, 54, 18, 29, "book", 2.39),
        (91, 66, 9, 22, "bottle", 2.39),
        (61, 98, 17, 10, "teapot", 1.98),
        (72, 129, 15, 14, "kettle", 1.59),
        (103, 183, 18, 13, "bowl", 1.20),
    ],
}


def _box(mesh, bounds, mat):
    x0, x1, y0, y1, z0, z1 = bounds
    if x1 <= x0 or y1 <= y0 or z1 <= z0:
        raise ValueError("non-positive HavenFall furniture box")
    mesh.box(x0, x1, y0, y1, z0, z1, mat)


def _item(mesh, x, y, base, width, height, kind, mat):
    depth = min(0.16, max(0.065, width * 0.62))
    y0, y1 = y - depth / 2, y + depth / 2
    w = max(0.045, width)
    x0, x1 = x - w / 2, x + w / 2
    z0, z1 = base, base + max(0.055, height)
    if kind == "book":
        count = max(2, min(5, round(width / 0.06)))
        gap = min(0.004, width / (count * 10))
        spine = (width - gap * (count - 1)) / count
        for i in range(count):
            xa = x0 + i * (spine + gap)
            _box(mesh, (xa, xa + spine, y0, y1, z0, z1), mat)
        return
    if kind in {"cup", "bowl"}:
        mesh.frustum(
            x, (y0 + y1) / 2, z0, w * 0.39, w * 0.48, max(0.055, height * 0.65), mat, 8
        )
        mesh.torus(x, (y0 + y1) / 2, z0 + height * 0.65, w * 0.42, 0.008, mat, 8, 3)
        return
    if kind in {"vase", "bottle", "flowerpot", "plant"}:
        body_h = height * (0.66 if kind == "bottle" else 0.82)
        r0 = w * (0.34 if kind == "bottle" else 0.46)
        r1 = w * (0.22 if kind == "bottle" else 0.38)
        mesh.frustum(x, (y0 + y1) / 2, z0, r0, r1, body_h, mat, 8)
        if kind == "bottle":
            neck = max(0.02, w * 0.16)
            _box(
                mesh,
                (
                    x - neck / 2,
                    x + neck / 2,
                    y0 + depth * 0.39,
                    y0 + depth * 0.61,
                    z0 + body_h,
                    z1,
                ),
                mat,
            )
        elif kind == "flowerpot":
            for i in range(5):
                dx = (i - 2) * w * 0.11
                end = (
                    x + dx * 1.5,
                    (y0 + y1) / 2,
                    z0 + height * (0.91 - abs(i - 2) * 0.045),
                )
                mesh.segment(
                    (x + dx, (y0 + y1) / 2, z0 + body_h * 0.78), end, 0.004, mat, 5
                )
                mesh.ellipsoid(
                    end[0],
                    end[1],
                    end[2],
                    w * 0.11,
                    depth * 0.13,
                    height * 0.055,
                    mat,
                    6,
                    3,
                )
        elif kind == "plant":
            for dx, dz, rx in (
                (-0.14, 0.72, 0.18),
                (0, 0.86, 0.16),
                (0.15, 0.74, 0.17),
            ):
                mesh.ellipsoid(
                    x + dx * w,
                    (y0 + y1) / 2,
                    z0 + dz * height,
                    w * rx,
                    depth * 0.17,
                    height * 0.18,
                    mat,
                    6,
                    3,
                )
        return
    # Compact teapot or kettle: belly, neck/lid and one source-sized handle.
    body_h = height * 0.72
    mesh.ellipsoid(
        x,
        (y0 + y1) / 2,
        z0 + body_h * 0.5,
        w * 0.48,
        depth * 0.47,
        body_h * 0.5,
        mat,
        8,
        4,
    )
    _box(
        mesh,
        (
            x - w * 0.18,
            x + w * 0.18,
            y0 + depth * 0.28,
            y0 + depth * 0.72,
            z0 + body_h,
            z1,
        ),
        mat,
    )
    if kind == "teapot":
        _box(
            mesh,
            (
                x - w * 0.45,
                x - w * 0.25,
                y0 + depth * 0.4,
                y0 + depth * 0.6,
                z0 + body_h * 0.55,
                z0 + body_h * 0.78,
            ),
            mat,
        )


def _make_section(index, mat, facing):
    m = Mesh()
    contents = Mesh()
    # The narrow rear wall, end frame and tile-owned right upright form one
    # continuous four-cell carcass when the exported sections meet by grid.
    _box(m, (0.03, 0.97, 0.05, 0.095, 0.12, HEIGHT - 0.06), "panel")
    # The full-depth end boards belong only to the two outside ends. Interior
    # tile seams use narrow front stiles instead of four repeated side cheeks.
    if index == 0:
        _box(m, (0.00, 0.06, 0.04, 0.56, 0.00, HEIGHT), mat)
    else:
        _box(m, (0.00, 0.03, 0.49, 0.56, 0.00, HEIGHT), mat)
    if index == 3:
        _box(m, (0.94, 1.00, 0.04, 0.56, 0.00, HEIGHT), mat)
    else:
        _box(m, (0.97, 1.00, 0.49, 0.56, 0.00, HEIGHT), mat)
    # The backboard edges meet through a concealed seam upright; front stiles
    # remain narrow so they do not turn each tile edge into a deep side cheek.
    if index < 3:
        _box(m, (0.95, 1.05, 0.05, 0.12, 0.12, HEIGHT - 0.06), mat)
    _box(m, (0.03, 0.97, 0.04, 0.56, 0.00, 0.12), mat)
    _box(m, (0.03, 0.97, 0.04, 0.56, HEIGHT - 0.08, HEIGHT), mat)
    _box(m, (0.47, 0.53, 0.08, 0.56, 1.14, HEIGHT - 0.08), mat)
    for z in SHELVES:
        _box(m, (0.03, 0.97, 0.08, 0.56, z - 0.035, z + 0.015), mat)
        _box(m, (0.08, 0.96, 0.515, 0.56, z - 0.035, z + 0.025), mat)
    # The source alternates cupboard faces and open niches across the row.
    door_ranges = {
        0: ((0.53, 0.93),),
        1: ((0.08, 0.47),),
        2: ((0.53, 0.93),),
        3: ((0.08, 0.49), (0.51, 0.93)),
    }[index]
    for x in (0.047, 0.500, 0.952):
        _box(m, (x - 0.022, x + 0.022, 0.089, 0.553, 0.112, 0.71), mat)
    for xa, xb in door_ranges:
        for x in (xa + 0.020, xb - 0.020):
            _box(m, (x - 0.013, x + 0.013, 0.092, 0.550, 0.671, 1.127), mat)
        _box(m, (xa, xb, 0.545, 0.585, 0.67, 1.13), mat)
        # Recessed edge stiles and central round boss are represented as finite
        # hardware rather than extra pixels burned into a door texture.
        for x in (xa + 0.025, xb - 0.025):
            _box(m, (x - 0.012, x + 0.012, 0.582, 0.598, 0.70, 1.10), mat)
        cx = (xa + xb) / 2
        m.frustum(cx, 0.587, 0.866, 0.012, 0.012, 0.035, mat, 6)
        m.ellipsoid(cx, 0.595, 0.885, 0.036, 0.014, 0.055, mat, 10, 4)
        for x in (xa + 0.025, xb - 0.025):
            for z in (0.73, 1.06):
                m.ellipsoid(x, 0.601, z, 0.012, 0.010, 0.021, mat, 8, 3)
    for z0, z1 in ((0.16, 0.35), (0.38, 0.57)):
        _box(m, (0.08, 0.96, 0.548, 0.585, z0, z1), mat)
        for x in (0.19, 0.42, 0.67, 0.87):
            m.ellipsoid(x, 0.593, (z0 + z1) / 2, 0.014, 0.010, 0.018, mat, 8, 3)
    # Thin shelf-backed cubbies above the cupboard retain the genuine openings.
    # Item proxies sit on the source-measured shelf levels and remain finite.
    for u, v, wp, hp, kind, support in ITEMS[index]:
        width = wp / 64.0
        depth = min(0.16, max(0.065, width * 0.62))
        y = 0.34 + depth / 2
        projected_x = (u - 64.0) / 64.0
        if facing == "S":
            x = projected_x + 0.74 * y - 0.422 + 0.45
        else:
            x = projected_x - 0.74 * y + 0.922
        x = min(0.89, max(0.11, x))
        height = hp / (K * 0.84)
        _item(contents, x, y, support, width, height, kind, mat)
    return m, contents


def _full_source(name, values, image):
    key = PREFIX + name.rsplit("_", 1)[1]
    canvas = Image.new("RGBA", (values[6], values[7]), (67, 43, 29, 255))
    canvas.alpha_composite(image, (values[4], values[5]))
    canvas.putalpha(255)
    canvas = Image.eval(canvas, lambda channel: min(255, round(channel * EXPOSURE)))
    panel = canvas.copy()
    wood_key = key + "_wood"
    wood = _wood_swatch(image)
    return key, canvas, key + "_panel", panel, wood_key, wood


def _transform_facing(mesh, facing):
    if facing == "E":
        mesh = mesh.transformed(degrees=-90, dy=1.0)
    sx, sy = (1.0, 0.74) if facing == "S" else (0.74, 1.0)
    dx, dy = (-0.45, -0.422) if facing == "S" else (-0.397, -0.475)
    out = Mesh()
    for i, (points, material, uv) in enumerate(mesh.faces):
        adjusted = [(sx * x + dx, sy * y + dy, 0.84 * z) for x, y, z in points]
        out.face(adjusted, material, uv, mesh.face_normals.get(i))
    return out


def _wood_swatch(image):
    best = None
    best_score = -1.0
    for top in range(0, image.height - 7, 3):
        for left in range(0, image.width - 7, 3):
            crop = image.crop((left, top, left + 8, top + 8)).convert("RGBA")
            colors = [pixel[:3] for pixel in crop.getdata() if pixel[3] > 200]
            if len(colors) < 52:
                continue
            brown = sum(
                red > green * 1.04 and green > blue * 1.03
                for red, green, blue in colors
            )
            score = brown / len(colors) * len(colors) / 64
            if score > best_score:
                best, best_score = crop, score
    if best is None or best_score < 0.45:
        return Image.new("RGBA", (8, 8), (90, 64, 43, 255))
    best.putdata(
        [
            (
                min(255, round(red * EXPOSURE)),
                min(255, round(green * EXPOSURE)),
                min(255, round(blue * EXPOSURE)),
                alpha,
            )
            for red, green, blue, alpha in best.getdata()
        ]
    )
    return best


def _source_uv(mesh, source_key, panel_key, wood_key, source_alpha):
    for i, (points, material, _uv) in enumerate(mesh.faces):
        a = tuple(points[1][j] - points[0][j] for j in range(3))
        b = tuple(points[2][j] - points[0][j] for j in range(3))
        normal = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        length = math.sqrt(sum(c * c for c in normal))
        camera = (0.519615, 0.69282, 0.5)
        visible = sum(normal[j] / length * camera[j] for j in range(3)) > 0.05
        center_u = sum(64.0 + 64.0 * (x - y) for x, y, _ in points) / len(points)
        center_v = sum(224.0 + 32.0 * (x + y) - K * z for x, y, z in points) / len(
            points
        )
        alpha_x, alpha_y = round(center_u - 0.5), round(center_v - 0.5)
        painted = (
            0 <= alpha_x < source_alpha.width
            and 0 <= alpha_y < source_alpha.height
            and source_alpha.getpixel((alpha_x, alpha_y)) > 0
        )
        if material == "panel":
            material = panel_key if visible and painted else wood_key
        else:
            material = source_key if visible and painted else wood_key
        if material == wood_key:
            mesh.faces[i] = (points, material, [(0.5, 0.5)] * len(points))
            continue
        uv = []
        for x, y, z in points:
            u = 64.0 + 64.0 * (x - y)
            v = 224.0 + 32.0 * (x + y) - K * z
            uv.append(
                (
                    max(0.0, min(1.0, (u - 0.5) / 127.0)),
                    max(0.0, min(1.0, (v - 0.5) / 255.0)),
                )
            )
        mesh.faces[i] = (points, material, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    number = int(name.rsplit("_", 1)[1])
    index = number - 72 if number <= 75 else 79 - number
    key, texture, panel_key, panel_texture, wood_key, wood_texture = _full_source(
        name, values, image
    )
    images.setdefault(key, texture)
    if images[key].tobytes() != texture.tobytes():
        raise ValueError("source variant cache collision")
    images.setdefault(panel_key, panel_texture)
    images.setdefault(wood_key, wood_texture)
    facing = props.get("Facing")
    if facing not in {"S", "E"}:
        raise ValueError("Unexpected teapotcase facing")
    mesh, contents = _make_section(index, key, facing)
    mesh = _transform_facing(mesh, facing)
    contents = _transform_facing(contents, facing)
    mesh.add(contents)
    source_alpha = Image.new("L", (values[6], values[7]), 0)
    source_alpha.paste(image.getchannel("A"), (values[4], values[5]))
    _source_uv(mesh, key, panel_key, wood_key, source_alpha)
    return (
        mesh,
        f"HavenFall teapotcase cell {index}: open backed cubbies, cupboard/drawer section, supported source-specific contents; {props.get('Facing')} facing",
    )
