"""Build the back-room cabinet, its potted plant, and source-mapped finishes."""

import math
from collections import deque

from PIL import Image
from model_geometry import Mesh


SPRITE = "shisan_rpd7_76"
PREFIX = "back_room_cabinet1_"
CAMERA = (0.519615, 0.69282, 0.5)


def _opaque_source(image):
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    pixels = rgba.load()
    for y in range(rgba.height):
        for x in range(rgba.width):
            r, g, b, _ = pixels[x, y]
            pixels[x, y] = (r, g, b, 255)
    valid = bytearray(
        1 if alpha.getpixel((x, y)) >= 96 else 0
        for y in range(rgba.height)
        for x in range(rgba.width)
    )
    owner = list(range(rgba.width * rgba.height))
    queue = deque(i for i, flag in enumerate(valid) if flag)
    while queue:
        index = queue.popleft()
        x, y = index % rgba.width, index // rgba.width
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < rgba.width and 0 <= ny < rgba.height:
                other = ny * rgba.width + nx
                if not valid[other]:
                    valid[other] = 1
                    owner[other] = owner[index]
                    queue.append(other)
    for index, value in enumerate(alpha.getdata()):
        if value < 96:
            source = owner[index]
            pixels[index % rgba.width, index // rgba.width] = pixels[
                source % rgba.width, source // rgba.width
            ]
    return rgba


def _median(image, bounds, mask=None):
    x0, y0, x1, y1 = bounds
    samples = []
    alpha = image.getchannel("A")
    for y in range(max(0, y0), min(image.height, y1)):
        for x in range(max(0, x0), min(image.width, x1)):
            if alpha.getpixel((x, y)) < 180:
                continue
            if mask is not None and not mask(x, y):
                continue
            samples.append(image.getpixel((x, y))[:3])
    if not samples:
        return (78, 49, 29)
    middle = len(samples) // 2
    return tuple(sorted(channel)[middle] for channel in zip(*samples))


def _material_image(source, rear_rgb):
    width, height = source.size
    page = Image.new("RGBA", (width * 3, height), (*rear_rgb, 255))
    page.paste(_opaque_source(source), (0, 0))
    return page


def _project(point, values):
    x, y, z = point
    return (
        64 + 64 * (x - y) - values[4],
        224 + 32 * (x + y) - 78.383666 * z - values[5],
    )


def _source_uv(point, values, image):
    px, py = _project(point, values)
    return (
        max(0.0, min(1.0, px / max(1, image.width - 1))) / 3,
        max(0.0, min(1.0, py / max(1, image.height - 1))),
    )


def _rear_uv():
    return (5 / 6, 0.5)


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _source_facing(points):
    n = _normal(points)
    return sum(n[i] * CAMERA[i] for i in range(3)) > 0


def _face(mesh, points, material, values, source, source_facing=None):
    if source_facing is None:
        source_facing = _source_facing(points)
    uv = (
        [_source_uv(p, values, source) for p in points]
        if source_facing
        else [_rear_uv()] * len(points)
    )
    mesh.face(points, material, uv)


def _box(mesh, bounds, material, values, source):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, points, material, values, source)


def _beveled_slab(mesh, bounds, material, values, source):
    x0, x1, y0, y1, z0, z1 = bounds
    bevel = min(0.012, (x1 - x0) / 12, (y1 - y0) / 12, (z1 - z0) / 3)

    def ring(z, inset):
        c = bevel
        return [
            (x0 + c + inset, y0 + inset, z),
            (x1 - c - inset, y0 + inset, z),
            (x1 - inset, y0 + c + inset, z),
            (x1 - inset, y1 - c - inset, z),
            (x1 - c - inset, y1 - inset, z),
            (x0 + c + inset, y1 - inset, z),
            (x0 + inset, y1 - c - inset, z),
            (x0 + inset, y0 + c + inset, z),
        ]

    lower = ring(z0, 0)
    shoulder = ring(z1 - bevel, 0)
    top = ring(z1, bevel)
    _face(mesh, list(reversed(lower)), material, values, source, False)
    for a, b in ((lower, shoulder), (shoulder, top)):
        for i in range(8):
            j = (i + 1) % 8
            _face(mesh, [a[i], a[j], b[j], b[i]], material, values, source)
    _face(mesh, top, material, values, source, True)


def _frame(mesh, bounds, rail, material, values, source):
    x0, x1, y0, y1, z0, z1 = bounds
    yi0, yi1 = y0 + rail, y1 - rail
    zi0, zi1 = z0 + rail, z1 - rail

    front = []
    for ya, yb in ((y0, yi0), (yi0, yi1), (yi1, y1)):
        front.append([(x1, ya, z0), (x1, yb, z0), (x1, yb, zi0), (x1, ya, zi0)])
        front.append([(x1, ya, zi1), (x1, yb, zi1), (x1, yb, z1), (x1, ya, z1)])
    front.extend(
        (
            [(x1, y0, zi0), (x1, yi0, zi0), (x1, yi0, zi1), (x1, y0, zi1)],
            [(x1, yi1, zi0), (x1, y1, zi0), (x1, y1, zi1), (x1, yi1, zi1)],
        )
    )
    for points in front:
        _face(mesh, points, material, values, source, True)
        _face(
            mesh,
            [(x0, y, z) for _, y, z in reversed(points)],
            material,
            values,
            source,
            False,
        )

    sides = [
        [(x0, y0, z), (x1, y0, z), (x1, y0, next_z), (x0, y0, next_z)]
        for z, next_z in ((z0, zi0), (zi0, zi1), (zi1, z1))
    ]
    sides.extend(
        [(x0, y1, z), (x0, y1, next_z), (x1, y1, next_z), (x1, y1, z)]
        for z, next_z in ((z0, zi0), (zi0, zi1), (zi1, z1))
    )
    sides.extend(
        [(x0, y, z0), (x0, next_y, z0), (x1, next_y, z0), (x1, y, z0)]
        for y, next_y in ((y0, yi0), (yi0, yi1), (yi1, y1))
    )
    sides.extend(
        [(x0, y, z1), (x1, y, z1), (x1, next_y, z1), (x0, next_y, z1)]
        for y, next_y in ((y0, yi0), (yi0, yi1), (yi1, y1))
    )
    sides.extend(
        (
            [(x0, yi0, zi0), (x0, yi0, zi1), (x1, yi0, zi1), (x1, yi0, zi0)],
            [(x0, yi1, zi0), (x1, yi1, zi0), (x1, yi1, zi1), (x0, yi1, zi1)],
            [(x0, yi0, zi0), (x1, yi0, zi0), (x1, yi1, zi0), (x0, yi1, zi0)],
            [(x0, yi0, zi1), (x0, yi1, zi1), (x1, yi1, zi1), (x1, yi0, zi1)],
        )
    )
    for points in sides:
        _face(mesh, points, material, values, source)


def _tapered_leg(
    mesh, cx, cy, top_width, bottom_width, z0, z1, material, values, source
):
    rings = []
    for z, width in ((z0, bottom_width), (z1, top_width)):
        half = width / 2
        rings.append(
            [
                (cx - half, cy - half, z),
                (cx + half, cy - half, z),
                (cx + half, cy + half, z),
                (cx - half, cy + half, z),
            ]
        )
    low, high = rings
    _face(mesh, list(reversed(low)), material, values, source, False)
    _face(mesh, high, material, values, source, True)
    for i in range(4):
        j = (i + 1) % 4
        _face(mesh, [low[i], low[j], high[j], high[i]], material, values, source)


def _ring(cx, cy, z, radius, sides):
    return [
        (
            cx + radius * math.cos(math.tau * i / sides),
            cy + radius * math.sin(math.tau * i / sides),
            z,
        )
        for i in range(sides)
    ]


def _pot(mesh, cx, cy, z0, values, source, pot_mat, soil_mat):
    sides = 48
    outer_profile = (
        (z0, 0.092),
        (z0 + 0.025, 0.103),
        (z0 + 0.115, 0.131),
        (z0 + 0.180, 0.141),
        (z0 + 0.205, 0.153),
    )
    outer = [_ring(cx, cy, z, r, sides) for z, r in outer_profile]
    for lower, upper in zip(outer, outer[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            pts = [lower[i], lower[j], upper[j], upper[i]]
            _face(mesh, pts, pot_mat, values, source)

    rim_z = z0 + 0.215
    outer_rim = _ring(cx, cy, rim_z, 0.162, sides)
    inner_rim = _ring(cx, cy, rim_z, 0.129, sides)
    outer_neck = outer[-1]
    for i in range(sides):
        j = (i + 1) % sides
        pts = [outer_neck[i], outer_neck[j], outer_rim[j], outer_rim[i]]
        _face(mesh, pts, pot_mat, values, source)
    for i in range(sides):
        j = (i + 1) % sides
        pts = [outer_rim[i], outer_rim[j], inner_rim[j], inner_rim[i]]
        _face(mesh, pts, pot_mat, values, source, True)

    inner_profile = ((rim_z, 0.129), (z0 + 0.182, 0.118), (z0 + 0.150, 0.099))
    inner = [_ring(cx, cy, z, r, sides) for z, r in inner_profile]
    for upper, lower in zip(inner, inner[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            pts = [upper[i], upper[j], lower[j], lower[i]]
            _face(mesh, pts, pot_mat, values, source, False)

    floor_ring = inner[-1]
    center = (cx, cy, z0 + 0.150)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh, [center, floor_ring[i], floor_ring[j]], soil_mat, values, source, True
        )

    bottom_ring = outer[0]
    bottom_center = (cx, cy, z0)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh,
            [bottom_center, bottom_ring[j], bottom_ring[i]],
            pot_mat,
            values,
            source,
            False,
        )
    mesh.smooth({pot_mat})


def _pixel_world(px, py, values, depth_sum):
    u = values[4] + px
    v = values[5] + py
    diff = (u - 64) / 64
    x = (depth_sum + diff) / 2
    y = (depth_sum - diff) / 2
    z = (224 + 32 * depth_sum - v) / 78.383666
    return (x, y, z)


def _leaf(
    mesh,
    root_xy,
    tip_xy,
    width_px,
    depth_sum,
    values,
    source,
    leaf_source,
    leaf_back,
    curve=0.0,
):
    stations = (
        (0.0, 0.35),
        (0.22, 0.72),
        (0.48, 1.0),
        (0.74, 0.68),
        (0.92, 0.30),
        (1.0, 0.035),
    )
    rings = []
    for t, width_factor in stations:
        px = root_xy[0] + (tip_xy[0] - root_xy[0]) * t + curve * math.sin(math.pi * t)
        py = root_xy[1] + (tip_xy[1] - root_xy[1]) * t
        half_width = width_px * width_factor / 2
        front_left = _pixel_world(px - half_width, py, values, depth_sum + 0.012)
        front_right = _pixel_world(px + half_width, py, values, depth_sum + 0.012)
        back_left = _pixel_world(px - half_width, py, values, depth_sum - 0.012)
        back_right = _pixel_world(px + half_width, py, values, depth_sum - 0.012)
        rings.append([front_left, front_right, back_right, back_left])
    for a, b in zip(rings, rings[1:]):
        front = [a[0], b[0], b[1], a[1]]
        front_uv = []
        for point in front:
            px, py = _project(point, values)
            py = min(py, 33.0)
            front_uv.append(
                (
                    max(0.0, min(1.0, px / max(1, source.width - 1))) / 3,
                    max(0.0, min(1.0, py / max(1, source.height - 1))),
                )
            )
        mesh.face(front, leaf_source, front_uv)
        _face(mesh, [a[3], a[2], b[2], b[3]], leaf_back, values, source, False)
        _face(mesh, [a[0], a[3], b[3], b[0]], leaf_back, values, source, False)
        _face(mesh, [a[1], b[1], b[2], a[2]], leaf_back, values, source, False)
    first, last = rings[0], rings[-1]
    _face(
        mesh, [first[0], first[1], first[2], first[3]], leaf_back, values, source, False
    )
    _face(mesh, [last[0], last[3], last[2], last[1]], leaf_back, values, source, False)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != SPRITE:
        return None

    alpha = image.getchannel("A")
    visible = alpha.point(lambda a: 255 if a >= 128 else 0).getbbox()
    if visible is None:
        raise ValueError("Cabinet source has no visible silhouette")

    wood = PREFIX + "wood"
    pot = PREFIX + "pot"
    soil = PREFIX + "soil"
    leaf_front = PREFIX + "leaf_front"
    leaf_back = PREFIX + "leaf_back"
    images.setdefault(wood, _material_image(image, _median(image, (32, 72, 54, 106))))
    images.setdefault(pot, _material_image(image, _median(image, (22, 36, 46, 48))))
    images.setdefault(soil, _material_image(image, _median(image, (26, 30, 40, 36))))
    images.setdefault(
        leaf_front, _material_image(image, _median(image, (18, 5, 52, 34)))
    )
    images.setdefault(
        leaf_back, _material_image(image, _median(image, (18, 5, 52, 34)))
    )

    # Recover the source object anchor from the packed visible bounds. The
    # existing tile has one sprite, no facing, and no SpriteGridPos.
    x0, y0, x1, y1 = visible
    d_center = (values[4] + (x0 + x1) / 2 - 64) / 64
    leg_offset = 0.167
    foot_width = 0.038
    source_floor_v = values[5] + y1
    s_center = (source_floor_v - 224) / 32 - 2 * leg_offset - foot_width
    cx, cy = (d_center + s_center) / 2, (s_center - d_center) / 2
    dx, dy = 0.40, 0.45
    xmin, xmax = cx - dx / 2, cx + dx / 2
    ymin, ymax = cy - dy / 2, cy + dy / 2
    z_case_bottom, z_case_top, z_top = 0.18, 0.82, 0.90

    mesh = Mesh()
    _box(mesh, (xmin, xmax, ymin, ymax, z_case_bottom, z_case_top), wood, values, image)

    # Four tapered legs meet a closed lower apron and the carcass at real joins.
    for lx in (cx - leg_offset, cx + leg_offset):
        for ly in (cy - leg_offset, cy + leg_offset):
            _tapered_leg(mesh, lx, ly, 0.056, 0.038, 0.0, 0.245, wood, values, image)
    apron_t = 0.045
    _box(
        mesh,
        (xmin, xmin + apron_t, ymin + 0.025, ymax - 0.025, 0.16, 0.255),
        wood,
        values,
        image,
    )
    _box(
        mesh,
        (xmax - apron_t, xmax, ymin + 0.025, ymax - 0.025, 0.16, 0.255),
        wood,
        values,
        image,
    )
    _box(
        mesh,
        (xmin + 0.025, xmax - 0.025, ymin, ymin + apron_t, 0.16, 0.255),
        wood,
        values,
        image,
    )
    _box(
        mesh,
        (xmin + 0.025, xmax - 0.025, ymax - apron_t, ymax, 0.16, 0.255),
        wood,
        values,
        image,
    )

    # Overhanging wooden cap and a closed inset front door with a narrow frame.
    _beveled_slab(
        mesh,
        (xmin - 0.008, xmax + 0.008, ymin - 0.008, ymax + 0.008, 0.82, z_top),
        wood,
        values,
        image,
    )
    door_x0, door_x1 = xmax - 0.006, xmax + 0.014
    door_y0, door_y1 = ymin + 0.024, ymax - 0.024
    door_z0, door_z1 = 0.22, 0.785
    _box(
        mesh,
        (door_x0, door_x1, door_y0, door_y1, door_z0, door_z1),
        wood,
        values,
        image,
    )
    rail_x0, rail_x1 = xmax + 0.010, xmax + 0.018
    rail_w = 0.026
    _frame(
        mesh,
        (rail_x0, rail_x1, door_y0, door_y1, door_z0, door_z1),
        rail_w,
        wood,
        values,
        image,
    )
    panel_x0, panel_x1 = xmax + 0.010, xmax + 0.013
    _box(
        mesh,
        (
            panel_x0,
            panel_x1,
            door_y0 + rail_w + 0.004,
            door_y1 - rail_w - 0.004,
            door_z0 + rail_w + 0.012,
            door_z1 - rail_w - 0.012,
        ),
        wood,
        values,
        image,
    )

    # Open ceramic planter with a turned lip, visible soil, and closed inner floor.
    pot_z0 = z_top
    _pot(mesh, cx, cy, pot_z0, values, image, pot, soil)

    # Source-visible lance-shaped leaves are individual closed ribbons. Their
    # front faces follow source pixels; the depth offsets and reverse faces give
    # the plant volume without mirroring the photographed leaves onto its back.
    leaves = (
        ((29, 42), (22, 7), 4.2, -0.045, -1.0),
        ((30, 42), (24, 13), 3.8, -0.020, 1.2),
        ((31, 42), (29, 8), 4.0, 0.012, -0.8),
        ((32, 42), (35, 4), 4.5, 0.040, 0.8),
        ((33, 42), (43, 5), 4.2, -0.005, -1.4),
        ((34, 42), (46, 13), 3.8, 0.025, 1.0),
        ((35, 42), (45, 18), 4.0, -0.035, -0.6),
        ((31, 42), (24, 20), 3.8, 0.050, 1.0),
        ((33, 42), (44, 19), 3.8, -0.055, -1.1),
        ((32, 42), (36, 15), 4.2, 0.018, 0.7),
        ((31, 42), (27, 17), 3.4, -0.005, -0.5),
        ((34, 42), (43, 17), 3.7, 0.055, 0.9),
    )
    for root_xy, tip_xy, width, depth, curve in leaves:
        x = root_xy[0] + (tip_xy[0] - root_xy[0]) * 0.12
        y = root_xy[1] + (tip_xy[1] - root_xy[1]) * 0.12
        near = _pixel_world(x, y, values, s_center + depth)
        mesh.segment((cx, cy, pot_z0 + 0.12), near, 0.010, leaf_back, 6)
        _leaf(
            mesh,
            root_xy,
            tip_xy,
            width,
            s_center + depth,
            values,
            image,
            leaf_front,
            leaf_back,
            curve,
        )

    return (
        mesh,
        "Back-room cabinet with four tapered supports, closed framed door, overhanging top, open ceramic planter with soil, and twelve individually modeled lance leaves",
    )
