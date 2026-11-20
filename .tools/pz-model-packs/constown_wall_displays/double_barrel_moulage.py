"""Finite wall-mounted double-barrel gun display for the two Constown facings."""

from collections import deque
import math

from PIL import Image, ImageDraw

from model_geometry import Mesh


NAMES = {"pineville_tiles_01_4", "pineville_tiles_01_5"}
P = "constown_double_barrel_"
K = 78.383666


def _canvas(values, image):
    _, _, width, height, ox, oy, full_w, full_h = values
    if image.size == (full_w, full_h):
        return image.convert("RGBA")
    canvas = Image.new("RGBA", (full_w, full_h), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (ox, oy))
    return canvas


def _point(facing, u, v, plane):
    if facing == "S":
        y = plane
        x = (u - 64) / 64 + y
    else:
        x = plane
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _depth(point, facing, plane):
    return (point[0], plane, point[2]) if facing == "S" else (plane, point[1], point[2])


def _nearest_wood(source, polygon):
    mask = Image.new("1", source.size)
    ImageDraw.Draw(mask).polygon(polygon, fill=1)
    wood = []
    pix = source.load()
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = pix[x, y]
            if mask.getpixel((x, y)) and a > 100 and r > g * 1.04 and g > b * 1.04:
                wood.append((x, y))
    if not wood:
        raise ValueError("Source board has no measurable wood pixels")
    out = Image.new("RGBA", source.size, (0, 0, 0, 0))
    dst = out.load()
    for y in range(source.height):
        for x in range(source.width):
            if not mask.getpixel((x, y)):
                continue
            r, g, b, a = pix[x, y]
            if a > 100 and r > g * 1.04 and g > b * 1.04:
                dst[x, y] = (r, g, b, 255)
                continue
            sx, sy = min(wood, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
            dst[x, y] = pix[sx, sy][:3] + (255,)
    # Extend board paint a few pixels past the mesh edge to prevent atlas filtering seams.
    return out


def _color(images, key, rgb):
    name = P + key
    if name not in images:
        images[name] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return name


def _triangulate(poly):
    points = [tuple(map(float, p)) for p in poly]
    area = sum(
        points[i][0] * points[(i + 1) % len(points)][1]
        - points[(i + 1) % len(points)][0] * points[i][1]
        for i in range(len(points))
    )
    if area < 0:
        points.reverse()
    ids = list(range(len(points)))
    result = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        return (
            cross(a, b, p) >= -1e-7
            and cross(b, c, p) >= -1e-7
            and cross(c, a, p) >= -1e-7
        )

    while len(ids) > 3:
        found = False
        for j, current in enumerate(ids):
            prev = ids[j - 1]
            nxt = ids[(j + 1) % len(ids)]
            a, b, c = points[prev], points[current], points[nxt]
            if cross(a, b, c) <= 1e-7:
                continue
            if any(
                inside(points[q], a, b, c) for q in ids if q not in (prev, current, nxt)
            ):
                continue
            result.append((a, b, c))
            ids.pop(j)
            found = True
            break
        if not found:
            raise ValueError("Profile is self-intersecting or cannot be triangulated")
    result.append(tuple(points[i] for i in ids))
    if area < 0:
        result = [tuple(reversed(tri)) for tri in result]
    return result


def _extruded_profile(
    mesh, facing, poly, source_key, edge_key, back_key, images, back_plane, front_plane
):
    area = sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1]
        - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    )
    if area < 0:
        poly = list(reversed(poly))
    # Source-space clockwise contours point outward toward the camera in both orientations.
    front_points = [_point(facing, u, v, front_plane) for u, v in poly]
    back_points = [_depth(p, facing, back_plane) for p in front_points]
    index = {tuple(p): i for i, p in enumerate(poly)}
    for tri in _triangulate(poly):
        mesh.face(
            [_point(facing, u, v, front_plane) for u, v in tri],
            source_key,
            [(u / 128, v / 256) for u, v in tri],
        )
    for tri in _triangulate(poly):
        tri = tuple(back_points[index[tuple(p)]] for p in reversed(tri))
        mesh.face(
            list(tri),
            back_key,
            [(0.5, 0.5)] * 3,
        )
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        pa, pb = front_points[i], front_points[j]
        ba, bb = back_points[i], back_points[j]
        mesh.face([pa, ba, bb, pb], edge_key, [(0, 0), (1, 0), (1, 1), (0, 1)])


def _tube(mesh, facing, a, b, radius, material, back_plane, front_plane, sides=8):
    p0 = _point(facing, *a, front_plane)
    p1 = _point(facing, *b, front_plane)
    mesh.segment(p0, p1, radius, material, sides)


def _radial_support_plane(facing, a, b, radius, sides, contact_plane):
    p0, p1 = _point(facing, *a, 0), _point(facing, *b, 0)
    axis = [p1[i] - p0[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    norm = math.sqrt(sum(v * v for v in u))
    u = [v / norm for v in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    normal_axis = 1 if facing == "S" else 0
    radial_min = min(
        u[normal_axis] * math.cos(i * math.tau / sides)
        + v[normal_axis] * math.sin(i * math.tau / sides)
        for i in range(sides)
    )
    return contact_plane - radius * radial_min


def _hollow_barrel(
    mesh, facing, a, b, outer_radius, inner_radius, outside, inside, plane, sides=10
):
    p0 = _point(facing, *a, plane)
    p1 = _point(facing, *b, plane)
    axis = [p1[i] - p0[i] for i in range(3)]
    length = math.sqrt(sum(v * v for v in axis))
    axis = [v / length for v in axis]
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 1, 0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    norm = math.sqrt(sum(v * v for v in u))
    u = [v / norm for v in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )

    def rings(radius):
        return [
            [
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
            for center in (p0, p1)
        ]

    outer = rings(outer_radius)
    inner = rings(inner_radius)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([outer[0][i], outer[0][j], outer[1][j], outer[1][i]], outside)
        mesh.face([inner[0][j], inner[0][i], inner[1][i], inner[1][j]], inside)
        mesh.face([outer[0][j], outer[0][i], inner[0][i], inner[0][j]], outside)
        mesh.face([outer[1][i], outer[1][j], inner[1][j], inner[1][i]], outside)


def _board(mesh, facing, source, images):
    if facing == "S":
        poly = [(68, 59), (119, 84), (119, 106), (68, 82)]
    else:
        poly = [(4, 83), (64, 58), (69, 83), (5, 108)]
    board = _nearest_wood(source, poly)
    suffix = "4" if facing == "S" else "5"
    tex = P + "board_" + suffix
    images[tex] = board
    edge = _color(images, "wood_edge_" + suffix, (112, 82, 55))
    back = _color(images, "board_back_" + suffix, (83, 58, 39))
    yback, yfront = -0.5, -0.49
    front = [_point(facing, u, v, yfront) for u, v in poly]
    rear = [_depth(p, facing, yback) for p in front]
    uv = [(u / 128, v / 256) for u, v in poly]
    mesh.face(front, tex, uv)
    mesh.face(rear[::-1], back, [(0.5, 0.5)] * 4)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face(
            [front[i], rear[i], rear[j], front[j]],
            edge,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return poly, -0.49


def _fasteners(mesh, facing, plane, material):
    centers = (
        [(70, 78), (115, 99), (116, 103)]
        if facing == "S"
        else [(8, 99), (8, 92), (61, 76), (62, 70)]
    )
    for u, v in centers:
        base = _point(facing, u, v, plane)
        end = (
            (base[0], plane + 0.004, base[2])
            if facing == "S"
            else (plane + 0.004, base[1], base[2])
        )
        mesh.segment(base, end, 0.0045, material, 8)


def _gun_profiles(facing):
    if facing == "S":
        return {
            "forearm": [
                (78, 72),
                (82, 71),
                (90, 77),
                (95, 83),
                (94, 88),
                (87, 85),
                (80, 81),
            ],
            "receiver": [
                (87, 77),
                (94, 79),
                (101, 85),
                (103, 90),
                (99, 94),
                (92, 92),
                (87, 87),
            ],
            "stock": [
                (97, 85),
                (102, 82),
                (106, 85),
                (110, 95),
                (108, 100),
                (103, 98),
                (99, 93),
            ],
            "barrels": [((58, 65), (91, 81)), ((59, 67), (92, 83))],
            "guard": [((93, 89), (92, 94)), ((92, 94), (98, 95)), ((98, 95), (99, 90))],
            "trigger": ((95, 87), (95, 92)),
            "colors": ((98, 101, 100), (55, 51, 44), (69, 49, 34)),
            "plate": (82, 90, 89, 95),
        }
    return {
        "forearm": [
            (50, 72),
            (46, 70),
            (38, 76),
            (31, 82),
            (32, 88),
            (40, 85),
            (47, 80),
        ],
        "receiver": [
            (41, 77),
            (35, 79),
            (28, 85),
            (26, 90),
            (30, 94),
            (37, 91),
            (42, 86),
        ],
        "stock": [
            (31, 85),
            (26, 82),
            (21, 85),
            (15, 96),
            (17, 101),
            (22, 99),
            (28, 93),
        ],
        "barrels": [((68, 61), (34, 80)), ((67, 63), (33, 82))],
        "guard": [((36, 89), (37, 94)), ((37, 94), (31, 95)), ((31, 95), (30, 90))],
        "trigger": ((34, 87), (34, 92)),
        "colors": ((98, 101, 100), (55, 51, 44), (69, 49, 34)),
        "plate": (32, 91, 40, 96),
    }


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Pass both original source facings")
    facing = props["Facing"]
    if (name.endswith("_4") and facing != "S") or (
        name.endswith("_5") and facing != "E"
    ):
        raise ValueError("Source facing metadata changed")
    source = _canvas(values, image)
    source_key = P + ("source_4" if facing == "S" else "source_5")
    filled = source.copy()
    # The physical contour clips the opaque color extension; no source alpha forms a hidden backing plane.
    px = filled.load()
    q = deque()
    seen = set()
    for y in range(filled.height):
        for x in range(filled.width):
            r, g, b, a = px[x, y]
            if a >= 240:
                px[x, y] = (r, g, b, 255)
                seen.add((x, y))
                q.append((x, y))
    while q:
        x, y = q.popleft()
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= xx < filled.width
                and 0 <= yy < filled.height
                and (xx, yy) not in seen
            ):
                seen.add((xx, yy))
                px[xx, yy] = px[x, y][:3] + (255,)
                q.append((xx, yy))
    images[source_key] = filled
    mesh = Mesh()
    _, board_front = _board(mesh, facing, source, images)
    profiles = _gun_profiles(facing)
    silver, dark, wood = profiles["colors"]
    edge_metal = _color(
        images, "metal_edge_" + facing, tuple(max(0, c - 27) for c in silver)
    )
    edge_wood = _color(
        images, "gun_wood_edge_" + facing, tuple(max(0, c - 18) for c in wood)
    )
    back_metal = _color(
        images, "gun_metal_back_" + facing, tuple(max(0, c - 40) for c in silver)
    )
    back_wood = _color(
        images, "gun_wood_back_" + facing, tuple(max(0, c - 22) for c in wood)
    )
    back_dark = _color(
        images, "gun_dark_back_" + facing, tuple(max(0, c - 22) for c in dark)
    )
    _extruded_profile(
        mesh,
        facing,
        profiles["stock"],
        source_key,
        edge_wood,
        back_wood,
        images,
        board_front,
        -0.465,
    )
    _extruded_profile(
        mesh,
        facing,
        profiles["forearm"],
        source_key,
        edge_wood,
        back_wood,
        images,
        board_front,
        -0.466,
    )
    _extruded_profile(
        mesh,
        facing,
        profiles["receiver"],
        source_key,
        edge_metal,
        back_dark,
        images,
        board_front,
        -0.464,
    )
    barrel_material = _color(images, "barrel_" + facing, silver)
    bore_material = _color(images, "bore_" + facing, (43, 45, 44))
    barrel_radius = 0.0105
    for a, b in profiles["barrels"]:
        barrel_sides = 10
        center_plane = _radial_support_plane(
            facing, a, b, barrel_radius, barrel_sides, board_front
        )
        _hollow_barrel(
            mesh,
            facing,
            a,
            b,
            barrel_radius,
            0.0045,
            barrel_material,
            bore_material,
            center_plane,
            barrel_sides,
        )
    guard = _color(images, "guard_" + facing, dark)
    guard_sides = 6
    guard_radius = 0.0048
    for a, b in profiles["guard"]:
        center_plane = _radial_support_plane(
            facing, a, b, guard_radius, guard_sides, board_front
        )
        _tube(
            mesh,
            facing,
            a,
            b,
            guard_radius,
            guard,
            board_front,
            center_plane,
            guard_sides,
        )
    trigger_radius = 0.0022
    a, b = profiles["trigger"]
    center_plane = _radial_support_plane(
        facing, a, b, trigger_radius, guard_sides, board_front
    )
    _tube(
        mesh,
        facing,
        a,
        b,
        trigger_radius,
        guard,
        board_front,
        center_plane,
        guard_sides,
    )
    # A tiny pale receiver plate is a physical fitting; its exact purpose is not legible in either pixel source.
    a, b, c, d = profiles["plate"]
    plate = [(a, b), (c, b), (c, d), (a, d)]
    pale = _color(images, "receiver_plate_" + facing, (187, 185, 169))
    plate_edge = _color(images, "receiver_plate_edge_" + facing, (84, 81, 72))
    _extruded_profile(
        mesh, facing, plate, pale, plate_edge, back_metal, images, board_front, -0.486
    )
    fastener = _color(images, "fastener_" + facing, (50, 40, 30))
    _fasteners(mesh, facing, board_front, fastener)
    return (
        mesh,
        "Source-fitted wall display board with separate stock, fore-end, receiver, twin barrels, open trigger guard, plate and board fasteners",
    )
