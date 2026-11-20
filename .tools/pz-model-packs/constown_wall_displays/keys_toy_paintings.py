"""Source-measured, finite framed art for Constown's Keys and toy wall tiles."""

from collections import deque
import math
from itertools import combinations
from statistics import median

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = {"pineville_tiles_02_20", "pineville_tiles_02_21"}
PREFIX = "constown_keys_toy_paintings_"
K = 78.383666
FRAME_FRONT = -0.4844
WALL_BACK = -0.5
ART_RECESS = 0.003
FRAME_INSET = 3.25


def restore(values, image):
    canvas = Image.new("RGBA", tuple(values[-2:]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def components(canvas):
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
        todo = [seed]
        component = [seed]
        while todo:
            x, y = todo.pop()
            for point in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if point in remaining:
                    remaining.remove(point)
                    component.append(point)
                    todo.append(point)
        result.append(component)
    for points in result:
        points.sort(key=lambda point: (point[1], point[0]))
    result.sort(key=lambda points: (min(y for _, y in points), -len(points)))
    if len(result) != 2:
        raise ValueError(
            f"Expected two disconnected framed pictures; found {len(result)}"
        )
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
    largest, chosen = -1, -1
    for index, point in enumerate(points[1:-1], 1):
        t = (
            0
            if denom == 0
            else max(
                0,
                min(1, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / denom),
            )
        )
        distance = math.hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dy)
        if distance > largest:
            largest, chosen = distance, index
    if largest <= tolerance:
        return [a, b]
    left = simplify_open(points[: chosen + 1], tolerance)
    right = simplify_open(points[chosen:], tolerance)
    return left[:-1] + right


def simplify_closed(points, tolerance=0.45):
    a, b = max(
        combinations(range(len(points)), 2),
        key=lambda ij: math.dist(points[ij[0]], points[ij[1]]),
    )
    paths = (points[a : b + 1], points[b:] + points[: a + 1])
    result = (
        simplify_open(paths[0], tolerance)[:-1]
        + simplify_open(paths[1], tolerance)[:-1]
    )
    if len(result) < 3:
        raise ValueError("Source outline simplification collapsed the frame")
    return result


def frame_outline(canvas, component):
    alpha = canvas.getchannel("A").load()
    points = []
    for x, y in component:
        if alpha[x, y] < 240:
            continue
        points.extend(((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
    outline = simplify_closed(convex_hull(points))
    area = sum(
        outline[i][0] * outline[(i + 1) % len(outline)][1]
        - outline[(i + 1) % len(outline)][0] * outline[i][1]
        for i in range(len(outline))
    )
    if area < 0:
        outline.reverse()
    return outline


def inset_toward_center(polygon, slope, distance):
    rectified = [(x, y - slope * x) for x, y in polygon]
    x0, x1 = min(x for x, _ in rectified), max(x for x, _ in rectified)
    t0, t1 = min(t for _, t in rectified), max(t for _, t in rectified)
    if x1 - x0 <= 2 * distance or t1 - t0 <= 2 * distance:
        raise ValueError("Frame inset consumes the source-measured picture")
    cx, ct = (x0 + x1) / 2, (t0 + t1) / 2
    fx = (x1 - x0 - 2 * distance) / (x1 - x0)
    ft = (t1 - t0 - 2 * distance) / (t1 - t0)
    return [
        (cx + (x - cx) * fx, ct + (t - ct) * ft + slope * (cx + (x - cx) * fx))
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


def to_depth(point, axis, depth):
    result = list(point)
    result[axis] = depth
    return tuple(result)


def material_uv(pixel):
    u, v = pixel
    return ((u - 0.5) / 127, (v - 0.5) / 255)


def source_component_texture(canvas, component, key, images, facing):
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
        for nx, ny in (
            (x - 1, y),
            (x + 1, y),
            (x, y - 1),
            (x, y + 1),
        ):
            if 0 <= nx < canvas.width and 0 <= ny < canvas.height and owner[ny][nx] < 0:
                owner[ny][nx] = owner[y][x]
                rgb[ny][nx] = color
                queue.append((nx, ny))

    shade = 0.79 if facing == "S" else 0.755
    pixels = []
    for row in rgb:
        for color in row:
            pixels.extend((min(255, round(channel / shade)) for channel in color))
            pixels.append(255)
    texture = Image.new("RGBA", canvas.size)
    texture.putdata([tuple(pixels[i : i + 4]) for i in range(0, len(pixels), 4)])
    images[key] = texture
    return key


def edge_colors(canvas, component, outline):
    bounds = (
        min(x for x, _ in outline),
        max(x for x, _ in outline),
        min(y for _, y in outline),
        max(y for _, y in outline),
    )
    x0, x1, y0, y1 = bounds
    samples = []
    for x, y in component:
        if min(x + 0.5 - x0, x1 - x - 0.5, y + 0.5 - y0, y1 - y - 0.5) <= 3.5:
            samples.append(canvas.getpixel((x, y))[:3])
    if not samples:
        samples = [canvas.getpixel(p)[:3] for p in component]
    return tuple(round(median(pixel[i] for pixel in samples)) for i in range(3))


def solid_texture(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def front_ring(mesh, points, material, uv, facing):
    normal = (1, 0, 0) if facing == "E" else (0, 1, 0)

    def triangle_score(indices):
        a, b, c = (points[i] for i in indices)
        u = tuple(b[i] - a[i] for i in range(3))
        v = tuple(c[i] - a[i] for i in range(3))
        cross = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        return sum(cross[i] * normal[i] for i in range(3))

    options = (
        ((0, 1, 2), (0, 2, 3)),
        ((0, 1, 3), (1, 2, 3)),
    )
    for triangles in options:
        if all(triangle_score(triangle) > 1e-12 for triangle in triangles):
            for triangle in triangles:
                mesh.face(
                    [points[i] for i in triangle],
                    material,
                    [uv[i] for i in triangle],
                )
            return
    raise ValueError("Frame border strip cannot be triangulated with outward faces")


def add_frame(mesh, canvas, component, facing, slope, images, sprite, index):
    outer_pixels = frame_outline(canvas, component)
    inner_pixels = inset_toward_center(outer_pixels, slope, FRAME_INSET)
    front_axis = 1 if facing == "S" else 0
    front = [source_world(u, v, facing, FRAME_FRONT) for u, v in outer_pixels]
    inner_front = [source_world(u, v, facing, FRAME_FRONT) for u, v in inner_pixels]
    artwork = [
        source_world(u, v, facing, FRAME_FRONT - ART_RECESS) for u, v in inner_pixels
    ]
    rear = [to_depth(point, front_axis, WALL_BACK) for point in front]

    source_key = PREFIX + sprite + f"_front_{index}"
    source_component_texture(canvas, component, source_key, images, facing)
    edge_rgb = edge_colors(canvas, component, outer_pixels)
    edge_key = solid_texture(images, PREFIX + sprite + f"_edge_{index}", edge_rgb)
    back_rgb = tuple(round(value * 0.62) for value in edge_rgb)
    back_key = solid_texture(images, PREFIX + sprite + f"_reverse_{index}", back_rgb)
    material = source_key

    # The front ring leaves a real recessed picture field; all faces are opaque.
    for i in range(len(outer_pixels)):
        j = (i + 1) % len(outer_pixels)
        front_ring(
            mesh,
            [front[i], front[j], inner_front[j], inner_front[i]],
            material,
            [
                material_uv(outer_pixels[i]),
                material_uv(outer_pixels[j]),
                material_uv(inner_pixels[j]),
                material_uv(inner_pixels[i]),
            ],
            facing,
        )
        mesh.face(
            [front[i], rear[i], rear[j], front[j]],
            edge_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        mesh.face(
            [inner_front[i], inner_front[j], artwork[j], artwork[i]],
            edge_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )

    # A single opaque rear board closes the complete frame and bears on the wall.
    mesh.face(
        list(reversed(rear)),
        back_key,
        [(0, 0)] * len(rear),
    )
    mesh.face(
        artwork,
        material,
        [material_uv(pixel) for pixel in inner_pixels],
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    expected_attachment = {"E": "attachedW", "S": "attachedS"}.get(facing)
    if (
        props.get("MoveType") != "WallObject"
        or props.get("CustomName") != "Paintings"
        or props.get("GroupName") != "Keys and toy"
        or expected_attachment not in props
    ):
        raise ValueError(f"Unexpected source properties for {name}: {props}")
    canvas = restore(values, image)
    slope = 0.5 if facing == "S" else -0.5
    parts = components(canvas)
    mesh = Mesh()
    for index, component in enumerate(parts):
        add_frame(mesh, canvas, component, facing, slope, images, name, index)
    return (
        mesh,
        "two individually framed wall pictures with source-sampled recessed prints, finite closed frames, opaque reverses, and exact wall-plane backing",
    )
