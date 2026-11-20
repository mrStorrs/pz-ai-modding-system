"""Two-cell closed green dumpster assemblies built from finite joined metal parts."""

from hashlib import sha256
from math import ceil, floor

from PIL import Image

from model_geometry import Mesh
from nearest_pixels import nearest_pixels

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = tuple(f"trash_containers_tk_01_{index}" for index in range(32, 40))
PREFIX = "community_closed_green_dumpsters_"
FACING_NAMES = {
    "E": ("trash_containers_tk_01_33", "trash_containers_tk_01_32"),
    "S": ("trash_containers_tk_01_34", "trash_containers_tk_01_35"),
    "W": ("trash_containers_tk_01_37", "trash_containers_tk_01_36"),
    "N": ("trash_containers_tk_01_38", "trash_containers_tk_01_39"),
}
GRID = {
    "trash_containers_tk_01_32": (0, 1),
    "trash_containers_tk_01_33": (0, 0),
    "trash_containers_tk_01_34": (0, 0),
    "trash_containers_tk_01_35": (1, 0),
    "trash_containers_tk_01_36": (0, 1),
    "trash_containers_tk_01_37": (0, 0),
    "trash_containers_tk_01_38": (0, 0),
    "trash_containers_tk_01_39": (1, 0),
}
SOURCE_VALUES = {
    "trash_containers_tk_01_32": [883, 288, 101, 109, 27, 135, 128, 256],
    "trash_containers_tk_01_33": [567, 219, 106, 107, 2, 149, 128, 256],
    "trash_containers_tk_01_34": [567, 328, 105, 102, 19, 149, 128, 256],
    "trash_containers_tk_01_35": [116, 0, 114, 105, 0, 135, 128, 256],
    "trash_containers_tk_01_36": [111, 323, 109, 108, 19, 133, 128, 256],
    "trash_containers_tk_01_37": [0, 547, 101, 106, 0, 146, 128, 256],
    "trash_containers_tk_01_38": [309, 509, 100, 104, 28, 146, 128, 256],
    "trash_containers_tk_01_39": [345, 109, 111, 107, 0, 133, 128, 256],
}
SOURCE_RGBA = {
    "trash_containers_tk_01_32": "6f6ffda610a3a9368bd98f20cf941d55ed37aa692bbc2ca4f8cc820fde5c8ee6",
    "trash_containers_tk_01_33": "3cd8128a4e4b1f741fda7b8593d41587c81d9a2a12fd61864dd9ddab56413e2f",
    "trash_containers_tk_01_34": "1a7a992877fe5daf789a7a2524d4463edc46ccf1e3c0d622130a877471092846",
    "trash_containers_tk_01_35": "6f89d4ef8c176a1e7bcf96db621aa353cd8a020274f5b02484eec0a560cfdfa0",
    "trash_containers_tk_01_36": "333df86592a8ac9f114dfca9eac2ce266b127e9331844c9bb8edc7447b9fdfd3",
    "trash_containers_tk_01_37": "0b0a3067949c664bfe25d1dd1b2c3c0037490caffaada362658990d8b531de50",
    "trash_containers_tk_01_38": "e98e0505d1f4f8b1a2c57974eaf9c9779912cbd46b327c83742f1a5521453554",
    "trash_containers_tk_01_39": "9436dd8c3a030c9a5bab67566cb55d09fb2fa13a8707c27c2549df7bd2dea46b",
}
COMMON_PROPS = {
    "BlocksPlacement": "",
    "CanScrap": "",
    "ContainerCapacity": "30",
    "CustomName": "Green Dumpster",
    "GroupName": "Closed",
    "IsMoveAble": "",
    "IsTrashCan": "",
    "Material": "MetalPlates",
    "Material2": "MetalPlates",
    "Material3": "MetalScrap",
    "PickUpLevel": "2",
    "PickUpTool": "Crowbar",
    "PickUpWeight": "300",
    "container": "bin",
    "solidtrans": "",
}
SOURCE_PROPS = {
    name: dict(COMMON_PROPS, Facing=facing, SpriteGridPos=f"{gx},{gy}")
    for name, (facing, (gx, gy)) in {
        "trash_containers_tk_01_32": ("E", GRID["trash_containers_tk_01_32"]),
        "trash_containers_tk_01_33": ("E", GRID["trash_containers_tk_01_33"]),
        "trash_containers_tk_01_34": ("S", GRID["trash_containers_tk_01_34"]),
        "trash_containers_tk_01_35": ("S", GRID["trash_containers_tk_01_35"]),
        "trash_containers_tk_01_36": ("W", GRID["trash_containers_tk_01_36"]),
        "trash_containers_tk_01_37": ("W", GRID["trash_containers_tk_01_37"]),
        "trash_containers_tk_01_38": ("N", GRID["trash_containers_tk_01_38"]),
        "trash_containers_tk_01_39": ("N", GRID["trash_containers_tk_01_39"]),
    }.items()
}

BROWN_NAMES = tuple(f"trash_containers_tk_01_{index}" for index in range(56, 64))
BROWN_PREFIX = "community_closed_brown_dumpsters_"
BROWN_TO_GREEN = dict(zip(BROWN_NAMES, NAMES))
BROWN_SOURCE_VALUES = {'trash_containers_tk_01_56': [220, 254, 101, 109, 27, 135, 128, 256],
 'trash_containers_tk_01_57': [111, 216, 107, 107, 2, 149, 128, 256],
 'trash_containers_tk_01_58': [228, 150, 105, 102, 19, 149, 128, 256],
 'trash_containers_tk_01_59': [115, 0, 113, 105, 0, 135, 128, 256],
 'trash_containers_tk_01_60': [0, 179, 109, 108, 19, 133, 128, 256],
 'trash_containers_tk_01_61': [335, 150, 101, 106, 0, 146, 128, 256],
 'trash_containers_tk_01_62': [323, 258, 100, 104, 28, 146, 128, 256],
 'trash_containers_tk_01_63': [115, 107, 111, 107, 0, 133, 128, 256]}
BROWN_SOURCE_RGBA = {'trash_containers_tk_01_56': 'e852e7c8f61bf0357c94d777d779868a466d70482a6a0307a01c0bdce7c2b6d6',
 'trash_containers_tk_01_57': 'c97d32ec38c637c5f20fb408a347b89cc367e6eb566cfc667d70525a7e448696',
 'trash_containers_tk_01_58': 'fb82f0e0225eb12b4116abb761f962f93c7f88864de5f680a53936bc5aac0a5f',
 'trash_containers_tk_01_59': 'cb59876818b1e2406d5194f842a4fb5de2ff2fb659c1fcd6a791babafcbe062e',
 'trash_containers_tk_01_60': '08832bda0c6f068ac3efc45ce1aa6cc6171abe034706166d928fa0d323535a15',
 'trash_containers_tk_01_61': '0fd3044bdebe2433991581f3385a647736f88e6ec5c86e0e6d197e05b7fb74ba',
 'trash_containers_tk_01_62': 'c0b1f523f09b7272a2fdca9fed245d3261298003f33562679ec0fc44612a999f',
 'trash_containers_tk_01_63': '0666a02eb10f27ddcb6d21a5e2a659f39c32267427a7af609e9d886ad2eeb9aa'}

# The source grids divide the body at its exact center without a visible front seam.
SECTION_X = ((-0.125, 0.5), (0.5, 1.125))
BODY_Y = (-0.49, 0.49)
BODY_BOTTOM = 0.068
BODY_TOP = 0.69
LID_BOTTOM = 0.689
LID_TOP = 0.742
LID_RIB_TOP = 0.766
SOURCE_TEX_OFFSET = {"N": 32, "S": 32, "E": 96, "W": 96}
SOURCE_FIT_X = 0.9325
SOURCE_FIT_Y = 0.96625
SOURCE_FIT_Z_SCALE = 1.014125
SOURCE_VIEW_OFFSETS = {
    "S": (0.00390625, 0.01171875),
    "E": (0.0078125, 0.0078125),
    "W": (-0.03125, 0.0),
    "N": (0.01953125, -0.03515625),
}


BROWN_VIEW_OFFSETS = {
    "E": (-0.046875, -0.03125),
    "S": (-0.03515625, -0.04296875),
    "W": (-0.046875, -0.046875),
    "N": (-0.02734375, -0.05078125),
}


def _median_color(pixels, fallback):
    if not pixels:
        return tuple(fallback)
    return tuple(
        sorted(pixel[channel] for pixel in pixels)[len(pixels) // 2]
        for channel in range(3)
    )


def _is_body_paint(pixel, brown):
    r, g, b = pixel
    if brown:
        return g * 1.16 < r < g * 1.70 and b * 1.14 < g < b * 1.85 and r > 40
    return g > r * 1.18 and g > b * 1.08


def _palette(source_art, brown=False):
    samples = [
        pixel[:3]
        for name in NAMES
        for pixel in source_art[name][1].convert("RGBA").getdata()
        if pixel[3] >= 180
    ]
    paint = [pixel for pixel in samples if _is_body_paint(pixel, brown)]
    neutral = [pixel for pixel in samples if max(pixel) - min(pixel) < 30]
    steel = [pixel for pixel in neutral if 90 <= sum(pixel) / 3 <= 190]
    dark = [pixel for pixel in neutral if sum(pixel) / 3 < 85]
    yellow = [
        pixel
        for pixel in samples
        if pixel[0] > pixel[1] * 1.28 and pixel[1] > pixel[2] * 1.55 and pixel[0] > 130
    ]
    lid_ridge = _median_color(
        [pixel for pixel in neutral if 80 <= sum(pixel) / 3 <= 120], (91, 93, 91)
    )
    lid_ridge = tuple(round(channel * (0.73 if brown else 0.82)) for channel in lid_ridge)
    return {
        "green": _median_color(paint, (104, 73, 56) if brown else (72, 96, 55)),
        "green_edge": _median_color(
            [pixel for pixel in paint if sum(pixel) > (260 if brown else 285)],
            (130, 91, 68) if brown else (104, 132, 78)
        ),
        "green_dark": _median_color(
            [pixel for pixel in paint if sum(pixel) < 210],
            (78, 54, 43) if brown else (43, 65, 38)
        ),
        "lid": _median_color([pixel for pixel in dark if pixel[0] < 75], (45, 47, 45)),
        "lid_ridge": lid_ridge,
        "steel": _median_color(steel, (133, 135, 132)),
        "rust": _median_color(
            [
                pixel
                for pixel in samples
                if pixel[0] > pixel[1] * 1.12
                and pixel[1] > pixel[2] * 1.08
                and pixel[0] < 160
            ],
            (90, 71, 52),
        ),
        "warning": _median_color(yellow, (189, 154, 34)),
        "interior": _median_color(
            [pixel for pixel in samples if max(pixel) < 90], (48, 49, 44)
        ),
    }


def _project_surface(point, facing, brown):
    x, y, z = point
    if facing == "N":
        x, y = 1.0 - x, -y
    dx, dy = (BROWN_VIEW_OFFSETS if brown else SOURCE_VIEW_OFFSETS)[facing]
    return (
        64 + 64 * (x + dx - y - dy) + SOURCE_TEX_OFFSET[facing],
        256 + 32 * (x + dx + y + dy) - 78.383666 * z,
    )


def _source_surface_bounds(facing, end, brown):
    x0, x1 = SECTION_X[0][0], SECTION_X[1][1]
    y0, y1 = BODY_Y[0] + 0.018, BODY_Y[1] - 0.018
    if end:
        x0 = x1 = x1 if facing == "S" else x0
    else:
        y0 = y1 = y1 if facing == "S" else y0
    corners = [
        _project_surface(_fit_point(x, y, z, brown), facing, brown)
        for x in (x0, x1)
        for y in (y0, y1)
        for z in (0 if brown else BODY_BOTTOM, BODY_TOP)
    ]
    us, vs = zip(*corners)
    return floor(min(us)) - 2, floor(min(vs)) - 2, ceil(max(us)) + 3, ceil(max(vs)) + 3


def _make_source_texture(images, source_art, facing, end, bounds, prefix, brown):
    key = prefix + "coating_" + facing + ("_end" if end else "_side")
    if key in images:
        return key
    base = images[prefix + "green"].getpixel((7, 7))
    left, top, right, bottom = bounds
    image = Image.new("RGBA", (right - left, bottom - top), base)
    for name in FACING_NAMES[facing]:
        values, crop = source_art[name]
        gx, gy = GRID[name]
        x = SOURCE_TEX_OFFSET[facing] + 64 * (gx - gy) + values[4] - left
        y = 32 + 32 * (gx + gy) + values[5] - top
        image.alpha_composite(crop, (x, y))
    if end:
        # The hood and latch already have depth. Their gray source pixels are not paint.
        end_x = SECTION_X[1][1] if facing == "S" else SECTION_X[0][0]
        anchor_u, anchor_v = _project_surface(_fit_point(end_x, 0, 0, brown), facing, brown)
        pixels = list(image.getdata())
        coating = []
        hardware = []
        for row in range(image.height):
            for column in range(image.width):
                offset_u = left + column + 0.5 - anchor_u
                z = (anchor_v - top - row - 0.5 - offset_u * 0.5) / 78.383666
                index = row * image.width + column
                r, g, b, _ = pixels[index]
                in_lock_zone = (
                    abs(offset_u) < (42 if brown else 30)
                    and (0.21 if brown else 0.29) < z < 0.67
                )
                if not in_lock_zone:
                    continue
                if brown:
                    if _is_body_paint((r, g, b), True) and g >= 47:
                        coating.append((column, row))
                    elif max(r, g, b) - min(r, g, b) < 35 or g < 47:
                        hardware.append(index)
                else:
                    if g > r * 1.10 and g > b * 1.10:
                        coating.append((column, row))
                    if max(r, g, b) - min(r, g, b) < 30:
                        hardware.append(index)
        if coating and hardware:
            nearest = nearest_pixels(coating, image.width, image.height)
            for index in hardware:
                x, y = nearest[index]
                pixels[index] = pixels[y * image.width + x]
        image.putdata(pixels)
    # Preview exposure retains source contrast on actual geometric side normals.
    exposure = 1.18 if end else 1.16
    rgb_lut = [min(255, round(c * exposure)) for c in range(256)]
    images[key] = image.point(rgb_lut * 3 + list(range(256)))
    return key


def _flat(images, key, rgb):
    if key not in images:
        image = Image.new("RGBA", (16, 16))
        for y in range(image.height):
            for x in range(image.width):
                factor = 0.94 + 0.12 * ((x * 7 + y * 11) % 17) / 16
                image.putpixel(
                    (x, y),
                    tuple(max(0, min(255, round(channel * factor))) for channel in rgb)
                    + (255,),
                )
        images[key] = image
    return key


def _planar_uv(points):
    spans = [
        max(point[axis] for point in points) - min(point[axis] for point in points)
        for axis in range(3)
    ]
    axes = [axis for axis in range(3) if spans[axis] > 1e-8]
    if len(axes) < 2:
        axes = [0, 1]
    u_axis, v_axis = sorted(axes, key=lambda axis: spans[axis], reverse=True)[:2]
    return [
        (
            (point[u_axis] - min(p[u_axis] for p in points)) / spans[u_axis],
            (point[v_axis] - min(p[v_axis] for p in points)) / spans[v_axis],
        )
        for point in points
    ]


def _add_box(mesh, bounds, material):
    part = Mesh()
    part.box(*bounds, material)
    for index, (points, key, _) in enumerate(part.faces):
        part.faces[index] = (points, key, _planar_uv(points))
    mesh.add(part)


def _add_lid_rib(mesh, bounds, dark_material, highlight_material):
    part = Mesh()
    part.box(*bounds, dark_material)
    for index, (points, material, _) in enumerate(part.faces):
        key = highlight_material if index == 1 else material
        part.faces[index] = (points, key, _planar_uv(points))
    mesh.add(part)


def _oriented_face(mesh, points, material, center):
    normal = _cross(points[0], points[1], points[2])
    face_center = tuple(
        sum(point[axis] for point in points) / len(points) for axis in range(3)
    )
    if sum(normal[axis] * (face_center[axis] - center[axis]) for axis in range(3)) < 0:
        points = list(reversed(points))
    mesh.face(points, material, _planar_uv(points))


def _cross(a, b, c):
    ab = tuple(b[axis] - a[axis] for axis in range(3))
    ac = tuple(c[axis] - a[axis] for axis in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _add_wedge(mesh, x0, x1, y0, y1, zbase, zrear, zfront, material):
    profile = ((x0, zbase), (x1, zbase), (x1, zfront), (x0, zrear))
    lower = [(x, y0, z) for x, z in profile]
    upper = [(x, y1, z) for x, z in profile]
    center = tuple(sum(point[axis] for point in lower + upper) / 8 for axis in range(3))
    _oriented_face(mesh, lower, material, center)
    _oriented_face(mesh, list(reversed(upper)), material, center)
    for i in range(4):
        j = (i + 1) % 4
        _oriented_face(mesh, [lower[i], lower[j], upper[j], upper[i]], material, center)


def _fit_point(x, y, z, brown):
    x, y, z = (x - 0.5) * SOURCE_FIT_X, y * SOURCE_FIT_Y, z * SOURCE_FIT_Z_SCALE
    if brown:
        # Narrower shoulders and shorter lid match the brown assembly across all four views.
        x, y, z = x * 0.9775, y * 0.91, z * 0.9775
    return 0.5 + x, y, z


def _module(cell, prefix, brown):
    """Build one section of the canonical two-cell assembly."""
    x0, x1 = SECTION_X[cell]
    y0, y1 = BODY_Y
    mesh = Mesh()
    green = prefix + "green"
    edge = prefix + "green_edge"
    dark = prefix + "green_dark"
    steel = prefix + "steel"
    lid = prefix + "lid"
    lid_ridge = prefix + "lid_ridge"
    rubber = prefix + "rubber"

    body_bottom = 0 if brown else BODY_BOTTOM
    _add_box(mesh, (x0, x1, y0 + 0.018, y1 - 0.018, body_bottom, BODY_TOP), green)
    if not brown:
        skid_start = x0 + 0.012 if cell == 0 else x0
        skid_end = x1 if cell == 0 else x1 - 0.012
        for y in (-0.31, 0.23):
            _add_box(
                mesh, (skid_start, skid_end, y, y + 0.08, 0, BODY_BOTTOM + 0.004), rubber
            )

    # Top and base rails, plus pressed corner channels at both module ends.
    for side in (-1, 1):
        ylo, yhi = (y0, y0 + 0.045) if side < 0 else (y1 - 0.045, y1)
        rim_lo = ylo - 0.014 if side < 0 else ylo
        rim_hi = yhi + 0.014 if side > 0 else yhi
        _add_box(
            mesh, (x0, x1, rim_lo, rim_hi, BODY_TOP - 0.018, BODY_TOP + 0.022), edge
        )
        _add_box(mesh, (x0, x1, ylo, yhi, body_bottom, body_bottom + 0.027), dark)
    outer_edges = (x0,) if cell == 0 else (x1,)
    for edge_x in outer_edges:
        channel_lo = max(x0, edge_x - 0.020)
        channel_hi = min(x1, edge_x + 0.020)
        if channel_hi - channel_lo < 0.006:
            continue
        for side in (-1, 1):
            ylo, yhi = (
                (y0 - 0.002, y0 + 0.032) if side < 0 else (y1 - 0.032, y1 + 0.002)
            )
            _add_box(
                mesh,
                (
                    channel_lo,
                    channel_hi,
                    ylo,
                    yhi,
                    body_bottom + 0.014,
                    BODY_TOP + 0.020,
                ),
                dark if brown else steel,
            )

    # A closed lid section meets the rim with a small buried overlap; raised pressed ribs
    # follow the source's longitudinal corrugations.
    _add_box(mesh, (x0, x1, y0 + 0.015, y1 - 0.015, LID_BOTTOM, LID_TOP), lid)
    rib_count = 7
    rib_width = 0.073 if brown else 0.032
    rib_height = 0.015 if brown else LID_RIB_TOP - LID_TOP
    for index in range(rib_count):
        center_y = y0 + 0.09 + index * ((y1 - y0 - 0.18) / (rib_count - 1))
        _add_lid_rib(
            mesh,
            (
                x0,
                x1,
                center_y - rib_width / 2,
                center_y + rib_width / 2,
                LID_TOP - 0.003,
                LID_TOP + rib_height,
            ),
            lid,
            lid_ridge,
        )

    # Hinges and their backing leaves physically bridge the back lip to the lid.
    for fraction in (0.18, 0.50, 0.82):
        hx = x0 + (x1 - x0) * fraction
        _add_box(
            mesh,
            (
                hx - 0.025,
                hx + 0.025,
                y0 - 0.012,
                y0 + 0.050,
                BODY_TOP - 0.008,
                LID_BOTTOM + 0.014,
            ),
            steel,
        )
        _add_box(
            mesh,
            (
                hx - 0.034,
                hx + 0.034,
                y0 - 0.006,
                y0 + 0.030,
                BODY_TOP + 0.015,
                BODY_TOP + 0.026,
            ),
            edge,
        )

    # Opposite source facings expose matching hardware on both short ends.
    lock = Mesh()
    if brown:
        _add_box(lock, (1.096, 1.165, -0.142, 0.142, 0.340, 0.477), dark)
        _add_wedge(lock, 1.105, 1.244, -0.175, 0.175, 0.395, 0.564, 0.478, steel)
        _add_box(lock, (1.134, 1.207, -0.15, 0.15, 0.359, 0.401), steel)
    else:
        _add_box(lock, (1.095, 1.151, -0.155, 0.155, 0.326, 0.425), dark)
        _add_wedge(lock, 1.13, 1.235, -0.16, 0.16, 0.408, 0.545, 0.498, steel)
        _add_box(lock, (1.145, 1.218, -0.105, 0.105, 0.355, 0.383), edge)
        _add_box(lock, (1.105, 1.175, -0.045, 0.045, 0.386, 0.417), steel)
    if cell == 0:
        for points, material, uv in lock.faces:
            mesh.face([(1 - x, y, z) for x, y, z in points[::-1]], material, uv[::-1])
    else:
        mesh.add(lock)
    for index, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[index] = (
            [_fit_point(x, y, z, brown) for x, y, z in points],
            material,
            uv,
        )
    # Each adjacent section supplies the continuation of the same body, lid and ribs.
    mesh.faces = [
        face for face in mesh.faces if not all(abs(p[0] - 0.5) < 1e-8 for p in face[0])
    ]
    return mesh


def _rotate_for_facing(mesh, facing):
    if facing == "S":
        return mesh
    if facing == "N":
        return mesh.transformed(180, dx=1)
    if facing == "E":
        return mesh.transformed(270, dy=1)
    if facing == "W":
        return mesh.transformed(90)
    raise ValueError(f"Unknown source facing: {facing}")


def _apply_source_finish(mesh, source_art, images, prefix, brown):
    for index, (points, material, uv) in enumerate(mesh.faces):
        if material != prefix + "green":
            continue
        normal = _cross(points[0], points[1], points[2])
        if abs(normal[2]) > 1e-8:
            continue
        # Use the same physical panel artwork on all four rotations.
        facing = "S" if normal[0] + normal[1] > 0 else "N"
        end = abs(normal[0]) > abs(normal[1])
        bounds = _source_surface_bounds(facing, end, brown)
        key = _make_source_texture(images, source_art, facing, end, bounds, prefix, brown)
        image = images[key]
        left, top, _, _ = bounds
        projected = [_project_surface(point, facing, brown) for point in points]
        mesh.faces[index] = (
            points,
            key,
            [
                ((u - left) / image.width, (v - top) / image.height)
                for u, v in projected
            ],
        )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER:
        return None
    brown = name in BROWN_TO_GREEN
    if not brown and name not in GRID:
        return None
    source_names = BROWN_NAMES if brown else NAMES
    expected_values = BROWN_SOURCE_VALUES if brown else SOURCE_VALUES
    expected_rgba = BROWN_SOURCE_RGBA if brown else SOURCE_RGBA
    canonical_name = BROWN_TO_GREEN[name] if brown else name
    expected_props = SOURCE_PROPS[canonical_name]
    if brown:
        expected_props = dict(expected_props, CustomName="Brown Dumpster")
    original = {
        key: value
        for key, value in props.items()
        if key not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if original != expected_props:
        raise ValueError(f"Unexpected audited dumpster properties: {name}")
    if not source_art or set(source_names) - source_art.keys():
        raise ValueError("All eight exact source-facing canvases are required")
    source_rows = [(sprite, source_art[sprite]) for sprite in source_names]
    for sprite, (metadata, crop) in source_rows + [(name, (values, image))]:
        if (
            list(metadata) != expected_values[sprite]
            or crop.mode != "RGBA"
            or crop.size != tuple(metadata[2:4])
            or sha256(crop.tobytes()).hexdigest() != expected_rgba[sprite]
        ):
            raise ValueError(f"Original source hash drift: {sprite}")
    canonical_art = dict(zip(NAMES, (row for _, row in source_rows)))
    prefix = BROWN_PREFIX if brown else PREFIX
    color = "brown" if brown else "green"

    facing = props["Facing"]
    gx, gy = GRID[canonical_name]
    if facing in ("S", "N"):
        canonical_cell = gx if facing == "S" else 1 - gx
    else:
        canonical_cell = gy if facing == "W" else 1 - gy
    if prefix + "green" not in images:
        palette = _palette(canonical_art, brown)
        for key, color_rgb in palette.items():
            _flat(images, prefix + key, color_rgb)
        _flat(images, prefix + "rubber", (35, 36, 34))

    mesh = _module(canonical_cell, prefix, brown)
    mesh = _apply_source_finish(mesh, canonical_art, images, prefix, brown)
    mesh = _rotate_for_facing(mesh, facing)
    view_dx, view_dy = (BROWN_VIEW_OFFSETS if brown else SOURCE_VIEW_OFFSETS)[facing]
    mesh = mesh.transformed(dx=view_dx, dy=view_dy)
    mesh = mesh.transformed(dx=-gx, dy=-gy)
    base = "a grounded steel shell" if brown else "two grounded skids"
    return mesh, (
        f"Two-cell closed {color} steel dumpster, {facing} facing, section {canonical_cell}, "
        f"with a ribbed lid, {base}, supported end lock, and source finish."
    )
