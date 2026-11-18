"""Closed, wall-contact source reliefs for Cathaya's injured emoji."""

from collections import defaultdict
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_108", "cathaya_furniture_03_109"}
PREFIX = "cathaya_emoji_injured_"
K = 78.383666
WALL = -0.5
THICKNESS = 0.018
ALPHA_CUTOFF = 16.5


def _canvas(values, image):
    out = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    out.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return out


def _rdp(points, tolerance=0.25):
    if len(points) <= 3:
        return points
    first, last = points[0], points[-1]
    dx, dy = last[0] - first[0], last[1] - first[1]
    length = math.hypot(dx, dy)
    best_i, best_distance = None, -1.0
    for i, p in enumerate(points[1:-1], 1):
        if length:
            distance = (
                abs(dy * p[0] - dx * p[1] + last[0] * first[1] - last[1] * first[0])
                / length
            )
        else:
            distance = math.hypot(p[0] - first[0], p[1] - first[1])
        if distance > best_distance:
            best_i, best_distance = i, distance
    if best_distance <= tolerance:
        return [first, last]
    left = _rdp(points[: best_i + 1], tolerance)
    right = _rdp(points[best_i:], tolerance)
    return left[:-1] + right


def _simplify_loop(loop, tolerance=0.25):
    if len(loop) < 4:
        return loop
    a, b = max(
        ((i, j) for i in range(len(loop)) for j in range(i + 1, len(loop))),
        key=lambda pair: (loop[pair[0]][0] - loop[pair[1]][0]) ** 2
        + (loop[pair[0]][1] - loop[pair[1]][1]) ** 2,
    )
    first = loop[a : b + 1]
    second = loop[b:] + loop[: a + 1]
    simplified = _rdp(first, tolerance)[:-1] + _rdp(second, tolerance)[:-1]
    if len(simplified) < 3:
        return loop
    return simplified


def _loops(canvas):
    """Trace interpolated alpha contours and simplify to <=0.25 source pixel error."""
    alpha = canvas.getchannel("A")
    px = alpha.load()
    threshold = ALPHA_CUTOFF
    segments = []
    for y in range(canvas.height - 1):
        for x in range(canvas.width - 1):
            values = (px[x, y], px[x + 1, y], px[x + 1, y + 1], px[x, y + 1])
            case = sum((value >= threshold) << i for i, value in enumerate(values))
            if case in (0, 15):
                continue
            corners = (
                (x + 0.5, y + 0.5),
                (x + 1.5, y + 0.5),
                (x + 1.5, y + 1.5),
                (x + 0.5, y + 1.5),
            )
            pairs = ((0, 1), (1, 2), (2, 3), (3, 0))
            crosspoints = {}
            for edge, (i, j) in enumerate(pairs):
                va, vb = values[i], values[j]
                if (va >= threshold) != (vb >= threshold):
                    t = (threshold - va) / (vb - va)
                    crosspoints[edge] = (
                        corners[i][0] + t * (corners[j][0] - corners[i][0]),
                        corners[i][1] + t * (corners[j][1] - corners[i][1]),
                    )
            edge_pairs = {
                1: ((3, 0),),
                2: ((0, 1),),
                3: ((3, 1),),
                4: ((1, 2),),
                6: ((0, 2),),
                7: ((3, 2),),
                8: ((2, 3),),
                9: ((0, 2),),
                11: ((1, 2),),
                12: ((1, 3),),
                13: ((0, 1),),
                14: ((3, 0),),
            }.get(case)
            if case in (5, 10):
                high_center = sum(values) / 4 >= threshold
                if (case == 5) == high_center:
                    edge_pairs = ((0, 1), (2, 3))
                else:
                    edge_pairs = ((3, 0), (1, 2))
            for e0, e1 in edge_pairs or ():
                a, b = crosspoints[e0], crosspoints[e1]
                ka, kb = (round(a[0], 6), round(a[1], 6)), (
                    round(b[0], 6),
                    round(b[1], 6),
                )
                segments.append((ka, kb))
    adjacent = defaultdict(list)
    for i, (a, b) in enumerate(segments):
        adjacent[a].append(i)
        adjacent[b].append(i)
    unused = set(range(len(segments)))
    loops = []
    while unused:
        index = next(iter(unused))
        start = segments[index][0]
        current = start
        loop = []
        while index in unused:
            unused.remove(index)
            a, b = segments[index]
            next_point = b if a == current else a
            loop.append(current)
            if next_point == start:
                break
            candidates = [i for i in adjacent[next_point] if i in unused]
            if not candidates:
                raise ValueError("Open interpolated source contour")
            current = next_point
            index = candidates[0]
        loop = _simplify_loop(loop)
        if len(loop) >= 3 and abs(_area(loop)) > 0.05:
            loops.append(loop)
    return loops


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
    if name.endswith("_109"):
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
        ix, iy = round(x), round(y)
        for sx, sy in ((ix, iy), (ix - 1, iy), (ix, iy - 1), (ix - 1, iy - 1)):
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
    front_normal = (0, 1, 0) if name.endswith("_109") else (1, 0, 0)
    back_key = PREFIX + name + "_back"
    edge_key = PREFIX + name + "_edge"
    contours = _loops(canvas)
    edge_rgb = _rgb_edge(canvas, [p for loop in contours for p in loop])
    if back_key not in images:
        images[back_key] = Image.new(
            "RGBA", (8, 8), tuple(round(v * 0.72) for v in edge_rgb) + (255,)
        )
    if edge_key not in images:
        images[edge_key] = Image.new("RGBA", (8, 8), edge_rgb + (255,))
    for contour in contours:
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
            expected = (0.0, -du, -dv) if name.endswith("_108") else (du, 0.0, -dv)
            if sum(n[k] * expected[k] for k in range(3)) < 0:
                quad.reverse()
            meshes.face(quad, edge_key)
    if meshes.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {meshes.triangles()}")
    return meshes


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = "E" if name.endswith("_108") else "S"
    attachment = "attachedW" if facing == "E" else "attachedN"
    if (
        props.get("GroupName") != "Emoji"
        or props.get("CustomName") != "Injured"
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
        f"Individually closed source-shaped bone and small-fragment wall cutouts for injured emoji; {facing} facing, {mesh.triangles()} triangles",
    )
