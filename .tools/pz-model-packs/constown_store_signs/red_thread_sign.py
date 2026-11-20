"""Source-composited three-cell Red Thread sign with a finite paper shell and needle."""

from collections import defaultdict
import math
import statistics

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
NAMES = tuple(f"pineville_signs_03_{i}" for i in (29, 30, 31))
GRID = {name: (i, 0) for i, name in enumerate(NAMES)}
PREFIX = "constown_red_thread_sign_"
CANVAS = (256, 320)
K = 78.383666
WALL = -0.5
FRONT = -0.47
CONTOUR_ALPHA = 96
NEEDLE_LOCAL = ((10.0, 99.0), (46.0, 28.0))


def _area(poly):
    return (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        / 2
    )


def _rdp(points, tolerance):
    if len(points) <= 3:
        return points
    first, last = points[0], points[-1]
    dx, dy = last[0] - first[0], last[1] - first[1]
    length = math.hypot(dx, dy)
    best_i, best_distance = None, -1.0
    for i, point in enumerate(points[1:-1], 1):
        distance = (
            abs(dy * point[0] - dx * point[1] + last[0] * first[1] - last[1] * first[0])
            / length
            if length
            else math.dist(point, first)
        )
        if distance > best_distance:
            best_i, best_distance = i, distance
    if best_distance <= tolerance:
        return [first, last]
    left = _rdp(points[: best_i + 1], tolerance)
    right = _rdp(points[best_i:], tolerance)
    return left[:-1] + right


def _simplify_loop(loop, tolerance=0.35):
    if len(loop) < 4:
        return loop
    a, b = max(
        ((i, j) for i in range(len(loop)) for j in range(i + 1, len(loop))),
        key=lambda ij: (
            (loop[ij[0]][0] - loop[ij[1]][0]) ** 2
            + (loop[ij[0]][1] - loop[ij[1]][1]) ** 2
        ),
    )
    one = _rdp(loop[a : b + 1], tolerance)[:-1]
    two = _rdp(loop[b:] + loop[: a + 1], tolerance)[:-1]
    result = one + two
    if len(result) < 3:
        raise ValueError("Subpixel source contour simplification collapsed the sign")
    return result


def _contours(image, threshold=CONTOUR_ALPHA):
    alpha = image.getchannel("A")
    pixel = alpha.load()
    width, height = image.size
    segments = []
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
    }
    for y in range(height - 1):
        for x in range(width - 1):
            values = (
                pixel[x, y],
                pixel[x + 1, y],
                pixel[x + 1, y + 1],
                pixel[x, y + 1],
            )
            case = sum((value >= threshold) << i for i, value in enumerate(values))
            if case in (0, 15):
                continue
            corners = (
                (x + 0.5, y + 0.5),
                (x + 1.5, y + 0.5),
                (x + 1.5, y + 1.5),
                (x + 0.5, y + 1.5),
            )
            crosspoints = {}
            for edge, (i, j) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))):
                va, vb = values[i], values[j]
                if (va >= threshold) != (vb >= threshold):
                    t = (threshold - va) / (vb - va)
                    crosspoints[edge] = (
                        corners[i][0] + t * (corners[j][0] - corners[i][0]),
                        corners[i][1] + t * (corners[j][1] - corners[i][1]),
                    )
            pairs = edge_pairs.get(case)
            if case in (5, 10):
                high_center = sum(values) / 4 >= threshold
                pairs = (
                    ((0, 1), (2, 3)) if (case == 5) == high_center else ((3, 0), (1, 2))
                )
            for e0, e1 in pairs or ():
                a, b = crosspoints[e0], crosspoints[e1]
                segments.append(
                    ((round(a[0], 6), round(a[1], 6)), (round(b[0], 6), round(b[1], 6)))
                )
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
            following = b if a == current else a
            loop.append(current)
            if following == start:
                break
            candidates = [edge for edge in adjacent[following] if edge in unused]
            if not candidates:
                raise ValueError("Open interpolated sign contour")
            current, index = following, candidates[0]
        loop = _simplify_loop(loop)
        if len(loop) >= 3 and abs(_area(loop)) > 0.05:
            loops.append(loop)
    return loops


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _inside(point, a, b, c):
    values = (_cross(a, b, point), _cross(b, c, point), _cross(c, a, point))
    return all(value >= -1e-8 for value in values) or all(
        value <= 1e-8 for value in values
    )


def _triangulate(poly):
    points = list(poly)
    if _area(points) < 0:
        points.reverse()
    remaining = list(range(len(points)))
    triangles = []
    while len(remaining) > 3:
        found = False
        for j, current in enumerate(remaining):
            previous, following = remaining[j - 1], remaining[(j + 1) % len(remaining)]
            a, b, c = points[previous], points[current], points[following]
            if _cross(a, b, c) <= 1e-8:
                continue
            if any(
                _inside(points[q], a, b, c)
                for q in remaining
                if q not in (previous, current, following)
            ):
                continue
            triangles.append((previous, current, following))
            del remaining[j]
            found = True
            break
        if not found:
            raise ValueError("Could not triangulate source-composited sign contour")
    triangles.append(tuple(remaining))
    return points, triangles


def _rgba_canvas(source_art):
    composite = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    for name in sorted(NAMES, key=lambda item: sum(GRID[item])):
        values, art = source_art[name]
        gx, gy = GRID[name]
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(art.convert("RGBA"), (values[4], values[5]))
        composite.alpha_composite(canvas, (64 * (gx - gy), 32 * (gx + gy)))
    return composite


def _median_color(samples, fallback):
    if not samples:
        return fallback
    return tuple(
        round(statistics.median(color[i] for color in samples)) for i in range(3)
    )


def _material_images(name, source, image_cache):
    front_key = PREFIX + "composite_print"
    back_key = PREFIX + "back"
    edge_key = PREFIX + "edge"
    needle_key = PREFIX + "needle"
    if front_key not in image_cache:
        cream = [
            (r, g, b)
            for r, g, b, a in source.getdata()
            if a >= 160 and r >= 175 and g >= 130 and b >= 105 and r >= g >= b
        ]
        base = _median_color(cream, (215, 190, 170))
        front = Image.new("RGBA", source.size, base + (255,))
        front.alpha_composite(source)
        image_cache[front_key] = front
        contour_pixels = []
        alpha = source.getchannel("A")
        for x in range(source.width):
            for y in range(source.height):
                if alpha.getpixel((x, y)) >= 192:
                    if any(
                        alpha.getpixel((xx, yy)) < CONTOUR_ALPHA
                        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                        if 0 <= xx < source.width and 0 <= yy < source.height
                    ):
                        contour_pixels.append(source.getpixel((x, y))[:3])
        edge = _median_color(contour_pixels, (169, 112, 95))
        image_cache[edge_key] = Image.new("RGBA", (8, 8), edge + (255,))
        image_cache[back_key] = Image.new(
            "RGBA", (8, 8), tuple(round(c * 0.72) for c in base) + (255,)
        )
        # The needle is visibly metallic gray in the middle source section.
        metal_samples = []
        for r, g, b, a in source.getdata():
            if (
                a >= 160
                and 28 <= (r + g + b) / 3 <= 135
                and max(r, g, b) - min(r, g, b) <= 45
            ):
                metal_samples.append((r, g, b))
        metal = _median_color(metal_samples, (82, 88, 85))
        image_cache[needle_key] = Image.new("RGBA", (8, 8), metal + (255,))
    return front_key, back_key, edge_key, needle_key


def _world(pixel, plane):
    u, v = pixel
    y = plane
    x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _uv(pixel):
    u, v = pixel
    return (u - 0.5) / (CANVAS[0] - 1), (v - 0.5) / (CANVAS[1] - 1)


def _normal(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _face(mesh, points, material, expected, uv=None):
    points = list(points)
    uv = list(uv) if uv is not None else None
    normal = _normal(points[0], points[1], points[2])
    if sum(normal[i] * expected[i] for i in range(3)) < 0:
        points.reverse()
        if uv is not None:
            uv.reverse()
    mesh.face(points, material, uv)


def _tube(mesh, a, b, radius, material, sides=10):
    axis = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(v * v for v in axis))
    axis = tuple(v / length for v in axis)
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 0, 1)
    cross = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ln = math.sqrt(sum(v * v for v in cross))
    u = tuple(v / ln for v in cross)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for center in (a, b):
        rings.append(
            [
                tuple(
                    center[k]
                    + radius
                    * (
                        u[k] * math.cos(2 * math.pi * j / sides)
                        + v[k] * math.sin(2 * math.pi * j / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    for j in range(sides):
        k = (j + 1) % sides
        center = tuple((a[i] + b[i]) / 2 for i in range(3))
        radial = tuple(
            (rings[0][j][i] + rings[0][k][i] + rings[1][j][i] + rings[1][k][i]) / 4
            - center[i]
            for i in range(3)
        )
        _face(
            mesh, [rings[0][j], rings[1][j], rings[1][k], rings[0][k]], material, radial
        )
    _face(mesh, list(reversed(rings[0])), material, tuple(-value for value in axis))
    _face(mesh, rings[1], material, axis)


def _whole_mesh(source, images):
    front_key, back_key, edge_key, needle_key = _material_images(
        NAMES[0], source, images
    )
    loops = _contours(source)
    if len(loops) != 1:
        raise ValueError(
            f"Expected one connected sign backing outline; found {len(loops)}"
        )
    outline, triangles = _triangulate(loops[0])
    if _area(outline) < 0:
        raise ValueError(
            "Sign contour orientation must be positive after triangulation"
        )
    mesh = Mesh()
    front = [_world(p, FRONT) for p in outline]
    back = [_world(p, WALL) for p in outline]
    for tri in triangles:
        pts = [front[i] for i in tri]
        uv = [_uv(outline[i]) for i in tri]
        _face(mesh, pts, front_key, (0, 1, 0), uv)
        _face(mesh, [back[i] for i in reversed(tri)], back_key, (0, -1, 0))
    tuple(sum(p[k] for p in front + back) / (len(front) + len(back)) for k in range(3))
    for i, a in enumerate(outline):
        j = (i + 1) % len(outline)
        f0, f1, b0, b1 = front[i], front[j], back[i], back[j]
        expected = (-(f1[2] - f0[2]), 0, f1[0] - f0[0])
        _face(mesh, [f1, f0, b0, b1], edge_key, expected)

    # The seam needle is part of the middle source section and stays inside its U range.
    # Coordinates below are restored from that section's trimmed source canvas.
    needle_u0, needle_v0 = 58 + NEEDLE_LOCAL[0][0] + 64, 112 + NEEDLE_LOCAL[0][1] + 32
    needle_u1, needle_v1 = 58 + NEEDLE_LOCAL[1][0] + 64, 112 + NEEDLE_LOCAL[1][1] + 32
    needle_a = _world((needle_u0, needle_v0), FRONT + 0.010)
    needle_b = _world((needle_u1, needle_v1), FRONT + 0.010)
    _tube(mesh, needle_a, needle_b, 0.012, needle_key, 10)
    return mesh, outline


def _screen_u(point):
    return 64 + 64 * (point[0] - point[1])


def _clip_u(vertices, boundary, keep_greater):
    if not vertices:
        return []
    output = []
    previous = vertices[-1]
    prev_u = _screen_u(previous[0])
    prev_inside = (
        prev_u >= boundary - 1e-8 if keep_greater else prev_u <= boundary + 1e-8
    )
    for current in vertices:
        curr_u = _screen_u(current[0])
        curr_inside = (
            curr_u >= boundary - 1e-8 if keep_greater else curr_u <= boundary + 1e-8
        )
        if curr_inside != prev_inside:
            t = (boundary - prev_u) / (curr_u - prev_u)
            point = tuple(
                previous[0][i] + t * (current[0][i] - previous[0][i]) for i in range(3)
            )
            uv = tuple(
                previous[1][i] + t * (current[1][i] - previous[1][i]) for i in range(2)
            )
            output.append((point, uv))
        if curr_inside:
            output.append(current)
        previous, prev_u, prev_inside = current, curr_u, curr_inside
    clean = []
    for vertex in output:
        if not clean or math.dist(vertex[0], clean[-1][0]) > 1e-8:
            clean.append(vertex)
    if len(clean) > 1 and math.dist(clean[0][0], clean[-1][0]) <= 1e-8:
        clean.pop()
    return clean


def _partition(whole, start_u, end_u, gx, gy):
    result = Mesh()
    for points, material, uv in whole.faces:
        if all(abs(_screen_u(p) - end_u) < 1e-7 for p in points):
            continue
        vertices = list(zip(points, uv))
        vertices = _clip_u(vertices, start_u, True)
        vertices = _clip_u(vertices, end_u, False)
        if len(vertices) < 3:
            continue
        local = [
            (tuple(p[i] - (gx if i == 0 else gy if i == 1 else 0) for i in range(3)), t)
            for p, t in vertices
        ]
        result.face([p for p, _ in local], material, [t for _, t in local])
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in GRID:
        return None
    gx, gy = GRID[name]
    if (
        props.get("Facing") != "S"
        or props.get("MoveType") != "WallObject"
        or props.get("CustomName") != "Sign"
        or props.get("GroupName") != "Red thread"
        or props.get("attachedN") != ""
        or props.get("SpriteGridPos") != f"{gx},{gy}"
    ):
        raise ValueError("Red Thread sign source metadata changed: " + name)
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError(
            "All three original sections are required to build the shared sign"
        )
    source = _rgba_canvas(source_art)
    whole, outline = _whole_mesh(source, images)
    start_u = values[4] + 64 * (gx - gy)
    end_u = values[4] + values[2] + 64 * (gx - gy)
    mesh = _partition(whole, start_u, end_u, gx, gy)
    if mesh.triangles() > 5000:
        raise ValueError("Per-section triangle budget exceeded: " + name)
    description = (
        f"section {gx + 1}/3 of one contour-cut Red Thread wall sign; opaque sampled print "
        "on the finite shared paper shell, with the source-observed needle in section 2"
    )
    return mesh, description
