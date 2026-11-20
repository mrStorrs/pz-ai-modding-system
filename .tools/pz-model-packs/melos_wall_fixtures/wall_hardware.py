"""Source-painted metal and timber assemblies for Melos wall hardware."""

from math import cos, sin, tau
from statistics import median

from PIL import Image

from estate_tabletop.light_jukebox_m1t1 import project_front
from havenfall_fanzong_wall_art import _components
from havenfall_paintings.geometry import add_panel, finish
from havenfall_windows.geometry import store, tilespace
from model_geometry import Mesh


WALLS = {"E": -0.5, "S": -0.5, "W": 0.5, "N": 0.5}


def pose(point, facing, depth, values):
    side = facing in {"E", "W"}
    x, y, z = tilespace(point, "W" if side else "N", depth, values)
    return (-y, x, z) if side else (x, y, z)


def mesh_band(
    mesh, cx, cy, base, height, outer_a, outer_b, width, mat, inside, sides=10
):
    rims = []
    for z, radius in (
        (base, outer_a),
        (base + height, outer_b),
        (base + height, outer_b - width),
        (base, outer_a - width),
    ):
        rims.append(
            [
                (
                    cx + radius * cos(tau * i / sides),
                    cy + radius * sin(tau * i / sides),
                    z,
                )
                for i in range(sides)
            ]
        )
    for level, left in enumerate(rims):
        right = rims[(level + 1) % len(rims)]
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face(
                [left[i], left[j], right[j], right[i]], mat if level < 2 else inside
            )


def measure_case(points, wall):
    x0 = min(p[0] for p in points)
    x1 = max(p[0] for p in points)
    z0 = min(p[2] for p in points)
    z1 = max(p[2] for p in points)
    mid = (x0 + x1) / 2
    depth = 0.155 if wall < 0 else -0.155
    side = wall + depth
    low, high = sorted((wall, side))
    return min(x0, x1), max(x0, x1), z0, z1, mid, side, low, high


def vent(mesh, limits, m):
    x0, x1, z0, z1, x, depth, y0, y1 = limits
    z0 += 0.008
    z1 -= 0.008
    mesh.box(x0 + 0.010, x1 - 0.010, y0, y1 - 0.040, z0, z1, m["dark"])
    mesh.box(
        x0 + 0.002,
        x0 + 0.043,
        y0 + 0.008,
        y1 - 0.010,
        z0 - 0.003,
        z1 + 0.001,
        m["edge"],
    )
    mesh.box(
        x1 - 0.042,
        x1 - 0.001,
        y0 + 0.007,
        y1 - 0.012,
        z0 - 0.004,
        z1 - 0.001,
        m["edge"],
    )
    for z in (z0, z1 - 0.035):
        mesh.box(
            x0 + 0.025,
            x1 - 0.024,
            y0 + 0.010,
            y1 - 0.013,
            z - 0.001,
            z + 0.034,
            m["edge"],
        )
    for row in range(8):
        z = z0 + 0.049 + row * ((z1 - z0 - 0.096) / 8)
        mesh.box(
            x0 + 0.025, x1 - 0.021, y1 - 0.058, y1 - 0.017, z, z + 0.013, m["steel"]
        )


def breaker_or_meter(mesh, limits, category, m):
    x0, x1, z0, z1, x, depth, y0, y1 = limits
    height = z1 - z0
    housing = 0.48 * height
    top = z1 - 0.012
    bottom = top - housing
    side = 0.075 * (x1 - x0)
    mesh.box(x0 + side, x1 - side, y0, y1 - 0.020, bottom, top, m["steel"])
    mesh.box(
        x0 + side + 0.012,
        x1 - side - 0.013,
        y1 - 0.030,
        y1 - 0.006,
        bottom + 0.025,
        top - 0.026,
        m["print"],
    )
    if category == "Fuse":
        z = (top + bottom) / 2
        mesh.segment(
            (x, y1 - 0.010, z),
            (x, y1 + 0.022, z),
            min(0.067, housing * 0.31),
            m["edge"],
            10,
        )
        mesh.segment(
            (x, y1 + 0.019, z),
            (x, y1 + 0.027, z),
            min(0.048, housing * 0.23),
            m["glass"],
            10,
        )
    else:
        for col in range(2):
            mesh.box(
                x - 0.037 + col * 0.046,
                x - 0.007 + col * 0.046,
                y1 - 0.009,
                y1 + 0.002,
                bottom + 0.103,
                bottom + 0.144,
                m["dark"],
            )
    count = 3 if category == "Electric" else 2
    width = x1 - x0
    for i in range(count):
        pipe = x + (i - (count - 1) / 2) * width * 0.22
        radius = 0.012
        mesh.segment(
            (pipe, y1 - 0.067, z0 + 0.026 + 0.016 * i),
            (pipe, y1 - 0.067, bottom + 0.021),
            radius,
            m["dark"],
            8,
        )


def gas_meter(mesh, limits, m):
    x0, x1, z0, z1, x, depth, y0, y1 = limits
    width = x1 - x0
    high = z1 - 0.12
    low = z0 + (z1 - z0) * 0.20
    cx = x + 0.14 * width
    hub = (low + high) / 2
    mesh.box(
        cx - 0.087, cx + 0.080, y0, y1 - 0.050, hub - 0.055, hub + 0.066, m["dark"]
    )
    mesh.ellipsoid(
        cx, y1 - 0.044, hub, width * 0.29, 0.105, (high - low) * 0.41, m["steel"], 10, 5
    )
    mesh.segment(
        (cx, y1 + 0.025, hub),
        (cx, y1 + 0.067, hub),
        min(0.078, width * 0.20),
        m["edge"],
        10,
    )
    mesh.segment(
        (cx, y1 + 0.064, hub),
        (cx, y1 + 0.074, hub),
        min(0.056, width * 0.15),
        m["glass"],
        10,
    )
    pipe_y = y1 - 0.024
    bends = [
        (cx, pipe_y, hub + 0.035),
        (cx, pipe_y, high + 0.015),
        (cx - 0.061, pipe_y + 0.006, high + 0.077),
        (x0 + 0.048, pipe_y + 0.006, high + 0.042),
        (x0 + 0.047, pipe_y, hub - 0.095),
        (x0 + 0.044, pipe_y + 0.005, low),
        (x0 + 0.078, pipe_y + 0.008, z0 + 0.014),
    ]
    for a, b in zip(bends, bends[1:]):
        mesh.segment(a, b, 0.021, m["edge"], 7)
    for xx, zz in ((cx, high - 0.017), (x0 + 0.047, hub - 0.041), (x0 + 0.046, low)):
        mesh.segment(
            (xx, pipe_y, zz - 0.025), (xx, pipe_y, zz + 0.026), 0.029, m["dark"], 7
        )


def wall_lamp(mesh, visible, facing, values, wall, m):
    direction = 1 if wall < 0 else -1
    center = wall + direction * 0.207
    top = min(y for x, y in visible)
    bottom = max(y for x, y in visible)
    split = top + 0.66 * (bottom - top)
    shade = [(x, y) for x, y in visible if y < split]
    mount = [(x, y) for x, y in visible if y > split + 2]
    shade_left, shade_right = min(x for x, y in shade), max(x for x, y in shade)
    radius = (shade_right - shade_left) / 181
    shade_u = (shade_left + shade_right) / 2
    shade_v = max(y for x, y in shade) - radius * 28
    x, _, z = pose((shade_u, shade_v), facing, center, values)
    plate_u = (min(x for x, y in mount) + max(x for x, y in mount)) / 2
    plate_v = (min(y for x, y in mount) + bottom) / 2
    plate_x, _, plate_z = pose(
        (plate_u, plate_v), facing, wall + direction * 0.010, values
    )
    height = max(0.204, (shade_v - top - 0.9) / 78.383666)
    low, high = sorted((wall, wall + direction * 0.027))
    mesh.box(
        plate_x - 0.103,
        plate_x + 0.107,
        low,
        high,
        plate_z - 0.075,
        plate_z + 0.077,
        m["mount"],
    )
    mesh.segment(
        (plate_x, wall + direction * 0.014, plate_z + 0.016),
        (x, center, z + 0.019),
        0.017,
        m["mount"],
        8,
    )
    mesh.segment(
        (x, center, z + 0.007), (x, center, z + 0.60 * height), 0.013, m["mount"], 8
    )
    mesh_band(
        mesh,
        x,
        center,
        z,
        height,
        radius,
        radius * 0.58,
        0.007,
        m["fabric"],
        m["inside"],
        16,
    )
    mesh.ellipsoid(x, center, z + 0.61 * height, 0.035, 0.035, 0.058, m["glass"], 8, 3)
    for i in range(3):
        angle = tau * i / 3
        reach = radius * 0.55
        mesh.segment(
            (x, center, z + 0.58 * height),
            (x + reach * cos(angle), center + reach * sin(angle), z + 0.94 * height),
            0.008,
            m["mount"],
            6,
        )


def birdhouse(mesh, limits, wall, m):
    x0, x1, z0, z1, x, depth, y0, y1 = limits
    half = (x1 - x0) * 0.35
    left, right = x - half, x + half
    base, top = z0 + 0.009, z1 - 0.192
    front = wall + 0.213
    hole_z = top - 0.154
    radius = min(0.048, half * 0.47)
    perimeter, rim, inner = [], [], []
    for i in range(12):
        angle = tau * (i + 1.5) / 12
        dx, dz = cos(angle), sin(angle)
        reach_x = half / abs(dx) if abs(dx) > 0.001 else 100
        reach_z = (
            (top - hole_z if dz > 0 else hole_z - base) / abs(dz)
            if abs(dz) > 0.001
            else 100
        )
        reach = min(reach_x, reach_z)
        perimeter.append((x + dx * reach, front, hole_z + dz * reach))
        rim.append((x + dx * radius, front, hole_z + dz * radius))
        inner.append(
            (x + dx * radius * 0.94, front - 0.093, hole_z + dz * radius * 0.94)
        )
    rear = [(xx, wall, zz) for xx, _, zz in perimeter]
    center = (x, wall, hole_z)
    mesh.face(inner[::-1], m["dark"])
    for i in range(len(perimeter)):
        j = (i + 1) % len(perimeter)
        mesh.face([center, rear[i], rear[j]], m["mount"])
        mesh.face([perimeter[j], perimeter[i], rim[i], rim[j]], m["print"])
        mesh.face([rim[j], rim[i], inner[i], inner[j]], m["dark"])
        mesh.face([perimeter[i], perimeter[j], rear[j], rear[i]], m["print"])
    roof = Mesh()
    forward = front + 0.024
    rear_roof = wall + 0.014
    gable_z = top + 0.100
    roof.face(
        [
            (left - 0.027, rear_roof, top - 0.020),
            (left - 0.027, forward, top - 0.020),
            (right + 0.027, forward, top - 0.020),
            (right + 0.027, rear_roof, top - 0.020),
        ],
        m["mount"],
    )
    roof.face(
        [
            (left - 0.027, forward, top - 0.020),
            (x, forward, gable_z),
            (right + 0.027, forward, top - 0.020),
        ],
        m["print"],
    )
    roof.face(
        [
            (left - 0.027, rear_roof, top - 0.020),
            (right + 0.027, rear_roof, top - 0.020),
            (x, rear_roof, gable_z),
        ],
        m["mount"],
    )
    roof.face(
        [
            (left - 0.027, rear_roof, top - 0.020),
            (x, rear_roof, gable_z),
            (x, forward, gable_z),
            (left - 0.027, forward, top - 0.020),
        ],
        m["print"],
    )
    roof.face(
        [
            (x, rear_roof, gable_z),
            (right + 0.027, rear_roof, top - 0.020),
            (right + 0.027, forward, top - 0.020),
            (x, forward, gable_z),
        ],
        m["print"],
    )
    mesh.add(roof)
    mesh.box(
        x - 0.031,
        x + 0.030,
        wall + 0.002,
        wall + 0.047,
        gable_z - 0.047,
        gable_z + 0.090,
        m["mount"],
    )
    mesh.segment(
        (x, front - 0.011, hole_z - 0.082),
        (x, front + 0.069, hole_z - 0.082),
        0.012,
        m["mount"],
        6,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "melos_tiles_for_miles_pack":
        return None
    facing = props["Facing"]
    wall = WALLS[facing]
    category = props.get("GroupName", "")
    raw = [
        (x + 0.5, y + 0.5)
        for x in range(image.width)
        for y in range(image.height)
        if image.getpixel((x, y))[3] >= 175
    ]
    depth = wall + (0.1 if wall < 0 else -0.1)
    pts = [pose(point, facing, depth, values) for point in raw]
    palette = {
        "edge": (131, 133, 123),
        "steel": (173, 175, 169),
        "dark": (49, 53, 51),
        "print": (108, 119, 108),
        "glass": (180, 185, 175),
        "fabric": (199, 181, 155),
        "inside": (153, 134, 110),
        "mount": (111, 96, 64),
    }
    case_tints = [image.getpixel((int(x), int(y)))[:3] for x, y in raw]
    actual = tuple(round(median(rgb[c] for rgb in case_tints)) for c in range(3))
    palette["print"] = actual
    if name.startswith("melos_tiles_gardencenter_"):
        palette["mount"] = (103, 47, 42)
    if category == "Gas Counter":
        palette["steel"] = (112, 119, 116)
        palette["edge"] = (101, 107, 104)
    if category == "Fuse":
        palette["steel"] = tuple(min(220, c + 21) for c in actual)
    mats = {
        k: store(images, "melos_hardware_" + k, Image.new("RGBA", (1, 1), (*rgb, 255)))
        for k, rgb in palette.items()
    }
    limits = measure_case(pts, wall)
    mesh = Mesh()
    is_lamp = name.startswith("melos_tiles_random_props_02_")
    if category == "Small Air":
        vent(mesh, limits, mats)
        desc = "Screw-mounted vent with a recessed intake and separate louvers."
    elif category == "Gas Counter":
        gas_meter(mesh, limits, mats)
        desc = "Wall-mounted gas meter with a rounded housing, separate gauge and supported bent piping."
    elif category in {"Electric", "Fuse"}:
        breaker_or_meter(mesh, limits, category, mats)
        desc = "Wall mounted utility case with a projecting face and supported conduit."
    elif name.startswith("melos_tiles_gardencenter_"):
        birdhouse(mesh, limits, wall, mats)
        desc = "Wall-mounted red timber birdhouse with a recessed round entry, gabled roof and projecting perch."
    elif is_lamp:
        wall_lamp(mesh, raw, facing, values, wall, mats)
        desc = "Mounted lamp with a physical arm, bulb and open tapered shade."
    else:
        # The remaining artwork is mounted directly against the wall in the original.
        projection = "E" if facing in {"W", "E"} else "S"
        printed = store(images, "melos_fixture_ink", finish(image, projection))
        shadow = mats["dark"]
        thickness = 0.065 if name.startswith("melos_tiles_wall_deco_") else 0.103
        shape = _components(image)
        front = wall + thickness if wall < 0 else wall
        back = wall if wall < 0 else wall - thickness
        add_panel(
            mesh,
            shape,
            name,
            values,
            projection,
            front,
            back,
            printed,
            shadow,
            image.size,
        )
        return (
            mesh,
            "Wall-seated sculpted fixture with finite frame, original front detail and closed backing.",
        )
    if facing in {"W", "E"}:
        mesh = mesh.transformed(-90)
    if not is_lamp:
        texture = Image.new("RGBA", (128, 256), (*actual, 255))
        texture.alpha_composite(image, (values[4], values[5]))
        print_key = store(images, "melos_fixture_art", texture)
        mesh = project_front(
            mesh, print_key, {mats["dark"], mats["glass"], mats["steel"]}
        )
    return mesh, desc
