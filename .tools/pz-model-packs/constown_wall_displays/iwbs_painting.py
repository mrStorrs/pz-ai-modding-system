"""Source-measured finite framed IWBS prints for Constown."""

from collections import deque
from itertools import combinations
import math
from statistics import median

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = {"pineville_artworks_14", "pineville_artworks_15"}
PREFIX = "constown_iwbs_painting_"
K = 78.383666
FRAME_FRONT = -0.4844
WALL_BACK = -0.5
PRINT_RECESS = 0.003
FRAME_INSET = 2.6


def restore(values, image):
    canvas = Image.new("RGBA", tuple(values[-2:]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def visible_components(canvas):
    alpha = canvas.getchannel("A").load()
    remaining = {
        (x, y)
        for y in range(canvas.height)
        for x in range(canvas.width)
        if alpha[x, y] >= 128
    }
    result = []
    while remaining:
        seed = remaining.pop()
        todo, component = [seed], [seed]
        while todo:
            x, y = todo.pop()
            for point in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if point in remaining:
                    remaining.remove(point)
                    component.append(point)
                    todo.append(point)
        component.sort(key=lambda point: (point[1], point[0]))
        result.append(component)
    if len(result) != 1:
        raise ValueError(f"Expected one framed print; found {len(result)} components")
    return result


def convex_hull(points):
    points = sorted(set(points))

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for point in points:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    for point in reversed(points):
        while len(upper) >= 2 and turn(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def simplify_open(points, tolerance):
    if len(points) <= 2:
        return points
    a, b = points[0], points[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    denom = dx * dx + dy * dy
    farthest, index = -1, -1
    for i, point in enumerate(points[1:-1], 1):
        t = (
            0
            if denom == 0
            else max(
                0, min(1, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / denom)
            )
        )
        distance = math.hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dy)
        if distance > farthest:
            farthest, index = distance, i
    if farthest <= tolerance:
        return [a, b]
    left = simplify_open(points[: index + 1], tolerance)
    right = simplify_open(points[index:], tolerance)
    return left[:-1] + right


def simplify_closed(points, tolerance=0.45):
    a, b = max(
        combinations(range(len(points)), 2),
        key=lambda pair: math.dist(points[pair[0]], points[pair[1]]),
    )
    arcs = (points[a : b + 1], points[b:] + points[: a + 1])
    result = (
        simplify_open(arcs[0], tolerance)[:-1] + simplify_open(arcs[1], tolerance)[:-1]
    )
    if len(result) < 3:
        raise ValueError("Source frame contour became degenerate")
    return result


def outline(canvas, component):
    alpha = canvas.getchannel("A").load()
    points = []
    for x, y in component:
        if alpha[x, y] >= 240:
            points.extend(((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
    result = simplify_closed(convex_hull(points))
    area = sum(
        result[i][0] * result[(i + 1) % len(result)][1]
        - result[i][1] * result[(i + 1) % len(result)][0]
        for i in range(len(result))
    )
    if area < 0:
        result.reverse()
    return result


def inset_toward_center(polygon, slope, distance):
    rectified = [(x, y - slope * x) for x, y in polygon]
    x0, x1 = min(x for x, _ in rectified), max(x for x, _ in rectified)
    t0, t1 = min(t for _, t in rectified), max(t for _, t in rectified)
    if x1 - x0 <= 2 * distance or t1 - t0 <= 2 * distance:
        raise ValueError("Frame inset consumes the source print")
    cx, ct = (x0 + x1) / 2, (t0 + t1) / 2
    fx, ft = (x1 - x0 - 2 * distance) / (x1 - x0), (t1 - t0 - 2 * distance) / (t1 - t0)
    return [
        (x2 := cx + (x - cx) * fx, ct + (t - ct) * ft + slope * x2)
        for x, t in rectified
    ]


def source_world(u, v, facing, depth):
    if facing == "S":
        y = depth
        x = y + (u - 64) / 64
    elif facing == "E":
        x = depth
        y = x - (u - 64) / 64
    else:
        raise ValueError(f"Unexpected source facing {facing}")
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def at_depth(point, axis, depth):
    result = list(point)
    result[axis] = depth
    return tuple(result)


def material_uv(pixel):
    u, v = pixel
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def source_texture(canvas, component, key, images, facing):
    if key in images:
        return key
    source = canvas.load()
    alpha = canvas.getchannel("A").load()
    owner = [[-1] * canvas.width for _ in range(canvas.height)]
    rgb = [[None] * canvas.width for _ in range(canvas.height)]
    queue = deque()
    for x, y in component:
        if alpha[x, y] >= 128:
            owner[y][x] = y * canvas.width + x
            rgb[y][x] = source[x, y][:3]
            queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        color = rgb[y][x]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < canvas.width and 0 <= ny < canvas.height and owner[ny][nx] < 0:
                owner[ny][nx] = owner[y][x]
                rgb[ny][nx] = color
                queue.append((nx, ny))
    shade = 0.79 if facing == "S" else 0.755
    pixels = []
    for row in rgb:
        for color in row:
            pixels.extend(min(255, round(value / shade)) for value in color)
            pixels.append(255)
    texture = Image.new("RGBA", canvas.size)
    texture.putdata([tuple(pixels[i : i + 4]) for i in range(0, len(pixels), 4)])
    images[key] = texture
    return key


def median_edge_color(canvas, component, poly):
    x0, x1 = min(p[0] for p in poly), max(p[0] for p in poly)
    y0, y1 = min(p[1] for p in poly), max(p[1] for p in poly)
    samples = [
        canvas.getpixel((x, y))[:3]
        for x, y in component
        if min(x + 0.5 - x0, x1 - x - 0.5, y + 0.5 - y0, y1 - y - 0.5) <= 3.0
    ]
    if not samples:
        samples = [canvas.getpixel(point)[:3] for point in component]
    return tuple(
        round(median(pixel[channel] for pixel in samples)) for channel in range(3)
    )


def solid_material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def front_ring(mesh, points, uv, material, facing):
    desired = (1, 0, 0) if facing == "E" else (0, 1, 0)

    def score(indices):
        a, b, c = (points[i] for i in indices)
        u = tuple(b[j] - a[j] for j in range(3))
        v = tuple(c[j] - a[j] for j in range(3))
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        return sum(n[j] * desired[j] for j in range(3))

    candidates = (
        ((0, 1, 2), (0, 2, 3)),
        ((0, 1, 3), (1, 2, 3)),
    )
    for triangles in candidates:
        if all(score(triangle) > 1e-12 for triangle in triangles):
            for triangle in triangles:
                mesh.face(
                    [points[index] for index in triangle],
                    material,
                    [uv[index] for index in triangle],
                )
            return
    raise ValueError("Source frame strip has no outward triangulation")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    if facing == "E":
        attachment_ok = "attachedW" in props
    elif facing == "S":
        attachment_ok = "attachedN" in props and "attachedS" in props
    else:
        attachment_ok = False
    if (
        not attachment_ok
        or props.get("MoveType") != "WallObject"
        or props.get("CustomName") != "Painting"
        or props.get("GroupName") != "IWBS"
    ):
        raise ValueError(f"Unexpected source metadata for {name}: {props}")

    canvas = restore(values, image)
    component = visible_components(canvas)[0]
    slope = 0.5 if facing == "S" else -0.5
    outer_pixels = outline(canvas, component)
    inner_pixels = inset_toward_center(outer_pixels, slope, FRAME_INSET)
    axis = 1 if facing == "S" else 0
    front = [source_world(u, v, facing, FRAME_FRONT) for u, v in outer_pixels]
    inner_front = [source_world(u, v, facing, FRAME_FRONT) for u, v in inner_pixels]
    print_face = [
        source_world(u, v, facing, FRAME_FRONT - PRINT_RECESS) for u, v in inner_pixels
    ]
    rear = [at_depth(point, axis, WALL_BACK) for point in front]

    mat = PREFIX + name + "_front"
    source_texture(canvas, component, mat, images, facing)
    edge_rgb = median_edge_color(canvas, component, outer_pixels)
    edge = solid_material(images, PREFIX + name + "_edge", edge_rgb)
    back = solid_material(
        images, PREFIX + name + "_back", tuple(round(v * 0.62) for v in edge_rgb)
    )
    mesh = Mesh()
    count = len(outer_pixels)
    for i in range(count):
        j = (i + 1) % count
        front_ring(
            mesh,
            [front[i], front[j], inner_front[j], inner_front[i]],
            [
                material_uv(outer_pixels[i]),
                material_uv(outer_pixels[j]),
                material_uv(inner_pixels[j]),
                material_uv(inner_pixels[i]),
            ],
            mat,
            facing,
        )
        mesh.face(
            [front[i], rear[i], rear[j], front[j]],
            edge,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        mesh.face(
            [inner_front[i], inner_front[j], print_face[j], print_face[i]],
            edge,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )

    mesh.face(list(reversed(rear)), back, [(0, 0)] * count)
    mesh.face(print_face, mat, [material_uv(point) for point in inner_pixels])
    return (
        mesh,
        "one source-contoured, closed wall frame with the original recessed studio portrait print, finite opaque reverse, and wall-plane contact",
    )
