"""Source-shaped, printed paper relief for Cathaya's two-cell grocery poster."""

from collections import defaultdict
import math

from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {
    "cathaya_furniture_02_0",
    "cathaya_furniture_02_1",
    "cathaya_furniture_02_2",
    "cathaya_furniture_02_3",
}
PREFIX = "cathaya_poster1_"
ALPHA_CUTOFF = 1
CONTOUR_TOLERANCE_PX = 0.45
PRINT_GAIN = 1.10
WALL = -0.5
SURFACE = -0.495
SEAM_SCREEN_U = {
    "cathaya_furniture_02_0": 4.0,
    "cathaya_furniture_02_1": 4.0,
    "cathaya_furniture_02_2": 124.0,
    "cathaya_furniture_02_3": 124.0,
}
PAPER_RGB = (247, 234, 202)


def polygon_area(points):
    return (
        sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        / 2
    )


def simplify_open(points, tolerance):
    if len(points) < 3:
        return points
    first, last = points[0], points[-1]
    dx, dy = last[0] - first[0], last[1] - first[1]
    length = math.hypot(dx, dy)
    distances = [
        (
            abs(dx * (first[1] - p[1]) - (first[0] - p[0]) * dy) / length
            if length
            else math.dist(first, p)
        )
        for p in points[1:-1]
    ]
    if not distances:
        return points
    split = max(range(len(distances)), key=distances.__getitem__) + 1
    if distances[split - 1] <= tolerance:
        return [first, last]
    return simplify_open(points[: split + 1], tolerance)[:-1] + simplify_open(
        points[split:], tolerance
    )


def simplify_loop(loop):
    split = max(range(1, len(loop)), key=lambda i: math.dist(loop[0], loop[i]))
    result = (
        simplify_open(loop[: split + 1], CONTOUR_TOLERANCE_PX)[:-1]
        + simplify_open(loop[split:] + loop[:1], CONTOUR_TOLERANCE_PX)[:-1]
    )
    if len(result) < 3 or abs(polygon_area(result)) < 1:
        raise ValueError("Poster alpha outline collapsed during simplification")
    return result


def outline(image):
    alpha = image.getchannel("A")
    pixels = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if alpha.getpixel((x, y)) >= ALPHA_CUTOFF
    }
    if not pixels:
        raise ValueError("Poster section has no supported alpha")
    remaining = set(pixels)
    components = []
    while remaining:
        seed = remaining.pop()
        todo, component = [seed], {seed}
        while todo:
            x, y = todo.pop()
            for neighbor in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.add(neighbor)
                    todo.append(neighbor)
        components.append(component)
    if len(components) != 1:
        raise ValueError(f"Expected one connected poster sheet, got {len(components)}")

    edges = defaultdict(list)
    for x, y in pixels:
        for neighbor, start, end in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbor not in pixels:
                edges[start].append(end)
    loops = []
    while edges:
        start = min(edges)
        current = start
        polygon = [start]
        while True:
            candidates = edges[current]
            nxt = min(candidates)
            candidates.remove(nxt)
            if not candidates:
                del edges[current]
            if nxt == start:
                break
            polygon.append(nxt)
            current = nxt
        if len(polygon) >= 3 and abs(polygon_area(polygon)) >= 1:
            loops.append(simplify_loop(polygon))
    if len(loops) != 1:
        raise ValueError(f"Expected one poster perimeter, got {len(loops)} loops")
    perimeter = loops[0]
    if polygon_area(perimeter) < 0:
        perimeter.reverse()
    return perimeter, len(pixels)


def triangulate(points):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    active = list(range(len(points)))
    result = []
    while len(active) > 3:
        for index, b in enumerate(active):
            a, c = active[index - 1], active[(index + 1) % len(active)]
            if cross(points[a], points[b], points[c]) <= 1e-9:
                continue
            if any(
                all(
                    cross(points[x], points[y], points[q]) >= -1e-9
                    for x, y in ((a, b), (b, c), (c, a))
                )
                for q in active
                if q not in (a, b, c)
            ):
                continue
            result.append((a, b, c))
            del active[index]
            break
        else:
            raise ValueError("Unable to triangulate poster outline")
    result.append(tuple(active))
    return result


def padded_texture(image):
    padded = Image.new("RGBA", (image.width + 2, image.height + 2))
    padded.paste(image, (1, 1))
    for x in range(image.width):
        padded.putpixel((x + 1, 0), image.getpixel((x, 0)))
        padded.putpixel(
            (x + 1, image.height + 1), image.getpixel((x, image.height - 1))
        )
    for y in range(image.height):
        padded.putpixel((0, y + 1), image.getpixel((0, y)))
        padded.putpixel((image.width + 1, y + 1), image.getpixel((image.width - 1, y)))
    for x, sx in ((0, 0), (image.width + 1, image.width - 1)):
        for y, sy in ((0, 0), (image.height + 1, image.height - 1)):
            padded.putpixel((x, y), image.getpixel((sx, sy)))
    if PRINT_GAIN != 1:
        rgb = padded.convert("RGB").point(
            lambda value: min(255, round(value * PRINT_GAIN))
        )
        rgb.putalpha(padded.getchannel("A"))
        padded = rgb
    return padded


def point(pixel, values, west):
    px = pixel[0] + values[4]
    py = pixel[1] + values[5]
    offset = (px - 64) / 64
    if west:
        x, y = SURFACE, SURFACE - offset
    else:
        x, y = SURFACE + offset, SURFACE
    z = (224 + 32 * (x + y) - py) / 78.383666
    return (x, y, z)


def source_uv(pixel, image):
    return (
        (pixel[0] + 0.5) / (image.width + 1),
        (pixel[1] + 0.5) / (image.height + 1),
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    west = "attachedW" in props
    expected_west = name.endswith("_0") or name.endswith("_1")
    if west != expected_west:
        raise ValueError(f"Facing/attachment disagreement for {name}")

    front_key = PREFIX + name + "_print"
    paper_key = PREFIX + name + "_paper"
    images.setdefault(front_key, padded_texture(image))
    images.setdefault(paper_key, Image.new("RGBA", (8, 8), PAPER_RGB + (255,)))

    perimeter, source_pixels = outline(image)
    gx, gy = map(int, props.get("SpriteGridPos", "0,0").split(","))
    seam_local_u = SEAM_SCREEN_U[name] - 64 * (gx - gy)
    partner_name = {
        "cathaya_furniture_02_0": "cathaya_furniture_02_1",
        "cathaya_furniture_02_1": "cathaya_furniture_02_0",
        "cathaya_furniture_02_2": "cathaya_furniture_02_3",
        "cathaya_furniture_02_3": "cathaya_furniture_02_2",
    }[name]
    if source_art is None or partner_name not in source_art:
        raise ValueError(f"Missing original paired section for {name}")
    partner_values, partner_image = source_art[partner_name]
    partner_perimeter, _ = outline(partner_image)
    partner_props = {
        "cathaya_furniture_02_0": {"SpriteGridPos": "0,1"},
        "cathaya_furniture_02_1": {"SpriteGridPos": "0,0"},
        "cathaya_furniture_02_2": {"SpriteGridPos": "0,0"},
        "cathaya_furniture_02_3": {"SpriteGridPos": "1,0"},
    }[partner_name]
    partner_gx, partner_gy = map(int, partner_props["SpriteGridPos"].split(","))
    partner_seam = SEAM_SCREEN_U[partner_name] - 64 * (partner_gx - partner_gy)
    partner_world_points = [
        point(p, partner_values, west)
        for p in partner_perimeter
        if abs(p[0] + partner_values[4] - partner_seam) < 1e-7
    ]
    if len(partner_world_points) != 2:
        raise ValueError(f"Expected one paired seam in {partner_name}")
    partner_z = sorted(p[2] for p in partner_world_points)
    seam_indices = [
        i
        for i, a in enumerate(perimeter)
        if abs(a[0] + values[4] - seam_local_u) < 1e-7
        and abs(perimeter[(i + 1) % len(perimeter)][0] + values[4] - seam_local_u)
        < 1e-7
    ]
    if len(seam_indices) != 1:
        raise ValueError(f"Expected one seam edge in {name}, got {len(seam_indices)}")
    seam_i = seam_indices[0]
    seam_j = (seam_i + 1) % len(perimeter)
    seam_a, seam_b = perimeter[seam_i], perimeter[seam_j]
    current_z = sorted((point(seam_a, values, west)[2], point(seam_b, values, west)[2]))
    common_interval = (max(current_z[0], partner_z[0]), min(current_z[1], partner_z[1]))
    if common_interval[0] >= common_interval[1]:
        raise ValueError(f"Paired sections have no shared seam interval: {name}")
    inserted = []
    for z in partner_z:
        if current_z[0] + 1e-9 < z < current_z[1] - 1e-9:
            t = (z - current_z[0]) / (current_z[1] - current_z[0])
            if point(seam_a, values, west)[2] > point(seam_b, values, west)[2]:
                t = 1 - t
            inserted.append(
                (
                    seam_i,
                    (
                        seam_a[0] * (1 - t) + seam_b[0] * t,
                        seam_a[1] * (1 - t) + seam_b[1] * t,
                    ),
                )
            )
    for index, split_point in reversed(inserted):
        perimeter.insert(index + 1, split_point)
    triangles = triangulate(perimeter)
    front = [point(p, values, west) for p in perimeter]
    back = [(WALL, p[1], p[2]) if west else (p[0], WALL, p[2]) for p in front]
    uvs = [source_uv(p, image) for p in perimeter]
    seam_edges = 0
    seam_closed_extensions = 0
    mesh = Mesh()

    for a, b, c in triangles:
        ids = (a, b, c)
        mesh.face([front[i] for i in ids], front_key, [uvs[i] for i in ids])
        mesh.face([back[i] for i in ids[::-1]], paper_key, [uvs[i] for i in ids[::-1]])
    for i, a in enumerate(perimeter):
        j = (i + 1) % len(perimeter)
        b = perimeter[j]
        if (
            abs(a[0] + values[4] - seam_local_u) < 1e-7
            and abs(b[0] + values[4] - seam_local_u) < 1e-7
        ):
            midpoint_z = (front[i][2] + front[j][2]) / 2
            if common_interval[0] - 1e-9 <= midpoint_z <= common_interval[1] + 1e-9:
                seam_edges += 1
                continue
            seam_closed_extensions += 1
        mesh.face(
            [front[j], front[i], back[i], back[j]],
            paper_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    if seam_edges < 1:
        raise ValueError(
            f"Expected exclusive shared seam coverage in {name}, got {seam_edges}"
        )

    description = (
        f"Source-printed poster section on an opaque {PAPER_RGB} paper backing; "
        f"{len(perimeter)}-vertex alpha perimeter at {CONTOUR_TOLERANCE_PX:.2f}px "
        f"tolerance, {PRINT_GAIN:.2f} print gain; shared seam coverage at screen U="
        f"{SEAM_SCREEN_U[name]:g} has no duplicate side face and {seam_closed_extensions} "
        f"outside-extension closing faces"
    )
    return mesh, description
