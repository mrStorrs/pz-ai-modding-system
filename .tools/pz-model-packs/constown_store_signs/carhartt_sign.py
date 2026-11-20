"""Finite, source-shaped Carhartt logo pieces for the two-cell wall sign."""

from collections import defaultdict
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_signs_01_17", "pineville_signs_01_18"}
PREFIX = "constown_carhartt_sign_"
BACK_X = -0.5
FRONT_X = -0.482
K = 78.383666
GRID = {
    "pineville_signs_01_17": (0, 1),
    "pineville_signs_01_18": (0, 0),
}


def _area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def _simplify(points, tolerance):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    distances = [
        abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / length
        if length
        else math.dist(a, p)
        for p in points[1:-1]
    ]
    if not distances:
        return [a, b]
    index = max(range(len(distances)), key=distances.__getitem__) + 1
    if distances[index - 1] <= tolerance:
        return [a, b]
    return _simplify(points[: index + 1], tolerance)[:-1] + _simplify(
        points[index:], tolerance
    )


def _inside(point, polygon):
    x, y = point
    contained = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            contained = not contained
    return contained


def _trace(image, threshold=128):
    scaled = (
        image.convert("RGBA")
        .getchannel("A")
        .resize((image.width * 4, image.height * 4), Image.Resampling.BILINEAR)
    )
    pixels = {
        (x, y)
        for y in range(scaled.height)
        for x in range(scaled.width)
        if scaled.getpixel((x, y)) >= threshold
    }
    edges = defaultdict(list)
    for x, y in pixels:
        for neighbor, a, b in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbor not in pixels:
                edges[a].append(b)

    loops = []
    while edges:
        start = min(edges)
        current = start
        loop = [start]
        while True:
            choices = edges[current]
            if not choices:
                raise ValueError("Source silhouette has an open contour")
            previous = loop[-2] if len(loop) > 1 else None
            if len(choices) == 1 or previous is None:
                nxt = choices[0]
            else:
                incoming = (current[0] - previous[0], current[1] - previous[1])

                def turn_rank(candidate):
                    outgoing = (candidate[0] - current[0], candidate[1] - current[1])
                    cross = incoming[0] * outgoing[1] - incoming[1] * outgoing[0]
                    dot = incoming[0] * outgoing[0] + incoming[1] * outgoing[1]
                    return (
                        0 if cross < 0 else 1 if cross == 0 and dot > 0 else 2,
                        candidate,
                    )

                nxt = min(choices, key=turn_rank)
            choices.remove(nxt)
            if not choices:
                del edges[current]
            if nxt == start:
                break
            loop.append(nxt)
            current = nxt
        if len(loop) < 3 or abs(_area(loop)) < 1:
            continue
        compact = []
        for point in loop:
            if not compact or point != compact[-1]:
                compact.append(point)
        loop = compact
        split = max(range(1, len(loop)), key=lambda i: math.dist(loop[0], loop[i]))
        loop = (
            _simplify(loop[: split + 1], 2.0)[:-1]
            + _simplify(loop[split:] + loop[:1], 2.0)[:-1]
        )
        compact = []
        for point in loop:
            if not compact or point != compact[-1]:
                compact.append(point)
        if len(compact) > 1 and compact[0] == compact[-1]:
            compact.pop()
        loop = compact
        if len(loop) >= 3 and abs(_area(loop)) >= 1:
            loops.append(loop)

    # Resolve topology from containment instead of relying on edge-walk orientation.
    rings = []
    for loop in loops:
        probe = (
            sum(p[0] for p in loop) / len(loop),
            sum(p[1] for p in loop) / len(loop),
        )
        containers = [
            other
            for other in loops
            if other is not loop
            and abs(_area(other)) > abs(_area(loop))
            and _inside(probe, other)
        ]
        depth = len(containers)
        positive = depth % 2 == 0
        if (_area(loop) > 0) != positive:
            loop.reverse()
        rings.append(([(x / 4, y / 4) for x, y in loop], depth))
    return rings


def _triangulate(outer, holes):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    polygon = list(outer)
    for hole in holes:
        candidates = []
        for oi, o in enumerate(polygon):
            for hi, h in enumerate(hole):
                midpoint = ((o[0] + h[0]) / 2, (o[1] + h[1]) / 2)
                if not _inside(midpoint, outer) or any(
                    _inside(midpoint, candidate) for candidate in holes
                ):
                    continue
                intersects = False
                for ring in [polygon] + holes:
                    for a, b in zip(ring, ring[1:] + ring[:1]):
                        if a in (o, h) or b in (o, h):
                            continue
                        if (
                            cross(o, h, a) * cross(o, h, b) < -1e-10
                            and cross(a, b, o) * cross(a, b, h) < -1e-10
                        ):
                            intersects = True
                            break
                    if intersects:
                        break
                if not intersects:
                    candidates.append((math.dist(o, h), oi, hi))
        if not candidates:
            raise ValueError("No valid bridge for source logo counter")
        _, oi, hi = min(candidates)
        bridge = list(hole[hi:]) + list(hole[:hi]) + [hole[hi]]
        polygon = polygon[: oi + 1] + bridge + [polygon[oi]] + polygon[oi + 1 :]

    active = list(range(len(polygon)))
    triangles = []
    while len(active) > 3:
        for j, b in enumerate(active):
            a, c = active[j - 1], active[(j + 1) % len(active)]
            if cross(polygon[a], polygon[b], polygon[c]) < 1e-9:
                continue
            if any(
                all(
                    cross(polygon[x], polygon[y], polygon[q]) >= -1e-9
                    for x, y in ((a, b), (b, c), (c, a))
                )
                for q in active
                if polygon[q] not in (polygon[a], polygon[b], polygon[c])
            ):
                continue
            triangles.append((a, b, c))
            del active[j]
            break
        else:
            for j, b in enumerate(active):
                if (
                    abs(
                        cross(
                            polygon[active[j - 1]],
                            polygon[b],
                            polygon[active[(j + 1) % len(active)]],
                        )
                    )
                    < 1e-9
                ):
                    del active[j]
                    break
            else:
                raise ValueError("Cannot triangulate source logo contour")
    if len(active) == 3 and abs(cross(*(polygon[i] for i in active))) > 1e-9:
        triangles.append(tuple(active))
    expected = _area(outer) + sum(_area(hole) for hole in holes)
    actual = sum(cross(*(polygon[i] for i in tri)) / 2 for tri in triangles)
    if abs(expected - actual) > 1e-5:
        raise ValueError(
            f"Logo contour triangulation area mismatch: {expected} vs {actual}"
        )
    return polygon, triangles


def _point(px, py, x):
    y = x + 1 - px / 64
    z = (224 + 32 * (x + y) - py) / K
    return (x, y, z)


def _uv(point, width, height):
    x = (point[0] + 0.5) / (width + 1)
    y = (point[1] + 0.5) / (height + 1)
    return (x, y)


def _side(mesh, a, b, front_x, rear_x, key):
    front_a = _point(a[0], a[1], front_x)
    front_b = _point(b[0], b[1], front_x)
    rear_a = (rear_x, front_a[1], front_a[2])
    rear_b = (rear_x, front_b[1], front_b[2])
    points = [front_a, rear_a, rear_b, front_b]
    ux, uy, uz = (points[1][i] - points[0][i] for i in range(3))
    vx, vy, vz = (points[2][i] - points[0][i] for i in range(3))
    normal = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    edge = (b[0] - a[0], b[1] - a[1])
    target = (0, -(0.5 * edge[0] + edge[1]) / K, edge[0] / 64)
    dot = sum(normal[i] * target[i] for i in range(3))
    if dot < 0:
        points.reverse()
    mesh.face(points, key, [(0.5, 0.5)] * 4)


def _build(name, values, image, images):
    front_key = PREFIX + name + "_source"
    edge_key = PREFIX + name + "_edge"
    rear_key = PREFIX + name + "_reverse"
    source = Image.new("RGBA", (image.width + 2, image.height + 2), (0, 0, 0, 0))
    source.alpha_composite(image.convert("RGBA"), (1, 1))
    images[front_key] = source
    opaque = [p[:3] for p in image.convert("RGBA").getdata() if p[3] >= 220]
    edge_rgb = (
        tuple(sorted(p[i] for p in opaque)[max(0, len(opaque) // 24)] for i in range(3))
        if opaque
        else (28, 28, 28)
    )
    images[edge_key] = Image.new("RGBA", (8, 8), edge_rgb + (255,))
    images[rear_key] = Image.new("RGBA", (16, 16), (54, 48, 43, 255))

    trim_x, trim_y = values[4:6]
    width, height = image.size
    rings = _trace(image)
    if not rings:
        raise ValueError(f"No source silhouette found for {name}")
    mesh = Mesh()
    outer_rings = [(poly, depth) for poly, depth in rings if depth % 2 == 0]
    for outer, depth in outer_rings:
        holes = [
            poly
            for poly, hole_depth in rings
            if hole_depth == depth + 1 and _inside(poly[0], outer)
        ]
        polygon, triangles = _triangulate(outer, holes)
        for tri in triangles:
            points = [polygon[i] for i in tri]
            source_points = [(trim_x + p[0], trim_y + p[1]) for p in points]
            front = [_point(px, py, FRONT_X) for px, py in source_points]
            back = [(BACK_X, p[1], p[2]) for p in front]
            uv = [_uv(p, width, height) for p in points]
            mesh.face(front, front_key, uv)
            mesh.face(back[::-1], rear_key, uv[::-1])
        for ring in [outer] + holes:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                _side(
                    mesh,
                    (trim_x + a[0], trim_y + a[1]),
                    (trim_x + b[0], trim_y + b[1]),
                    FRONT_X,
                    BACK_X,
                    edge_key,
                )
    if mesh.triangles() > 5000:
        raise ValueError(
            f"{name} exceeds the 5000-triangle sprite budget: {mesh.triangles()}"
        )
    mesh._source_rings = rings
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("The original Carhartt source art is required")
    gx, gy = GRID[name]
    if (
        props.get("Facing") != "E"
        or props.get("MoveType") != "WallObject"
        or props.get("SpriteGridPos") != f"{gx},{gy}"
    ):
        raise ValueError(f"Unexpected Carhartt source placement metadata: {name}")
    if props.get("GroupName") != "Carhartt" or props.get("CustomName") != "Sign":
        raise ValueError(f"Unexpected Carhartt sign identity: {name}")
    return (
        _build(name, values, image, images),
        "Source-shaped finite Carhartt script logo relief with real counters and rear contact at the E-facing wall; no board or hardware is visible in the source",
    )
