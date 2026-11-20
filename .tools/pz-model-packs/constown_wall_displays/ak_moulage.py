"""Source-fitted, wall-mounted AK-style rifle for the two Constown facings."""

import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_tiles_01_24": "E", "pineville_tiles_01_25": "S"}
PREFIX = "constown_ak_moulage_"
K = 78.383666
CENTERS = {"E": 35.0, "S": 87.0}
MIRROR = {"E": 1.0, "S": -1.0}
SOURCE_SHIFT = {"E": (2.0, 0.0), "S": (-2.0, 1.0)}
WALL_DEPTH = -0.5
NORMAL = {"E": (1.0, 0.0, 0.0), "S": (0.0, 1.0, 0.0)}

# Screen-space component outlines are coarse structural profiles, not pixel
# silhouettes. Their source-projected front faces carry the original pixel art.
PARTS = {
    "handguard": [],
    "stock": [
        (-8, 119),
        (9, 119),
        (8, 125),
        (6, 140),
        (6, 150),
        (2, 155),
        (-2, 158),
        (-5, 158),
        (-9, 154),
        (-9, 127),
    ],
    "buttplate": [(-9, 151), (5, 151), (3, 155), (-2, 158), (-5, 158), (-9, 155)],
    "receiver": [
        (-8, 96),
        (-6, 92),
        (-2, 93),
        (6, 93),
        (9, 96),
        (9, 106),
        (7, 109),
        (1, 110),
        (-5, 109),
        (-8, 106),
    ],
    "selector_lever": [
        (-11, 106),
        (-10, 104),
        (-8, 106),
        (-8, 110),
        (-10, 112),
        (-11, 110),
    ],
    "pistol_grip": [
        (-7, 107),
        (-4, 106),
        (-1, 109),
        (-1, 117),
        (-3, 122),
        (-6, 124),
        (-8, 120),
        (-7, 112),
    ],
    "magazine": [
        (6, 113),
        (9, 113),
        (9, 120),
        (8, 130),
        (6, 138),
        (4, 141),
        (3, 137),
        (4, 128),
        (5, 120),
    ],
    "front_sight": [(3, 58), (6, 58), (6, 63), (5, 67), (2, 67), (2, 62)],
    "rear_sight": [(-8, 91), (-4, 90), (0, 91), (1, 96), (-7, 96)],
}

HANDGUARD = {
    "E": [
        (-7, 65),
        (-5, 63),
        (-2, 63),
        (5, 65),
        (6, 75),
        (9, 85),
        (9, 98),
        (5, 103),
        (-7, 104),
        (-8, 98),
    ],
    "S": [(-3, 65), (5, 66), (6, 75), (8, 85), (8, 97), (7, 103), (-7, 104), (-8, 98)],
}

PART_DEPTH = {
    "stock": 0.015,
    "buttplate": 0.018,
    "handguard": 0.018,
    "receiver": 0.022,
    "selector_lever": 0.028,
    "pistol_grip": 0.024,
    "magazine": 0.020,
    "front_sight": 0.024,
    "rear_sight": 0.024,
}
PART_MATERIAL = {
    "stock": "wood",
    "buttplate": "steel",
    "handguard": "wood",
    "receiver": "metal",
    "selector_lever": "steel",
    "pistol_grip": "wooddark",
    "magazine": "metal",
    "front_sight": "steel",
    "rear_sight": "steel",
}


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _orient_face(mesh, points, key, normal, uv=None):
    a, b, c = points[:3]
    cross = _cross(
        tuple(b[i] - a[i] for i in range(3)), tuple(c[i] - a[i] for i in range(3))
    )
    if _dot(cross, normal) < 0:
        points = list(reversed(points))
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, key, uv)


def _screen_point(facing, center_u, s, v):
    du, dv = SOURCE_SHIFT[facing]
    return center_u + MIRROR[facing] * s + du, v + dv


def _world_at_screen(facing, u, v, depth):
    if facing == "E":
        x = depth
        y = depth - (u - 64.0) / 64.0
    else:
        y = depth
        x = (u - 64.0) / 64.0 + depth
    z = (224.0 + 32.0 * (x + y) - v) / K
    return (x, y, z)


def _project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def _source_uv(point, image_size):
    u, v = _project(point)
    return (
        min(1.0, max(0.0, (u - 0.5) / (image_size[0] - 1))),
        min(1.0, max(0.0, (v - 0.5) / (image_size[1] - 1))),
    )


def _area(poly):
    return sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1]
        - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    )


def _inside_triangle(p, a, b, c, orientation):
    def cross(x, y, z):
        return (y[0] - x[0]) * (z[1] - y[1]) - (y[1] - x[1]) * (z[0] - y[0])

    return all(
        orientation * cross(x, y, p) >= -1e-8 for x, y in ((a, b), (b, c), (c, a))
    )


def _triangulate(poly):
    orientation = 1 if _area(poly) > 0 else -1
    remaining = list(range(len(poly)))
    triangles = []
    while len(remaining) > 3:
        found = False
        for pos, current in enumerate(remaining):
            prev, nxt = remaining[pos - 1], remaining[(pos + 1) % len(remaining)]
            a, b, c = poly[prev], poly[current], poly[nxt]
            turn = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if orientation * turn <= 1e-8:
                continue
            if any(
                _inside_triangle(poly[k], a, b, c, orientation)
                for k in remaining
                if k not in (prev, current, nxt)
            ):
                continue
            triangles.append((prev, current, nxt))
            del remaining[pos]
            found = True
            break
        if not found:
            raise ValueError(
                "Source profile is self-intersecting or cannot be triangulated"
            )
    triangles.append(tuple(remaining))
    return triangles


def _screen_outward(facing, edge_a, edge_b, area):
    du, dv = edge_b[0] - edge_a[0], edge_b[1] - edge_a[1]
    if area > 0:
        ou, ov = dv, -du
    else:
        ou, ov = -dv, du
    if facing == "E":
        return (0.0, -ou / 64.0, -ov / K)
    return (ou / 64.0, 0.0, -ov / K)


def _median_patch(image, box, key, images):
    x0, y0, x1, y1 = (int(round(value)) for value in box)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(image.width, x1), min(image.height, y1)
    crop = image.crop((x0, y0, x1, y1)).convert("RGBA")
    pixels = crop.load()
    colors = [
        pixels[x, y][:3]
        for y in range(crop.height)
        for x in range(crop.width)
        if pixels[x, y][3] >= 128
    ]
    if not colors:
        colors = [tuple(image.getpixel((image.width // 2, image.height // 2))[:3])]
    channels = [sorted(color[c] for color in colors) for c in range(3)]
    median = tuple(channel[len(channel) // 2] for channel in channels)
    images[key] = Image.new("RGBA", (16, 16), median + (255,))


def _front_profile(
    mesh, profile, name, facing, center_u, depth, key, back_key, side_key, image_size
):
    screen = [_screen_point(facing, center_u, s, v) for s, v in profile]
    front = [_world_at_screen(facing, u, v, depth) for u, v in screen]
    nx, ny, nz = NORMAL[facing]
    back = [(p[0] - depth * nx, p[1] - depth * ny, p[2] - depth * nz) for p in front]
    for tri in _triangulate(screen):
        front_tri = [front[i] for i in tri]
        front_uv = [_source_uv(front[i], image_size) for i in tri]
        back_tri = [back[i] for i in tri]
        _orient_face(mesh, front_tri, key, NORMAL[facing], front_uv)
        _orient_face(
            mesh, list(reversed(back_tri)), back_key, tuple(-q for q in NORMAL[facing])
        )
    area = _area(screen)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        outward = _screen_outward(facing, screen[i], screen[j], area)
        side = [front[i], front[j], back[j], back[i]]
        side_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        _orient_face(mesh, side, side_key, outward, side_uv)


def _vertical_cylinder(
    mesh, facing, center_u, v_top, v_bottom, depth, radius, key, sides=10
):
    center = _world_at_screen(facing, center_u, (v_top + v_bottom) / 2, depth)
    z0 = _world_at_screen(facing, center_u, v_bottom, depth)[2]
    z1 = _world_at_screen(facing, center_u, v_top, depth)[2]
    bottom, top = [], []
    # The ring plane spans wall tangent and wall normal, so the tube has a real
    # circular section rather than an isometric pixel-width extrusion.
    tangent = (0, -1, 0) if facing == "E" else (1, 0, 0)
    normal = NORMAL[facing]
    for i in range(sides):
        angle = math.tau * i / sides
        dx = radius * (tangent[0] * math.cos(angle) + normal[0] * math.sin(angle))
        dy = radius * (tangent[1] * math.cos(angle) + normal[1] * math.sin(angle))
        bottom.append((center[0] + dx, center[1] + dy, z0))
        top.append((center[0] + dx, center[1] + dy, z1))
    _orient_face(mesh, list(reversed(bottom)), key, (0, 0, -1))
    _orient_face(mesh, top, key, (0, 0, 1))
    for i in range(sides):
        j = (i + 1) % sides
        edge = [bottom[i], bottom[j], top[j], top[i]]
        mid = tuple(sum(p[k] for p in edge) / 4 for k in range(3))
        out = (mid[0] - center[0], mid[1] - center[1], 0)
        _orient_face(mesh, edge, key, out)


def _trigger_guard(mesh, facing, center_u, key, depth):
    # Four finite steel rails leave the observed trigger opening clear.
    corners = [(0, 109), (6, 110), (5, 117), (1, 118)]
    points = [
        _world_at_screen(facing, *_screen_point(facing, center_u, s, v), depth)
        for s, v in corners
    ]
    for a, b in zip(points, points[1:] + points[:1]):
        mesh.segment(a, b, 0.0045, key, sides=6)


def _build(name, image, hidden_image, images):
    facing = NAMES[name]
    center_u = CENTERS[facing]
    source_key = PREFIX + name + "_source"
    images[source_key] = image.copy()
    hidden_key = PREFIX + name + "_hidden"
    images[hidden_key] = hidden_image.copy()
    patches = {}
    sign = MIRROR[facing]
    wood_x = sorted((center_u + sign * -10, center_u + sign * 3))
    source_boxes = {
        "wood": (wood_x[0], 61, wood_x[1] + 1, 108),
        "wooddark": (center_u - 1, 98, center_u + 10, 128),
        "metal": (center_u - 12, 90, center_u + 13, 125),
        "steel": (center_u - 12, 140, center_u + 13, 161),
    }
    hidden_center = CENTERS["S" if facing == "E" else "E"]
    # Hidden-face crops are sampled from the other original view, with its
    # opposite screen orientation accounted for before taking the color patch.
    hidden_sign = MIRROR["S" if facing == "E" else "E"]
    hidden_wood_x = sorted(
        (hidden_center + hidden_sign * -10, hidden_center + hidden_sign * 3)
    )
    hidden_boxes = {
        "wood": (hidden_wood_x[0], 61, hidden_wood_x[1] + 1, 108),
        "wooddark": (hidden_center - 1, 98, hidden_center + 10, 128),
        "metal": (hidden_center - 12, 90, hidden_center + 13, 125),
        "steel": (hidden_center - 12, 140, hidden_center + 13, 161),
    }
    for material, box in source_boxes.items():
        key = PREFIX + name + "_side_" + material
        _median_patch(image, box, key, images)
        patches[material] = key
        back = PREFIX + name + "_back_" + material
        _median_patch(hidden_image, hidden_boxes[material], back, images)
        patches[material + "_back"] = back

    mesh = Mesh()
    for part, profile in PARTS.items():
        if part == "handguard":
            profile = HANDGUARD[facing]
        material = PART_MATERIAL[part]
        _front_profile(
            mesh,
            profile,
            part,
            facing,
            center_u,
            PART_DEPTH[part],
            source_key,
            patches[material + "_back"],
            patches[material],
            image.size,
        )

    # The long steel barrel runs alongside the upper wooden handguard; its
    # front sight and rear sight are separate supported steel blocks.
    du, dv = SOURCE_SHIFT[facing]
    barrel_u = center_u + MIRROR[facing] * 4.5 + du
    _vertical_cylinder(
        mesh, facing, barrel_u, 58 + dv, 105 + dv, 0.032, 0.010, patches["metal"]
    )
    _trigger_guard(mesh, facing, center_u, patches["steel"], 0.025)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = NAMES[name]
    if (
        props.get("Facing") != facing
        or props.get("CustomName") != "moulage"
        or props.get("GroupName") != "AK"
    ):
        raise ValueError(f"Unexpected Constown AK properties for {name}")
    if props.get("MoveType") != "WallObject" or "IsHigh" not in props:
        raise ValueError(f"Unexpected Constown AK placement metadata for {name}")
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError("Both original AK facings are required")
    full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    full.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    other = next(key for key in NAMES if key != name)
    other_values, other_packed = source_art[other]
    hidden = Image.new("RGBA", (other_values[6], other_values[7]), (0, 0, 0, 0))
    hidden.alpha_composite(
        other_packed.convert("RGBA"), (other_values[4], other_values[5])
    )
    mesh = _build(name, full, hidden, images)
    mesh = mesh.transformed(dx=WALL_DEPTH, dy=WALL_DEPTH, dz=64 * WALL_DEPTH / K)
    return (
        mesh,
        "Wall-mounted AK-style rifle with stock, handguard, barrel, sights, receiver, magazine, wooden grip and an open trigger guard; the rear is source-colored from the opposite original facing",
    )
