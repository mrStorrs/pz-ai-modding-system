"""Finite source-shaped Ro-Miku GLC counter and its illuminated display."""

import math
import numpy as np
from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_light01_46_"
SURFACE_Z = 17 * 2.4494896 / 96
PROJECTION_RADIUS = math.sqrt(64 * 64 + 32 * 32 + 78.383666 * 78.383666)


def material(images, name, rgb, source):
    key = PREFIX + name
    if key not in images:
        pixels = np.asarray(source).astype(np.int32)
        difference = np.sum((pixels[:, :, :3] - rgb) ** 2, axis=2)
        difference[pixels[:, :, 3] < 180] = 200000
        windows = np.lib.stride_tricks.sliding_window_view(difference, (6, 6))
        y, x = np.unravel_index(windows.mean(axis=(-1, -2)).argmin(), windows.shape[:2])
        sample = pixels[y:y + 6, x:x + 6, :3].copy()
        sample[difference[y:y + 6, x:x + 6] > 4000] = rgb
        finish = rgb + (sample - sample.mean(axis=(0, 1))) * 0.75
        images[key] = Image.fromarray(np.clip(finish, 0, 255).astype(np.uint8)).convert("RGBA")
    return key


def box_axes(mesh, center, axes, half_sizes, color):
    u, v, n = axes

    def point(a, b, c):
        return tuple(
            center[k]
            + u[k] * a * half_sizes[0]
            + v[k] * b * half_sizes[1]
            + n[k] * c * half_sizes[2]
            for k in range(3)
        )

    a, b, c, d = (
        point(-1, -1, -1),
        point(1, -1, -1),
        point(1, 1, -1),
        point(-1, 1, -1),
    )
    e, f, g, h = (point(-1, -1, 1), point(1, -1, 1), point(1, 1, 1), point(-1, 1, 1))
    for face in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        mesh.face(face, color)


def norm(v):
    length = math.sqrt(sum(q * q for q in v))
    return tuple(q / length for q in v)


def add3(a, b, scale=1.0):
    return tuple(a[i] + b[i] * scale for i in range(3))


def sub3(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def bar(mesh, a, b, width, depth, color):
    along = norm(sub3(b, a))
    across = (1.0, 0.0, 0.0)
    if abs(sum(along[i] * across[i] for i in range(3))) > 0.9:
        across = (0.0, 1.0, 0.0)
    across = norm(
        sub3(
            across,
            tuple(
                sum(along[i] * across[i] for i in range(3)) * along[j] for j in range(3)
            ),
        )
    )
    normal = norm(cross(across, along))
    center = tuple((a[i] + b[i]) * 0.5 for i in range(3))
    box_axes(
        mesh,
        center,
        (across, along, normal),
        (width * 0.5, math.dist(a, b) * 0.5 + width * 0.35, depth * 0.5),
        color,
    )


def display_frame(mesh, dark, warm, suffix):
    if suffix == "47":
        left_b = (-0.164, 0.008, SURFACE_Z + 0.013)
        right_b = (0.352, -0.055, SURFACE_Z + 0.013)
        left_t = (-0.334, -0.193, 1.112)
        right_t = (0.205, -0.232, 1.112)
    else:
        left_b = (-0.203, 0.328, SURFACE_Z + 0.013)
        right_b = (-0.156, -0.250, SURFACE_Z + 0.013)
        left_t = (-0.265, 0.265, 1.112)
        right_t = (-0.203, -0.328, 1.112)
    bar(mesh, left_b, left_t, 0.026, 0.034, dark)
    bar(mesh, right_b, right_t, 0.026, 0.034, dark)
    bar(mesh, left_b, right_b, 0.026, 0.034, dark)
    bar(mesh, left_t, right_t, 0.026, 0.034, dark)
    for foot in (left_b, right_b):
        mesh.box(
            foot[0] - 0.022,
            foot[0] + 0.022,
            foot[1] - 0.022,
            foot[1] + 0.022,
            SURFACE_Z,
            SURFACE_Z + 0.018,
            warm,
        )


def hoop(mesh, center, radius, tube, color, plane="xz", sides=17, rings=4):
    rows = []
    for i in range(sides):
        theta = math.tau * i / sides
        if plane == "xz":
            radial = (math.cos(theta), 0.0, math.sin(theta))
            normal = (0.0, 1.0, 0.0)
        else:
            radial = (0.0, -math.cos(theta), math.sin(theta))
            normal = (1.0, 0.0, 0.0)
        row = []
        for j in range(rings):
            phi = math.tau * j / rings
            point = tuple(
                center[k]
                + radius * radial[k]
                + tube * (math.cos(phi) * radial[k] + math.sin(phi) * normal[k])
                for k in range(3)
            )
            row.append(point)
        rows.append(row)
    for i in range(sides):
        ni = (i + 1) % sides
        for j in range(rings):
            nj = (j + 1) % rings
            mesh.face((rows[i][j], rows[i][nj], rows[ni][nj], rows[ni][j]), color)


def orb(mesh, center, radius, color):
    sides, rings = 12, 7
    rows = []
    for ri in range(1, rings):
        latitude = -math.pi / 2 + math.pi * ri / rings
        row = []
        for si in range(sides):
            longitude = math.tau * si / sides
            point = (
                center[0] + radius * math.cos(latitude) * math.cos(longitude),
                center[1] + radius * math.cos(latitude) * math.sin(longitude),
                center[2] + radius * math.sin(latitude),
            )
            row.append(point)
        rows.append(row)

    def uv(point):
        dx, dy, dz = (point[k] - center[k] for k in range(3))
        projected_u = 64 * (dx - dy)
        projected_v = 32 * (dx + dy) - 78.383666 * dz
        diameter = 2 * PROJECTION_RADIUS * radius
        return (0.5 + projected_u / diameter, 0.5 + projected_v / diameter)

    south, north = (
        (center[0], center[1], center[2] - radius),
        (center[0], center[1], center[2] + radius),
    )
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face(
            (south, rows[0][j], rows[0][i]),
            color,
            (uv(south), uv(rows[0][j]), uv(rows[0][i])),
        )
        mesh.face(
            (rows[-1][i], rows[-1][j], north),
            color,
            (uv(rows[-1][i]), uv(rows[-1][j]), uv(north)),
        )
    for low, high in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face(
                (low[i], low[j], high[j], high[i]),
                color,
                (uv(low[i]), uv(low[j]), uv(high[j]), uv(high[i])),
            )


def book_box(mesh, x, y, z, width, depth, height, cover, pages, spine=None):
    inset = min(0.008, depth / 5)
    mesh.box(
        x - width / 2 + inset,
        x + width / 2 - inset,
        y - depth / 2 + inset,
        y + depth / 2 - inset,
        z + inset,
        z + height - inset,
        pages,
    )
    for low, high in (
        (y - depth / 2, y - depth / 2 + inset),
        (y + depth / 2 - inset, y + depth / 2),
    ):
        mesh.box(x - width / 2, x + width / 2, low, high, z, z + height, cover)
    mesh.box(
        x - width / 2,
        x - width / 2 + inset,
        y - depth / 2,
        y + depth / 2,
        z,
        z + height,
        spine or cover,
    )


def flat_book(mesh, x, y, z, width, depth, thickness, cover, pages, spine):
    mesh.box(
        x - width / 2, x + width / 2, y - depth / 2, y + depth / 2, z, z + 0.006, cover
    )
    mesh.box(
        x - width / 2,
        x + width / 2,
        y - depth / 2,
        y + depth / 2,
        z + thickness - 0.006,
        z + thickness,
        cover,
    )
    mesh.box(
        x - width / 2 + 0.005,
        x + width / 2 - 0.005,
        y - depth / 2 + 0.005,
        y + depth / 2 - 0.005,
        z + 0.005,
        z + thickness - 0.005,
        pages,
    )
    mesh.box(
        x - width / 2,
        x - width / 2 + 0.006,
        y - depth / 2,
        y + depth / 2,
        z,
        z + thickness,
        spine,
    )


def placed_book(mesh, x, y, z, facing, builder, *args):
    local = Mesh()
    builder(local, 0.0, 0.0, 0.0, *args)
    local = local.transformed(270 if facing == "E" else 0, dx=x, dy=y, dz=z)
    mesh.add(local)


def marked_book(mesh, x, y, z, facing, cover, pages, mark):
    local = Mesh()
    width, depth, height = 0.16, 0.036, 0.255
    book_box(local, 0, 0, 0, width, depth, height, cover, pages, cover)
    front = (0.0, 1.0, 0.0)

    def stroke(a, b, width_px=0.014):
        direction = norm(sub3(b, a))
        normal = cross(direction, front)
        center = tuple((a[i] + b[i]) * 0.5 for i in range(3))
        box_axes(
            local,
            center,
            (direction, front, normal),
            (math.dist(a, b) * 0.5, 0.003, width_px * 0.5),
            mark,
        )

    cover_y = depth * 0.5 + 0.001
    stroke((-0.05, cover_y, 0.20), (0.05, cover_y, 0.20))
    stroke((0.05, cover_y, 0.20), (-0.05, cover_y, 0.06))
    stroke((-0.05, cover_y, 0.06), (0.05, cover_y, 0.06))
    local = local.transformed(270 if facing == "E" else 0, dx=x, dy=y, dz=z)
    mesh.add(local)


def extract_orb(full, center, radius, key, images):
    size = max(16, round(radius * 2))
    candidates = []
    for y in range(
        max(0, round(center[1] - radius - 2)),
        min(full.height, round(center[1] + radius + 3)),
    ):
        for x in range(
            max(0, round(center[0] - radius - 2)),
            min(full.width, round(center[0] + radius + 3)),
        ):
            r, g, b, a = full.getpixel((x, y))
            if (
                a
                and g > 65
                and b > 65
                and max(r, g, b) - min(r, g, b) > 18
                and r < max(g, b) * 0.9
            ):
                candidates.append((x, y))
    if not candidates:
        return material(images, key, (28, 139, 153), full)
    tex = Image.new("RGBA", (size, size))
    for ty in range(size):
        v = (ty + 0.5) / size
        sy = center[1] + (v - 0.5) * radius * 2
        for tx in range(size):
            u = (tx + 0.5) / size
            sx = center[0] + (u - 0.5) * radius * 2
            ix, iy = round(sx), round(sy)
            px = (
                full.getpixel((ix, iy))
                if 0 <= ix < full.width and 0 <= iy < full.height
                else (0, 0, 0, 0)
            )
            inside = (
                (sx - center[0]) ** 2 + (sy - center[1]) ** 2
            ) <= radius * radius * 1.05
            if not inside or not px[3] or px[0] > px[1] * 1.05:
                nearest = min(
                    candidates, key=lambda p: (p[0] - sx) ** 2 + (p[1] - sy) ** 2
                )
                px = full.getpixel(nearest)
            tex.putpixel(
                (tx, ty),
                tuple(min(255, round(channel * 1.08)) for channel in px[:3]) + (255,),
            )
    images[key] = tex
    return key


def restore_canvas(values, image):
    full = Image.new("RGBA", tuple(values[-2:]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return full


def stone_faces(mesh, bounds, source, material, images):
    mesh.box(*bounds, material)
    for index, origin, axis, texture_uv in (
        (-3, (44, 97), (-39, -20), [(0, 1), (0, 0), (1, 0), (1, 1)]),
        (-1, (86, 77), (-39, 20), [(0, 1), (1, 1), (1, 0), (0, 0)]),
    ):
        key = f"{material}_{index}"
        texture = Image.new("RGBA", (48, 24))
        for y in range(texture.height):
            for x in range(texture.width):
                u = (x + 0.5) / texture.width
                sx = round(origin[0] + axis[0] * u)
                sy = round(origin[1] + axis[1] * u + y * 0.91)
                r, g, b, alpha = source.getpixel((sx, sy))
                texture.putpixel(
                    (x, y), (r, g, b, 255) if alpha >= 200 else (91, 83, 75, 255)
                )
        images[key] = texture
        points, _, _ = mesh.faces[index]
        mesh.faces[index] = (points, key, texture_uv)
        opposite_points = mesh.faces[index - 1][0]
        # Keep the stone grain upright on the opposing vertical face.
        z_low = bounds[4]
        axis_index = 0 if abs(opposite_points[0][0] - opposite_points[2][0]) > 0.001 else 1
        low = min(p[axis_index] for p in opposite_points)
        opposite_uv = [(float(p[axis_index] > low), float(p[2] == z_low)) for p in opposite_points]
        mesh.faces[index - 1] = opposite_points, key, opposite_uv


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name not in {
        "robin_furniture_light01_46",
        "robin_furniture_light01_47",
    }:
        return None
    suffix = name.rsplit("_", 1)[1]
    full = restore_canvas(values, image)

    stone = material(images, suffix + "_counter_stone", (98, 92, 86), image)
    stone_dark = material(
        images, suffix + "_counter_shadow", (69, 67, 64), image
    )
    walnut = material(
        images, suffix + "_counter_wood", (157, 121, 77), image
    )
    edgewood = material(
        images, suffix + "_counter_edge", (190, 157, 115), image
    )
    topdark = material(images, suffix + "_counter_top", (35, 34, 34), image)
    frame = material(images, suffix + "_frame_charcoal", (58, 57, 55), image)
    red = material(images, suffix + "_orbit_red", (200, 55, 50), image)
    gold = material(images, suffix + "_orb_gold", (230, 175, 65), image)
    silver = material(images, suffix + "_hardware", (176, 189, 188), image)
    page = material(images, suffix + "_paper", (203, 199, 175), image)
    burgundy = material(
        images, suffix + "_book_burgundy", (122, 30, 53), image
    )
    navy = material(images, suffix + "_book_navy", (39, 64, 111), image)
    teal = material(images, suffix + "_book_teal", (41, 111, 104), image)
    teal_dark = material(
        images, suffix + "_book_teal_dark", (26, 78, 74), image
    )
    brown = material(images, suffix + "_book_brown", (135, 82, 56), image)
    orb_big = extract_orb(
        full,
        (66, 161) if suffix == "47" else (45, 159),
        12,
        PREFIX + suffix + "_orb_large",
        images,
    )
    orb_small = extract_orb(
        full,
        (55, 150) if suffix == "47" else (62, 146),
        9,
        PREFIX + suffix + "_orb_small",
        images,
    )

    m = Mesh()
    m.box(-0.35, 0.35, -0.35, 0.35, 0.0, 0.052, stone_dark)
    m.box(-0.392, 0.395, -0.396, 0.399, 0.031, 0.049, walnut)
    stone_faces(
        m,
        (-0.39, 0.393, -0.393, 0.397, 0.045, SURFACE_Z - 0.032),
        image.convert("RGBA"),
        stone,
        images,
    )
    m.box(-0.411, 0.417, -0.414, 0.416, SURFACE_Z - 0.040, SURFACE_Z - 0.004, walnut)
    m.box(-0.381, 0.388, -0.382, 0.386, SURFACE_Z - 0.007, SURFACE_Z + 0.002, topdark)
    for x0, x1 in ((-0.408, -0.378), (0.383, 0.414)):
        m.box(x0, x1, -0.409, 0.411, SURFACE_Z - 0.035, SURFACE_Z, edgewood)
    for y0, y1 in ((-0.414, -0.379), (0.379, 0.416)):
        m.box(-0.380, 0.387, y0, y1, SURFACE_Z - 0.033, SURFACE_Z - 0.002, edgewood)

    display_frame(m, frame, stone_dark, suffix)

    if suffix == "47":
        large, small, ring_plane = (-0.014, -0.045, 0.78), (-0.050, 0.091, 0.96), "xz"
        stack = (-0.012, 0.285)
        red_books = (0.124, 0.214)
        navy_book = (0.126, 0.141)
        brown_book = (0.147, 0.339)
    else:
        large, small, ring_plane = (-0.208, 0.088, 0.78), (-0.058, -0.026, 0.96), "yz"
        stack = (0.285, -0.014)
        red_books = (0.217, 0.216)
        navy_book = (0.143, 0.211)
        brown_book = (0.342, 0.213)
    side = 1 if suffix == "47" else 0
    sphere_front = (0.0, 0.018, 0.0) if side else (0.018, 0.0, 0.0)
    hoop(m, add3(large, sphere_front), 0.157, 0.012, red, plane=ring_plane)
    if side:
        m.segment(
            (large[0] - 0.11, large[1] + 0.02, large[2] + 0.09),
            (small[0] + 0.04, small[1] + 0.02, small[2] - 0.02),
            0.011,
            red,
            8,
        )
        m.segment(
            (small[0], small[1] + 0.015, small[2] + 0.057),
            (small[0] + 0.018, small[1] + 0.015, small[2] + 0.12),
            0.009,
            gold,
            8,
        )
        m.ellipsoid(
            small[0] + 0.02,
            small[1] + 0.015,
            small[2] + 0.114,
            0.03,
            0.026,
            0.033,
            gold,
            sides=8,
            rings=3,
        )
        m.ellipsoid(
            large[0] + 0.12,
            large[1] + 0.02,
            large[2] - 0.085,
            0.035,
            0.025,
            0.028,
            silver,
            sides=8,
            rings=3,
        )
    else:
        m.segment(
            (large[0] + 0.02, large[1] - 0.10, large[2] + 0.09),
            (small[0] + 0.02, small[1] + 0.04, small[2] - 0.02),
            0.011,
            red,
            8,
        )
        m.segment(
            (small[0] + 0.015, small[1], small[2] + 0.057),
            (small[0] + 0.015, small[1] - 0.018, small[2] + 0.12),
            0.009,
            gold,
            8,
        )
        m.ellipsoid(
            small[0] + 0.015,
            small[1] - 0.02,
            small[2] + 0.114,
            0.026,
            0.03,
            0.033,
            gold,
            sides=8,
            rings=3,
        )
        m.ellipsoid(
            large[0] + 0.02,
            large[1] - 0.12,
            large[2] - 0.085,
            0.025,
            0.035,
            0.028,
            silver,
            sides=8,
            rings=3,
        )
    orb(m, large, 0.133, orb_big)
    orb(m, small, 0.085, orb_small)

    z0 = SURFACE_Z
    facing = props.get("Facing", "S")
    placed_book(
        m,
        stack[0],
        stack[1],
        z0,
        facing,
        flat_book,
        0.30,
        0.16,
        0.034,
        teal_dark,
        page,
        teal,
    )
    placed_book(
        m,
        stack[0] + 0.005,
        stack[1] - 0.004,
        z0 + 0.034,
        facing,
        flat_book,
        0.28,
        0.15,
        0.034,
        teal,
        page,
        teal_dark,
    )
    placed_book(
        m,
        stack[0] + 0.012,
        stack[1] - 0.01,
        z0 + 0.068,
        facing,
        flat_book,
        0.25,
        0.14,
        0.032,
        teal_dark,
        page,
        teal,
    )
    placed_book(
        m,
        red_books[0],
        red_books[1],
        z0,
        facing,
        book_box,
        0.14,
        0.050,
        0.39,
        burgundy,
        page,
        burgundy,
    )
    placed_book(
        m,
        red_books[0] + (0 if side else 0.055),
        red_books[1] + (0.055 if side else 0),
        z0,
        facing,
        book_box,
        0.12,
        0.048,
        0.35,
        burgundy,
        page,
        burgundy,
    )
    placed_book(
        m,
        navy_book[0],
        navy_book[1],
        z0,
        facing,
        book_box,
        0.14,
        0.052,
        0.37,
        navy,
        page,
        burgundy,
    )
    placed_book(
        m,
        navy_book[0] - (0 if side else 0.014),
        navy_book[1] - (0.014 if side else 0),
        z0 + 0.370,
        facing,
        flat_book,
        0.18,
        0.12,
        0.034,
        navy,
        page,
        burgundy,
    )
    marked_book(m, brown_book[0], brown_book[1], z0, facing, brown, page, page)

    if side:
        m.segment(
            (-0.296, -0.148, 1.04),
            (large[0], large[1] - 0.046, large[2]),
            0.015,
            silver,
            6,
        )
        m.segment(
            (-0.250, -0.202, 1.103),
            (small[0], small[1] - 0.048, small[2]),
            0.014,
            gold,
            6,
        )
    else:
        m.segment(
            (-0.231, 0.237, 1.044),
            (large[0] - 0.044, large[1], large[2]),
            0.015,
            silver,
            6,
        )
        m.segment(
            (-0.245, 0.108, 1.111),
            (small[0] - 0.044, small[1], small[2]),
            0.014,
            gold,
            6,
        )
    return (
        m,
        f"Estate 39 source-shaped illuminated counter {suffix}; support surface {SURFACE_Z:.9f} from authored Surface=17",
    )
