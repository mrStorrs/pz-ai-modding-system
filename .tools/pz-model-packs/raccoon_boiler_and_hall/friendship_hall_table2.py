"""Source-fitted single-cell Friendship Hall flower-table model."""

import math

from begonia_furniture import material
from model_geometry import Mesh


NAME = "shisan_rpd5_45"
PREFIX = "friendship_hall_table2_"
CENTER = (0.235, 0.515)
TABLE_Z = 0.820


def rounded_rect(cx, cy, width, depth, radius, steps=2):
    points = []
    for x, y, start in (
        (cx + width / 2 - radius, cy + depth / 2 - radius, 0),
        (cx - width / 2 + radius, cy + depth / 2 - radius, 90),
        (cx - width / 2 + radius, cy - depth / 2 + radius, 180),
        (cx + width / 2 - radius, cy - depth / 2 + radius, 270),
    ):
        for i in range(steps + 1):
            theta = math.radians(start + i * 90 / steps)
            points.append((x + radius * math.cos(theta), y + radius * math.sin(theta)))
    return points


def closed_rect_rings(mesh, center, rings, material_key):
    cx, cy = center
    profiles = [rounded_rect(cx, cy, width, depth, radius) for width, depth, radius, _ in rings]
    for index, (width, depth, radius, z) in enumerate(rings):
        if index == 0:
            mesh.face([(x, y, z) for x, y in reversed(profiles[index])], material_key)
        if index + 1 < len(rings):
            _, _, _, next_z = rings[index + 1]
            low, high = profiles[index], profiles[index + 1]
            for i in range(len(low)):
                j = (i + 1) % len(low)
                mesh.face(
                    [(*low[i], z), (*low[j], z), (*high[j], next_z), (*high[i], next_z)],
                    material_key,
                )
        else:
            mesh.face([(x, y, z) for x, y in profiles[index]], material_key)


def rounded_slab(mesh, center, width, depth, radius, z0, z1, key, top_cap=True):
    low = rounded_rect(*center, width, depth, radius)
    high = low
    mesh.face([(x, y, z0) for x, y in reversed(low)], key)
    for i in range(len(low)):
        j = (i + 1) % len(low)
        mesh.face([( *low[i], z0), (*low[j], z0), (*high[j], z1), (*high[i], z1)], key)
    if top_cap:
        mesh.face([(x, y, z1) for x, y in high], key)


def inlay(mesh, center, outer, inner, z, wood, cloth):
    cx, cy = center
    outer_loop = rounded_rect(cx, cy, *outer)
    inner_loop = rounded_rect(cx, cy, *inner)
    for i in range(len(outer_loop)):
        j = (i + 1) % len(outer_loop)
        mesh.face([(*outer_loop[i], z), (*outer_loop[j], z), (*inner_loop[j], z), (*inner_loop[i], z)], wood)
    mesh.face([(*point, z) for point in inner_loop], cloth)


def loft(mesh, center, profiles, key, sides=16, top_cap=True, bottom_cap=True):
    cx, cy = center
    rows = []
    for z, rx, ry in profiles:
        rows.append([
            (cx + rx * math.cos(i * math.tau / sides), cy + ry * math.sin(i * math.tau / sides), z)
            for i in range(sides)
        ])
    if bottom_cap:
        mesh.face(list(reversed(rows[0])), key)
    for lower, upper in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], key)
    if top_cap:
        mesh.face(rows[-1], key)


def sloped_beam(mesh, start, end, root_width, tip_width, material_key):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = math.hypot(dx, dy)
    side = (-dy / length, dx / length)
    root_bottom, tip_bottom = 0.045, 0.012
    root_top, tip_top = 0.088, 0.036
    def corners(center, width, bottom, top):
        return [
            (center[0] + side[0] * sign * width / 2, center[1] + side[1] * sign * width / 2, z)
            for z in (bottom, top)
            for sign in (-1, 1)
        ]
    root = corners(start, root_width, root_bottom, root_top)
    tip = corners(end, tip_width, tip_bottom, tip_top)
    a, b = root[0], root[1]
    d, c = root[2], root[3]
    e, f = tip[0], tip[1]
    h, g = tip[2], tip[3]
    for face in ((a, d, h, e), (b, f, g, c), (a, e, f, b), (d, c, g, h), (a, b, c, d), (e, h, g, f)):
        mesh.face(face[::-1], material_key)


def leaf(mesh, start, end, width, key):
    direction = tuple(end[i] - start[i] for i in range(3))
    length = math.sqrt(sum(a * a for a in direction))
    axis = tuple(a / length for a in direction)
    ref = (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)
    side = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    side_len = math.sqrt(sum(a * a for a in side))
    side = tuple(a / side_len for a in side)
    middle = tuple((start[i] + end[i]) * 0.5 for i in range(3))
    left = tuple(middle[i] - side[i] * width * 0.5 for i in range(3))
    right = tuple(middle[i] + side[i] * width * 0.5 for i in range(3))
    ridge = tuple(middle[i] + axis[i] * 0.035 for i in range(3))
    edge = (start, left, end, right)
    mesh.face([start, left, ridge], key)
    mesh.face([left, end, ridge], key)
    mesh.face([end, right, ridge], key)
    mesh.face([right, start, ridge], key)
    normal = (side[1] * axis[2] - side[2] * axis[1], side[2] * axis[0] - side[0] * axis[2], side[0] * axis[1] - side[1] * axis[0])
    lower = tuple(start[i] + normal[i] * 0.003 for i in range(3))
    lower_left = tuple(left[i] + normal[i] * 0.003 for i in range(3))
    lower_end = tuple(end[i] + normal[i] * 0.003 for i in range(3))
    lower_right = tuple(right[i] + normal[i] * 0.003 for i in range(3))
    lower_ridge = tuple(ridge[i] + normal[i] * 0.003 for i in range(3))
    mesh.face([lower, lower_left, lower_ridge][::-1], key)
    mesh.face([lower_left, lower_end, lower_ridge][::-1], key)
    mesh.face([lower_end, lower_right, lower_ridge][::-1], key)
    mesh.face([lower_right, lower, lower_ridge][::-1], key)
    for a, b, c, d in zip(edge, edge[1:] + edge[:1], (lower_left, lower_end, lower_right, lower), (lower, lower_left, lower_end, lower_right)):
        mesh.face([b, a, d, c], key)


def blossom(mesh, center, radius, color_key, gold_key):
    x, y, z = center
    mesh.ellipsoid(x, y, z, radius * 0.34, radius * 0.34, radius * 0.37, gold_key, 5, 2)
    for i in range(4):
        angle = i * math.tau / 4
        px, py = x + math.cos(angle) * radius * 0.57, y + math.sin(angle) * radius * 0.57
        mesh.ellipsoid(px, py, z, radius * 0.58, radius * 0.42, radius * 0.25, color_key, 5, 2)


def source_average(image, boxes, keep=lambda pixel: True, gain=1.0):
    samples = [
        image.getpixel((x, y))[:3]
        for x0, y0, x1, y1 in boxes
        for y in range(y0, y1)
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] > 200 and keep(image.getpixel((x, y)))
    ]
    if not samples:
        raise ValueError("Source material sample region has no opaque pixels")
    return tuple(max(0, min(255, round(sum(p[i] for p in samples) / len(samples) * gain))) for i in range(3))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    r, g, b = source_average(image, [(4, 45, 18, 55), (57, 48, 71, 62)], lambda p: p[0] > p[1] * 1.25 and p[1] > p[2] * 1.12, 1.20)
    wood = material(images, PREFIX + "wood", (r, g, b))
    edge = material(images, PREFIX + "carved_edge", source_average(image, [(5, 54, 19, 71), (57, 58, 70, 77)], lambda p: p[0] > p[1] * 1.30 and p[1] > p[2] * 1.1, 1.35))
    cloth = material(images, PREFIX + "ivory_inlay", source_average(image, [(20, 48, 29, 70), (45, 49, 57, 73)], lambda p: min(p) > 150, 1.12))
    column = material(images, PREFIX + "turned_pedestal", source_average(image, [(29, 77, 48, 99)], lambda p: p[0] > p[1] * 1.25 and p[1] > p[2] * 1.1, 1.25))
    woodlight = material(images, PREFIX + "grain_highlight", source_average(image, [(5, 46, 18, 54), (58, 50, 71, 60)], lambda p: p[0] > p[1] * 1.20, 1.35))
    brass = material(images, PREFIX + "brass", source_average(image, [(33, 68, 45, 80)], lambda p: p[0] > p[1] * 1.15 and p[1] > p[2], 1.3))
    green = material(images, PREFIX + "leaf_green", source_average(image, [(19, 19, 33, 51), (44, 22, 58, 49)], lambda p: p[1] > p[0] * 1.08 and p[1] > p[2] * 1.04, 1.25))
    greenlight = material(images, PREFIX + "leaf_light", source_average(image, [(19, 19, 33, 51), (44, 22, 58, 49)], lambda p: p[1] > p[0] * 1.05 and p[1] > p[2] * 1.02, 1.5))
    stem = material(images, PREFIX + "stem", source_average(image, [(19, 19, 33, 51), (44, 22, 58, 49)], lambda p: p[1] > p[0] * 1.08 and p[1] > p[2] * 1.04, 0.85))
    red = material(images, PREFIX + "red_flowers", source_average(image, [(18, 3, 57, 46)], lambda p: p[0] > p[1] * 1.45 and p[0] > p[2] * 1.35 and p[0] > 80, 1.4))
    purple = material(images, PREFIX + "purple_flowers", source_average(image, [(18, 3, 57, 46)], lambda p: p[2] > p[0] * 1.18 and p[2] > p[1] * 1.15 and p[2] > 45, 1.45))
    cream = material(images, PREFIX + "cream_flowers", source_average(image, [(18, 3, 57, 46)], lambda p: min(p) > 145 and p[0] >= p[1] >= p[2], 1.05))
    pale = material(images, PREFIX + "pale_flowers", source_average(image, [(18, 3, 57, 46)], lambda p: min(p) > 155, 1.05))
    gold = material(images, PREFIX + "flower_centres", source_average(image, [(18, 3, 57, 46)], lambda p: p[0] > p[1] * 1.12 and p[1] > p[2] * 1.2, 1.45))

    mesh = Mesh()
    bouquet = Mesh()
    cx, cy = CENTER
    top_width, top_depth = 0.64, 0.42
    top_bottom, top = TABLE_Z - 0.055, TABLE_Z

    # The rounded wooden top has a true ivory inset instead of a painted box face.
    tabletop = Mesh()
    rounded_slab(tabletop, CENTER, top_width, top_depth, 0.045, top_bottom, top, edge, top_cap=False)
    inlay(tabletop, CENTER, (top_width, top_depth, 0.045), (0.53, 0.31, 0.025), top, wood, cloth)
    mesh.add(tabletop)

    # A shallow carved apron follows the table perimeter and meets the pedestal.
    for sign in (-1, 1):
        y = cy + sign * (top_depth * 0.5 - 0.030)
        mesh.box(cx - 0.255, cx + 0.255, y - 0.018, y + 0.018, 0.720, 0.770, wood)
        x = cx + sign * (top_width * 0.5 - 0.030)
        mesh.box(x - 0.018, x + 0.018, cy - 0.155, cy + 0.155, 0.720, 0.770, edge)

    # The turned column intersects both the apron and the broad four-way foot.
    closed_rect_rings(mesh, CENTER, [
        (0.30, 0.22, 0.035, 0.060), (0.27, 0.20, 0.035, 0.115),
        (0.18, 0.15, 0.025, 0.210), (0.20, 0.16, 0.025, 0.315),
        (0.20, 0.16, 0.025, 0.590), (0.24, 0.18, 0.030, 0.680),
        (0.28, 0.20, 0.035, 0.760), (0.24, 0.18, 0.030, 0.795),
    ], column)
    mesh.ellipsoid(cx, cy + 0.083, 0.520, 0.055, 0.008, 0.080, woodlight, 8, 3)
    for axis in (0, 1):
        for sign in (-1, 1):
            if axis == 0:
                start, end = (cx + sign * 0.075, cy, 0.078), (cx + sign * 0.27, cy, 0.036)
                sloped_beam(mesh, start, end, 0.10, 0.075, wood)
                foot = (cx + sign * 0.27, cy)
            else:
                start, end = (cx, cy + sign * 0.075, 0.078), (cx, cy + sign * 0.21, 0.036)
                sloped_beam(mesh, start, end, 0.10, 0.075, wood)
                foot = (cx, cy + sign * 0.21)
            rounded_slab(mesh, foot, 0.13, 0.095, 0.025, 0.0, 0.045, woodlight)

    # An open, flared brass urn anchors the bouquet to the center of the cloth.
    vase_center = CENTER
    loft(bouquet, vase_center, [
        (TABLE_Z - 0.002, 0.070, 0.060), (TABLE_Z + 0.025, 0.081, 0.068),
        (TABLE_Z + 0.064, 0.060, 0.053), (TABLE_Z + 0.096, 0.034, 0.030),
        (TABLE_Z + 0.135, 0.047, 0.041), (TABLE_Z + 0.158, 0.063, 0.052),
        (TABLE_Z + 0.166, 0.062, 0.052), (TABLE_Z + 0.166, 0.048, 0.039),
        (TABLE_Z + 0.134, 0.033, 0.027), (TABLE_Z + 0.080, 0.024, 0.021),
    ], brass, 8, top_cap=True, bottom_cap=True)

    base = (cx, cy, TABLE_Z + 0.075)
    flower_heads = [
        (-0.15, 0.01, 1.31, 0.056, red), (-0.09, 0.12, 1.42, 0.064, purple),
        (-0.045, -0.12, 1.30, 0.052, pale), (0.01, 0.06, 1.48, 0.067, cream),
        (0.10, -0.10, 1.39, 0.060, red), (0.16, 0.04, 1.30, 0.056, purple),
        (0.11, 0.14, 1.34, 0.050, pale), (-0.17, -0.10, 1.22, 0.047, purple),
    ]
    for index, (dx, dy, z, radius, petal_key) in enumerate(flower_heads):
        target = (cx + dx, cy + dy, z - radius * 0.26)
        bouquet.segment(base, target, 0.008 if index % 3 else 0.009, stem, 5)
        # The narrow leaves share the stalk centerline.
        sign = -1 if index % 2 else 1
        fraction = 0.32 + (index % 3) * 0.10
        leaf_start = tuple(a + (b - a) * fraction for a, b in zip(base, target))
        leaf_tip = (leaf_start[0] + sign * 0.13, leaf_start[1] - sign * 0.055, leaf_start[2] + 0.11)
        leaf(bouquet, leaf_start, leaf_tip, 0.072, green if index % 2 else greenlight)
        leaf(bouquet, leaf_start, (leaf_start[0] - sign * 0.105, leaf_start[1] + sign * 0.07, leaf_start[2] + 0.065), 0.060, green)
        blossom(bouquet, (cx + dx, cy + dy, z), radius, petal_key, gold)

    mesh.add(bouquet)
    return mesh, "One-cell carved walnut pedestal table with ivory inset, open brass urn and a mixed flower bouquet with modeled stems and leaves"
