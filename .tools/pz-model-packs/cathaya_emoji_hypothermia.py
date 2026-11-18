"""Finite, source-printed thin extruded cold-art wall cutouts for the Cathaya cold-art source sprites."""

import math
from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
FACINGS = {
    "cathaya_furniture_03_102": "E",
    "cathaya_furniture_03_103": "S",
}
SIMPLIFY_TOLERANCE_PX = 0.45


def contour(image, threshold=16, simplify=True):
    width, height = image.size
    alpha = image.getchannel("A")
    mask = [
        [alpha.getpixel((x, y)) >= threshold for x in range(width)]
        for y in range(height)
    ]
    edges = {}
    for y in range(height):
        for x in range(width):
            if not mask[y][x]:
                continue
            pixel = (x, y)
            candidates = (
                ((x, y), (x + 1, y), y == 0 or not mask[y - 1][x]),
                ((x + 1, y), (x + 1, y + 1), x + 1 == width or not mask[y][x + 1]),
                ((x + 1, y + 1), (x, y + 1), y + 1 == height or not mask[y + 1][x]),
                ((x, y + 1), (x, y), x == 0 or not mask[y][x - 1]),
            )
            for start, end, exposed in candidates:
                if exposed:
                    edges.setdefault(start, []).append(end)
    if any(len(ends) != 1 for ends in edges.values()):
        raise ValueError(
            "Alpha silhouette has a point-touching boundary; resolve it explicitly"
        )
    remaining = {(start, ends[0]) for start, ends in edges.items()}
    loops = []
    while remaining:
        first = min(remaining)
        start, end = first
        loop = [start]
        while True:
            remaining.remove((start, end))
            start = end
            if start == loop[0]:
                break
            loop.append(start)
            ends = edges.get(start)
            if not ends:
                raise ValueError("Open alpha contour")
            end = ends[0]
        # Remove collinear pixel-boundary points without changing the contour.
        changed = True
        while changed and len(loop) > 3:
            changed = False
            keep = []
            for i, p in enumerate(loop):
                a, b = loop[i - 1], loop[(i + 1) % len(loop)]
                if (p[0] - a[0]) * (b[1] - p[1]) == (p[1] - a[1]) * (b[0] - p[0]):
                    changed = True
                else:
                    keep.append(p)
            loop = keep
        loops.append(simplify_closed(loop, SIMPLIFY_TOLERANCE_PX) if simplify else loop)
    return loops


def simplify_path(points, tolerance):
    keep = {0, len(points) - 1}
    pending = [(0, len(points) - 1)]
    while pending:
        start, end = pending.pop()
        a, b = points[start], points[end]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length2 = dx * dx + dy * dy
        furthest, greatest = None, tolerance
        for i in range(start + 1, end):
            p = points[i]
            t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2))
            distance = math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)
            if distance > greatest:
                furthest, greatest = i, distance
        if furthest is not None:
            keep.add(furthest)
            pending.extend(((start, furthest), (furthest, end)))
    return [points[i] for i in sorted(keep)]


def simplify_closed(points, tolerance):
    pair = max(
        ((i, j) for i in range(len(points)) for j in range(i + 1, len(points))),
        key=lambda ab: (points[ab[0]][0] - points[ab[1]][0]) ** 2
        + (points[ab[0]][1] - points[ab[1]][1]) ** 2,
    )
    i, j = pair
    paths = (points[i : j + 1], points[j:] + points[: i + 1])
    first, second = (simplify_path(path, tolerance) for path in paths)
    result = first[:-1] + second[:-1]
    if len(result) < 3:
        raise ValueError(
            "Subpixel contour simplification collapsed the source silhouette"
        )
    return result


def signed_area(poly):
    return (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        / 2
    )


def triangulate(poly):
    if signed_area(poly) < 0:
        poly = list(reversed(poly))
    remaining = list(range(len(poly)))
    triangles = []
    while len(remaining) > 3:
        ear = None
        for j, current in enumerate(remaining):
            prev = remaining[j - 1]
            nxt = remaining[(j + 1) % len(remaining)]
            a, b, c = poly[prev], poly[current], poly[nxt]
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if cross <= 0:
                continue
            blocked = False
            for idx in remaining:
                if idx in (prev, current, nxt):
                    continue
                p = poly[idx]
                sides = (
                    (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]),
                    (c[0] - b[0]) * (p[1] - b[1]) - (c[1] - b[1]) * (p[0] - b[0]),
                    (a[0] - c[0]) * (p[1] - c[1]) - (a[1] - c[1]) * (p[0] - c[0]),
                )
                if min(sides) >= 0:
                    blocked = True
                    break
            if not blocked:
                ear = j
                triangles.append((a, b, c))
                break
        if ear is None:
            raise ValueError(
                "Could not triangulate the cold-emblem source alpha contour"
            )
        del remaining[ear]
    triangles.append(tuple(poly[i] for i in remaining))
    return triangles


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in FACINGS:
        return None
    facing = FACINGS[name]
    if props.get("Facing") != facing:
        raise ValueError(f"Source facing changed for {name}: {props.get('Facing')}")
    _, _, width, height, ox, oy, canvas_w, canvas_h = values
    if (canvas_w, canvas_h) != (128, 256) or image.size != (width, height):
        raise ValueError(
            f"Unexpected packed image dimensions for {name}: {values}, {image.size}"
        )

    loops = contour(image)
    if len(loops) != 1:
        raise ValueError(
            f"Expected one connected cold-emblem silhouette, found {len(loops)}"
        )
    outline = loops[0]
    if signed_area(outline) < 0:
        outline.reverse()
    triangles = triangulate(outline)
    art_key = "cathaya_emoji_hypothermia_art_" + name.rsplit("_", 1)[1]
    padded = Image.new("RGBA", (width + 6, height + 6))
    padded.paste(image, (3, 3))
    images.setdefault(art_key, padded)

    # Build a narrow opaque edge field from pixels immediately inside the source
    # contour; the transparent canvas itself is never turned into a solid frame.
    edge_key = "cathaya_emoji_hypothermia_edge_" + name.rsplit("_", 1)[1]
    edge_image = Image.new("RGBA", (len(outline), 2))
    for i, (a, b) in enumerate(zip(outline, outline[1:] + outline[:1])):
        dx, dy = b[0] - a[0], b[1] - a[1]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        length = max(math.hypot(dx, dy), 1)
        inward_x, inward_y = -dy / length, dx / length
        sx = min(width - 1, max(0, int(mx + inward_x * 0.75)))
        sy = min(height - 1, max(0, int(my + inward_y * 0.75)))
        sample = image.getpixel((sx, sy))
        rgb = sample[:3] if sample[3] else (93, 118, 128)
        edge_image.putpixel((i, 0), rgb + (255,))
        edge_image.putpixel((i, 1), rgb + (255,))
    images.setdefault(edge_key, edge_image)

    mesh = Mesh()
    front_plane, rear_plane = -0.49, -0.50

    def point(pixel, plane):
        local_x, local_y = pixel
        u, v = ox + local_x, oy + local_y
        if facing == "E":
            x, y = plane, plane + 1 - u / 64
        else:
            x, y = u / 64 + plane - 1, plane
        z = (224 + 32 * (x + y) - v) / 78.383666
        return (x, y, z)

    def uv(pixel):
        return ((pixel[0] + 2.5) / (width + 5), (pixel[1] + 2.5) / (height + 5))

    for tri in triangles:
        mesh.face([point(p, front_plane) for p in tri], art_key, [uv(p) for p in tri])
        mesh.face(
            [point(p, rear_plane) for p in reversed(tri)],
            art_key,
            [uv(p) for p in reversed(tri)],
        )

    edge_count = len(outline)
    for i, (a, b) in enumerate(zip(outline, outline[1:] + outline[:1])):
        u0, u1 = i / edge_count, (i + 1) / edge_count
        edge_uv = [(u0, 0), (u0, 1), (u1, 1), (u1, 0)]
        mesh.face(
            [
                point(a, front_plane),
                point(a, rear_plane),
                point(b, rear_plane),
                point(b, front_plane),
            ],
            edge_key,
            edge_uv,
        )
    return mesh, "thin extruded thin extruded cold-art wall cutout"
