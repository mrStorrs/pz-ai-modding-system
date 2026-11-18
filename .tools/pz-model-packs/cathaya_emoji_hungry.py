"""Closed, wall-contact source reliefs for Cathaya's hungry emoji."""

from collections import defaultdict
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_80", "cathaya_furniture_03_81"}
PREFIX = "cathaya_emoji_hungry_"
K = 78.383666
WALL = -0.5
THICKNESS = 0.018
ALPHA_CUTOFF = 48


def _canvas(values, image):
    out = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    out.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return out


def _loops(canvas):
    alpha = canvas.getchannel("A").load()
    edges = []
    for y in range(canvas.height):
        for x in range(canvas.width):
            if alpha[x, y] < ALPHA_CUTOFF:
                continue
            if y == 0 or alpha[x, y - 1] < ALPHA_CUTOFF:
                edges.append(((x, y), (x + 1, y)))
            if x + 1 == canvas.width or alpha[x + 1, y] < ALPHA_CUTOFF:
                edges.append(((x + 1, y), (x + 1, y + 1)))
            if y + 1 == canvas.height or alpha[x, y + 1] < ALPHA_CUTOFF:
                edges.append(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or alpha[x - 1, y] < ALPHA_CUTOFF:
                edges.append(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for i, (a, _) in enumerate(edges):
        outgoing[a].append(i)
    unused = set(range(len(edges)))
    result = []
    while unused:
        index = next(iter(unused))
        start = edges[index][0]
        loop = []
        while index in unused:
            unused.remove(index)
            a, b = edges[index]
            loop.append(a)
            if b == start:
                break
            candidates = [i for i in outgoing[b] if i in unused]
            if not candidates:
                raise ValueError("Open source silhouette contour")
            if len(candidates) == 1:
                index = candidates[0]
            else:
                previous = (b[0] - a[0], b[1] - a[1])

                def turn_key(i):
                    q = edges[i][1]
                    direction = (q[0] - b[0], q[1] - b[1])
                    cross = previous[0] * direction[1] - previous[1] * direction[0]
                    dot = previous[0] * direction[0] + previous[1] * direction[1]
                    return (cross, dot)

                index = max(candidates, key=turn_key)
        simplified = []
        for i, point in enumerate(loop):
            prev, nxt = loop[i - 1], loop[(i + 1) % len(loop)]
            if (point[0] - prev[0], point[1] - prev[1]) != (
                nxt[0] - point[0],
                nxt[1] - point[1],
            ):
                simplified.append(point)
        if len(simplified) >= 3:
            result.append(simplified)
    return result


def _area(poly):
    return (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        / 2
    )


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _inside(p, a, b, c):
    return (
        _cross(a, b, p) >= -1e-8
        and _cross(b, c, p) >= -1e-8
        and _cross(c, a, p) >= -1e-8
    )


def _triangulate(poly):
    if _area(poly) < 0:
        poly = list(reversed(poly))
    remaining = list(range(len(poly)))
    triangles = []
    while len(remaining) > 3:
        found = False
        for j, current in enumerate(remaining):
            prev, nxt = remaining[j - 1], remaining[(j + 1) % len(remaining)]
            a, b, c = poly[prev], poly[current], poly[nxt]
            if _cross(a, b, c) <= 1e-8:
                continue
            if any(
                _inside(poly[q], a, b, c)
                for q in remaining
                if q not in (prev, current, nxt)
            ):
                continue
            triangles.append((a, b, c))
            del remaining[j]
            found = True
            break
        if not found:
            raise ValueError("Could not triangulate source contour")
    triangles.append(tuple(poly[i] for i in remaining))
    return triangles


def _world(name, pixel, front):
    u, v = pixel
    plane = WALL + (THICKNESS if front else 0.0)
    if name.endswith("_81"):
        y = plane
        x = plane + (u - 64) / 64
    else:
        x = plane
        y = plane - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _face_normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _rgb_edge(canvas, poly):
    px = canvas.load()
    colors = []
    for x, y in poly:
        for sx, sy in ((x, y), (x - 1, y), (x, y - 1), (x - 1, y - 1)):
            if 0 <= sx < canvas.width and 0 <= sy < canvas.height:
                r, g, b, a = px[sx, sy]
                if a >= 128:
                    colors.append((r, g, b))
    if not colors:
        return (105, 119, 133)
    return tuple(sorted(c[i] for c in colors)[len(colors) // 2] for i in range(3))


def _build(name, canvas, images):
    art = PREFIX + name + "_source_art"
    images.setdefault(art, canvas.copy())
    meshes = Mesh()
    front_normal = (0, 1, 0) if name.endswith("_81") else (1, 0, 0)
    back_key = PREFIX + name + "_back"
    edge_key = PREFIX + name + "_edge"
    edge_rgb = _rgb_edge(canvas, [p for loop in _loops(canvas) for p in loop])
    if back_key not in images:
        images[back_key] = Image.new(
            "RGBA", (8, 8), tuple(round(v * 0.72) for v in edge_rgb) + (255,)
        )
    if edge_key not in images:
        images[edge_key] = Image.new("RGBA", (8, 8), edge_rgb + (255,))
    for contour in _loops(canvas):
        tris = _triangulate(contour)
        front_points = [_world(name, p, True) for p in contour]
        back_points = [_world(name, p, False) for p in contour]
        for tri in tris:
            ids = [contour.index(p) for p in tri]
            pts = [front_points[i] for i in ids]
            normal = _face_normal(pts)
            if sum(normal[i] * front_normal[i] for i in range(3)) < 0:
                ids.reverse()
                pts.reverse()
            uv = [
                ((p[0] - 0.5) / 127, (p[1] - 0.5) / 255)
                for p in (contour[i] for i in ids)
            ]
            meshes.face(pts, art, uv)
            bpts = [back_points[i] for i in reversed(ids)]
            meshes.face(bpts, back_key)
        for i, a in enumerate(contour):
            j = (i + 1) % len(contour)
            b = contour[j]
            f0, f1 = front_points[i], front_points[j]
            r0, r1 = back_points[i], back_points[j]
            quad = [f0, f1, r1, r0]
            n = _face_normal(quad)
            dx, dy = b[0] - a[0], b[1] - a[1]
            orientation = 1 if _area(contour) > 0 else -1
            du, dv = orientation * dy, -orientation * dx
            expected = (0.0, -du, -dv) if name.endswith("_80") else (du, 0.0, -dv)
            if sum(n[k] * expected[k] for k in range(3)) < 0:
                quad.reverse()
            meshes.face(quad, edge_key)
    if meshes.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {meshes.triangles()}")
    return meshes


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "E" if name.endswith("_80") else "S"
    attachment = "attachedW" if facing == "E" else "attachedN"
    if (
        props.get("GroupName") != "Emoji"
        or props.get("CustomName") != "Hungry"
        or props.get("Facing") != facing
        or props.get("MoveType") != "WallObject"
        or props.get(attachment) != ""
    ):
        raise ValueError(f"Unexpected wall-mounted emoji metadata for {name}")
    if image.size != (values[2], values[3]) or tuple(values[6:8]) != (128, 256):
        raise ValueError("Source packing or original canvas scale changed")
    canvas = _canvas(values, image)
    mesh = _build(name, canvas, images)
    return (
        mesh,
        f"Two individually closed, source-shaped thin wall relief components for hungry emoji; {facing} facing, {mesh.triangles()} triangles",
    )
