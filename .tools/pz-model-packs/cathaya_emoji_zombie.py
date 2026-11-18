"""Simplified source-contour reliefs for Cathaya's zombie emoji sprites."""

from collections import defaultdict

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_120", "cathaya_furniture_03_121"}
PREFIX = "cathaya_emoji_zombie_"
K = 78.383666
WALL = -0.5
THICKNESS = 0.006
SIMPLIFY_TOLERANCE = 0.45


def _cross2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _contour(image):
    alpha = image.getchannel("A")
    edges = []
    for y in range(image.height):
        for x in range(image.width):
            if alpha.getpixel((x, y)) == 0:
                continue
            if y == 0 or alpha.getpixel((x, y - 1)) == 0:
                edges.append(((x, y), (x + 1, y)))
            if x == image.width - 1 or alpha.getpixel((x + 1, y)) == 0:
                edges.append(((x + 1, y), (x + 1, y + 1)))
            if y == image.height - 1 or alpha.getpixel((x, y + 1)) == 0:
                edges.append(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or alpha.getpixel((x - 1, y)) == 0:
                edges.append(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for i, (start, _) in enumerate(edges):
        outgoing[start].append(i)
    unused = set(range(len(edges)))
    loops = []
    while unused:
        first = min(unused)
        start = edges[first][0]
        contour = []
        current = first
        while current in unused:
            unused.remove(current)
            a, b = edges[current]
            contour.append(a)
            if b == start:
                break
            candidates = [i for i in outgoing[b] if i in unused]
            if not candidates:
                raise ValueError("Source alpha boundary is open")
            direction = (b[0] - a[0], b[1] - a[1])
            turn_order = [
                (direction[1], -direction[0]),
                direction,
                (-direction[1], direction[0]),
                (-direction[0], -direction[1]),
            ]
            current = min(
                candidates,
                key=lambda i: turn_order.index(
                    (edges[i][1][0] - edges[i][0][0], edges[i][1][1] - edges[i][0][1])
                ),
            )
        loops.append(contour)
    if len(loops) != 1:
        raise ValueError(f"Expected one connected silhouette, found {len(loops)} loops")
    contour = loops[0]
    area = (
        sum(
            contour[i][0] * contour[(i + 1) % len(contour)][1]
            - contour[(i + 1) % len(contour)][0] * contour[i][1]
            for i in range(len(contour))
        )
        / 2
    )
    if area < 0:
        contour.reverse()
    return contour


def _distance_to_segment(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length2 = dx * dx + dy * dy
    if not length2:
        return ((point[0] - start[0]) ** 2 + (point[1] - start[1]) ** 2) ** 0.5
    t = max(
        0.0,
        min(1.0, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length2),
    )
    return (
        (point[0] - start[0] - t * dx) ** 2 + (point[1] - start[1] - t * dy) ** 2
    ) ** 0.5


def _rdp(points, tolerance):
    if len(points) <= 2:
        return points
    maximum = -1.0
    index = 0
    for i in range(1, len(points) - 1):
        distance = _distance_to_segment(points[i], points[0], points[-1])
        if distance > maximum:
            maximum, index = distance, i
    if maximum <= tolerance:
        return [points[0], points[-1]]
    return _rdp(points[: index + 1], tolerance)[:-1] + _rdp(points[index:], tolerance)


def _simplify_closed(points, tolerance):
    i = max(
        range(len(points)),
        key=lambda j: (points[j][0] - points[0][0]) ** 2
        + (points[j][1] - points[0][1]) ** 2,
    )
    j = max(
        range(len(points)),
        key=lambda k: (points[k][0] - points[i][0]) ** 2
        + (points[k][1] - points[i][1]) ** 2,
    )
    first = points[i : j + 1] if i < j else points[i:] + points[: j + 1]
    second = points[j:] + points[: i + 1] if i < j else points[j : i + 1]
    result = _rdp(first, tolerance)[:-1] + _rdp(second, tolerance)[:-1]
    compact = []
    for p in result:
        if not compact or p != compact[-1]:
            compact.append(p)
    if len(compact) < 3:
        raise ValueError("Contour simplification collapsed the silhouette")
    return compact


def _triangulate(polygon):
    if len(polygon) < 3:
        raise ValueError("Cannot triangulate a degenerate source contour")
    ids = list(range(len(polygon)))
    area = sum(
        polygon[i][0] * polygon[(i + 1) % len(polygon)][1]
        - polygon[(i + 1) % len(polygon)][0] * polygon[i][1]
        for i in range(len(polygon))
    )
    if area < 0:
        ids.reverse()
    result = []
    while len(ids) > 3:
        found = False
        for k, b in enumerate(ids):
            a, c = ids[k - 1], ids[(k + 1) % len(ids)]
            if _cross2(polygon[a], polygon[b], polygon[c]) <= 1e-9:
                continue
            inside = False
            for q in ids:
                if q in (a, b, c):
                    continue
                s0 = _cross2(polygon[a], polygon[b], polygon[q])
                s1 = _cross2(polygon[b], polygon[c], polygon[q])
                s2 = _cross2(polygon[c], polygon[a], polygon[q])
                if s0 >= -1e-9 and s1 >= -1e-9 and s2 >= -1e-9:
                    inside = True
                    break
            if inside:
                continue
            result.append((a, b, c))
            del ids[k]
            found = True
            break
        if not found:
            raise ValueError("Could not triangulate simplified source contour")
    result.append(tuple(ids))
    return result


def _world(name, pixel, values, plane, z=None):
    u = values[4] + pixel[0]
    v = values[5] + pixel[1]
    if name.endswith("_121"):
        x, y = plane + (u - 64) / 64, plane
    else:
        x, y = plane, plane - (u - 64) / 64
    if z is None:
        z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(pixel, image):
    return (pixel[0] / image.width, pixel[1] / image.height)


def _cross3(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _mesh(name, values, image, images):
    if image.size != (values[2], values[3]) or values[6:] != [128, 256]:
        raise ValueError(
            f"Unexpected source packing for {name}: {image.size}, {values}"
        )
    contour = _contour(image)
    simplified = _simplify_closed(contour, SIMPLIFY_TOLERANCE)
    triangles = _triangulate(simplified)
    key = PREFIX + name
    art = key + "_source_art"
    images.setdefault(art, image.copy())
    border = [
        image.getpixel(p)[:3]
        for p in contour
        if 0 <= p[0] < image.width and 0 <= p[1] < image.height
    ]
    rear_color = tuple(
        round(sorted(p[i] for p in border)[len(border) // 2] * 0.5) for i in range(3)
    )
    rear = _material(images, key + "_rear", rear_color)
    is_south = name.endswith("_121")
    wanted = (0, 1, 0) if is_south else (1, 0, 0)
    front_plane = WALL + THICKNESS
    front = [_world(name, p, values, front_plane) for p in simplified]
    back = [
        _world(name, p, values, WALL, front[i][2]) for i, p in enumerate(simplified)
    ]
    mesh = Mesh()
    for a, b, c in triangles:
        if (
            sum(_cross3(front[a], front[b], front[c])[i] * wanted[i] for i in range(3))
            < 0
        ):
            b, c = c, b
        mesh.face(
            [front[a], front[b], front[c]],
            art,
            [_uv(simplified[i], image) for i in (a, b, c)],
        )
        mesh.face([back[a], back[c], back[b]], rear)

    alpha = image.getchannel("A")
    for a, b in zip(simplified, simplified[1:] + simplified[:1]):
        midpoint = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        x = max(0, min(image.width - 1, round(midpoint[0] - 0.5)))
        y = max(0, min(image.height - 1, round(midpoint[1] - 0.5)))
        if alpha.getpixel((x, y)) == 0:
            x, y = min(
                contour,
                key=lambda p: (p[0] - midpoint[0]) ** 2 + (p[1] - midpoint[1]) ** 2,
            )
            x = max(0, min(image.width - 1, x))
            y = max(0, min(image.height - 1, y))
        pa, pb = _world(name, a, values, front_plane), _world(
            name, b, values, front_plane
        )
        qa, qb = _world(name, a, values, WALL, pa[2]), _world(
            name, b, values, WALL, pb[2]
        )
        uv = (x / max(1, image.width - 1), y / max(1, image.height - 1))
        mesh.face([pb, pa, qa, qb], art, [uv] * 4)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {mesh.triangles()}")
    return mesh, len(contour), len(simplified)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "S" if name.endswith("_121") else "E"
    attachment = "attachedN" if facing == "S" else "attachedW"
    if (
        props.get("GroupName") != "Emoji"
        or props.get("CustomName") != "Zombie"
        or props.get("Facing") != facing
        or props.get("MoveType") != "WallObject"
        or props.get(attachment) != ""
    ):
        raise ValueError(f"Unexpected source metadata for {name}")
    mesh, source_points, simplified_points = _mesh(name, values, image, images)
    return (
        mesh,
        f"green zombie face with torn red detail wall relief; simplified source contour {source_points} to {simplified_points} points",
    )
