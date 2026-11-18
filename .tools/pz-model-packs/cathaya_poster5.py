"""Source-shaped thin wall sheets for Cathaya's vintage Poster5 print."""

from collections import defaultdict
import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_02_20", "cathaya_furniture_02_21"}
PREFIX = "cathaya_poster5_"
ALPHA_CUTOFF = 1
CONTOUR_TOLERANCE_PX = 0.30
PRINT_GAIN = 1.12
WALL = -0.5
SURFACE = -0.499
PAPER_RGB = (194, 194, 190)
EXPECTED = {
    "cathaya_furniture_02_20": (
        [1863, 1864, 35, 87, 16, 79, 128, 256],
        "attachedW",
        "0,0",
    ),
    "cathaya_furniture_02_21": (
        [1925, 1802, 35, 87, 77, 79, 128, 256],
        "attachedN",
        "0,0",
    ),
}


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
    expected_values, attachment, grid = EXPECTED[name]
    if list(values) != expected_values:
        raise ValueError(f"Source packing changed for {name}: {values}")
    if attachment not in props or props.get("SpriteGridPos", "0,0") != grid:
        raise ValueError(f"Facing, attachment or grid changed for {name}")
    west = attachment == "attachedW"
    front_key = PREFIX + name + "_print"
    backing_key = PREFIX + name + "_backing"
    images.setdefault(front_key, padded_texture(image))
    images.setdefault(backing_key, Image.new("RGBA", (8, 8), PAPER_RGB + (255,)))
    perimeter, source_pixels = outline(image)
    front = [point(p, values, west) for p in perimeter]
    back = [(WALL, p[1], p[2]) if west else (p[0], WALL, p[2]) for p in front]
    uvs = [source_uv(p, image) for p in perimeter]
    mesh = Mesh()
    triangles = triangulate(perimeter)
    for a, b, c in triangles:
        ids = (a, b, c)
        mesh.face([front[i] for i in ids], front_key, [uvs[i] for i in ids])
        mesh.face(
            [back[i] for i in ids[::-1]], backing_key, [uvs[i] for i in ids[::-1]]
        )
    for i in range(len(perimeter)):
        j = (i + 1) % len(perimeter)
        mesh.face(
            [front[j], front[i], back[i], back[j]],
            backing_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    description = (
        f"Alpha-shaped finite poster sheet with source print and inferred opaque reverse; "
        f"{len(perimeter)}-vertex contour at {CONTOUR_TOLERANCE_PX:.2f}px tolerance, "
        f"{PRINT_GAIN:.2f} print gain, exact backing plane {WALL}, {mesh.triangles()} triangles"
    )
    return mesh, description
