"""Finite, source-shaped relief for Cathaya's Hyperthermia wall emoji."""

from collections import Counter, defaultdict
import math

from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_100", "cathaya_furniture_03_101"}
PREFIX = "cathaya_hyperthermia_"
ALPHA_CUTOFF = 1
CONTOUR_TOLERANCE_PX = 0.24
WALL = -0.5
SURFACE = -0.495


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


def simplify_loop(loop, tolerance):
    split = max(range(1, len(loop)), key=lambda i: math.dist(loop[0], loop[i]))
    first = simplify_open(loop[: split + 1], tolerance)[:-1]
    second = simplify_open(loop[split:] + loop[:1], tolerance)[:-1]
    result = first + second
    if len(result) < 3 or abs(polygon_area(result)) < 1:
        raise ValueError("Contour simplification collapsed source geometry")
    return result


def separate_pinches(loop):
    counts = Counter(loop)
    points = list(loop)
    for point, count in counts.items():
        if count != 2:
            if count > 2:
                raise ValueError(
                    "Source outline has an unresolved multi-way contour pinch"
                )
            continue
        indices = [index for index, value in enumerate(points) if value == point]
        midpoints = []
        for index in indices:
            before, after = points[index - 1], points[(index + 1) % len(points)]
            midpoints.append(((before[0] + after[0]) / 2, (before[1] + after[1]) / 2))
        dx = midpoints[1][0] - midpoints[0][0]
        dy = midpoints[1][1] - midpoints[0][1]
        length = math.hypot(dx, dy)
        if length < 1e-9:
            normal = (1.0, 0.0)
        else:
            normal = (-dy / length, dx / length)
        radius = min(0.08, CONTOUR_TOLERANCE_PX / 3)
        for index, sign in zip(indices, (-1, 1)):
            points[index] = (
                points[index][0] + sign * radius * normal[0],
                points[index][1] + sign * radius * normal[1],
            )
    return points


def alpha_contours(image, cutoff=ALPHA_CUTOFF):
    alpha = image.getchannel("A")
    pixels = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if alpha.getpixel((x, y)) >= cutoff
    }
    if not pixels:
        raise ValueError("Source image has no supported alpha")

    remaining = set(pixels)
    components = []
    while remaining:
        seed = remaining.pop()
        component = {seed}
        todo = [seed]
        while todo:
            x, y = todo.pop()
            for neighbor in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.add(neighbor)
                    todo.append(neighbor)
        components.append(component)
    # A detached one-pixel alpha residue has no source-supported physical form.
    main = max(components, key=len)

    edges = defaultdict(list)
    for x, y in main:
        for neighbor, start, end in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbor not in main:
                edges[start].append(end)

    loops = []
    while edges:
        start = min(edges)
        current = start
        loop = [start]
        while True:
            candidates = edges[current]
            # Deterministic turn choice at touching pixel corners.
            nxt = min(candidates)
            candidates.remove(nxt)
            if not candidates:
                del edges[current]
            if nxt == start:
                break
            loop.append(nxt)
            current = nxt
        if len(loop) >= 3 and abs(polygon_area(loop)) >= 1:
            loops.append(simplify_loop(loop, CONTOUR_TOLERANCE_PX))

    raw_outer = max(loops, key=lambda loop: abs(polygon_area(loop)))
    omitted = [loop for loop in loops if loop is not raw_outer]
    if any(abs(polygon_area(loop)) > 1.01 for loop in omitted):
        raise ValueError(
            "Source has a meaningful alpha hole not supported by this simple sign shell"
        )
    outer = separate_pinches(raw_outer)
    if polygon_area(outer) < 0:
        outer.reverse()
    return outer, len(components), len(pixels)


def triangulate_simple(points):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    active = list(range(len(points)))
    triangles = []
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
            triangles.append((a, b, c))
            del active[index]
            break
        else:
            raise ValueError("Unable to triangulate simplified source contour")
    triangles.append(tuple(active))
    return triangles


def _source_uv(p, image):
    # The source is padded by one replicated texel, so edge UVs stay in [0,1]
    # while each source pixel center maps to its exact atlas pixel center.
    return (
        (p[0] + 0.5) / (image.width + 1),
        (p[1] + 0.5) / (image.height + 1),
    )


def _padded_source(image):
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
    return padded


def _point(p, values, west):
    px, py = p[0] + values[4], p[1] + values[5]
    offset = (px - 64) / 64
    if west:
        x, y = SURFACE, SURFACE - offset
    else:
        x, y = SURFACE + offset, SURFACE
    z = (224 + 32 * (x + y) - py) / 78.383666
    return (x, y, z)


def _back_point(front, west):
    return (WALL, front[1], front[2]) if west else (front[0], WALL, front[2])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    west = "attachedW" in props
    if (name.endswith("_100") and not west) or (name.endswith("_101") and west):
        raise ValueError(f"Source facing/attachment disagreement for {name}")

    texture = PREFIX + name
    reverse = texture + "_reverse"
    images.setdefault(texture, _padded_source(image))
    visible = [rgba[:3] for rgba in image.getdata() if rgba[3] >= 192]
    if not visible:
        raise ValueError("No opaque source pixels available for reverse finish")
    rgb = Counter(visible).most_common(1)[0][0]
    images.setdefault(reverse, Image.new("RGBA", (8, 8), rgb + (255,)))

    outline, component_count, pixel_count = alpha_contours(image)
    cap_triangles = triangulate_simple(outline)
    front = [_point(p, values, west) for p in outline]
    back = [_back_point(p, west) for p in front]
    uv = [_source_uv(p, image) for p in outline]
    mesh = Mesh()

    for a, b, c in cap_triangles:
        ids = (a, b, c)
        mesh.face([front[i] for i in ids], texture, [uv[i] for i in ids])
        mesh.face([back[i] for i in ids[::-1]], reverse, [uv[i] for i in ids[::-1]])
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face(
            [front[j], front[i], back[i], back[j]],
            reverse,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )

    description = (
        f"Thin alpha-cut wall relief; {len(outline)}-vertex simplified source contour, "
        f"dominant alpha>=1 contour ({pixel_count} connected pixels; "
        f"{component_count} source components); "
        "isolated single-pixel residue and one-pixel pinhole are treated as antialiasing, "
        f"{CONTOUR_TOLERANCE_PX:.2f}px contour tolerance, {SURFACE:.3f} facing and "
        f"{WALL:.2f} true wall-contact planes; reverse is inferred from modal source color"
    )
    return mesh, description
