"""Source-shaped Ro-Miku counter with a real double louver-door front."""

import math
import statistics
from PIL import Image
from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {
    "robin_cooking01_9": "N",
    "robin_cooking01_11": "E",
    "robin_cooking01_13": "S",
    "robin_cooking01_15": "W",
}
PREFIX = "estate_black_middle_counter_"
CANVAS = (128, 256)
PADDED = (130, 258)
K = 78.383666
CAMERA = (0.519615, 0.69282, 0.5)
BASE_BOUNDS = (-0.5131001, 0.5071001, -0.1220761, 0.4582760)
BODY_BOTTOM = 0.060
BODY_TOP = 0.779
COUNTER_BOTTOM = 0.775
COUNTER_TOP = 0.877
FRONT_Y = BASE_BOUNDS[2]
FRAME = {
    "default": (-0.4406, 0.46565, 0.1123, 0.7374),
    "S": (-0.43594, 0.47031, 0.09942, 0.72455),
}
FRAME_WIDTH = 0.031
CENTER_GAP = 0.026
SLAT_COUNT = 12
FACING_TRANSFORM = {
    "N": (0, 0.0, 0.0),
    "E": (90, 0.0, -0.0062),
    "S": (180, -0.0070, 0.0),
    "W": (270, 0.0, -0.0158),
}
COMMON_PROPS = {
    "BlocksPlacement": "",
    "CanBreak": "",
    "CanScrap": "",
    "ContainerPosition": "Low",
    "CustomName": "Counter",
    "GenericCraftingSurface": "true",
    "GroupName": "Ro-Miku MK-BCM",
    "IsLow": "",
    "IsMoveAble": "",
    "IsTable": "",
    "Material": "Wood",
    "Material2": "Nails",
    "PickUpWeight": "50",
    "Surface": "35",
    "container": "counter",
    "solidtrans": "",
}


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _transform(p, facing):
    degrees, dx, dy = FACING_TRANSFORM[facing]
    angle = math.radians(degrees)
    x, y, z = p
    return (
        x * math.cos(angle) - y * math.sin(angle) + dx,
        x * math.sin(angle) + y * math.cos(angle) + dy,
        z,
    )


def _source_uv(p):
    x, y, z = p
    u = max(0.0, min(127.0, 64 + 64 * (x - y)))
    v = max(0.0, min(255.0, 224 + 32 * (x + y) - K * z))
    return ((u + 1) / 129, (v + 1) / 257)


def _face(mesh, points, material, normal, uv=None):
    points = list(points)
    uv = list(uv) if uv is not None else None
    cross = _cross(points[0], points[1], points[2])
    if sum(cross[i] * normal[i] for i in range(3)) < 0:
        points.reverse()
        if uv is not None:
            uv.reverse()
    mesh.face(points, material, uv)


def _solid(rgb, name, images):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _palette(source_art, images):
    keys = {
        "body": PREFIX + "body_finish",
        "teal": PREFIX + "door_finish",
        "top_edge": PREFIX + "counter_edge",
    }
    if all(key in images for key in keys.values()):
        return {
            name: tuple(images[key].getpixel((0, 0))[:3]) for name, key in keys.items()
        }
    body, teal, greys = [], [], []
    for name in ("robin_cooking01_11", "robin_cooking01_13"):
        values, art = source_art[name]
        for y in range(art.height):
            for x in range(art.width):
                r, g, b, a = art.getpixel((x, y))
                if a < 200:
                    continue
                if g > r + 28 and b > r + 28 and g > 75 and b > 75:
                    teal.append((r, g, b))
                if max(r, g, b) < 65 and max(r, g, b) - min(r, g, b) < 16:
                    body.append((r, g, b))
                if 95 <= r <= 155 and abs(r - g) < 8 and abs(g - b) < 8:
                    greys.append((r, g, b))

    def median_color(colors, fallback):
        return (
            tuple(round(statistics.median(p[i] for p in colors)) for i in range(3))
            if colors
            else fallback
        )

    colors = {
        "body": median_color(body, (29, 29, 28)),
        "teal": median_color(teal, (58, 155, 150)),
        "top_edge": median_color(greys, (134, 134, 134)),
    }
    for name, key in keys.items():
        images[key] = Image.new("RGBA", (8, 8), colors[name] + (255,))
    return colors


def _source_map(name, values, art, images, base):
    key = PREFIX + name + "_source"
    if key in images:
        return key
    full = Image.new("RGBA", CANVAS, tuple(base) + (255,))
    full.alpha_composite(art.convert("RGBA"), (values[4], values[5]))
    padded = Image.new("RGBA", PADDED, tuple(base) + (255,))
    padded.alpha_composite(full, (1, 1))
    images[key] = padded
    return key


def _box(
    mesh,
    bounds,
    material,
    facing,
    *,
    source_key=None,
    visible_source=True,
    front_facing=None,
    label="box",
):
    x0, x1, y0, y1, z0, z1 = bounds
    source_start = len(mesh.faces)
    faces = (
        ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], (0, 0, 1), "top"),
        (
            [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
            (0, 0, -1),
            "bottom",
        ),
        ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], (1, 0, 0), "x_plus"),
        (
            [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)],
            (-1, 0, 0),
            "x_minus",
        ),
        ([(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], (0, 1, 0), "y_plus"),
        (
            [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
            (0, -1, 0),
            "y_minus",
        ),
    )
    degrees = FACING_TRANSFORM[facing][0]
    angle = math.radians(degrees)
    for points, local_normal, side in faces:
        world = [_transform(p, facing) for p in points]
        normal = (
            local_normal[0] * math.cos(angle) - local_normal[1] * math.sin(angle),
            local_normal[0] * math.sin(angle) + local_normal[1] * math.cos(angle),
            local_normal[2],
        )
        mapped = source_key is not None and (
            side == "y_minus"
            if front_facing
            else visible_source and sum(normal[i] * CAMERA[i] for i in range(3)) > 0.05
        )
        key = source_key if mapped else material
        if mapped:
            if front_facing:
                anchors = [
                    _transform((p[0], FRONT_Y, p[2]), front_facing) for p in points
                ]
            else:
                anchors = world
            uv = [_source_uv(p) for p in anchors]
        else:
            uv = None
        _face(mesh, world, key, normal, uv)
    mesh.authored_parts.append((label, source_start, len(mesh.faces)))


def _frame_shell(mesh, facing, source_key, front_facing):
    x0, x1, z0, z1 = FRAME.get(facing, FRAME["default"])
    front = FRONT_Y - 0.006
    back = FRONT_Y + 0.030
    gap = CENTER_GAP / 2
    xl0, xl1 = x0 + FRAME_WIDTH + 0.006, -gap - 0.003
    xr0, xr1 = gap + 0.003, x1 - FRAME_WIDTH - 0.006
    zo0, zo1 = z0 + FRAME_WIDTH + 0.008, z1 - FRAME_WIDTH - 0.008
    xs = (x0, xl0, xl1, xr0, xr1, x1)
    zs = (z0, zo0, zo1, z1)
    occupied = {(i, j) for i in range(len(xs) - 1) for j in range(len(zs) - 1)}
    occupied.remove((1, 1))
    occupied.remove((3, 1))
    start = len(mesh.faces)
    for i, j in sorted(occupied):
        xa, xb, za, zb = xs[i], xs[i + 1], zs[j], zs[j + 1]
        for y, normal in ((front, (0, -1, 0)), (back, (0, 1, 0))):
            points = [(xa, y, za), (xb, y, za), (xb, y, zb), (xa, y, zb)]
            world = [_transform(p, facing) for p in points]
            uv = (
                [_source_uv(_transform((p[0], FRONT_Y, p[2]), facing)) for p in points]
                if normal[1] < 0
                else None
            )
            _face(
                mesh,
                world,
                source_key if uv is not None else PREFIX + "door_finish",
                _rotated_normal(normal, facing),
                uv,
            )
    for i, j in sorted(occupied):
        xa, xb, za, zb = xs[i], xs[i + 1], zs[j], zs[j + 1]
        edges = (
            (
                j == 0 or (i, j - 1) not in occupied,
                [(xa, front, za), (xb, front, za), (xb, back, za), (xa, back, za)],
                (0, 0, -1),
            ),
            (
                i == len(xs) - 2 or (i + 1, j) not in occupied,
                [(xb, front, za), (xb, front, zb), (xb, back, zb), (xb, back, za)],
                (1, 0, 0),
            ),
            (
                j == len(zs) - 2 or (i, j + 1) not in occupied,
                [(xa, front, zb), (xa, back, zb), (xb, back, zb), (xb, front, zb)],
                (0, 0, 1),
            ),
            (
                i == 0 or (i - 1, j) not in occupied,
                [(xa, front, za), (xa, back, za), (xa, back, zb), (xa, front, zb)],
                (-1, 0, 0),
            ),
        )
        for boundary, points, normal in edges:
            if boundary:
                world = [_transform(p, facing) for p in points]
                _face(
                    mesh, world, PREFIX + "door_finish", _rotated_normal(normal, facing)
                )
    mesh.authored_parts.append(("double_door_frame_shell", start, len(mesh.faces)))
    return ((xl0, xl1, zo0, zo1), (xr0, xr1, zo0, zo1))


def _rotated_normal(normal, facing):
    angle = math.radians(FACING_TRANSFORM[facing][0])
    return (
        normal[0] * math.cos(angle) - normal[1] * math.sin(angle),
        normal[0] * math.sin(angle) + normal[1] * math.cos(angle),
        normal[2],
    )


def _add_door(mesh, facing, source_key, front_facing):
    _, _, z0, z1 = FRAME.get(facing, FRAME["default"])
    # Closed twin door panels sit inside a shallow recessed frame. Their front face
    # samples the actual source artwork while the louvers and frame have real volume.
    panel_rects = _frame_shell(mesh, facing, source_key, front_facing)
    panel_y0, panel_y1 = FRONT_Y - 0.004, FRONT_Y + 0.028
    for index, (left, right, panel_z0, panel_z1) in enumerate(panel_rects):
        bounds = (
            left + 0.003,
            right - 0.003,
            panel_y0,
            panel_y1,
            panel_z0 + 0.003,
            panel_z1 - 0.003,
        )
        _box(
            mesh,
            bounds,
            PREFIX + "body_finish",
            facing,
            source_key=source_key,
            front_facing=front_facing,
            label=f"louvered_door_{index}",
        )
        hinge_x = left if index == 0 else right
        for hinge, zc in enumerate((0.23, 0.59)):
            _box(
                mesh,
                (
                    hinge_x - 0.004,
                    hinge_x + 0.004,
                    FRONT_Y - 0.004,
                    panel_y1 - 0.001,
                    zc - 0.031,
                    zc + 0.031,
                ),
                PREFIX + "body_finish",
                facing,
                label=f"door_{index}_hinge_{hinge}",
            )
        # Twelve thin, finite slats per panel reproduce the repeated horizontal vent ribs.
        low, high = panel_z0 + 0.025, panel_z1 - 0.025
        for slat in range(SLAT_COUNT):
            z = low + (high - low) * (slat + 0.5) / SLAT_COUNT
            slat_bounds = (
                left + 0.012,
                right - 0.012,
                panel_y0 - 0.001,
                panel_y0 + 0.003,
                z - 0.0045,
                z + 0.0045,
            )
            _box(
                mesh,
                slat_bounds,
                PREFIX + "body_finish",
                facing,
                source_key=source_key,
                front_facing=front_facing,
                label=f"door_{index}_vent_{slat}",
            )
        # Small inner-edge pulls are placed near the source's two upper handles.
        handle_x = right - 0.018 if index == 0 else left + 0.018
        handle = (
            handle_x - 0.012,
            handle_x + 0.012,
            panel_y0 - 0.008,
            panel_y0 + 0.003,
            0.575,
            0.623,
        )
        _box(
            mesh,
            handle,
            PREFIX + "door_finish",
            facing,
            source_key=source_key,
            front_facing=front_facing,
            label=f"door_handle_{index}",
        )


def _make_one(name, facing, values, art, images, source_art):
    palette = _palette(source_art, images)
    source_key = _source_map(name, values, art, images, palette["body"])
    body_key = PREFIX + "body_finish"
    edge_key = PREFIX + "counter_edge"
    mesh = Mesh()
    mesh.authored_parts = []
    x0, x1, y0, y1 = BASE_BOUNDS
    # Grounded toe plinth, carcass and a separate thick counter cap with slight structural overlaps.
    _box(
        mesh,
        (x0 + 0.012, x1 - 0.012, y0 + 0.012, y1 - 0.012, 0.0, 0.082),
        body_key,
        facing,
        source_key=source_key,
        label="grounded_toe_plinth",
    )
    _box(
        mesh,
        (x0, x1, y0, y1, BODY_BOTTOM, BODY_TOP),
        body_key,
        facing,
        source_key=source_key,
        label="closed_carcass",
    )
    _box(
        mesh,
        (x0 - 0.002, x1 + 0.002, y0 - 0.002, y1 + 0.002, COUNTER_BOTTOM, COUNTER_TOP),
        edge_key,
        facing,
        source_key=source_key,
        label="countertop_cap",
    )
    front_facing = facing if facing in {"E", "S"} else "S"
    door_name = next(n for n, side in NAMES.items() if side == front_facing)
    door_key = _source_map(door_name, *source_art[door_name], images, palette["body"])
    _add_door(mesh, facing, door_key, front_facing)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds 5000 triangles")
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = NAMES[name]
    if props != COMMON_PROPS | {"Facing": facing}:
        raise ValueError(f"Unexpected source properties for {name}")
    if source_art is None or name not in source_art:
        raise ValueError(f"Exact source art is required for {name}")
    source_values, source = source_art[name]
    if (
        list(values) != list(source_values)
        or list(values[4:])
        != {
            "robin_cooking01_9": [0, 136, 128, 256],
            "robin_cooking01_11": [1, 125, 128, 256],
            "robin_cooking01_13": [20, 125, 128, 256],
            "robin_cooking01_15": [23, 136, 128, 256],
        }[name]
    ):
        raise ValueError(f"Source packing changed for {name}")
    mesh = _make_one(name, facing, values, source, images, source_art)
    return (
        mesh,
        "floor-supported Ro-Miku counter with opaque carcass, thick light worktop, inset twin louvered doors, turquoise outer/middle rails and two pulls; original per-facing coordinates retained",
    )
