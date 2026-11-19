"""Source-shaped, wall-supported green plant shelves for the community pack."""

import hashlib
import math

from PIL import Image
from model_geometry import Mesh


OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {"DylansGardenStuff02_36", "DylansGardenStuff02_37"}
PREFIX = "community_green_shelves_"
PROPERTIES = {
    "DylansGardenStuff02_36": {
        "BlocksPlacement": "",
        "CustomName": "Green shelves",
        "Facing": "E",
        "IsHigh": "",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "100",
    },
    "DylansGardenStuff02_37": {
        "BlocksPlacement": "",
        "CustomName": "Green shelves",
        "Facing": "S",
        "IsHigh": "",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "100",
    },
}
VALUES = {
    "DylansGardenStuff02_36": (622, 769, 69, 209, 4, 26, 128, 256),
    "DylansGardenStuff02_37": (360, 886, 72, 107, 56, 13, 128, 256),
}
SOURCE_SHA256 = {
    "DylansGardenStuff02_36": "b75ddbe408308a3c5b344e5a909f542a6ca7bf0d08289fab07d755c7a575276b",
    "DylansGardenStuff02_37": "133c9aa306437e7a5af1f94750d36e5eef97ebf38af5c6752ca6492ffbfa3527",
}
K = 78.383666
PAD = 1


def _cross(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _tile(images, key, rgb):
    images.setdefault(key, Image.new("RGBA", (8, 8), tuple(rgb) + (255,)))


def _add_face(mesh, points, role, materials, texture_size, normals=None):
    mesh.face(points, materials[role], normals=normals)


def _box(mesh, bounds, role, materials, texture_size):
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
        _add_face(mesh, list(points), role, materials, texture_size)


def _prism(mesh, outline, z0, z1, role, materials, texture_size):
    lower = [(x, y, z0) for x, y in outline]
    upper = [(x, y, z1) for x, y in outline]
    _add_face(mesh, list(reversed(lower)), role, materials, texture_size)
    _add_face(mesh, upper, role, materials, texture_size)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        _add_face(
            mesh,
            [lower[i], lower[j], upper[j], upper[i]],
            role,
            materials,
            texture_size,
        )


def _ellipsoid(
    mesh, x, y, z, rx, ry, rz, role, materials, texture_size, sides=6, rings=3
):
    raw = Mesh()
    raw.ellipsoid(x, y, z, rx, ry, rz, "temporary", sides, rings)
    part = Mesh()
    for points, _, uv in raw.faces:
        centroid = tuple(sum(p[k] for p in points) / len(points) for k in range(3))
        if (
            _dot(
                _cross(points[0], points[1], points[2]),
                tuple(centroid[k] - (x, y, z)[k] for k in range(3)),
            )
            < 0
        ):
            points = list(reversed(points))
            uv = list(reversed(uv))
        part.face(points, "temporary", uv)
    part.smooth(["temporary"])
    for fi, (points, _, uv) in enumerate(part.faces):
        mesh.face(points, materials[role], uv, part.face_normals[fi])


def _frustum(
    mesh, x, y, z0, z1, r0, r1, inner_r, role, materials, texture_size, sides=8
):
    outer0 = [
        (
            x + r0 * math.cos(i * math.tau / sides),
            y + r0 * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    outer1 = [
        (
            x + r1 * math.cos(i * math.tau / sides),
            y + r1 * math.sin(i * math.tau / sides),
            z1,
        )
        for i in range(sides)
    ]
    inner = [
        (
            x + inner_r * math.cos(i * math.tau / sides),
            y + inner_r * math.sin(i * math.tau / sides),
            z1 - 0.006,
        )
        for i in range(sides)
    ]
    _add_face(mesh, list(reversed(outer0)), role, materials, texture_size)
    for i in range(sides):
        j = (i + 1) % sides
        _add_face(
            mesh,
            [outer0[i], outer0[j], outer1[j], outer1[i]],
            role,
            materials,
            texture_size,
        )
        _add_face(
            mesh,
            [outer1[i], outer1[j], inner[j], inner[i]],
            role,
            materials,
            texture_size,
        )
    center = (x, y, z1 - 0.006)
    for i in range(sides):
        j = (i + 1) % sides
        _add_face(mesh, [center, inner[i], inner[j]], "soil", materials, texture_size)


def _cylinder(mesh, start, end, radius, role, materials, texture_size, sides=6):
    axis = tuple(end[i] - start[i] for i in range(3))
    length = math.sqrt(_dot(axis, axis))
    if length < 1e-8:
        raise ValueError("Green-shelf stem has zero length")
    axis = tuple(value / length for value in axis)
    ref = (0.0, 1.0, 0.0) if abs(axis[0]) > 0.8 else (1.0, 0.0, 0.0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ulen = math.sqrt(_dot(u, u))
    u = tuple(value / ulen for value in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )

    def ring(center):
        return [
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

    lower, upper = ring(start), ring(end)
    _add_face(mesh, list(reversed(lower)), role, materials, texture_size)
    _add_face(mesh, upper, role, materials, texture_size)
    for i in range(sides):
        j = (i + 1) % sides
        points = [lower[i], lower[j], upper[j], upper[i]]
        midpoint = tuple(sum(point[k] for point in points) / 4 for k in range(3))
        center = tuple((start[k] + end[k]) * 0.5 for k in range(3))
        delta = tuple(midpoint[k] - center[k] for k in range(3))
        axial = _dot(delta, axis)
        radial = tuple(delta[k] - axis[k] * axial for k in range(3))
        if _dot(_cross(points[0], points[1], points[2]), radial) < 0:
            points.reverse()
        _add_face(mesh, points, role, materials, texture_size)


def _flower(mesh, x, y, soil_z, materials, texture_size):
    top = soil_z + 0.050
    for fx, fy in ((-0.018, 0.0), (0.018, 0.0)):
        cx, cy = x + fx, y + fy
        _cylinder(
            mesh,
            (cx, cy, soil_z - 0.002),
            (cx, cy, top),
            0.0027,
            "plant",
            materials,
            texture_size,
            5,
        )
        for leaf_dx, leaf_dy in ((-0.004, 0.0), (0.004, 0.003)):
            _ellipsoid(
                mesh,
                cx + leaf_dx,
                cy + leaf_dy,
                soil_z + 0.020,
                0.009,
                0.0045,
                0.003,
                "plant",
                materials,
                texture_size,
                5,
                3,
            )
        _ellipsoid(
            mesh,
            cx,
            cy,
            top,
            0.0050,
            0.0050,
            0.0050,
            "center",
            materials,
            texture_size,
            5,
            3,
        )
        for dx, dy in ((-0.012, 0.0), (0.012, 0.0), (0.0, -0.008), (0.0, 0.008)):
            _ellipsoid(
                mesh,
                cx + dx,
                cy + dy,
                top - 0.004,
                0.0243,
                0.01485,
                0.0168,
                "flower",
                materials,
                texture_size,
                5,
                3,
            )


def _part_materials(images, materials, label, roles):
    result = dict(materials)
    for role in roles:
        key = materials[role] + "_part_" + label
        images[key] = images[materials[role]]
        result[role] = key
    return result


def _pot(mesh, x, y, z, materials, texture_size, flowering=True):
    height = 0.062 if flowering else 0.100
    top = z + height
    _frustum(mesh, x, y, z, top, 0.027, 0.037, 0.029, "pot", materials, texture_size, 8)
    soil_z = top - 0.006
    if flowering:
        _flower(mesh, x, y - 0.004, soil_z, materials, texture_size)
    else:
        _cylinder(
            mesh,
            (x, y, soil_z - 0.003),
            (x, y, top + 0.015),
            0.0032,
            "plant",
            materials,
            texture_size,
            5,
        )
        _ellipsoid(
            mesh,
            x,
            y,
            top + 0.037,
            0.044,
            0.044,
            0.039,
            "bush",
            materials,
            texture_size,
            8,
            4,
        )


def _tray(mesh, cx, cy, z, materials, texture_size):
    length, depth, h = 0.300, 0.130, 0.032
    x0, x1, y0, y1 = cx - length / 2, cx + length / 2, cy - depth / 2, cy + depth / 2
    wall = 0.005
    outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inner = [
        (x0 + wall, y0 + wall),
        (x1 - wall, y0 + wall),
        (x1 - wall, y1 - wall),
        (x0 + wall, y1 - wall),
    ]
    low = [(x, y, z) for x, y in outer]
    high = [(x, y, z + h) for x, y in outer]
    floor = [(x, y, z + wall) for x, y in inner]
    rim = [(x, y, z + h) for x, y in inner]
    _add_face(mesh, list(reversed(low)), "tray", materials, texture_size)
    _add_face(mesh, floor, "tray", materials, texture_size)
    for i in range(4):
        j = (i + 1) % 4
        for points in (
            [low[i], low[j], high[j], high[i]],
            [high[i], high[j], rim[j], rim[i]],
            [floor[j], floor[i], rim[i], rim[j]],
        ):
            _add_face(mesh, points, "tray", materials, texture_size)
    for row in range(3):
        for col in range(5):
            x = cx + (col - 2) * 0.055
            y = cy + (row - 1) * 0.037
            _frustum(
                mesh,
                x,
                y,
                z + wall - 0.001,
                z + h - 0.002,
                0.0125,
                0.0175,
                0.013,
                "tray",
                materials,
                texture_size,
                5,
            )


def _bent_stile(mesh, lower, upper, y0, y1, z0, knee, z1, materials, texture_size):
    rows = []
    for xr, z in ((lower, z0), (lower, knee), (upper, z1)):
        rows.append([(xr[0], y0, z), (xr[1], y0, z), (xr[1], y1, z), (xr[0], y1, z)])
    _add_face(mesh, list(reversed(rows[0])), "frame", materials, texture_size)
    _add_face(mesh, rows[-1], "frame", materials, texture_size)
    for low, high in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            _add_face(
                mesh,
                [low[i], low[j], high[j], high[i]],
                "frame",
                materials,
                texture_size,
            )


def _build(owner, name, props, values, image, images):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.paste(image, (values[4], values[5]))
    padded = Image.new(
        "RGBA", (canvas.width + 2 * PAD, canvas.height + 2 * PAD), (0, 0, 0, 0)
    )
    padded.paste(canvas, (PAD, PAD))

    suffix = name.rsplit("_", 1)[1]
    mats = {
        "front_rigid": PREFIX + suffix + "_source_rigid",
        "front_plant": PREFIX + suffix + "_source_plant",
        "front_flower": PREFIX + suffix + "_source_flower",
        "frame": PREFIX + "sampled_frame_green",
        "shelf": PREFIX + "sampled_shelf_green",
        "dark": PREFIX + "sampled_dark_green",
        "pot": PREFIX + "sampled_white_pot",
        "tray": PREFIX + "sampled_brown_tray",
        "soil": PREFIX + "sampled_soil",
        "rear_bush": PREFIX + "sampled_bush_green",
        "rear_organic": PREFIX + "sampled_leaf_and_petal",
        "rear_center": PREFIX + "sampled_flower_center",
        "plant": PREFIX + "sampled_leaf_green",
        "flower": PREFIX + "sampled_petal_pink",
        "center": PREFIX + "sampled_flower_center",
        "bush": PREFIX + "sampled_bush_green",
    }
    mats = {role: key + "_" + suffix for role, key in mats.items()}
    mats["shelf"] = mats["frame"]
    mats["dark"] = mats["frame"]
    palette = _palette(image)
    for role, color in (
        ("frame", "frame"),
        ("pot", "pot"),
        ("tray", "tray"),
        ("soil", "soil"),
        ("plant", "plant"),
        ("flower", "flower"),
        ("center", "center"),
        ("bush", "bush"),
    ):
        _tile(images, mats[role], palette[color])

    texture_size = padded.size
    mesh = Mesh()
    x0, x1 = -0.3785, 0.3965
    yback, yfront = -0.5000, -0.1907
    front_left, front_right = -0.3150, 0.3330
    outline = ((x0, yback), (x1, yback), (front_right, yfront), (front_left, yfront))
    zbottom, ztop = 1.3614, 2.1700
    shelf_levels = (1.400, 1.678, 1.907)
    board_thickness = 0.026

    # Narrow wall-contact stiles and a shallow upper panel preserve the open bays.
    panel_left, panel_right = x0 + 0.060, x1 - 0.015
    _box(
        mesh,
        (
            panel_left + 0.002,
            panel_right - 0.002,
            yback + 0.001,
            yback + 0.006,
            2.018,
            ztop - 0.002,
        ),
        "frame",
        mats,
        texture_size,
    )
    for low, high in ((2.016, 2.034), (ztop - 0.018, ztop)):
        _box(
            mesh,
            (panel_left, panel_right, yback + 0.002, yback + 0.022, low, high),
            "frame",
            mats,
            texture_size,
        )
    for index in range(14):
        x = panel_left + 0.020 + index * (panel_right - panel_left - 0.040) / 13
        _box(
            mesh,
            (x - 0.0075, x + 0.0075, yback + 0.004, yback + 0.020, 2.032, ztop - 0.016),
            "frame",
            mats,
            texture_size,
        )

    upper_top = shelf_levels[2] + board_thickness
    for x in (front_left, front_right - 0.022):
        _box(
            mesh,
            (
                x,
                x + 0.022,
                yfront - 0.010,
                yfront + 0.006,
                zbottom + 0.010,
                upper_top + 0.018,
            ),
            "frame",
            mats,
            texture_size,
        )
    for backx, frontx in (
        (x0 + 0.060, front_left + 0.011),
        (x1 - 0.026, front_right - 0.011),
    ):
        _cylinder(
            mesh,
            (backx, yback + 0.020, ztop - 0.020),
            (frontx, yfront - 0.002, upper_top + 0.012),
            0.011,
            "frame",
            mats,
            texture_size,
            4,
        )
    for low, high in (
        (shelf_levels[0] + board_thickness, shelf_levels[1]),
        (shelf_levels[1] + board_thickness, shelf_levels[2]),
    ):
        for y in (yback + 0.075, yback + 0.150, yback + 0.225):
            f = (y - yback) / (yfront - yback)
            for x in (x0 + (front_left - x0) * f, x1 + (front_right - x1) * f):
                _cylinder(
                    mesh,
                    (x, y, low - 0.002),
                    (x, y, high + 0.002),
                    0.011,
                    "frame",
                    mats,
                    texture_size,
                    4,
                )

    for low, high in (
        (shelf_levels[0] + board_thickness, shelf_levels[1]),
        (shelf_levels[1] + board_thickness, shelf_levels[2]),
    ):
        for fz in (1 / 3, 2 / 3):
            z = low + (high - low) * fz
            for xb, xf in ((x0, front_left), (x1, front_right)):
                a = yback + 0.020
                b = yfront - 0.012
                xa = xb + (xf - xb) * (a - yback) / (yfront - yback)
                xx = xb + (xf - xb) * (b - yback) / (yfront - yback)
                _cylinder(
                    mesh, (xa, a, z), (xx, b, z), 0.011, "frame", mats, texture_size, 4
                )

    stile_knee = ztop - 0.100
    _bent_stile(
        mesh,
        (x0, x0 + 0.022),
        (x0 + 0.060, x0 + 0.082),
        yback,
        yback + 0.030,
        zbottom,
        stile_knee,
        ztop,
        mats,
        texture_size,
    )
    _bent_stile(
        mesh,
        (x1 - 0.022, x1),
        (x1 - 0.037, x1 - 0.015),
        yback,
        yback + 0.030,
        zbottom,
        stile_knee,
        ztop,
        mats,
        texture_size,
    )

    for z in shelf_levels:
        _prism(mesh, outline, z, z + board_thickness, "shelf", mats, texture_size)
        # Rear cleats and end brackets intersect the board rather than merely touching it.
        _box(
            mesh,
            (
                x0 + 0.020,
                x1 - 0.020,
                yback + 0.018,
                yback + 0.052,
                z - 0.022,
                z + 0.006,
            ),
            "frame",
            mats,
            texture_size,
        )
        for sx0, sx1 in ((x0 + 0.020, x0 + 0.055), (x1 - 0.055, x1 - 0.020)):
            _box(
                mesh,
                (sx0, sx1, yback + 0.035, yfront - 0.010, z - 0.020, z + 0.010),
                "frame",
                mats,
                texture_size,
            )
        _box(
            mesh,
            (
                front_left,
                front_right,
                yfront - 0.020,
                yfront + 0.002,
                z + 0.006,
                z + board_thickness + 0.006,
            ),
            "frame",
            mats,
            texture_size,
        )

    # Four dark potted shrubs line the back edge of the top tier; four flowering pots sit forward.
    upper_top = shelf_levels[2] + board_thickness
    for x in (-0.2576, -0.0856, 0.0853, 0.2569):
        local = _part_materials(
            images, mats, f"shrub_{x}", ("pot", "plant", "bush", "soil")
        )
        _pot(mesh, x, -0.4365, upper_top, local, texture_size, flowering=False)
    for x in (-0.2265625, -0.0859375, 0.0859375, 0.2265625):
        local = _part_materials(
            images, mats, f"upper_{x}", ("pot", "plant", "flower", "center", "soil")
        )
        _pot(mesh, x, -0.31875, upper_top, local, texture_size, flowering=True)

    # Two seed-starting trays fill the middle tier, with fifteen recessed cells in each.
    middle_top = shelf_levels[1] + board_thickness
    for label, x in (("left", -0.1435), ("right", 0.1732)):
        local = _part_materials(images, mats, label, ("tray", "soil"))
        _tray(mesh, x, -0.3205, middle_top, local, texture_size)

    # Four small flowering pots occupy the lower tier.
    lower_top = shelf_levels[0] + board_thickness
    for x in (-0.234375, -0.09375, 0.078125, 0.21875):
        local = _part_materials(
            images, mats, f"lower_{x}", ("pot", "plant", "flower", "center", "soil")
        )
        _pot(mesh, x, -0.2796875, lower_top, local, texture_size, flowering=True)

    degrees = 270 if props["Facing"] == "E" else 0
    mesh = mesh.transformed(degrees)
    _finish(mesh, canvas, images, set(), PREFIX + suffix + "_finish_")
    if mesh.triangles() > 5000:
        raise ValueError(
            f"Green shelves exceed the per-sprite triangle budget: {mesh.triangles()}"
        )
    return mesh, (
        "Three-tier green wall shelf with a narrowed wall-contact back panel, grooved backboard, end supports and cleats; "
        "four rear topiary pots and four front flowering pots on the upper tier, two finite 15-cell seed trays "
        "side by side on the middle tier, and four flowering pots below. Source art is projected "
        "to visible faces and supplies the observed back-panel slat finish; "
        "the back plane contacts the intended wall and the shelf has no invented floor legs."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != PROPERTIES[name] or tuple(values) != VALUES[name]:
        raise ValueError("Audited green-shelves metadata or source packing changed")
    if hashlib.sha256(image.tobytes()).hexdigest() != SOURCE_SHA256[name]:
        raise ValueError("Audited green-shelves source pixels changed")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("Both source facings are required to model this shelf family")
    for other in NAMES:
        if (
            tuple(source_art[other][0]) != VALUES[other]
            or hashlib.sha256(source_art[other][1].tobytes()).hexdigest()
            != SOURCE_SHA256[other]
        ):
            raise ValueError("Green-shelves source facing packing changed")
    return _build(owner, name, props, values, image, images)


def _palette(image):
    pixels = [p[:3] for p in image.getdata() if p[3] >= 128]

    def select(test):
        return [p for p in pixels if test(*p)]

    def median(rows):
        if not rows:
            raise ValueError("Source shelf finish samples missing")
        return tuple(sorted(p[c] for p in rows)[len(rows) // 2] for c in range(3))

    frame = select(lambda r, g, b: g > r * 1.03 and g > b * 1.04 and b > g * 0.50)
    bush = select(lambda r, g, b: g > r * 1.10 and g > b * 1.5)
    white = select(
        lambda r, g, b: min(r, g, b) > 100 and max(r, g, b) - min(r, g, b) < 45
    )
    brown = select(lambda r, g, b: r > g * 1.03 and g > b * 1.1 and r - b > 20)
    pink = select(lambda r, g, b: r > g * 1.20 and b > g * 1.03 and r > 65)
    brown.sort(key=sum)
    pink.sort(key=sum)
    return {
        "frame": median(frame),
        "bush": median(bush),
        "plant": median(bush),
        "pot": median(white),
        "tray": median(brown),
        "soil": median(brown[: max(1, len(brown) // 3)]),
        "flower": median(pink),
        "center": median(pink[: max(1, len(pink) // 3)]),
    }


def _own_finish(key, pixel):
    r, g, b, a = pixel
    if "white_pot" in key:
        return max(r, g, b) > 70 and max(r, g, b) - min(r, g, b) < 0.28 * max(r, g, b)
    if "flower_center" in key or "petal_pink" in key:
        return r > g * 1.05 and b > g * 0.95 and r > 70
    if "brown_tray" in key or "soil" in key:
        return r > g * 1.02 and g > b * 1.08
    return g > r * 1.01 and g > b * 1.04


def _finish(mesh, canvas, images, temporary_keys, prefix, shift=(0, 0)):
    import numpy as np
    from community_large_plastic_bins import _pixels
    from nearest_pixels import nearest_pixels
    from cathaya_radioactive_barrel import padded, field_uv

    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    light = np.array((0.3, 0.4, 0.8660254))
    depth = {}
    owner = {}
    colors = {}
    target = {}
    projected = []
    for fi, (points, material, uv) in enumerate(mesh.faces):
        ps = np.array(points)
        n = np.cross(ps[1] - ps[0], ps[2] - ps[0])
        n /= np.linalg.norm(n)
        visible = n @ camera > 0
        key = (
            prefix + "observed_" + material
            if visible
            else "community_green_shelves_inferred_" + material.split("_part_", 1)[0]
        )
        if not visible:
            field = images[material]
            out = Image.new("RGBA", field.size)
            out.putdata(
                [
                    tuple(min(255, round(c / 0.8)) for c in pixel[:3]) + (255,)
                    for pixel in field.getdata()
                ]
            )
            images[key] = out
            projected.append((points, key, uv))
            continue
        screen = np.array(
            [
                (
                    64 + 64 * (x - shift[0] - y + shift[1]),
                    224 + 32 * (x - shift[0] + y - shift[1]) - K * z,
                )
                for x, y, z in ps
            ]
        )
        normals = np.array(mesh.face_normals.get(fi, [n] * len(ps)))
        lighting = 0.65 + 0.35 * np.maximum(0, normals @ light)
        zz = ps @ camera
        projected.append((points, key, screen))
        target.setdefault(key, {})
        for j in range(1, len(ps) - 1):
            ids = [0, j, j + 1]
            for x, y, w in _pixels(screen[ids], 128, 256):
                shade = float(w @ lighting[ids])
                d = float(w @ zz[ids])
                old = target[key].get((x, y))
                if old is None or d > old[0]:
                    target[key][x, y] = (d, shade)
                if d > depth.get((x, y), -float("inf")):
                    depth[x, y] = d
                    owner[x, y] = key
    for xy, key in owner.items():
        pixel = canvas.getpixel(xy)
        if pixel[3] >= 96 and _own_finish(key, pixel):
            colors.setdefault(key, {})[xy] = pixel[:3]
    rects = {}
    for key, pixels in target.items():
        points = [q for ps, k, uv in projected if k == key for q in uv]
        left = int(math.floor(min(p[0] for p in points)))
        top = int(math.floor(min(p[1] for p in points)))
        right = int(math.ceil(max(p[0] for p in points)))
        bottom = int(math.ceil(max(p[1] for p in points)))
        w, h = right - left, bottom - top
        rects[key] = (left, top, w, h)
        seeds = colors.get(key, {})
        original = key.split("observed_", 1)[1]
        fallback = tuple(
            min(255, round(c / 0.8)) for c in images[original].getpixel((0, 0))[:3]
        )
        field = Image.new("RGBA", (w, h), fallback + (255,))
        if seeds:
            near = nearest_pixels([(x - left, y - top) for x, y in seeds], w, h)
            for fy in range(h):
                for fx in range(w):
                    x, y = fx + left, fy + top
                    sx, sy = near[fy * w + fx]
                    rgb = seeds[sx + left, sy + top]
                    shade = pixels.get(
                        (x, y), pixels.get((sx + left, sy + top), (0, 0.8))
                    )[1]
                    field.putpixel(
                        (fx, fy),
                        tuple(min(255, max(0, round(c / shade))) for c in rgb) + (255,),
                    )
        images[key] = padded(field)
    faces = []
    for ps, key, coords in projected:
        if key in rects:
            left, top, w, h = rects[key]
            uv = [field_uv((u - left) / w, (v - top) / h, w, h) for u, v in coords]
        else:
            uv = coords
        faces.append((ps, key, uv))
    mesh.faces = faces
    for key in temporary_keys:
        images.pop(key, None)
