"""Finite, source-fitted wall sign divided along its original three tile cells."""

import statistics

from PIL import Image
from model_geometry import Mesh


FAMILY = "constown_rogers_sign"
NAMES = (
    "pineville_signs_03_36",
    "pineville_signs_03_37",
    "pineville_signs_03_38",
)
GRID_X = dict(zip(NAMES, (0, 1, 2)))
WALL_Y = -0.5
THICKNESS = 0.0078125
FRONT_Y = WALL_Y + THICKNESS
CAMERA_Z = 78.383666
SEAM_V = {124: (160.0, 222.5), 187: (191.5, 253.5)}


def _convex_hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("sign source mask has no polygonal footprint")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def _source_outline(image, threshold=200):
    alpha = image.convert("RGBA").getchannel("A")
    points = []
    for y in range(image.height):
        for x in range(image.width):
            if alpha.getpixel((x, y)) >= threshold:
                points.extend(((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
    hull = _convex_hull(points)
    # The source uses long straight edges with clipped outer corners. Removing
    # collinear mask steps leaves the physical perimeter without pixel stair steps.
    reduced = []
    for index, point in enumerate(hull):
        before, after = hull[index - 1], hull[(index + 1) % len(hull)]
        if (point[0] - before[0]) * (after[1] - point[1]) == (point[1] - before[1]) * (
            after[0] - point[0]
        ):
            continue
        reduced.append(point)
    if len(reduced) < 4:
        raise ValueError("sign source perimeter unexpectedly collapsed")
    return reduced


def _point(source_x, source_y, y):
    x = y + (source_x - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - source_y) / CAMERA_Z
    return x, y, z


def _normal_y(points):
    if len(points) < 3:
        return 0.0
    a = points[0]
    for index in range(1, len(points) - 1):
        b, c = points[index], points[index + 1]
        ab = tuple(b[i] - a[i] for i in range(3))
        ac = tuple(c[i] - a[i] for i in range(3))
        normal_y = ab[2] * ac[0] - ab[0] * ac[2]
        if abs(normal_y) > 1e-12:
            return normal_y
    return 0.0


def _remove_collinear(outline, source_outline):
    indices = list(range(len(outline)))
    changed = True
    while changed and len(indices) > 3:
        changed = False
        for position, current in enumerate(indices):
            previous = indices[position - 1]
            following = indices[(position + 1) % len(indices)]
            a, b, c = outline[previous], outline[current], outline[following]
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if abs(cross) <= 1e-9:
                indices.remove(current)
                changed = True
                break
    return [outline[i] for i in indices], [source_outline[i] for i in indices]


def _remove_fan_collinear(outline, source_outline):
    outline, source_outline = list(outline), list(source_outline)
    changed = True
    while changed and len(outline) > 3:
        changed = False
        origin = outline[0]
        for index in range(1, len(outline) - 1):
            a, b = outline[index], outline[index + 1]
            area = (a[0] - origin[0]) * (b[1] - origin[1]) - (a[1] - origin[1]) * (
                b[0] - origin[0]
            )
            if abs(area) <= 1e-9:
                del outline[index]
                del source_outline[index]
                changed = True
                break
    return outline, source_outline


def _surface(mesh, points, material, uvs, normal_sign=1):
    if _normal_y(points) * normal_sign < 0:
        points = list(reversed(points))
        uvs = list(reversed(uvs))
    mesh.face(points, material, uvs)


def _palette(color):
    return Image.new("RGBA", (8, 8), tuple(int(channel) for channel in color) + (255,))


def _edge_color(source_art):
    samples = []
    for name in NAMES:
        crop = source_art[name][1].convert("RGBA")
        width, height = crop.size
        for y in range(height):
            for x in range(width):
                if min(x, y, width - 1 - x, height - 1 - y) > 3:
                    continue
                r, g, b, alpha = crop.getpixel((x, y))
                if alpha >= 128 and max(r, g, b) < 220 and min(r, g, b) > 35:
                    samples.append((r, g, b))
    if not samples:
        raise ValueError("source sign frame has no usable edge samples")
    return tuple(
        round(statistics.median(sample[i] for sample in samples)) for i in range(3)
    )


def _build_section(name, values, image, edge, back):
    _, _, width, height, crop_x, crop_y, _, _ = values
    source_outline = _source_outline(image)
    outline = list(source_outline)
    gx = GRID_X[name]
    for side in (0, width):
        seam_x = crop_x + side + 64 * gx
        if seam_x not in SEAM_V:
            continue
        indices = [i for i, point in enumerate(source_outline) if point[0] == side]
        if len(indices) < 2:
            continue
        top = min(source_outline[i][1] for i in indices)
        bottom = max(source_outline[i][1] for i in indices)
        target_top, target_bottom = SEAM_V[seam_x]
        for index in indices:
            px, py = source_outline[index]
            ratio = (py - top) / (bottom - top)
            target = target_top + ratio * (target_bottom - target_top)
            outline[index] = (px, target - crop_y - 32 * gx)
    outline, source_outline = _remove_collinear(outline, source_outline)
    outline, source_outline = _remove_fan_collinear(outline, source_outline)
    front_points = [_point(crop_x + px, crop_y + py, FRONT_Y) for px, py in outline]
    back_points = [(x, WALL_Y, z) for x, _y, z in front_points]
    uvs = [(px / width, py / height) for px, py in source_outline]
    mesh = Mesh()
    _surface(mesh, front_points, FAMILY + "_print_" + name, uvs)
    _surface(
        mesh,
        [back_points[0], *reversed(back_points[1:])],
        back,
        [(0, 0)] * len(back_points),
        normal_sign=-1,
    )

    for index, (front_a, front_b) in enumerate(
        zip(range(len(front_points)), list(range(1, len(front_points))) + [0])
    ):
        a_px, _ = outline[front_a]
        b_px, _ = outline[front_b]
        at_left_boundary = abs(a_px) < 1e-9 and abs(b_px) < 1e-9
        at_right_boundary = abs(a_px - width) < 1e-9 and abs(b_px - width) < 1e-9
        if (at_left_boundary and gx > 0) or (at_right_boundary and gx < 2):
            continue
        mesh.face(
            [
                front_points[front_b],
                front_points[front_a],
                back_points[front_a],
                back_points[front_b],
            ],
            edge,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Constown42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("source_art is required for exact printed sign panels")
    expected_grid = f"{GRID_X[name]},0"
    if (
        props.get("Facing") != "S"
        or props.get("MoveType") != "WallObject"
        or "attachedN" not in props
        or props.get("SpriteGridPos") != expected_grid
    ):
        raise ValueError("unexpected Rogers sign facing, attachment or cell ownership")
    original_values, original_crop = source_art[name]
    if (
        tuple(values) != tuple(original_values)
        or image.size != original_crop.size
        or image.convert("RGBA").tobytes() != original_crop.convert("RGBA").tobytes()
    ):
        raise ValueError("generator image does not match the exact packed source crop")

    key = FAMILY + "_edge"
    if key not in images:
        samples = _edge_color(source_art)
        images[key] = _palette(samples)
    back_key = FAMILY + "_back"
    if back_key not in images:
        samples = _edge_color(source_art)
        images[back_key] = _palette(tuple(round(channel * 0.58) for channel in samples))
    print_key = FAMILY + "_print_" + name
    if (
        print_key in images
        and images[print_key].tobytes() != image.convert("RGBA").tobytes()
    ):
        raise ValueError("sprite-specific sign texture key collision")
    images[print_key] = image.convert("RGBA")

    mesh = _build_section(name, values, image, key, back_key)
    return (
        mesh,
        "thin finite printed Rogers sign section with shared three-cell frame and exact wall backing",
    )
