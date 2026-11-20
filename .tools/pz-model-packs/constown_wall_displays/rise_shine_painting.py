"""Source-measured wall frame and original Rise and Shine print."""

from collections import deque
from itertools import combinations
import math
from statistics import median

from PIL import Image

from model_geometry import Mesh


OWNER = "Constown42"
NAMES = {"pineville_artworks_20", "pineville_artworks_21"}
PREFIX = "constown_rise_shine_painting_"
K = 78.383666
FRAME_FRONT = -0.4844
WALL_BACK = -0.5
PRINT_RECESS = 0.003
FRAME_INSET = 3.0


def restore(values, image):
    canvas = Image.new("RGBA", tuple(values[-2:]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def one_component(canvas):
    alpha = canvas.getchannel("A").load()
    remaining = {
        (x, y)
        for y in range(canvas.height)
        for x in range(canvas.width)
        if alpha[x, y] >= 128
    }
    parts = []
    while remaining:
        seed = remaining.pop()
        component, todo = [seed], [seed]
        while todo:
            x, y = todo.pop()
            for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if p in remaining:
                    remaining.remove(p)
                    component.append(p)
                    todo.append(p)
        component.sort(key=lambda p: (p[1], p[0]))
        parts.append(component)
    if len(parts) != 1:
        raise ValueError(f"Expected one source poster silhouette; found {len(parts)}")
    return parts[0]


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
    out = (
        simplify_open(arcs[0], tolerance)[:-1] + simplify_open(arcs[1], tolerance)[:-1]
    )
    if len(out) < 3:
        raise ValueError("Source poster outline collapsed")
    return out


def measured_outline(canvas, component):
    alpha = canvas.getchannel("A").load()
    corners = []
    for x, y in component:
        if alpha[x, y] >= 240:
            corners.extend(((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
    result = simplify_closed(convex_hull(corners))
    area = sum(
        result[i][0] * result[(i + 1) % len(result)][1]
        - result[i][1] * result[(i + 1) % len(result)][0]
        for i in range(len(result))
    )
    if area < 0:
        result.reverse()
    return result


def inset_polygon(polygon, slope, distance):
    rectified = [(x, y - slope * x) for x, y in polygon]
    x0, x1 = min(x for x, _ in rectified), max(x for x, _ in rectified)
    t0, t1 = min(t for _, t in rectified), max(t for _, t in rectified)
    if x1 - x0 <= 2 * distance or t1 - t0 <= 2 * distance:
        raise ValueError("Frame inset consumes the source print")
    cx, ct = (x0 + x1) / 2, (t0 + t1) / 2
    sx = (x1 - x0 - 2 * distance) / (x1 - x0)
    st = (t1 - t0 - 2 * distance) / (t1 - t0)
    inset = []
    for x, t in rectified:
        ix = cx + (x - cx) * sx
        it = ct + (t - ct) * st
        inset.append((ix, it + slope * ix))
    return inset


def world_from_source(u, v, facing, depth):
    if facing == "S":
        y = depth
        x = y + (u - 64) / 64
    elif facing == "E":
        x = depth
        y = x - (u - 64) / 64
    else:
        raise ValueError(f"Unexpected facing {facing}")
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def set_depth(point, axis, value):
    result = list(point)
    result[axis] = value
    return tuple(result)


def uv_for_source(point):
    return ((point[0] - 0.5) / 127, (point[1] - 0.5) / 255)


def front_texture(canvas, component, key, images, facing):
    if key in images:
        return key
    source = canvas.load()
    alpha = canvas.getchannel("A").load()
    owners = [[-1] * canvas.width for _ in range(canvas.height)]
    pixels = [[None] * canvas.width for _ in range(canvas.height)]
    pending = deque()
    for x, y in component:
        if alpha[x, y] >= 128:
            owners[y][x] = y * canvas.width + x
            pixels[y][x] = source[x, y][:3]
            pending.append((x, y))
    while pending:
        x, y = pending.popleft()
        color = pixels[y][x]
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (
                0 <= nx < canvas.width
                and 0 <= ny < canvas.height
                and owners[ny][nx] < 0
            ):
                owners[ny][nx] = owners[y][x]
                pixels[ny][nx] = color
                pending.append((nx, ny))
    illumination = 0.79 if facing == "S" else 0.755
    rgba = []
    for row in pixels:
        for color in row:
            rgba.extend(min(255, round(c / illumination)) for c in color)
            rgba.append(255)
    image = Image.new("RGBA", canvas.size)
    image.putdata([tuple(rgba[i : i + 4]) for i in range(0, len(rgba), 4)])
    images[key] = image
    return key


def median_frame_color(canvas, component, polygon):
    x0, x1 = min(p[0] for p in polygon), max(p[0] for p in polygon)
    y0, y1 = min(p[1] for p in polygon), max(p[1] for p in polygon)
    samples = [
        canvas.getpixel((x, y))[:3]
        for x, y in component
        if min(x + 0.5 - x0, x1 - x - 0.5, y + 0.5 - y0, y1 - y - 0.5) <= 3.5
    ]
    if not samples:
        samples = [canvas.getpixel(p)[:3] for p in component]
    return tuple(
        round(median(sample[channel] for sample in samples)) for channel in range(3)
    )


def solid(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def add_front_ring(mesh, points, uv, material, facing):
    facing_normal = (1, 0, 0) if facing == "E" else (0, 1, 0)

    def face_score(indices):
        a, b, c = [points[i] for i in indices]
        u = tuple(b[i] - a[i] for i in range(3))
        v = tuple(c[i] - a[i] for i in range(3))
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        return sum(n[i] * facing_normal[i] for i in range(3))

    for split in (((0, 1, 2), (0, 2, 3)), ((0, 1, 3), (1, 2, 3))):
        if all(face_score(tri) > 1e-12 for tri in split):
            for tri in split:
                mesh.face([points[i] for i in tri], material, [uv[i] for i in tri])
            return
    raise ValueError("Frame border cannot be triangulated outward")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    facing = props.get("Facing")
    attachment_ok = (
        "attachedW" in props
        if facing == "E"
        else "attachedN" in props and "attachedS" in props
        if facing == "S"
        else False
    )
    if (
        not attachment_ok
        or props.get("MoveType") != "WallObject"
        or props.get("CustomName") != "Painting"
        or props.get("GroupName") != "Rise and shine"
    ):
        raise ValueError(f"Unexpected source metadata for {name}: {props}")

    canvas = restore(values, image)
    component = one_component(canvas)
    slope = 0.5 if facing == "S" else -0.5
    outer_pixels = measured_outline(canvas, component)
    inner_pixels = inset_polygon(outer_pixels, slope, FRAME_INSET)
    axis = 1 if facing == "S" else 0
    front = [world_from_source(u, v, facing, FRAME_FRONT) for u, v in outer_pixels]
    inner_front = [
        world_from_source(u, v, facing, FRAME_FRONT) for u, v in inner_pixels
    ]
    artwork = [
        world_from_source(u, v, facing, FRAME_FRONT - PRINT_RECESS)
        for u, v in inner_pixels
    ]
    rear = [set_depth(point, axis, WALL_BACK) for point in front]

    prefix = PREFIX + name
    face_material = front_texture(canvas, component, prefix + "_front", images, facing)
    frame_rgb = median_frame_color(canvas, component, outer_pixels)
    edge_material = solid(images, prefix + "_edge", frame_rgb)
    back_material = solid(
        images, prefix + "_back", tuple(round(c * 0.62) for c in frame_rgb)
    )
    mesh = Mesh()
    count = len(outer_pixels)
    for i in range(count):
        j = (i + 1) % count
        add_front_ring(
            mesh,
            [front[i], front[j], inner_front[j], inner_front[i]],
            [
                uv_for_source(outer_pixels[i]),
                uv_for_source(outer_pixels[j]),
                uv_for_source(inner_pixels[j]),
                uv_for_source(inner_pixels[i]),
            ],
            face_material,
            facing,
        )
        mesh.face(
            [front[i], rear[i], rear[j], front[j]],
            edge_material,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        mesh.face(
            [inner_front[i], inner_front[j], artwork[j], artwork[i]],
            edge_material,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    mesh.face(list(reversed(rear)), back_material, [(0, 0)] * count)
    mesh.face(artwork, face_material, [uv_for_source(p) for p in inner_pixels])
    return (
        mesh,
        "source-contoured Rise and Shine poster with original recessed artwork, closed opaque frame and backing touching the facing wall plane",
    )
