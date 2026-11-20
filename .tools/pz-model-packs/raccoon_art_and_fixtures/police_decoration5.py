"""Source-fitted finite stone facade sections for Police Decoration5."""

import math
from collections import defaultdict
from PIL import Image
from model_geometry import Mesh

OWNER = "RaccoonCityB42"
NAMES = {f"shisan_rpd3_{i}" for i in range(80, 84)}
PREFIX = "police_decoration5_"
K = 78.383666
# Select the depth along the unconstrained source-camera axis so the lowest
# traced source silhouette point rests on Z=0 while preserving its 2D FRS.
FRONT_X = -0.0938
DEPTH = 0.08


def _sample(images, source_art, name):
    canvas_key = PREFIX + name + "_front"
    stone_key = PREFIX + name + "_stone"
    if canvas_key not in images:
        values, art = source_art[name]
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(art, (values[4], values[5]))
        images[canvas_key] = canvas
        pixels = [p[:3] for p in canvas.getdata() if p[3] > 200]
        if not pixels:
            raise ValueError(f"Empty source canvas: {name}")
        avg = tuple(round(sum(p[c] for p in pixels) / len(pixels)) for c in range(3))
        patch = Image.new("RGBA", (1, 1), avg + (255,))
        images[stone_key] = patch
    return canvas_key, stone_key


def _front_point(u, v, relief=0.0):
    # The visible source face is the wall plane. End-cap overhang is retained
    # from its exact art projection rather than warped into the sprite cell.
    x = FRONT_X + relief
    y = x + 1 - u / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(u, v):
    return (u / 127, v / 255)


def _area(points):
    return (
        sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        / 2
    )


def _rdp(points, tolerance=0.5):
    if len(points) <= 3:
        return points
    pairs = [
        (math.dist(points[i], points[j]), i, j)
        for i in range(len(points))
        for j in range(i + 1, len(points))
    ]
    _, start, end = max(pairs)
    if start > end:
        start, end = end, start
    first = points[start : end + 1]
    second = points[end:] + points[: start + 1]

    def simplify(line):
        if len(line) <= 2:
            return line
        a, b = line[0], line[-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        den = math.hypot(dx, dy)
        best, index = -1, -1
        for i, p in enumerate(line[1:-1], 1):
            distance = abs(dy * p[0] - dx * p[1] + b[0] * a[1] - b[1] * a[0]) / max(
                den, 1e-9
            )
            if distance > best:
                best, index = distance, i
        if best <= tolerance:
            return [a, b]
        left, right = simplify(line[: index + 1]), simplify(line[index:])
        return left[:-1] + right

    left, right = simplify(first), simplify(second)
    return left[:-1] + right[:-1]


def _contours(canvas):
    alpha = canvas.getchannel("A")
    occupied = {
        (x, y) for y in range(256) for x in range(128) if alpha.getpixel((x, y)) > 0
    }
    edges = set()
    for x, y in occupied:
        if (x, y - 1) not in occupied:
            edges.add(((x, y), (x + 1, y)))
        if (x + 1, y) not in occupied:
            edges.add(((x + 1, y), (x + 1, y + 1)))
        if (x, y + 1) not in occupied:
            edges.add(((x + 1, y + 1), (x, y + 1)))
        if (x - 1, y) not in occupied:
            edges.add(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for a, b in edges:
        outgoing[a].append(b)
    loops = []
    while edges:
        edge = min(edges)
        start, nxt = edge
        loop = [start]
        previous, current = start, nxt
        edges.remove(edge)
        while current != start:
            loop.append(current)
            options = [p for p in outgoing[current] if (current, p) in edges]
            if not options:
                raise ValueError("Source alpha boundary is not a closed loop")
            incoming = (current[0] - previous[0], current[1] - previous[1])

            # At diagonal contacts, follow the rightmost turn so touching
            # pixels remain separate finite components.
            def turn_key(point):
                out = (point[0] - current[0], point[1] - current[1])
                return (
                    math.atan2(
                        incoming[0] * out[1] - incoming[1] * out[0],
                        incoming[0] * out[0] + incoming[1] * out[1],
                    )
                    % math.tau
                )

            following = max(options, key=turn_key)
            edges.remove((current, following))
            previous, current = current, following
        reduced = _rdp(loop)
        if len(reduced) >= 3 and abs(_area(reduced)) > 1:
            loops.append(reduced)
    return loops


def _inside(p, a, b, c, sign):
    def cross(x, y, z):
        return (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0])

    return all(sign * cross(x, y, p) >= -1e-8 for x, y in ((a, b), (b, c), (c, a)))


def _triangulate(poly):
    sign = 1 if _area(poly) > 0 else -1
    indices = list(range(len(poly)))
    triangles = []
    while len(indices) > 3:
        ear = None
        for pos, current in enumerate(indices):
            prev, nxt = indices[pos - 1], indices[(pos + 1) % len(indices)]
            a, b, c = poly[prev], poly[current], poly[nxt]
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if sign * cross <= 1e-8:
                continue
            if any(
                _inside(poly[k], a, b, c, sign)
                for k in indices
                if k not in (prev, current, nxt)
            ):
                continue
            ear = (pos, (prev, current, nxt))
            break
        if ear is None:
            raise ValueError("Could not triangulate source silhouette")
        pos, tri = ear
        triangles.append(tri)
        indices.pop(pos)
    triangles.append(tuple(indices))
    return triangles


def _outward(m):
    edges = defaultdict(list)
    for i, (points, _, _) in enumerate(m.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            ka = tuple(round(x, 8) for x in a)
            kb = tuple(round(x, 8) for x in b)
            edges[tuple(sorted((ka, kb)))].append(i)
    if any(len(uses) != 2 for uses in edges.values()):
        bad = sum(len(uses) != 2 for uses in edges.values())
        raise ValueError(f"Facade shell has {bad} nonmanifold edges")
    adj = [set() for _ in m.faces]
    for uses in edges.values():
        a, b = uses
        adj[a].add(b)
        adj[b].add(a)
    unseen = set(range(len(m.faces)))
    volumes = []
    while unseen:
        start = unseen.pop()
        stack, component = [start], [start]
        while stack:
            i = stack.pop()
            for j in adj[i] & unseen:
                unseen.remove(j)
                stack.append(j)
                component.append(j)
        volume = 0.0
        for i in component:
            points = m.faces[i][0]
            a = points[0]
            for j in range(1, len(points) - 1):
                b, c = points[j], points[j + 1]
                volume += (
                    a[0] * (b[1] * c[2] - b[2] * c[1])
                    + a[1] * (b[2] * c[0] - b[0] * c[2])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])
                ) / 6
        if abs(volume) < 1e-9:
            raise ValueError("Facade shell has negligible signed volume")
        if volume < 0:
            for i in component:
                p, key, uv = m.faces[i]
                m.faces[i] = (p[::-1], key, uv[::-1])
            volume = -volume
        volumes.append(volume)
    return volumes


def _build(canvas, front, stone):
    loops = _contours(canvas)
    if not loops:
        raise ValueError("Source alpha has no closed silhouette")
    loops.sort(key=lambda loop: abs(_area(loop)), reverse=True)
    mesh = Mesh()

    def relief_at(u, v):
        pixel = canvas.getpixel(
            (max(0, min(127, round(u))), max(0, min(255, round(v))))
        )
        luma = 0.2126 * pixel[0] + 0.7152 * pixel[1] + 0.0722 * pixel[2]
        return max(0.0, min(0.012, (luma - 118) * 0.00020))

    def refined_front_triangle(tri):
        # Two centroid splits create low-amplitude source-shading relief while
        # retaining each original silhouette edge exactly.
        initial = [[loop_point(tri[0]), loop_point(tri[1]), loop_point(tri[2])]]
        for _ in range(2):
            refined = []
            for a, b, c in initial:
                center = tuple(sum(p[i] for p in (a, b, c)) / 3 for i in range(2))
                refined.extend(((a, b, center), (b, c, center), (c, a, center)))
            initial = refined
        for pts in initial:
            relief = [0 if p in boundary_points else relief_at(*p) for p in pts]
            mesh.face(
                [_front_point(*p, d) for p, d in zip(pts, relief)],
                front,
                [_uv(*p) for p in pts],
            )

    for loop in loops:
        boundary_points = set(loop)
        front_points = [_front_point(*p) for p in loop]
        back_points = [(p[0] - DEPTH, p[1], p[2]) for p in front_points]
        for tri in _triangulate(loop):

            def loop_point(index):
                return loop[index]

            refined_front_triangle(tri)
            mesh.face([back_points[i] for i in tri[::-1]], stone)
        for i in range(len(loop)):
            j = (i + 1) % len(loop)
            mesh.face(
                [front_points[j], front_points[i], back_points[i], back_points[j]],
                stone,
            )
    volumes = _outward(mesh)
    return mesh, loops, volumes


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or not NAMES <= source_art.keys():
        raise ValueError("All four Decoration5 sections are required")
    if props.get("Facing") != "E":
        raise ValueError(f"Unexpected source facing for {name}: {props.get('Facing')}")
    front, stone = _sample(images, source_art, name)
    canvas = images[front]
    mesh, _, _ = _build(canvas, front, stone)
    mesh.faces = [
        ([(x, y * 0.998, z) for x, y, z in points], mat, uv)
        for points, mat, uv in mesh.faces
    ]
    bottom = min(z for points, _, _ in mesh.faces for _, _, z in points)
    grounded = [
        p for points, _, _ in mesh.faces for p in points if p[2] < bottom + 0.031
    ]
    if bottom < 0.14:
        _, center_y, _ = min(grounded, key=lambda p: p[2])
        x0 = min(p[0] for p in grounded) + 0.006
        x1 = max(p[0] for p in grounded) - 0.006
        mesh.box(
            x0,
            x1,
            center_y - 0.033,
            center_y + 0.033,
            0,
            max(0.036, bottom + 0.022),
            stone,
        )
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} has {mesh.triangles()} triangles")
    return mesh, (
        "Source-projected police-station stone facade section with carved front, "
        "finite 0.08 m opaque stone return and closed rear; the arched "
        "panel is decorative and remains closed because no source opening is visible"
    )
