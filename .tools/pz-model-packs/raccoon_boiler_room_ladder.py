"""Geometry and source-sampled finishes for the boiler-room ladder."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "boiler_room_ladder_"
PROJECTION = PREFIX + "source_projection"
WOOD = PREFIX + "wood_finish"
GREEN = PREFIX + "green_wrap"
BLUE = PREFIX + "blue_band"


def _unit(vector):
    length = math.sqrt(sum(value * value for value in vector))
    return tuple(value / length for value in vector)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _mul(vector, amount):
    return tuple(value * amount for value in vector)


def _projection_uv(point, values):
    x, y, z = point
    px = 64 * (x - y) + 64
    py = 224 + 32 * (x + y) - 78.383666 * z
    width, height, offset_x, offset_y = values[2:6]
    px -= offset_x
    py -= offset_y
    return (
        max(0.0, min(1.0, (px - 0.5) / (width - 1))),
        max(0.0, min(1.0, (py - 0.5) / (height - 1))),
    )


def _face(mesh, points, material, expected, uv):
    a, b, c = points[:3]
    normal = (
        (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]),
        (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]),
        (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]),
    )
    if _dot(normal, expected) < 0:
        points = list(reversed(points))
        uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _beam(
    mesh,
    a,
    b,
    width,
    depth,
    side_material,
    source_image,
    values,
    cross_axis,
    project_front=True,
):
    tangent = _unit(_sub(b, a))
    across = _unit(_sub(cross_axis, _mul(tangent, _dot(tangent, cross_axis))))
    depth_axis = _unit(
        (
            tangent[1] * across[2] - tangent[2] * across[1],
            tangent[2] * across[0] - tangent[0] * across[2],
            tangent[0] * across[1] - tangent[1] * across[0],
        )
    )
    rings = []
    for center in (a, b):
        rings.append(
            [
                _add(
                    center,
                    _add(
                        _mul(across, side * width / 2),
                        _mul(depth_axis, side_y * depth / 2),
                    ),
                )
                for side, side_y in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
        )
    corners = ((0, 0), (1, 0), (1, 1), (0, 1))

    def local_uv(ring_index, corner_index):
        across_side, depth_side = corners[corner_index]
        return float(across_side), float(ring_index)

    for ring_index, expected in ((0, _mul(tangent, -1)), (1, tangent)):
        points = rings[ring_index]
        uv = [local_uv(ring_index, i) for i in range(4)]
        _face(mesh, points, side_material, expected, uv)

    for i in range(4):
        j = (i + 1) % 4
        points = [rings[0][i], rings[0][j], rings[1][j], rings[1][i]]
        center = tuple(sum(point[k] for point in points) / 4 for k in range(3))
        axis_center = tuple((a[k] + b[k]) / 2 for k in range(3))
        expected = _unit(_sub(center, axis_center))
        use_projection = project_front and expected[1] > 0.9
        if use_projection:
            uv = [_projection_uv(point, values) for point in points]
            material = PROJECTION
        else:
            uv = [local_uv(0, i), local_uv(0, j), local_uv(1, j), local_uv(1, i)]
            material = side_material
        _face(mesh, points, material, expected, uv)


def _sampled_finish(source, sample_paths, values):
    # This strip stays inside the observed bare rail, below its green wrap.
    result = Image.new("RGBA", (12, 96))
    ox, oy = values[4:6]
    valid = []
    for y in range(120, 233):
        t = (y - 122) / 109
        x = 31 + 33 * t
        for xx in range(round(x) - 1, round(x) + 2):
            sx, sy = xx - ox, y - oy
            if not (0 <= sx < source.width and 0 <= sy < source.height):
                continue
            r, g, b, a = source.getpixel((sx, sy))
            if a >= 80 and max(r, g, b) - min(r, g, b) < max(30, max(r, g, b) * 0.25):
                valid.append((xx, y, (r, g, b)))
    if not valid:
        raise ValueError("No bare rail surface samples")
    for row in range(96):
        t = row / 95
        y = 231 - 109 * t
        x = 64 - 33 * t
        for col in range(12):
            target = x + (col - 5.5) / 5.5
            color = min(valid, key=lambda p: (p[0] - target) ** 2 + (p[1] - y) ** 2)[2]
            result.putpixel((col, row), color + (255,))
    return result


def _patch_finish(source, box, fallback, values):
    x0, y0, x1, y1 = box
    ox, oy = values[4:6]
    crop = source.convert("RGBA").crop((x0 - ox, y0 - oy, x1 - ox, y1 - oy))
    if crop.width < 1 or crop.height < 1:
        return Image.new("RGBA", (8, 32), fallback + (255,))
    filled = Image.new("RGBA", crop.size, fallback + (255,))
    filled.alpha_composite(crop)
    return filled


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != "shisan_rpd5_30":
        return None

    rail_center_x = 0.094
    rail_center_y = 0.156
    base_z = 0.0072
    top_z = 2.04
    base = (rail_center_x, rail_center_y, base_z)
    top = (rail_center_x, 0.71, top_z)
    spacing = 0.10
    source_texture = image.convert("RGBA").copy()
    backing = Image.new("RGBA", source_texture.size, (104, 99, 88, 255))
    backing.alpha_composite(source_texture)
    source_texture = backing
    if PROJECTION not in images:
        images[PROJECTION] = source_texture

    left_path = (
        (base[0], base[1] + spacing / 2, base[2]),
        (top[0], top[1] + spacing / 2, top[2]),
    )
    right_path = (
        (base[0], base[1] - spacing / 2, base[2]),
        (top[0], top[1] - spacing / 2, top[2]),
    )
    wood_paths = [right_path]
    if WOOD not in images:
        images[WOOD] = _sampled_finish(image, wood_paths, values)
    if GREEN not in images:
        images[GREEN] = _patch_finish(image, (18, 91, 26, 110), (42, 145, 126), values)
    if BLUE not in images:
        images[BLUE] = _patch_finish(image, (28, 136, 33, 141), (71, 105, 155), values)

    mesh = Mesh()
    rail_width, rail_depth = 0.045, 0.05
    rails = []
    for side in (1, -1):
        offset = (0, side * spacing / 2, 0)
        a = _add(base, offset)
        b = _add(top, offset)
        rails.append((a, b))
        _beam(mesh, a, b, rail_width, rail_depth, WOOD, image, values, (1, 0, 0))
        foot_bottom = (a[0], a[1], 0.0)
        foot_top = (a[0], a[1], 0.075)
        _beam(
            mesh,
            foot_bottom,
            foot_top,
            rail_width,
            rail_depth,
            WOOD,
            image,
            values,
            (1, 0, 0),
            project_front=False,
        )

    rung_count = 7
    for index in range(1, rung_count + 1):
        t = index / (rung_count + 1)
        left = tuple(rails[0][0][i] * (1 - t) + rails[0][1][i] * t for i in range(3))
        right = tuple(rails[1][0][i] * (1 - t) + rails[1][1][i] * t for i in range(3))
        left = (left[0], left[1], left[2])
        right = (right[0], right[1], right[2])
        _beam(mesh, left, right, 0.035, 0.055, WOOD, image, values, (0, 0, 1))

    left_a, left_b = rails[0]
    cap_start = 0.82
    cap_a = tuple(left_a[i] * (1 - cap_start) + left_b[i] * cap_start for i in range(3))
    cap_b = left_b
    _beam(mesh, cap_a, cap_b, 0.10, 0.06, GREEN, image, values, (1, 0, 0))

    band_a_t, band_b_t = 0.64, 0.68
    band_a = tuple(left_a[i] * (1 - band_a_t) + left_b[i] * band_a_t for i in range(3))
    band_b = tuple(left_a[i] * (1 - band_b_t) + left_b[i] * band_b_t for i in range(3))
    _beam(mesh, band_a, band_b, 0.045, 0.055, BLUE, image, values, (1, 0, 0))

    description = (
        "Two leaning rectangular timber rails, seven cross-rungs with physical overlap joints, "
        "a green upper rail wrap, and a blue mid-rail collar. Rails terminate on the floor. "
        "Rung count and hidden rear finishes are inferred from the single source-facing sprite; "
        "the cast shadow is excluded from geometry."
    )
    return mesh, description
