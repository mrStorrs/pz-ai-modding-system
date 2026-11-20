"""Finite wall-mounted printed target board and connected award ribbons."""

from collections import defaultdict
import math
import statistics

from PIL import Image

from model_geometry import Mesh

OWNER = "Constown42"
NAME = "pineville_tiles_02_0"
PREFIX = "constown_target_artwork_"
CANVAS = (128, 256)
WALL_X = -0.5
BOARD_FRONT_X = -0.47
RIBBON_FRONT_X = -0.47
K = 78.383666
ALPHA_THRESHOLD = 96


def _area(points):
    return (
        sum(
            points[i][0] * points[(i + 1) % len(points)][1]
            - points[(i + 1) % len(points)][0] * points[i][1]
            for i in range(len(points))
        )
        / 2
    )


def _rdp(points, tolerance):
    if len(points) <= 3:
        return points
    first, last = points[0], points[-1]
    dx, dy = last[0] - first[0], last[1] - first[1]
    length = math.hypot(dx, dy)
    best_index, best_distance = 0, -1
    for index, point in enumerate(points[1:-1], 1):
        distance = (
            abs(dy * point[0] - dx * point[1] + last[0] * first[1] - last[1] * first[0])
            / length
            if length
            else math.dist(point, first)
        )
        if distance > best_distance:
            best_index, best_distance = index, distance
    if best_distance <= tolerance:
        return [first, last]
    left = _rdp(points[: best_index + 1], tolerance)
    right = _rdp(points[best_index:], tolerance)
    return left[:-1] + right


def _simplify(loop, tolerance=0.3):
    if len(loop) < 4:
        return loop
    a, b = max(
        ((i, j) for i in range(len(loop)) for j in range(i + 1, len(loop))),
        key=lambda pair: (
            (loop[pair[0]][0] - loop[pair[1]][0]) ** 2
            + (loop[pair[0]][1] - loop[pair[1]][1]) ** 2
        ),
    )
    first = _rdp(loop[a : b + 1], tolerance)[:-1]
    second = _rdp(loop[b:] + loop[: a + 1], tolerance)[:-1]
    simplified = first + second
    if len(simplified) < 3:
        raise ValueError("Contour simplification collapsed a source component")
    return simplified


def _components(mask):
    pixels = mask.load()
    width, height = mask.size
    unseen = {
        (x, y) for y in range(height) for x in range(width) if pixels[x, y] >= 128
    }
    components = []
    while unseen:
        start = unseen.pop()
        stack, points = [start], [start]
        while stack:
            x, y = stack.pop()
            for neighbor in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    stack.append(neighbor)
                    points.append(neighbor)
        if len(points) > 4:
            components.append(points)
    return sorted(components, key=len, reverse=True)


def _contour(mask):
    pixel = mask.load()
    width, height = mask.size
    segments = []
    edges = {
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
            case = sum((value >= 128) << i for i, value in enumerate(values))
            if case in (0, 15):
                continue
            corners = (
                (x + 0.5, y + 0.5),
                (x + 1.5, y + 0.5),
                (x + 1.5, y + 1.5),
                (x + 0.5, y + 1.5),
            )
            crosspoints = {}
            for edge, (a, b) in enumerate(((0, 1), (1, 2), (2, 3), (3, 0))):
                va, vb = values[a], values[b]
                if (va >= 128) != (vb >= 128):
                    t = (128 - va) / (vb - va)
                    crosspoints[edge] = tuple(
                        corners[a][k] + t * (corners[b][k] - corners[a][k])
                        for k in range(2)
                    )
            pairs = edges.get(case)
            if case in (5, 10):
                high_center = sum(values) / 4 >= 128
                pairs = (
                    ((0, 1), (2, 3)) if (case == 5) == high_center else ((3, 0), (1, 2))
                )
            for e0, e1 in pairs or ():
                segments.append(
                    (
                        tuple(round(v, 6) for v in crosspoints[e0]),
                        tuple(round(v, 6) for v in crosspoints[e1]),
                    )
                )
    adjacent = defaultdict(list)
    for index, (a, b) in enumerate(segments):
        adjacent[a].append(index)
        adjacent[b].append(index)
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
                raise ValueError("Open source contour")
            current, index = following, candidates[0]
        simplified = _simplify(loop)
        if len(simplified) >= 3 and abs(_area(simplified)) > 0.05:
            loops.append(simplified)
    if len(loops) != 1:
        raise ValueError(f"Expected one loop for a physical shell; found {len(loops)}")
    return loops[0]


def _padded_outline(mask):
    padded = Image.new("L", (mask.width + 2, mask.height + 2), 0)
    padded.paste(mask, (1, 1))
    return [(x - 1, y - 1) for x, y in _contour(padded)]


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _inside(point, a, b, c):
    values = (_cross(a, b, point), _cross(b, c, point), _cross(c, a, point))
    return all(value >= -1e-8 for value in values) or all(
        value <= 1e-8 for value in values
    )


def _triangulate(polygon):
    points = list(polygon)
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
            raise ValueError("Could not triangulate a source component contour")
    triangles.append(tuple(remaining))
    return points, triangles


def _median_color(colors, fallback):
    if not colors:
        return fallback
    return tuple(
        round(statistics.median(color[i] for color in colors)) for i in range(3)
    )


def _world(pixel, plane_x):
    u, v = pixel
    x = plane_x
    y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _uv(pixel):
    u, v = pixel
    return ((u - 0.5) / (CANVAS[0] - 1), (v - 0.5) / (CANVAS[1] - 1))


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
    if (
        sum(_normal(points[0], points[1], points[2])[i] * expected[i] for i in range(3))
        < 0
    ):
        points.reverse()
        if uv is not None:
            uv.reverse()
    mesh.face(points, material, uv)


def _opaque_texture(art, values, matte, mask, image_key, images):
    if image_key in images:
        return image_key
    canvas = Image.new("RGBA", CANVAS, tuple(matte) + (255,))
    mask_pixels = mask.load()
    art.getchannel("A")
    for x in range(art.width):
        for y in range(art.height):
            if mask_pixels[x, y] < 128:
                continue
            source = art.getpixel((x, y))
            if source[3] == 255:
                canvas.putpixel((values[4] + x, values[5] + y), source)
            elif source[3] > 0:
                base = canvas.getpixel((values[4] + x, values[5] + y))
                a = source[3] / 255
                canvas.putpixel(
                    (values[4] + x, values[5] + y),
                    tuple(round(source[i] * a + base[i] * (1 - a)) for i in range(3))
                    + (255,),
                )
    images[image_key] = canvas
    return image_key


def _part_mesh(outline, values, front_x, front_mat, back_mat, edge_mat):
    polygon, triangles = _triangulate(outline)
    mesh = Mesh()
    global_pixels = [(p[0] + values[4], p[1] + values[5]) for p in polygon]
    front = [_world(p, front_x) for p in global_pixels]
    back = [_world(p, WALL_X) for p in global_pixels]
    uv = [_uv(p) for p in global_pixels]
    for tri in triangles:
        _face(mesh, [front[i] for i in tri], front_mat, (1, 0, 0), [uv[i] for i in tri])
        _face(mesh, [back[i] for i in reversed(tri)], back_mat, (-1, 0, 0))
    for i in range(len(polygon)):
        j = (i + 1) % len(polygon)
        f0, f1, b0, b1 = front[i], front[j], back[i], back[j]
        mesh.face([f1, f0, b0, b1], edge_mat, [(0, 0), (0, 1), (1, 1), (1, 0)])
    return mesh


def _materials(values, art, images, board_mask, ribbon_mask):
    board_samples = []
    ribbon_samples = []
    for x in range(art.width):
        for y in range(art.height):
            color = art.getpixel((x, y))
            if color[3] < 160:
                continue
            if board_mask.getpixel((x, y)) >= 128:
                board_samples.append(color[:3])
            if ribbon_mask.getpixel((x, y)) >= 128:
                ribbon_samples.append(color[:3])
    board_edge = []
    for x in range(art.width):
        for y in range(art.height):
            if board_mask.getpixel((x, y)) < 128:
                continue
            if any(
                board_mask.getpixel((xx, yy)) < 128
                for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                if 0 <= xx < art.width and 0 <= yy < art.height
            ):
                color = art.getpixel((x, y))
                if color[3] >= 160:
                    board_edge.append(color[:3])
    ribbon_edge = []
    for x in range(art.width):
        for y in range(art.height):
            if ribbon_mask.getpixel((x, y)) < 128:
                continue
            if any(
                ribbon_mask.getpixel((xx, yy)) < 128
                for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                if 0 <= xx < art.width and 0 <= yy < art.height
            ):
                color = art.getpixel((x, y))
                if color[3] >= 160:
                    ribbon_edge.append(color[:3])
    board_matte = _median_color(board_samples, (78, 91, 103))
    ribbon_matte = _median_color(ribbon_samples, (74, 71, 70))
    board_edge_color = _median_color(board_edge, (39, 43, 45))
    ribbon_edge_color = _median_color(ribbon_edge, (55, 53, 51))
    front_board = _opaque_texture(
        art, values, board_matte, board_mask, PREFIX + "board_print", images
    )
    front_ribbon = _opaque_texture(
        art, values, ribbon_matte, ribbon_mask, PREFIX + "ribbon_print", images
    )
    back_board = PREFIX + "board_back"
    back_ribbon = PREFIX + "ribbon_back"
    edge_board = PREFIX + "board_edge"
    edge_ribbon = PREFIX + "ribbon_edge"
    for key, color in (
        (back_board, tuple(round(c * 0.76) for c in board_edge_color)),
        (back_ribbon, tuple(round(c * 0.7) for c in ribbon_matte)),
        (edge_board, board_edge_color),
        (edge_ribbon, ribbon_edge_color),
    ):
        if key not in images:
            images[key] = Image.new("RGBA", (8, 8), color + (255,))
    return front_board, back_board, edge_board, front_ribbon, back_ribbon, edge_ribbon


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if (
        props.get("Facing") != "E"
        or props.get("MoveType") != "WallObject"
        or props.get("CustomName") != "artwork"
        or props.get("GroupName") != "Target"
        or "attachedW" not in props
        or "WallOverlay" not in props
    ):
        raise ValueError("Target artwork source metadata changed")
    source = source_art if source_art is not None else {name: (values, image)}
    if name not in source:
        raise ValueError("Exact target artwork source is required")
    source_values, art = source[name]
    if list(source_values) != list(values) or tuple(art.size) != (42, 123):
        raise ValueError("Target source packing or crop dimensions changed")
    threshold = art.getchannel("A").point(lambda a: 255 if a >= ALPHA_THRESHOLD else 0)
    components = _components(threshold)
    if len(components) != 2:
        raise ValueError(
            f"Expected board and hanging ribbon cluster; found {len(components)}"
        )
    masks = []
    for component in components:
        mask = Image.new("L", art.size, 0)
        for x, y in component:
            mask.putpixel((x, y), 255)
        masks.append(mask)
    board_mask, ribbon_mask = masks
    board_outline = _padded_outline(board_mask)
    ribbon_outline = _padded_outline(ribbon_mask)
    materials = _materials(values, art, images, board_mask, ribbon_mask)
    front_board, back_board, edge_board, front_ribbon, back_ribbon, edge_ribbon = (
        materials
    )
    board = _part_mesh(
        board_outline, values, BOARD_FRONT_X, front_board, back_board, edge_board
    )
    ribbons = _part_mesh(
        ribbon_outline, values, RIBBON_FRONT_X, front_ribbon, back_ribbon, edge_ribbon
    )
    if board.triangles() + ribbons.triangles() > 5000:
        raise ValueError("Target artwork triangle budget exceeded")
    mesh = Mesh()
    mesh.add(board)
    mesh.add(ribbons)
    description = (
        "finite east-facing closed target board with source-printed scoring rings and a separate "
        "closed three-color hanging ribbon cluster; both backings reach the west wall"
    )
    return mesh, description
