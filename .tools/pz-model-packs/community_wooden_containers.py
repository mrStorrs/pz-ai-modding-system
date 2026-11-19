"""Build source-fitted open wooden containers and the observed orange planting."""

import hashlib
import math
import statistics
from PIL import Image

from model_geometry import Mesh


OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {
    "DylansGardenStuff01_19": "bare",
    "DylansGardenStuff01_21": "flowers",
}
K = 78.383666
BOX_LENGTH = 112 / 128
BOX_HEIGHT = (224 + 32 * (-0.15625 - BOX_LENGTH) - 106) / K
POST = 0.075
WALL = 0.045
SOIL_Z = 0.98


def _fullcanvas(values, art):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(art.convert("RGBA"), (values[4], values[5]))
    return canvas


def _source_uv(point):
    x, y, z = point
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return (
        max(0.0, min(1.0, (u - 0.5) / 127)),
        max(0.0, min(1.0, (v - 0.5) / 255)),
    )


def _box_uv(point, bounds, normal):
    x0, x1, y0, y1, z0, z1 = bounds
    x, y, z = point
    if abs(normal[0]) > 0:
        return ((y - y0) / max(1e-8, y1 - y0), (z - z0) / max(1e-8, z1 - z0))
    if abs(normal[1]) > 0:
        return ((x - x0) / max(1e-8, x1 - x0), (z - z0) / max(1e-8, z1 - z0))
    return ((x - x0) / max(1e-8, x1 - x0), (y - y0) / max(1e-8, y1 - y0))


def _lit_source(image, factor, fallback):
    result = Image.new("RGBA", image.size)
    tile = fallback.convert("RGBA")
    for y in range(0, image.height, tile.height):
        for x in range(0, image.width, tile.width):
            result.alpha_composite(
                tile.crop(
                    (
                        0,
                        0,
                        min(tile.width, image.width - x),
                        min(tile.height, image.height - y),
                    )
                ),
                (x, y),
            )
    result.alpha_composite(image)
    pixels = result.load()
    for y in range(result.height):
        for x in range(result.width):
            r, g, b, alpha = pixels[x, y]
            if alpha:
                pixels[x, y] = (
                    min(255, round(r / factor)),
                    min(255, round(g / factor)),
                    min(255, round(b / factor)),
                    255,
                )
    return result


def _wood_patch(source, box, darken=1.0):
    patch = source.crop(box).convert("RGBA")
    if patch.width < 2 or patch.height < 2:
        raise ValueError("Wood sample patch is empty")
    px = patch.load()
    opaque = []
    for y in range(patch.height):
        for x in range(patch.width):
            r, g, b, a = px[x, y]
            if a:
                opaque.append((r, g, b))
    fill = tuple(
        round(statistics.median(color[i] for color in opaque)) for i in range(3)
    )
    for y in range(patch.height):
        for x in range(patch.width):
            r, g, b, a = px[x, y]
            if not a:
                r, g, b = fill
            px[x, y] = (
                round(r * darken),
                round(g * darken),
                round(b * darken),
                255,
            )
    return patch


def _sampled_color(source, predicate, fallback):
    values = [
        pixel[:3] for pixel in source.getdata() if pixel[3] >= 128 and predicate(*pixel)
    ]
    if not values:
        return fallback
    return tuple(
        round(statistics.median(color[i] for color in values)) for i in range(3)
    )


def _grain(color, key):
    texture = Image.new("RGBA", (16, 16))
    for y in range(texture.height):
        for x in range(texture.width):
            delta = ((x * 17 + y * 29 + key * 11) % 9) - 4
            texture.putpixel(
                (x, y),
                tuple(max(0, min(255, channel + delta)) for channel in color) + (255,),
            )
    return texture


def _palette(source):
    orange = _sampled_color(
        source,
        lambda r, g, b, a: r > 150 and 40 < g < 180 and b < 95 and r > g * 1.25,
        (174, 86, 27),
    )
    orange = tuple(min(255, round(channel * 1.08)) for channel in orange)
    bright = _sampled_color(
        source,
        lambda r, g, b, a: r > 185 and 50 < g < 180 and b < 100 and r > g * 1.25,
        (202, 101, 31),
    )
    bright = tuple(min(255, round(channel * 1.08)) for channel in bright)
    dark = (
        min(255, round(orange[0] * 0.78)),
        min(255, round(orange[1] * 0.70)),
        min(255, round(orange[2] * 0.72)),
    )
    leaf = _sampled_color(
        source,
        lambda r, g, b, a: 45 < g and g > r * 1.12 and g > b * 1.12 and r < 145,
        (80, 91, 35),
    )
    leaf_light = _sampled_color(
        source,
        lambda r, g, b, a: 65 < g < 150 and g > r * 1.25 and g > b * 1.2 and r < 125,
        (95, 111, 43),
    )
    leaf_dark = _sampled_color(
        source,
        lambda r, g, b, a: 20 < g < 90 and g > r * 1.15 and g > b * 1.1 and r < 80,
        (43, 65, 26),
    )
    leaf = tuple(min(255, round(channel * 1.12)) for channel in leaf)
    leaf_light = tuple(min(255, round(channel * 1.10)) for channel in leaf_light)
    leaf_dark = tuple(min(255, round(channel * 1.12)) for channel in leaf_dark)
    return orange, bright, dark, leaf, leaf_light, leaf_dark


def _materials(source_art, images):
    required = {
        *(
            f"community_wooden_containers_source_19_{plane}"
            for plane in ("x", "y", "top")
        ),
        "community_wooden_containers_backwood",
        "community_wooden_containers_insidewood",
        "community_wooden_containers_soil",
        "community_wooden_containers_nails",
        "community_wooden_containers_flower_mid",
        "community_wooden_containers_flower_light",
        "community_wooden_containers_flower_dark",
        "community_wooden_containers_leaf_mid",
        "community_wooden_containers_leaf_light",
        "community_wooden_containers_leaf_dark",
    }
    if required.issubset(images):
        return
    canvases = {name: _fullcanvas(*source_art[name]) for name in NAMES}
    soil_source = canvases["DylansGardenStuff01_19"]
    plant_source = canvases["DylansGardenStuff01_21"]
    wood_patch = _rear_wood(soil_source)
    inside_patch = _wood_patch(soil_source, (38, 176, 54, 192), 0.72)
    soil_patch = _wood_patch(soil_source, (42, 113, 76, 139))
    for plane, factor in (("x", 0.755), ("y", 0.79), ("top", 0.9531)):
        key = f"community_wooden_containers_source_19_{plane}"
        if key not in images:
            images[key] = _lit_source(soil_source, factor, wood_patch)
    for key, image in (
        ("community_wooden_containers_backwood", wood_patch),
        ("community_wooden_containers_insidewood", inside_patch),
        ("community_wooden_containers_soil", soil_patch),
    ):
        if key not in images:
            images[key] = image
    palette = _palette(plant_source)
    for key, color in zip(
        (
            "community_wooden_containers_flower_mid",
            "community_wooden_containers_flower_light",
            "community_wooden_containers_flower_dark",
            "community_wooden_containers_leaf_mid",
            "community_wooden_containers_leaf_light",
            "community_wooden_containers_leaf_dark",
        ),
        palette,
    ):
        if key not in images:
            images[key] = _grain(color, len(key))
    nail_color = _sampled_color(
        soil_source,
        lambda r, g, b, a: a >= 128 and r < 70 and g < 55 and b < 40,
        (39, 27, 19),
    )
    nail_key = "community_wooden_containers_nails"
    if nail_key not in images:
        images[nail_key] = _grain(nail_color, 17)


def _face_material(name, normal):
    # Both variants share a crate; the bare source recovers wood hidden by foliage.
    suffix = "19"
    if normal == (1, 0, 0):
        return f"community_wooden_containers_source_{suffix}_x", True
    if normal == (0, 1, 0):
        return f"community_wooden_containers_source_{suffix}_y", True
    if normal == (0, 0, 1):
        return f"community_wooden_containers_source_{suffix}_top", True
    if normal in ((0, -1, 0), (-1, 0, 0)):
        return "community_wooden_containers_insidewood", False
    return "community_wooden_containers_backwood", False


def _cylinder_between(mesh, a, b, radius, material, sides=8):
    mesh.segment(a, b, radius, material, sides)


def _inner_box(values, source):
    bbox = source.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    if bbox is None:
        raise ValueError("Container has no visible source pixels")
    left, top, right, bottom = bbox
    length = BOX_LENGTH
    center_u = (left + right) / 2
    center_difference = (center_u - 64) / 64
    center_sum = (bottom - 1 - 224) / 32 - length
    cx = (center_difference + center_sum) / 2
    cy = (center_sum - center_difference) / 2
    h = BOX_HEIGHT
    return (cx, cy, length, h, bbox)


def _flower_centers(source):
    pixels = source.load()
    remaining = {
        (x, y)
        for y in range(source.height)
        for x in range(source.width)
        if (
            lambda r, g, b, a: a >= 128
            and r > 150
            and 40 < g < 180
            and b < 95
            and r > g * 1.25
        )(*pixels[x, y])
    }
    result = []
    while remaining:
        start = min(remaining, key=lambda p: (p[1], p[0]))
        remaining.remove(start)
        queue = [start]
        points = []
        while queue:
            x, y = queue.pop()
            points.append((x, y))
            for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    queue.append(neighbor)
        if len(points) >= 4:
            count = max(1, round(len(points) / 16))
            mean = (
                sum(p[0] for p in points) / len(points),
                sum(p[1] for p in points) / len(points),
            )
            centers = [
                max(points, key=lambda p: (p[0] - mean[0]) ** 2 + (p[1] - mean[1]) ** 2)
            ]
            while len(centers) < count:
                candidate = max(
                    points,
                    key=lambda p: min(
                        (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2 for c in centers
                    ),
                )
                if (
                    min(
                        (candidate[0] - c[0]) ** 2 + (candidate[1] - c[1]) ** 2
                        for c in centers
                    )
                    < 20
                ):
                    break
                centers.append(candidate)
            for _ in range(8):
                groups = [[] for _ in centers]
                for point in points:
                    slot = min(
                        range(len(centers)),
                        key=lambda i: (point[0] - centers[i][0]) ** 2
                        + (point[1] - centers[i][1]) ** 2,
                    )
                    groups[slot].append(point)
                centers = [
                    (
                        (
                            sum(p[0] for p in group) / len(group),
                            sum(p[1] for p in group) / len(group),
                        )
                        if group
                        else centers[i]
                    )
                    for i, group in enumerate(groups)
                ]
            result.extend(
                (len(group), centers[i][0], centers[i][1])
                for i, group in enumerate(groups)
                if group
            )
    return sorted(result, key=lambda p: (p[2], p[1]))


def _pixel_to_world(u, v, box_bounds):
    """Invert the source projection while keeping foliage over the finite box."""
    du = (u - 64) / 64
    x0, x1, y0, y1 = box_bounds
    margin = 0.15
    x0, x1, y0, y1 = x0 - margin, x1 + margin, y0 - margin, y1 + margin
    sum_min = max(2 * x0 - du, 2 * y0 + du)
    sum_max = min(2 * x1 - du, 2 * y1 + du)
    minimum_z = SOIL_Z + 0.035
    maximum_z = 1.62
    source_v = (v - 224) / 32
    sum_min = max(sum_min, source_v + K * minimum_z / 32)
    sum_max = min(sum_max, source_v + K * maximum_z / 32)
    if sum_min > sum_max:
        # Preserve the source's horizontal coordinate and choose the closest
        # physically possible height when edge flowers overhang the box.
        sum_value = min(maximum_z, max(minimum_z, 1.39))
        sum_value = (v - 224 + K * sum_value) / 32
        sum_value = min(sum_max, max(sum_min, sum_value))
    else:
        desired_height = min(1.435, max(0.975, 1.405 - 0.007 * (v - 100)))
        desired_sum = (v - 224 + K * desired_height) / 32
        sum_value = min(sum_max, max(sum_min, desired_sum))
    height = (224 + 32 * sum_value - v) / K
    return (0.5 * (du + sum_value), 0.5 * (-du + sum_value), height)


def _flower(mesh, center, index, scale=1.0):
    radius = 0.036 * scale
    center = (center[0], center[1], center[2] - 0.0064)
    rings = []
    for r, z in ((radius, 0), (radius * 0.75, 0.018 * scale)):
        rings.append(
            [
                (
                    center[0] + r * math.cos(math.tau * i / 6 + index * 0.17),
                    center[1] + r * math.sin(math.tau * i / 6 + index * 0.17),
                    center[2] + z,
                )
                for i in range(6)
            ]
        )
    top = (center[0], center[1], center[2] + 0.026 * scale)
    bottom = (center[0], center[1], center[2] - 0.006)
    key = "community_wooden_containers_flower_mid"
    for i in range(6):
        j = (i + 1) % 6
        mesh.face([bottom, rings[0][j], rings[0][i]], key)
        mesh.face([rings[0][i], rings[0][j], rings[1][j], rings[1][i]], key)
        mesh.face([rings[1][i], rings[1][j], top], key)


def _planter(mesh, name, source_art, images):
    values, crop = source_art[name]
    cx, cy, length, height, _bbox = _inner_box(values, _fullcanvas(values, crop))
    # Keep the planted box aligned to the bare variant's visible wooden base.
    if name.endswith("_21"):
        base_values, base_crop = source_art["DylansGardenStuff01_19"]
        cx, cy, base_length, height, _ = _inner_box(
            base_values, _fullcanvas(base_values, base_crop)
        )
        length = base_length
        cx += 1 / 128
    x0, x1 = cx - length / 2, cx + length / 2
    y0, y1 = cy - length / 2, cy + length / 2
    floor_z, middle0, middle1, top0 = 0.0, 0.48, 0.57, height - 0.09
    bands = ((floor_z, 0.09), (middle0, middle1), (top0, height))
    plank_intervals = ((0.09, middle0), (middle1, top0))

    wood_boxes = []

    def add_wood(mesh, name, bounds):
        wood_boxes.append(bounds)

    for px in (x0, x1 - POST):
        for py in (y0, y1 - POST):
            add_wood(mesh, name, (px, px + POST, py, py + POST, floor_z, height))

    for low, high in bands:
        # Four-sided rails butt into the corner posts, leaving one uninterrupted open top.
        for xlo, xhi in ((x0 + POST, x1 - POST),):
            add_wood(
                mesh,
                name,
                (
                    xlo - 0.002,
                    xhi + 0.002,
                    y1 - WALL,
                    y1 - 0.001,
                    max(low, 0.001),
                    min(high, height - 0.001),
                ),
            )
            add_wood(
                mesh,
                name,
                (
                    xlo - 0.002,
                    xhi + 0.002,
                    y0 + 0.001,
                    y0 + WALL,
                    max(low, 0.001),
                    min(high, height - 0.001),
                ),
            )
        for ylo, yhi in ((y0 + POST, y1 - POST),):
            add_wood(
                mesh,
                name,
                (
                    x0 + 0.001,
                    x0 + WALL,
                    ylo - 0.002,
                    yhi + 0.002,
                    max(low, 0.001),
                    min(high, height - 0.001),
                ),
            )
            add_wood(
                mesh,
                name,
                (
                    x1 - WALL,
                    x1 - 0.001,
                    ylo - 0.002,
                    yhi + 0.002,
                    max(low, 0.001),
                    min(high, height - 0.001),
                ),
            )

    count = 4
    for low, high in plank_intervals:
        for side in range(4):
            for index in range(count):
                available = length - 2 * POST
                gap = 0.004
                width = (available - gap * (count - 1)) / count
                p0 = x0 + POST + index * (width + gap)
                p1 = p0 + width
                q0 = y0 + POST + index * (width + gap)
                q1 = q0 + width
                if side == 0:
                    bounds = (p0, p1, y1 - WALL, y1 - 0.018, low - 0.002, high + 0.002)
                elif side == 1:
                    bounds = (p0, p1, y0 + 0.018, y0 + WALL, low - 0.002, high + 0.002)
                elif side == 2:
                    bounds = (x1 - WALL, x1 - 0.018, q0, q1, low - 0.002, high + 0.002)
                else:
                    bounds = (x0 + 0.018, x0 + WALL, q0, q1, low - 0.002, high + 0.002)
                add_wood(mesh, name, bounds)

    # Short interior floor slats sit above the grounded lower perimeter rails.
    add_wood(
        mesh,
        name,
        (
            x0 + WALL - 0.002,
            x1 - WALL + 0.002,
            y0 + WALL - 0.002,
            y1 - WALL + 0.002,
            0.075,
            0.12,
        ),
    )
    for bounds in wood_boxes:
        _wood_box(mesh, bounds, (x0, x1, y0, y1, 0, height))

    # The soil is a real supported fill volume with a slightly uneven, textured top.
    sx0, sx1 = x0 + WALL + 0.004, x1 - WALL - 0.004
    sy0, sy1 = y0 + WALL + 0.004, y1 - WALL - 0.004
    soil_key = "community_wooden_containers_soil"
    _soil(mesh, (sx0, sx1, sy0, sy1, 0.12, SOIL_Z), soil_key)

    # Small iron nail heads are placed at visible post/rail joints.
    nail = "community_wooden_containers_nails"
    nail_radius = 0.016
    nail_depth = 0.008

    def add_nail(a, b):
        first = len(mesh.faces)
        key = nail + "_part_" + str(first)
        images[key] = images[nail]
        _cylinder_between(mesh, a, b, nail_radius, nail, sides=5)
        for fi in range(first, len(mesh.faces)):
            points, _, uv = mesh.faces[fi]
            mesh.faces[fi] = (points, key, uv)

    joint_z = (0.045, (middle0 + middle1) / 2, height - 0.045)
    for py in (y0 + POST / 2, y1 - POST / 2):
        for z in joint_z:
            start = (x1 - 0.007, py, z)
            end = (x1 + nail_depth, py, z)
            add_nail(start, end)
    for px in (x0 + POST / 2, x1 - POST / 2):
        for z in joint_z:
            start = (px, y1 - 0.007, z)
            end = (px, y1 + nail_depth, z)
            add_nail(start, end)

    prefix = "community_wooden_containers_finished_" + name + "_"
    bare = _fullcanvas(*source_art["DylansGardenStuff01_19"])
    shared = "community_wooden_containers_source_19_x"
    source_fields = {
        f"community_wooden_containers_source_19_{plane}" for plane in ("x", "y", "top")
    }
    for fi, (points, key, uv) in enumerate(mesh.faces):
        if key in source_fields:
            mesh.faces[fi] = (points, shared, uv)
    shift = (1 / 128, 0) if name.endswith("_21") else (0, 0)
    _finish(mesh, bare, images, set(), prefix + "wood_", shift)
    wood = mesh
    mesh = Mesh()
    flower_count = 0
    if name.endswith("_21"):
        plant_canvas = _fullcanvas(*source_art[name])
        heads = _flower_centers(plant_canvas)
        stems = []
        for index, (_area, u, v) in enumerate(heads):
            hx, hy, hz = _pixel_to_world(u + 0.5, v + 0.5, (x0, x1, y0, y1))
            # Unobserved crown depth varies rigid blossom positions along the source camera ray.
            depth = 0.13 * math.sin(index * 2.399963)
            hx += 0.6123724357 * depth
            hy += 0.6123724357 * depth
            hz += 0.5 * depth
            # Roots stay in the opening; the narrow stems can lean to the source-observed edge blooms.
            root_angle = index * 2.399963
            root_spread = 0.045 + (index % 3) * 0.03
            rx = min(
                sx1 - 0.035, max(sx0 + 0.035, hx + math.cos(root_angle) * root_spread)
            )
            ry = min(
                sy1 - 0.035, max(sy0 + 0.035, hy + math.sin(root_angle) * root_spread)
            )
            stalk_base = (rx, ry, SOIL_Z - 0.045)
            stalk_top = (hx, hy, hz + 0.0012)
            _cylinder_between(
                mesh,
                stalk_base,
                stalk_top,
                0.0035,
                "community_wooden_containers_leaf_dark",
                sides=3,
            )
            stems.append((stalk_base, stalk_top))
            _flower(
                mesh, (hx, hy, hz), index, max(0.72, min(1.25, math.sqrt(_area / 16)))
            )
            flower_count += 1
        _guided_foliage(mesh, plant_canvas, stems)

    if mesh.faces:
        _finish(mesh, plant_canvas, images, set(), prefix + "plant_")
        offset = len(wood.faces)
        wood.faces.extend(mesh.faces)
        wood.face_normals.update({offset + k: v for k, v in mesh.face_normals.items()})
    mesh = wood
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} uses {mesh.triangles()} triangles")
    if min(p[2] for face, _, _ in mesh.faces for p in face) < -1e-7:
        raise ValueError(f"{name} extends below the grounded box base")
    return mesh, (
        f"Source-fitted open four-sided wooden container, {length:.3f} tile square "
        f"footprint and {height:.3f} tile side height, with three perimeter rail levels, "
        f"four continuous corner posts, segmented upright planks, interior floor and "
        f"soil fill, and grounded bottom rails. {flower_count} individually modeled "
        "orange flower heads with rooted stems and finite green leaves."
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    e = SOURCE[name]
    if (
        tuple(values) != e["values"]
        or hashlib.sha256(image.tobytes()).hexdigest() != e["sha256"]
    ):
        raise ValueError("Original planter source packing/pixels changed")
    if {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    } != e["properties"]:
        raise ValueError("Original planter metadata changed")
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError(
            "Both exact source variants are required to build the shared container forms"
        )
    for reference, entry in SOURCE.items():
        packed, original = source_art[reference]
        if (
            tuple(packed) != entry["values"]
            or hashlib.sha256(original.tobytes()).hexdigest() != entry["sha256"]
        ):
            raise ValueError("Shared original planter/flower reference changed")
    if (
        props.get("CustomName") != "Wooden containers"
        or props.get("Material") != "Wood"
    ):
        raise ValueError(f"Unexpected source properties for {name}")
    actual_values, actual_image = source_art[name]
    if tuple(actual_values) != tuple(values) or actual_image.size != image.size:
        raise ValueError("Source art/value mismatch")
    _materials(source_art, images)
    mesh, description = _planter(
        mesh=Mesh(), name=name, source_art=source_art, images=images
    )
    return mesh, description


def _soil(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    n = 3
    grid = []
    for j in range(n + 1):
        grid.append(
            [
                (
                    x0 + (x1 - x0) * i / n,
                    y0 + (y1 - y0) * j / n,
                    z1 + 0.004 * math.sin(i * 2.7 + j * 1.9),
                )
                for i in range(n + 1)
            ]
        )
    for j in range(n):
        for i in range(n):
            a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
            mesh.face([a, b, c], material)
            mesh.face([a, c, d], material)
    ring = (
        grid[0]
        + [grid[j][-1] for j in range(1, n + 1)]
        + list(reversed(grid[-1][:-1]))
        + [grid[j][0] for j in range(n - 1, 0, -1)]
    )
    center = ((x0 + x1) / 2, (y0 + y1) / 2, z0)
    for i, a in enumerate(ring):
        b = ring[(i + 1) % len(ring)]
        aa = (a[0], a[1], z0)
        bb = (b[0], b[1], z0)
        mesh.face([aa, bb, b, a], material)
        mesh.face([center, bb, aa], material)


def _own_finish(key, pixel):
    r, g, b, a = pixel
    if "flower_" in key:
        return r > g * 1.25 and r > b * 1.4 and r > 110
    if "leaf_" in key:
        return g > r * 1.10 and g > b * 1.10
    return True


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
            else "community_wooden_containers_inferred_"
            + material.split("_part_", 1)[0]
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
        if pixel[3] >= 128 and _own_finish(key, pixel):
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


SOURCE = {
    "DylansGardenStuff01_19": {
        "values": (242, 314, 116, 143, 3, 106, 128, 256),
        "sha256": "fca1741a69d19e3d9abc13b5d2305be116776df593d1945252775306a70afbbf",
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Wooden containers",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "65",
            "solidtrans": "",
        },
    },
    "DylansGardenStuff01_21": {
        "values": (740, 0, 113, 151, 7, 98, 128, 256),
        "sha256": "4d97012c2e38b057347a45e028105ace561b5273e4728d8c64f95066fc855ea5",
        "properties": {
            "BlocksPlacement": "",
            "CustomName": "Wooden containers",
            "IsMoveAble": "",
            "Material": "Wood",
            "Material2": "Wood",
            "Material3": "Nails",
            "PickUpWeight": "65",
            "solidtrans": "",
        },
    },
}


def _rear_wood(canvas):
    # Rectify observed plain wood; rear fasteners are not copied as painted hardware.
    values = (0, 0, 128, 256, 0, 0, 128, 256)
    cx, cy, length, height, _ = _inner_box(values, canvas)
    x = cx + length / 2
    y0 = cy - length / 2
    result = Image.new("RGBA", (64, 96))
    joint_z = (0.045, 0.525, height - 0.045)
    for iy in range(96):
        for ix in range(64):
            y = y0 + length * (ix + 0.5) / 64
            z = height * (iy + 0.5) / 96
            near_nail = (
                any(abs(z - h) < 0.024 for h in joint_z)
                and min(abs(y - (y0 + POST / 2)), abs(y - (y0 + length - POST / 2)))
                < 0.025
            )
            if near_nail:
                y += 0.06 if y < cy else -0.06
            u = 64 + 64 * (x - y)
            v = 224 + 32 * (x + y) - K * z
            pixel = canvas.getpixel(
                (max(0, min(127, int(u))), max(0, min(255, int(v))))
            )
            result.putpixel((ix, iy), pixel if pixel[3] >= 128 else (0, 0, 0, 0))
    from nearest_pixels import nearest_pixels

    seeds = [
        (x, y)
        for y in range(96)
        for x in range(64)
        if result.getpixel((x, y))[3] >= 128
    ]
    near = nearest_pixels(seeds, 64, 96)
    for y in range(96):
        for x in range(64):
            sx, sy = near[y * 64 + x]
            result.putpixel((x, y), result.getpixel((sx, sy))[:3] + (255,))
    return result


def _wood_box(mesh, bounds, whole):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points, normal in (
        ((a, d, c, b), (0, 0, -1)),
        ((e, f, g, h), (0, 0, 1)),
        ((a, b, f, e), (0, -1, 0)),
        ((d, h, g, c), (0, 1, 0)),
        ((a, e, h, d), (-1, 0, 0)),
        ((b, c, g, f), (1, 0, 0)),
    ):
        material, projected = _face_material("", normal)
        if not projected and (
            (normal[0] < 0 and x0 < whole[0] + POST + 0.0001)
            or (normal[1] < 0 and y0 < whole[2] + POST + 0.0001)
        ):
            material = "community_wooden_containers_backwood"
        mesh.face(
            points,
            material,
            (
                [_source_uv(p) for p in points]
                if projected
                else [_box_uv(p, whole, normal) for p in points]
            ),
        )


def _guided_foliage(mesh, canvas, stems):
    import numpy as np

    groups = {}
    for y in range(256):
        for x in range(128):
            r, g, b, a = canvas.getpixel((x, y))
            if a >= 128 and g > 45 and g > r * 1.12 and g > b * 1.12 and r < 145:
                groups.setdefault((x // 6, y // 6), []).append((x + 0.5, y + 0.5))
    camera = np.array((0.6123724357, 0.6123724357, 0.5))
    right = np.array((2**-0.5, -(2**-0.5), 0))
    across = np.array((0.640856382, 0.640856382, -0.422618262))
    normal = np.cross(right, across)
    normal /= np.linalg.norm(normal)
    for index, (grid, pixels) in enumerate(sorted(groups.items())):
        if len(pixels) < 4:
            continue
        angle = math.radians(5 + (index * 17 % 16))
        across = np.array(
            (2**-0.5 * math.cos(angle), 2**-0.5 * math.cos(angle), -math.sin(angle))
        )
        normal = np.cross(right, across)
        normal /= np.linalg.norm(normal)
        projected_v = 32 * (across[0] + across[1]) - K * across[2]
        pixels = np.array(pixels)
        u, v = pixels.mean(0)
        cov = (pixels - pixels.mean(0)).T @ (pixels - pixels.mean(0)) / len(pixels)
        eigenvalues, eigenvectors = np.linalg.eigh(cov)
        axis = eigenvectors[:, 1]
        if axis[0] < 0:
            axis = -axis
        direction = right * axis[0] / 90.509668 + across * axis[1] / projected_v
        direction /= np.linalg.norm(direction)
        lateral = np.cross(normal, direction)
        lateral /= np.linalg.norm(lateral)
        length = min(0.125, max(0.055, 4.6 * math.sqrt(max(eigenvalues[1], 0.2)) / 86))
        width = min(0.065, max(0.027, 4.6 * math.sqrt(max(eigenvalues[0], 0.15)) / 80))
        z = 1.16
        total = (v - 224 + K * z) / 32
        difference = (u - 64) / 64
        origin = np.array(((total + difference) / 2, (total - difference) / 2, z))
        options = []
        for a, b in stems:
            a = np.array(a)
            d = np.array(b) - a
            q = a - origin
            dp = d - camera * (d @ camera)
            qp = q - camera * (q @ camera)
            t = min(0.94, max(0.25, -float(qp @ dp) / max(float(dp @ dp), 1e-12)))
            root = a + d * t
            center = origin + camera * ((root - origin) @ camera)
            options.append((float(np.linalg.norm(center - root)), root, center))
        _, root, center = min(options, key=lambda o: o[0])
        center = center - camera * 0.025
        length *= 1.30
        width *= 1.50
        ring = [
            center - direction * length / 2,
            center - lateral * width / 2,
            center + direction * length / 2,
            center + lateral * width / 2,
        ]
        top = center + normal * 0.0015
        bottom = center - normal * 0.005
        inside = center - normal * 0.0006
        key = (
            "community_wooden_containers_leaf_light"
            if index % 3 == 0
            else "community_wooden_containers_leaf_mid"
        )
        for i in range(4):
            j = (i + 1) % 4
            mesh.face([top, ring[i], ring[j]], key)
            mesh.face([bottom, ring[j], ring[i]], key)
        if np.linalg.norm(inside - root) > 0.002:
            mesh.segment(
                root, inside, 0.0030, "community_wooden_containers_leaf_dark", sides=3
            )
