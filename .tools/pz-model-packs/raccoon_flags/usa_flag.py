"""Build the two source-facing, ground-reaching USA flag props."""

import hashlib
import math
import colorsys
from statistics import median

from PIL import Image

from model_geometry import Mesh


OWNER = "RaccoonCityB42"
NAMES = ("shisan_rpd_44", "shisan_rpd_45")
PREFIX = "usa_flag_"
HASHES = {
    "shisan_rpd_44": "411e7da3624c4ef6ef971eeea401c32ac5acdebf93d8004a5c0d6e6228359f8d",
    "shisan_rpd_45": "8a59055d30051609f58651a139b9b69519678031b83cacf66c849e3ca4d92a88",
}
EXPECTED = {
    "shisan_rpd_44": ("S", (455, 218, 46, 98, 51, 134, 128, 256)),
    "shisan_rpd_45": ("E", (715, 887, 48, 98, 34, 132, 128, 256)),
}
EXPECTED_PROPERTIES = {
    "shisan_rpd_44": {
        "CustomName": "USA Flag",
        "Facing": "S",
        "IsMoveAble": "",
        "PickUpWeight": "10",
    },
    "shisan_rpd_45": {
        "CustomName": "USA Flag",
        "Facing": "E",
        "IsMoveAble": "",
        "PickUpWeight": "10",
    },
}
CAMERA_RAY = (0.612372, 0.612372, 0.5)


def _hsv(pixel):
    r, g, b = pixel[:3]
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return h * 360, s, v


def _staff_mask(image):
    rgba = image.convert("RGBA")
    seeds = []
    for y in range(rgba.height):
        if y > 73:
            continue
        for x in range(rgba.width):
            pixel = rgba.getpixel((x, y))
            if pixel[3] < 32:
                continue
            hue, saturation, value = _hsv(pixel)
            if 10 < hue < 55 and saturation > 0.23 and value < 0.84:
                seeds.append((x, y))
    if len(seeds) < 100:
        raise ValueError("Unable to isolate the source staff pixels")
    top = min(y for x, y in seeds)
    bottom = max(y for x, y in seeds)
    count = len(seeds)
    mean_y = sum(y for x, y in seeds) / count
    mean_x = sum(x for x, y in seeds) / count
    slope = sum((y - mean_y) * (x - mean_x) for x, y in seeds) / sum(
        (y - mean_y) ** 2 for x, y in seeds
    )
    intercept = mean_x - slope * mean_y
    mask = set()
    for y in range(max(0, top - 2), min(rgba.height - 1, bottom + 2) + 1):
        center = intercept + slope * y
        radius = 3.25 if y < top + 8 else 3.0
        for x in range(rgba.width):
            pixel = rgba.getpixel((x, y))
            if pixel[3] == 0 or abs(x - center) > radius:
                continue
            hue, saturation, value = _hsv(pixel)
            if 13 < hue < 58 and saturation > 0.16 and value < 0.9:
                mask.add((x, y))
    return mask, (top, bottom, intercept, slope)


def _world_point(px, py, z):
    difference = (px - 64) / 64
    total = (py - 224 + 78.383666 * z) / 32
    return ((total + difference) / 2, (total - difference) / 2, z)


def _source_canvas_point(values, x, y, z):
    return _world_point(values[4] + x, values[5] + y, z)


def _seal_diagonal_cells(active, width, height, step, intercept, slope):
    while True:
        fill = set()
        for cy in range(height - 1):
            for cx in range(width - 1):
                quad = ((cx, cy), (cx + 1, cy), (cx, cy + 1), (cx + 1, cy + 1))
                occupied = [point in active for point in quad]
                if occupied == [True, False, False, True]:
                    missing = (quad[1], quad[2])
                elif occupied == [False, True, True, False]:
                    missing = (quad[0], quad[3])
                else:
                    continue
                fill.add(
                    min(
                        missing,
                        key=lambda point: abs(
                            point[0] * step
                            + step / 2
                            - (intercept + slope * (point[1] * step + step / 2))
                        ),
                    )
                )
        if not fill:
            return active
        active.update(fill)


def _connect_cloth_cells(active):
    components = []
    seen = set()
    for start in active:
        if start in seen:
            continue
        component = {start}
        stack = [start]
        seen.add(start)
        while stack:
            x, y = stack.pop()
            for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if neighbor in active and neighbor not in seen:
                    seen.add(neighbor)
                    component.add(neighbor)
                    stack.append(neighbor)
        components.append(component)
    if len(components) < 2:
        return active
    components.sort(key=lambda component: (-len(component), min(component)))
    connected = set(components[0])
    for component in components[1:]:
        _, start, end = min(
            (abs(a[0] - b[0]) + abs(a[1] - b[1]), a, b)
            for a in component
            for b in connected
        )
        x, y = start
        while x != end[0]:
            x += 1 if end[0] > x else -1
            connected.add((x, y))
        while y != end[1]:
            y += 1 if end[1] > y else -1
            connected.add((x, y))
        connected.update(component)
    return connected


def _z_profile(y, y0, y1, z0, z1):
    t = max(0.0, min(1.0, (y - y0) / (y1 - y0)))
    return z0 + (z1 - z0) * t


def _add_cloth(mesh, image, values, staff_mask, staff_line, front_key, back_key):
    rgba = image.convert("RGBA")
    step = 2
    active = set()
    for y0 in range(0, rgba.height, step):
        for x0 in range(0, rgba.width, step):
            if any(
                rgba.getpixel((x, y))[3] > 0 and (x, y) not in staff_mask
                for y in range(y0, min(y0 + step, rgba.height))
                for x in range(x0, min(x0 + step, rgba.width))
            ):
                active.add((x0 // step, y0 // step))
    staff_top_y, staff_bottom_y, intercept, slope = staff_line
    staff_top_y = max(2, staff_top_y)
    staff_bottom_y = min(rgba.height - 2, staff_bottom_y)
    max_join_distance = max(5.0, rgba.width * 0.48)
    grid_width, grid_height = (
        (rgba.width + step - 1) // step,
        (rgba.height + step - 1) // step,
    )
    active = _seal_diagonal_cells(
        active, grid_width, grid_height, step, intercept, slope
    )
    active = _connect_cloth_cells(active)
    active = _seal_diagonal_cells(
        active, grid_width, grid_height, step, intercept, slope
    )
    if not active:
        raise ValueError("No source cloth pixels remain after staff separation")
    y_min = min(y * step for x, y in active)
    y_max = min(rgba.height, (max(y for x, y in active) + 1) * step)
    camera = CAMERA_RAY

    def fold(x, y):
        center = intercept + slope * y
        free = min(1.0, abs(x - center) / max(1.0, rgba.width * 0.48))
        t = max(0.0, min(1.0, (y - y_min) / max(1, y_max - y_min)))
        edge_falloff = math.sin(math.pi * t)
        return (
            free
            * edge_falloff
            * (0.018 * math.sin(x * 0.44 + y * 0.13) + 0.009 * math.sin(y * 0.31))
        )

    def point(x, y, side):
        staff_distance = abs(x - (intercept + slope * y))
        blend = max(0.0, min(1.0, (staff_distance - 4.0) / (max_join_distance - 4.0)))
        staff_z = _z_profile(y, staff_top_y, staff_bottom_y, 1.18, 0.015)
        free_z = _z_profile(y, y_min, y_max, 1.20, 0.012)
        z = staff_z + (free_z - staff_z) * blend
        base = _source_canvas_point(values, x, y, z)
        depth = fold(x, y) + side * 0.007
        return tuple(base[i] + camera[i] * depth for i in range(3))

    def uv(x, y):
        return x / rgba.width, y / rgba.height

    for cx, cy in sorted(active, key=lambda q: (q[1], q[0])):
        x0, x1 = cx * step, min(rgba.width, (cx + 1) * step)
        y0, y1 = cy * step, min(rgba.height, (cy + 1) * step)
        front = [point(x0, y0, 1), point(x1, y0, 1), point(x1, y1, 1), point(x0, y1, 1)]
        back = [
            point(x0, y0, -1),
            point(x1, y0, -1),
            point(x1, y1, -1),
            point(x0, y1, -1),
        ]
        face_uv = [uv(x0, y0), uv(x1, y0), uv(x1, y1), uv(x0, y1)]
        mesh.face(front, front_key, face_uv)
        mesh.face(back[::-1], back_key, face_uv[::-1])
        sides = (
            ((cx, cy - 1), 0, 1),
            ((cx + 1, cy), 1, 2),
            ((cx, cy + 1), 2, 3),
            ((cx - 1, cy), 3, 0),
        )
        for neighbor, a, b in sides:
            if neighbor in active:
                continue
            mesh.face(
                [front[a], back[a], back[b], front[b]],
                front_key,
                [face_uv[a], face_uv[a], face_uv[b], face_uv[b]],
            )


def reverse_cloth(front):
    source = front.load()
    rows = {
        y: [x for x in range(front.width) if source[x, y][3] >= 96]
        for y in range(front.height)
    }
    populated = [y for y, xs in rows.items() if xs]
    if not populated:
        raise ValueError("USA flag has no opaque cloth samples")
    back = Image.new("RGBA", front.size)
    target = back.load()
    for y in range(front.height):
        sample_y = y if rows[y] else min(populated, key=lambda row: abs(row - y))
        samples = rows[sample_y]
        for x in range(front.width):
            reflected = samples[0] + samples[-1] - x
            sampled_x = min(samples, key=lambda column: abs(column - reflected))
            target[x, y] = (*source[sampled_x, sample_y][:3], 255)
    return back


def _make_textures(name, image, staff_mask, source_art, images):
    front_key = PREFIX + name + "_front"
    back_key = PREFIX + name + "_back"
    wood_key = PREFIX + "staff_wood"
    if front_key not in images:
        front = image.convert("RGBA").copy()
        for x, y in staff_mask:
            r, g, b, a = front.getpixel((x, y))
            if a:
                front.putpixel((x, y), (r, g, b, 0))
        images[front_key] = front
        images[back_key] = reverse_cloth(front)
    if wood_key not in images:
        samples = []
        for source_name in NAMES:
            source = source_art[source_name][1].convert("RGBA")
            mask, _ = _staff_mask(source)
            samples.extend(
                source.getpixel(p)[:3] for p in mask if source.getpixel(p)[3] >= 160
            )
        color = tuple(
            max(0, min(255, int(median(channel)) + lift))
            for channel, lift in zip(zip(*samples), (10, 8, 4))
        )
        wood = Image.new("RGBA", (16, 16))
        for y in range(16):
            for x in range(16):
                shade = ((x - 7.5) / 7.5) * 10 + ((y - 7.5) / 7.5) * 4
                wood.putpixel(
                    (x, y),
                    tuple(max(0, min(255, int(c + shade))) for c in color) + (255,),
                )
        images[wood_key] = wood
    return front_key, back_key, wood_key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not set(NAMES) <= source_art.keys():
        raise ValueError("Both original facing sources are required")
    expected_values = EXPECTED[name][1]
    if props != EXPECTED_PROPERTIES[name]:
        raise ValueError("Original properties changed for " + name)
    if tuple(values) != expected_values:
        raise ValueError("Original packed values changed for " + name)
    for source_name in NAMES:
        if not HASHES[source_name]:
            raise ValueError("Original image hash has not been recorded")
        if (
            hashlib.sha256(
                source_art[source_name][1].convert("RGBA").tobytes()
            ).hexdigest()
            != HASHES[source_name]
        ):
            raise ValueError("Original source image drift: " + source_name)

    staff_mask, line = _staff_mask(image)
    top, bottom, intercept, slope = line
    front_key, back_key, wood_key = _make_textures(
        name, image, staff_mask, source_art, images
    )
    mesh = Mesh()

    def center_at(y):
        return intercept + slope * y

    staff_top_y = max(2, top)
    staff_bottom_y = min(image.height - 2, bottom)
    staff_low_base = _source_canvas_point(
        values, center_at(staff_bottom_y), staff_bottom_y, 0.0
    )
    staff_low = tuple(staff_low_base[i] + CAMERA_RAY[i] * 0.0215 for i in range(3))
    staff_neck_y = min(staff_bottom_y - 2, staff_top_y + 3)
    staff_neck = _source_canvas_point(
        values,
        center_at(staff_neck_y),
        staff_neck_y,
        _z_profile(staff_neck_y, staff_top_y, staff_bottom_y, 1.18, 0.015),
    )
    mesh.segment(staff_neck, staff_low, 0.025, wood_key, sides=8)
    finial_y = min(staff_bottom_y - 2, staff_top_y + 2)
    finial_center = _source_canvas_point(
        values,
        center_at(finial_y),
        finial_y,
        _z_profile(finial_y, staff_top_y, staff_bottom_y, 1.18, 0.015),
    )
    mesh.ellipsoid(*finial_center, 0.035, 0.038, 0.043, wood_key, sides=10, rings=5)
    _add_cloth(mesh, image, values, staff_mask, line, front_key, back_key)

    minimum_z = min(point[2] for points, _, _ in mesh.faces for point in points)
    mesh = mesh.transformed(dz=-minimum_z)
    staff_low = (*staff_low[:2], staff_low[2] - minimum_z)
    axis = 1 if props["Facing"] == "S" else 0
    depth = -0.415 - staff_low[axis]
    mesh = mesh.transformed(dx=depth, dy=depth, dz=depth * 64 / 78.383666)
    x, y, z = staff_low
    x += depth
    y += depth
    z += depth * 64 / 78.383666
    if axis == 1:
        mesh.box(x - 0.038, x + 0.038, -0.5, y + 0.016, z - 0.041, z + 0.040, wood_key)
    else:
        mesh.box(-0.5, x + 0.016, y - 0.038, y + 0.038, z - 0.041, z + 0.040, wood_key)

    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} has {mesh.triangles()}")
    return (
        mesh,
        "USA flag with patterned folded cloth, diagonal wood staff with a wall bracket and rounded finial",
    )
