"""Finite, source-mapped grey awnings for Constown's two canopy facings."""

import math

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_tiles_01_10", "pineville_tiles_01_11"}
PREFIX = "constown_grey_canopy_"
SOURCE_CORNERS = {
    "pineville_tiles_01_10": ((61, 6), (126, 37), (77, 76), (16, 41)),
    "pineville_tiles_01_11": ((62, 6), (0, 37), (5, 76), (110, 41)),
}
WALL = {"pineville_tiles_01_10": ("y", -0.5), "pineville_tiles_01_11": ("x", -0.5)}


def point_in_polygon(x, y, polygon):
    inside = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            inside = not inside
    return inside


def make_fabric(image, corners):
    """Keep source paint inside the real roof footprint and make the cloth opaque."""
    crop = image.convert("RGBA").crop((0, 0, 128, 100))
    polygon = [tuple(map(float, p)) for p in corners]
    valid = []
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = crop.getpixel((x, y))
            if (
                point_in_polygon(x + 0.5, y + 0.5, polygon)
                and a > 16
                and max(r, g, b) - min(r, g, b) < 19
            ):
                valid.append((x, y))
    if not valid:
        raise ValueError("Canopy fabric polygon contains no source pixels")
    observed = set(valid)
    rgb = crop.convert("RGB")
    output = Image.new("RGBA", crop.size)
    px = output.load()
    for y in range(crop.height):
        for x in range(crop.width):
            source = crop.getpixel((x, y))
            if point_in_polygon(x + 0.5, y + 0.5, polygon):
                if (x, y) in observed:
                    color = source[:3]
                else:
                    sx, sy = min(valid, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
                    color = rgb.getpixel((sx, sy))
            else:
                color = (48, 48, 49)
            px[x, y] = color + (255,)
    return output


def world_from_source(pixel, name, edge):
    """Invert the fixed isometric camera at the observed wall/front depth."""
    u, v = pixel
    axis, fixed = WALL[name]
    if axis == "y":
        y = fixed if edge == "back" else 0.24
        x = (u - 64) / 64 + y
    else:
        x = fixed if edge == "back" else 0.24
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / 78.383666
    return (x, y, z)


def interp(a, b, t):
    return tuple(x * (1 - t) + y * t for x, y in zip(a, b))


def source_uv(pixel):
    return (pixel[0] / 127, pixel[1] / 99)


def add_box(mesh, center, axis, half_width, half_depth, material):
    length = math.dist((0, 0, 0), axis)
    if length < 1e-8:
        raise ValueError("zero-length canopy bracket member")
    direction = tuple(v / length for v in axis)
    reference = (0, 0, 1) if abs(direction[2]) < 0.9 else (0, 1, 0)
    side = (
        direction[1] * reference[2] - direction[2] * reference[1],
        direction[2] * reference[0] - direction[0] * reference[2],
        direction[0] * reference[1] - direction[1] * reference[0],
    )
    side_len = math.sqrt(sum(c * c for c in side))
    side = tuple(c / side_len for c in side)
    normal = (
        direction[1] * side[2] - direction[2] * side[1],
        direction[2] * side[0] - direction[0] * side[2],
        direction[0] * side[1] - direction[1] * side[0],
    )
    c = tuple(center)
    ends = [
        tuple(c[i] - direction[i] * length / 2 for i in range(3)),
        tuple(c[i] + direction[i] * length / 2 for i in range(3)),
    ]
    vertices = []
    for p in ends:
        for s, n in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vertices.append(
                tuple(
                    p[i] + side[i] * half_width * s + normal[i] * half_depth * n
                    for i in range(3)
                )
            )
    a, b, cc, d, e, f, g, h = vertices
    for face in (
        (a, d, cc, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, cc),
        (a, e, h, d),
        (b, cc, g, f),
    ):
        mesh.face(face, material)


def add_wall_plate(mesh, point, name, material):
    x, y, z = point
    if WALL[name][0] == "y":
        mesh.box(x - 0.019, x + 0.019, -0.5, -0.468, 1.68, 1.84, material)
    else:
        mesh.box(-0.5, -0.468, y - 0.019, y + 0.019, 1.68, 1.84, material)


def add_closed_roof(mesh, name, corners, material, underside):
    # Four-by-four bilinear panels give the cloth a slight real sag without
    # turning source antialiasing into geometry.
    grid = []
    for row in range(5):
        t = row / 4
        line = []
        for col in range(5):
            s = col / 4
            back = interp(corners[0], corners[1], s)
            front = interp(corners[3], corners[2], s)
            p = interp(back, front, t)
            sag = 0.008 * math.sin(math.pi * s) * math.sin(math.pi * t)
            line.append((p[0], p[1], p[2] - sag))
        grid.append(line)

    area = sum(
        a[0] * b[1] - b[0] * a[1] for a, b in zip(corners, corners[1:] + corners[:1])
    )
    positive_top = area > 0
    # The roof UVs follow each source pixel center at the same point on the grid.
    for r in range(4):
        for c in range(4):
            points = (grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c])
            indices = ((r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c))
            uv = []
            for rr, cc in indices:
                s, t = cc / 4, rr / 4
                back = interp(SOURCE_CORNERS[name][0], SOURCE_CORNERS[name][1], s)
                front = interp(SOURCE_CORNERS[name][3], SOURCE_CORNERS[name][2], s)
                uv.append(source_uv(interp(back, front, t)))
            if not positive_top:
                points = tuple(reversed(points))
                uv.reverse()
            mesh.face(points, material, uv)

    bottom = [[(p[0], p[1], p[2] - 0.018) for p in row] for row in grid]
    for r in range(4):
        for c in range(4):
            points = (
                bottom[r][c],
                bottom[r + 1][c],
                bottom[r + 1][c + 1],
                bottom[r][c + 1],
            )
            if not positive_top:
                points = tuple(reversed(points))
            mesh.face(points, underside)
    perimeter = (
        [grid[0][i] for i in range(5)]
        + [grid[i][4] for i in range(1, 5)]
        + [grid[4][i] for i in range(3, -1, -1)]
        + [grid[i][0] for i in range(3, 0, -1)]
    )
    if not positive_top:
        perimeter.reverse()
    lower = [(p[0], p[1], p[2] - 0.018) for p in perimeter]
    for i in range(len(perimeter)):
        j = (i + 1) % len(perimeter)
        mesh.face((perimeter[i], lower[i], lower[j], perimeter[j]), underside)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("Facing") != ("S" if name.endswith("_10") else "E"):
        raise ValueError("Source Facing does not match assigned canopy sprite")
    restored = Image.new("RGBA", (int(values[6]), int(values[7])), (0, 0, 0, 0))
    restored.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    image = restored
    key = PREFIX + name
    fabric_key, edge_key, support_key, rail_key = (
        key + "_fabric",
        key + "_edge",
        key + "_support",
        key + "_rail",
    )
    if fabric_key not in images:
        images[fabric_key] = make_fabric(image, SOURCE_CORNERS[name])
    pixels = image.convert("RGBA")
    draw_coords = range(4, 124)
    roof_rgb = [
        pixels.getpixel((x, y))[:3]
        for y in range(7, 78)
        for x in draw_coords
        if pixels.getpixel((x, y))[3] > 150
        and point_in_polygon(x + 0.5, y + 0.5, SOURCE_CORNERS[name])
    ]
    edge_color = (
        tuple(round(sum(c[i] for c in roof_rgb) / len(roof_rgb)) for i in range(3))
        if roof_rgb
        else (62, 62, 64)
    )
    support_samples = [
        pixels.getpixel((x, y))[:3]
        for y in range(64, 98)
        for x in range(128)
        if pixels.getpixel((x, y))[3] > 100
        and pixels.getpixel((x, y))[0] > 125
        and pixels.getpixel((x, y))[0] - pixels.getpixel((x, y))[2] > 15
    ]
    support_color = (
        tuple(
            round(sum(c[i] for c in support_samples) / len(support_samples))
            for i in range(3)
        )
        if support_samples
        else (188, 177, 134)
    )
    back_a, back_b = SOURCE_CORNERS[name][:2]
    dx, dy = back_b[0] - back_a[0], back_b[1] - back_a[1]
    length_sq = dx * dx + dy * dy
    rail_samples = []
    for py in range(100):
        for px in range(128):
            r, g, b, alpha = pixels.getpixel((px, py))
            t = max(
                0,
                min(
                    1,
                    ((px + 0.5 - back_a[0]) * dx + (py + 0.5 - back_a[1]) * dy)
                    / length_sq,
                ),
            )
            distance = math.hypot(
                px + 0.5 - back_a[0] - t * dx, py + 0.5 - back_a[1] - t * dy
            )
            if alpha > 128 and distance <= 1.5:
                rail_samples.append((r, g, b))
    rail_color = (
        tuple(
            round(sum(c[i] for c in rail_samples) / len(rail_samples)) for i in range(3)
        )
        if rail_samples
        else support_color
    )
    for mkey, color, size in (
        (edge_key, edge_color, (8, 8)),
        (support_key, support_color, (8, 8)),
        (rail_key, rail_color, (8, 8)),
    ):
        if mkey not in images:
            images[mkey] = Image.new("RGBA", size, color + (255,))

    src = SOURCE_CORNERS[name]
    back = (
        world_from_source(src[0], name, "back"),
        world_from_source(src[1], name, "back"),
    )
    front = (
        world_from_source(src[3], name, "front"),
        world_from_source(src[2], name, "front"),
    )
    corners = (back[0], back[1], front[1], front[0])
    mesh = Mesh()
    add_closed_roof(mesh, name, corners, fabric_key, edge_key)

    # A dark finite hem follows the free edge; the fitted pale rail is a real
    # wall-side member and physically intersects the rear cloth edge.
    for a, b, mat, width, depth in ((corners[3], corners[2], edge_key, 0.020, 0.012),):
        center = tuple((a[i] + b[i]) / 2 for i in range(3))
        add_box(mesh, center, tuple(b[i] - a[i] for i in range(3)), width, depth, mat)
    rail_center = tuple((corners[0][i] + corners[1][i]) / 2 for i in range(3))
    if WALL[name][0] == "y":
        rail_center = (rail_center[0], -0.488, rail_center[2])
    else:
        rail_center = (-0.488, rail_center[1], rail_center[2])
    add_box(
        mesh,
        rail_center,
        tuple(corners[1][i] - corners[0][i] for i in range(3)),
        0.012,
        0.008,
        rail_key,
    )

    # The reference reveals the near-side bracket; the far-side support is
    # occluded and its exact construction is not recoverable from these views.
    for edge in (1,):
        back_pt = corners[edge]
        front_pt = corners[3 if edge == 0 else 2]
        add_wall_plate(mesh, back_pt, name, support_key)
        low = (back_pt[0], back_pt[1], 1.70)
        t = 0.45 if name.endswith("_10") else 0.55
        brace_end = tuple(back_pt[i] * (1 - t) + front_pt[i] * t for i in range(3))
        brace_end = (brace_end[0], brace_end[1], brace_end[2] - 0.005)
        upper_mount = (back_pt[0], back_pt[1], 1.81)
        for a, b, w in ((low, brace_end, 0.010), (upper_mount, brace_end, 0.010)):
            center = tuple((a[i] + b[i]) / 2 for i in range(3))
            add_box(
                mesh,
                center,
                tuple(b[i] - a[i] for i in range(3)),
                w,
                0.020,
                support_key,
            )
    description = "Source-mapped closed grey striped awning with hem, wall rail, wall plates and intersecting twin cantilever brackets; source plane and dimensions fitted per facing"
    return mesh, description
