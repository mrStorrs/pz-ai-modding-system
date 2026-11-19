"""Source-matched open and closed community safe models."""

import math
from collections import Counter

from PIL import Image

from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = tuple(f"DylansRandomFurniture02_{i}" for i in (24, 25, 26, 27))
PREFIX = "community_safes_"
CAMERA = (0.64, 0.64, 0.52)
SURFACE_SUPPORT_Z = 34.0 / 96.0 * math.sqrt(6.0)
ROTATION = {
    "DylansRandomFurniture02_24": 270,
    "DylansRandomFurniture02_25": 0,
    "DylansRandomFurniture02_26": 0,
    "DylansRandomFurniture02_27": 270,
}
PROPS = {
    f"DylansRandomFurniture02_{i}": {
        "BlocksPlacement": "",
        "CanScrap": "",
        "CustomName": "Safe",
        "Facing": facing,
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "IsTableTop": "",
        "Material": "Electric",
        "Material2": "Mechanical",
        "PickUpWeight": "50",
        "Surface": "34",
        "solidtrans": "",
    }
    for i, facing in ((24, "S"), (25, "E"), (26, "N"), (27, "W"))
}

PROFILE = {
    "DylansRandomFurniture02_24": (
        0.50,
        0.43,
        0.366,
        0.078125,
        0.1015625,
        SURFACE_SUPPORT_Z,
        (33 / 78.383666) / 0.366,
        (0.65625, 0.375 / 0.43),
    ),
    "DylansRandomFurniture02_25": (
        0.50,
        0.43,
        0.49,
        0.1171875,
        0.1015625,
        SURFACE_SUPPORT_Z,
        (33 / 78.383666) / 0.49,
        (0.34375 / 0.50, 0.34375 / 0.43),
    ),
    "DylansRandomFurniture02_26": (
        0.57,
        0.52,
        0.425,
        0.053,
        0.123,
        SURFACE_SUPPORT_Z,
        0.98,
        (0.90, 0.90),
    ),
    "DylansRandomFurniture02_27": (
        0.57,
        0.52,
        0.437,
        0.0724,
        0.1156,
        SURFACE_SUPPORT_Z,
        0.96,
        (0.87, 0.87),
    ),
}


def _median(image, predicate=None, default=(80, 80, 80)):
    channels = [[], [], []]
    for r, g, b, a in image.getdata():
        if a < 96 or (predicate and not predicate(r, g, b)):
            continue
        for c, value in enumerate((r, g, b)):
            channels[c].append(value)
    if not channels[0]:
        return default
    return tuple(sorted(channel)[len(channel) // 2] for channel in channels)


def _materials(name, source_art, images):
    values, source = source_art[name]
    pixels = [p[:3] for p in source.getdata() if p[3] >= 192]
    top = Counter(
        source.getpixel((x, y))[:3]
        for y in range(min(12, source.height))
        for x in range(source.width)
        if source.getpixel((x, y))[3] >= 192
    ).most_common(1)[0][0]
    side = Counter(pixels).most_common(1)[0][0]
    closed = name.endswith(("_26", "_27"))
    front = (
        Counter(p for p in pixels if 25 < max(p) < max(top) - 5).most_common(1)[0][0]
        if closed
        else side
    )
    brass = _median(
        source,
        lambda r, g, b: min(r, g) > b * 1.15
        and r > 100
        and g > 90
        and 0.8 * g < r < 1.25 * g,
        (165, 160, 112),
    )
    a = math.radians(ROTATION[name])
    front_shade = 0.65 + 0.35 * max(0, -0.3 * math.sin(a) + 0.4 * math.cos(a))
    colors = {
        "source": top,
        "neutral": side,
        "metal": tuple(round(c / (0.65 + 0.35 * 0.8660254)) for c in top),
        "silver": (
            tuple(
                min(245, round(c / 0.79))
                for c in _median(
                    source,
                    lambda r, g, b: min(r, g, b) > 115
                    and max(r, g, b) - min(r, g, b) < 35,
                    (180, 185, 190),
                )
            )
            if closed
            else tuple(
                min(245, round(c / (0.65 + 0.35 * 0.8660254) * 1.2)) for c in top
            )
        ),
        "dark": tuple(
            min(245, round(c / front_shade))
            for c in (
                front
                if closed
                else _median(source, lambda r, g, b: max(r, g, b) < 110, (80, 80, 87))
            )
        ),
        "brass": tuple(min(245, round(c / 0.8)) for c in brass),
    }
    pale = _median(
        source,
        lambda r, g, b: r > 175 and g > 170 and min(r, g) > b * 1.1,
        (205, 200, 175),
    )
    images[PREFIX + "contents_" + name.lower()] = Image.new(
        "RGBA", (1, 1), tuple(min(250, round(c / front_shade)) for c in pale) + (255,)
    )
    keys = []
    for role in ("source", "neutral", "metal", "silver", "dark", "brass"):
        key = PREFIX + role + "_" + name.lower()
        images[key] = Image.new("RGBA", (1, 1), colors[role] + (255,))
        keys.append(key)
    return tuple(keys)


def _rot(point, angle, profile):
    x, y, z = point
    w, d, h, dx, dy, dz, zs, xy_scale = profile
    x *= xy_scale[0]
    y *= xy_scale[1]
    theta = math.radians(angle)
    c, s = math.cos(theta), math.sin(theta)
    return (c * x - s * y + dx, s * x + c * y + dy, dz + z * zs)


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _face(mesh, points, desired, angle, profile, materials):
    if sum(_normal(points)[i] * desired[i] for i in range(3)) < 0:
        points = list(reversed(points))
    world = [_rot(p, angle, profile) for p in points]
    mesh.face(world, materials[2], [(0.5, 0.5)] * len(world))


def _box(mesh, bounds, material_name, desired_mat, angle, profile, materials):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    _, _, metal, silver, dark, brass = materials
    key = {"metal": metal, "silver": silver, "dark": dark, "brass": brass}.get(
        material_name, metal
    )
    if desired_mat:
        key += "_" + desired_mat
    m = list(materials)
    m[2] = key
    for pts, n in (
        ((a, d, c, b), (0, 0, -1)),
        ((e, f, g, h), (0, 0, 1)),
        ((a, b, f, e), (0, -1, 0)),
        ((d, h, g, c), (0, 1, 0)),
        ((a, e, h, d), (-1, 0, 0)),
        ((b, c, g, f), (1, 0, 0)),
    ):
        _face(mesh, pts, n, angle, profile, m)


def _cylinder_y(
    mesh, x, y0, y1, z, r, material_name, angle, profile, materials, sides=12
):
    _, _, metal, silver, dark, brass = materials
    key = {"metal": metal, "silver": silver, "dark": dark, "brass": brass}[
        material_name
    ]
    if material_name == "dark":
        key += "_dial"
    m = list(materials)
    m[2] = key
    sx, sy = profile[-1]
    zs = profile[-2]
    radius = r * math.sqrt(sx * sy)
    rx, rz = radius / sx, radius / zs
    ring0 = [
        (
            x + rx * math.cos(i * math.tau / sides),
            y0,
            z + rz * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    ring1 = [
        (
            x + rx * math.cos(i * math.tau / sides),
            y1,
            z + rz * math.sin(i * math.tau / sides),
        )
        for i in range(sides)
    ]
    _face(mesh, ring0, (0, -1, 0), angle, profile, m)
    _face(mesh, ring1, (0, 1, 0), angle, profile, m)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh,
            [ring0[i], ring0[j], ring1[j], ring1[i]],
            (
                math.cos((i + 0.5) * math.tau / sides),
                0,
                math.sin((i + 0.5) * math.tau / sides),
            ),
            angle,
            profile,
            m,
        )


def _open_door(mesh, angle, profile, materials, door_top):
    materials = list(materials)
    materials[2] += "_door"
    root = (0.215, 0.215)
    sx, sy = profile[-1]
    norm = math.hypot(1 / sx, 1 / sy)
    tangent = (1 / sx / norm, 1 / sy / norm, 0)
    normal = (-1 / sx / norm, 1 / sy / norm, 0)
    length = 0.39
    thickness = 0.024
    z0 = 0.025
    z1 = door_top

    def point(s, t, z):
        return (
            root[0] + tangent[0] * s + normal[0] * t,
            root[1] + tangent[1] * s + normal[1] * t,
            z,
        )

    p0, p1 = point(0, 0, z0), point(length, 0, z0)
    q0, q1 = point(0, thickness, z0), point(length, thickness, z0)
    p0t, p1t = point(0, 0, z1), point(length, 0, z1)
    q0t, q1t = point(0, thickness, z1), point(length, thickness, z1)
    outside = [q0, q1, q1t, q0t]
    inside = [
        point(0.19, thickness, 0.13),
        point(0.285, thickness, 0.13),
        point(0.285, thickness, 0.265),
        point(0.19, thickness, 0.265),
    ]
    recessed = [
        point(0.19, thickness - 0.008, 0.13),
        point(0.285, thickness - 0.008, 0.13),
        point(0.285, thickness - 0.008, 0.265),
        point(0.19, thickness - 0.008, 0.265),
    ]
    for i in range(4):
        j = (i + 1) % 4
        _face(
            mesh,
            [outside[i], outside[j], inside[j], inside[i]],
            normal,
            angle,
            profile,
            materials,
        )
        wall = tuple(-a for a in _normal([inside[i], inside[j], recessed[j]]))
        _face(
            mesh,
            [inside[i], inside[j], recessed[j], recessed[i]],
            wall,
            angle,
            profile,
            materials,
        )
    insert = list(materials)
    insert[2] += "_insert"
    _face(mesh, recessed, normal, angle, profile, insert)
    _face(
        mesh, [p1, p0, p0t, p1t], (-normal[0], -normal[1], 0), angle, profile, materials
    )
    _face(
        mesh,
        [p0, q0, q0t, p0t],
        (-tangent[0], -tangent[1], 0),
        angle,
        profile,
        materials,
    )
    _face(mesh, [q1, p1, p1t, q1t], tangent, angle, profile, materials)
    _face(mesh, [p0, p1, q1, q0], (0, 0, -1), angle, profile, materials)
    _face(mesh, [p0t, q0t, q1t, p1t], (0, 0, 1), angle, profile, materials)
    materials[2] = materials[2].removesuffix("_door")
    hx, hy = root[0] + normal[0] * 0.008, root[1] + normal[1] * 0.008
    hinge_levels = (0.07, 0.275) if door_top < 0.38 else (0.08, 0.33)
    for z in hinge_levels:
        _cylinder_z(
            mesh, hx, hy, z, z + 0.055, 0.012, "silver", angle, profile, materials, 8
        )


def _cylinder_z(
    mesh, x, y, z0, z1, r, material_name, angle, profile, materials, sides=8
):
    _, _, metal, silver, dark, brass = materials
    key = {"metal": metal, "silver": silver, "dark": dark, "brass": brass}[
        material_name
    ]
    m = list(materials)
    m[2] = key
    sx, sy = profile[-1]
    radius = r * math.sqrt(sx * sy)
    rx, ry = radius / sx, radius / sy
    low = [
        (
            x + rx * math.cos(i * math.tau / sides),
            y + ry * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    high = [
        (
            x + rx * math.cos(i * math.tau / sides),
            y + ry * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    _face(mesh, low, (0, 0, -1), angle, profile, m)
    _face(mesh, high, (0, 0, 1), angle, profile, m)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh,
            [low[i], low[j], high[j], high[i]],
            (
                math.cos((i + 0.5) * math.tau / sides),
                math.sin((i + 0.5) * math.tau / sides),
                0,
            ),
            angle,
            profile,
            m,
        )


def _octagonal_shell(mesh, w, d, h, bevel, angle, profile, materials, name):
    x0, x1 = -w / 2, w / 2
    y0, y1 = -d / 2, d / 2
    ring = [
        (x0 + bevel, y0),
        (x1 - bevel, y0),
        (x1, y0 + bevel),
        (x1, y1 - bevel),
        (x1 - bevel, y1),
        (x0 + bevel, y1),
        (x0, y1 - bevel),
        (x0, y0 + bevel),
    ]
    _face(
        mesh,
        [(x, y, 0) for x, y in reversed(ring)],
        (0, 0, -1),
        angle,
        profile,
        materials,
    )
    _face(mesh, [(x, y, h) for x, y in ring], (0, 0, 1), angle, profile, materials)
    for i, (x, y) in enumerate(ring):
        nx, ny = ring[(i + 1) % len(ring)]
        desired = ((x + nx) / 2, (y + ny) / 2, 0)
        _face(
            mesh,
            [(x, y, 0), (nx, ny, 0), (nx, ny, h), (x, y, h)],
            desired,
            angle,
            profile,
            materials,
        )


def _build_open(name, materials):
    mesh = Mesh()
    w, d, h = 0.50, 0.43, PROFILE[name][2]
    angle = ROTATION[name]
    profile = PROFILE[name]
    x0, x1 = -w / 2, w / 2
    y0, y1 = -d / 2, d / 2
    _box(
        mesh,
        (x0, x0 + 0.04, y0, y1, 0, h),
        "metal",
        "case_left",
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (x1 - 0.04, x1, y0, y1, 0, h),
        "metal",
        "case_right",
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (x0 + 0.039, x1 - 0.039, y0, y1, 0, 0.035),
        "metal",
        "case_bottom",
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (x0 + 0.039, x1 - 0.039, y0, y1, h - 0.035, h),
        "metal",
        "case_top",
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (x0 + 0.039, x1 - 0.039, y0, y0 + 0.04, 0.034, h - 0.034),
        "metal",
        "case_back",
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (x0 + 0.02, x0 + 0.052, y1 - 0.045, y1 + 0.006, 0.018, h - 0.02),
        "metal",
        "frame",
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (x1 - 0.052, x1 - 0.02, y1 - 0.045, y1 + 0.006, 0.018, h - 0.02),
        "metal",
        "frame",
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (x0 + 0.019, x1 - 0.019, y1 - 0.045, y1 + 0.006, 0.018, 0.042),
        "metal",
        "frame",
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (x0 + 0.019, x1 - 0.019, y1 - 0.045, y1 + 0.006, h - 0.04, h - 0.02),
        "metal",
        "frame",
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (-0.024, -0.006, -0.175, 0.16, 0.075, h - 0.055),
        "metal",
        None,
        angle,
        profile,
        materials,
    )
    drawer_levels = (
        (0.045, 0.101, 0.157, 0.213) if h < 0.4 else (0.075, 0.151, 0.227, 0.303)
    )
    for z in (a + 0.02 for a in drawer_levels):
        _box(
            mesh,
            (-0.004, 0.211, -0.15, 0.171, z, z + 0.008),
            "silver",
            "tray",
            angle,
            profile,
            materials,
        )
        _box(
            mesh,
            (-0.004, 0.211, 0.148, 0.184, z + 0.008, z + 0.045),
            "metal",
            "drawer",
            angle,
            profile,
            materials,
        )
        _cylinder_y(
            mesh,
            0.164,
            0.183,
            0.194,
            z + 0.036,
            0.007,
            "brass",
            angle,
            profile,
            materials,
            8,
        )
    _box(
        mesh,
        (-0.18, -0.025, 0.12, 0.198, 0.145, 0.15),
        "silver",
        None,
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (-0.16, -0.04, 0.14, 0.195, 0.15, min(h - 0.14, 0.35)),
        "dark",
        None,
        angle,
        profile,
        materials,
    )
    _box(
        mesh,
        (-0.169, -0.092, 0.12, 0.195, 0.035, 0.15),
        "silver",
        "contents",
        angle,
        profile,
        materials,
    )
    fixture_top = h - 0.039
    fixture_bottom = fixture_top - 0.050
    _box(
        mesh,
        (-0.14, 0.12, 0.12, 0.20, fixture_bottom, fixture_top),
        "brass",
        None,
        angle,
        profile,
        materials,
    )
    _cylinder_y(
        mesh,
        -0.016,
        0.195,
        0.21,
        fixture_top - 0.012,
        0.014,
        "silver",
        angle,
        profile,
        materials,
        10,
    )
    door_top = h - 0.016
    _open_door(mesh, angle, profile, materials, door_top)
    return mesh


def _build_closed(name, materials):
    mesh = Mesh()
    w, d, h = 0.57, 0.52, PROFILE[name][2]
    angle = ROTATION[name]
    profile = PROFILE[name]
    _octagonal_shell(mesh, w, d, h, 0.018, angle, profile, materials, name)
    _box(
        mesh,
        (-0.255, 0.255, 0.254, 0.276, 0.025, h - 0.025),
        "dark",
        None,
        angle,
        profile,
        materials,
    )
    dial_x = 0.06 if name.endswith("_26") else -0.15
    dial_z = 0.23 if name.endswith("_26") else 0.26
    _cylinder_y(
        mesh, dial_x, 0.276, 0.312, dial_z, 0.044, "dark", angle, profile, materials, 16
    )
    _cylinder_y(
        mesh,
        dial_x,
        0.310,
        0.320,
        dial_z,
        0.012,
        "silver",
        angle,
        profile,
        materials,
        10,
    )
    _cylinder_y(
        mesh,
        dial_x + 0.055,
        0.273,
        0.326,
        dial_z - 0.018,
        0.012,
        "silver",
        angle,
        profile,
        materials,
        10,
    )
    return mesh


def _finish(mesh, name, images, materials):
    top = images[materials[0]].getpixel((0, 0))[:3]
    side = images[materials[1]].getpixel((0, 0))[:3]
    closed = name.endswith(("_26", "_27"))
    angle = math.radians(ROTATION[name])
    c, s = math.cos(angle), math.sin(angle)
    result = []
    for ps, key, uv in mesh.faces:
        nn = _normal(ps)
        length = math.sqrt(sum(n * n for n in nn))
        n = tuple(a / length for a in nn)
        local = (c * n[0] + s * n[1], -s * n[0] + c * n[1], n[2])
        shade = 0.65 + 0.35 * max(0, 0.3 * n[0] + 0.4 * n[1] + 0.8660254 * n[2])
        visible = sum(n[i] * CAMERA[i] for i in range(3)) > 0
        if "_case_" in key:
            role = key.split("_case_")[-1]
            interior = (
                (role == "left" and local[0] > 0.8)
                or (role == "right" and local[0] < -0.8)
                or (role == "top" and local[2] < -0.8)
                or (role == "back" and local[1] > 0.8)
            )
            if interior:
                rgb = tuple(
                    round(a * 0.55) for a in images[materials[2]].getpixel((0, 0))[:3]
                )
            elif visible and n[2] > 0.8:
                rgb = tuple(round(a / shade) for a in top)
            elif visible and local[1] > 0.8:
                rgb = tuple(min(245, round(a * 1.03 / shade)) for a in top)
            elif visible:
                rgb = tuple(round(a / shade) for a in side)
            else:
                rgb = images[materials[2]].getpixel((0, 0))[:3]
        elif key.endswith("_frame"):
            rgb = tuple(
                min(245, round(a * 1.03 / (0.65 + 0.35 * (0.3 * (-s) + 0.4 * c))))
                for a in top
            )
        elif key.endswith("_drawer"):
            rgb = tuple(
                min(245, round(a * 1.03 / (0.65 + 0.35 * (0.3 * (-s) + 0.4 * c))))
                for a in side
            )
        elif key.endswith("_tray"):
            rgb = (
                tuple(round(a * 0.5) for a in images[materials[2]].getpixel((0, 0))[:3])
                if n[2] < -0.9
                else images[materials[3]].getpixel((0, 0))[:3]
            )
        elif key.endswith("_dial"):
            rgb = tuple(
                round(c * 0.55) for c in images[materials[4]].getpixel((0, 0))[:3]
            )
        elif key.endswith("_contents"):
            rgb = images[PREFIX + "contents_" + name.lower()].getpixel((0, 0))[:3]
        elif key.endswith("_door_insert"):
            rgb = tuple(min(245, round(a / shade)) for a in (113, 112, 120))
        elif key.endswith("_door"):
            rgb = tuple(round(a / 0.823241) for a in (166, 165, 173))
        elif key == materials[2]:
            if closed and visible:
                target = top if n[2] > 0.8 else side
                rgb = tuple(round(a / shade) for a in target)
            else:
                rgb = images[key].getpixel((0, 0))[:3]
        else:
            rgb = images[key].getpixel((0, 0))[:3]
        rgb = tuple(max(0, min(250, round(a))) for a in rgb)
        paint = PREFIX + name + "_" + "_".join(map(str, rgb))
        images[paint] = Image.new("RGBA", (1, 1), rgb + (255,))
        result.append((ps, paint, [(0.5, 0.5)] * len(ps)))
    mesh.faces = result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != PROPS[name]:
        raise ValueError(f"Audited safe metadata changed: {name}")
    if source_art is None or name not in source_art:
        raise ValueError(f"Original source art required for {name}")
    if (
        tuple(source_art[name][0]) != tuple(values)
        or tuple(values[6:]) != (128, 256)
        or image.size != tuple(values[2:4])
    ):
        raise ValueError("Original safe source packing changed")
    materials = _materials(name, source_art, images)
    mesh = (
        _build_open(name, materials)
        if name.endswith(("_24", "_25"))
        else _build_closed(name, materials)
    )
    _finish(mesh, name, images, materials)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {name} {mesh.triangles()}")
    return (
        mesh,
        "source-profiled "
        + (
            "open light-gray safe with hinged door, interior shelves and fitted lock block"
            if name.endswith(("_24", "_25"))
            else "closed dark safe with raised combination dial and lever"
        )
        + f"; facing={props['Facing']}",
    )
