"""Finite rounded sheet-metal Keep Out signs with exact source lettering."""

from collections import deque
import math

from PIL import Image
from model_geometry import Mesh

OWNER = "Constown42"
NAMES = {"pineville_signs_02_14", "pineville_signs_02_15"}
PREFIX = "constown_keep_out_sign_"
K = 78.383666
WALL = -0.5
FRONT = -0.49
TOLERANCE_PX = 0.25
SPECS = {
    "pineville_signs_02_14": {
        "facing": "S",
        "attachment": "attachedN",
        "values": [768, 771, 52, 73, 66, 68, 128, 256],
    },
    "pineville_signs_02_15": {
        "facing": "E",
        "attachment": "attachedW",
        "values": [713, 772, 53, 73, 6, 68, 128, 256],
    },
}


def _source_canvas(images, name, values, crop):
    key = PREFIX + "source_" + name
    if key in images:
        return key
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    pixels, queue = canvas.load(), deque()
    for y in range(256):
        for x in range(128):
            p = pixels[x, y]
            if p[3] >= 128:
                pixels[x, y] = (*p[:3], 255)
                queue.append((x, y))
    if not queue:
        raise ValueError(f"Empty sign source: {name}")
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < 128 and 0 <= ny < 256 and pixels[nx, ny][3] < 128:
                pixels[nx, ny] = pixels[x, y]
                queue.append((nx, ny))
    images[key] = canvas
    return key


def _flat(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _edge_color(image):
    pixels = []
    for y in range(image.height):
        for x in range(image.width):
            p = image.getpixel((x, y))
            if p[3] >= 128 and (
                x < 3 or x >= image.width - 3 or y < 3 or y >= image.height - 3
            ):
                pixels.append(p[:3])
    if not pixels:
        pixels = [p[:3] for p in image.getdata() if p[3] >= 128]
    return tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))


def _outline(image):
    alpha = image.getchannel("A")
    filled = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if alpha.getpixel((x, y)) >= 128
    }
    if not filled:
        raise ValueError("Sign has no opaque contour")
    remaining = set(filled)
    components = 0
    while remaining:
        components += 1
        todo = [remaining.pop()]
        while todo:
            x, y = todo.pop()
            for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if p in remaining:
                    remaining.remove(p)
                    todo.append(p)
    if components != 1:
        raise ValueError(f"Expected one connected sign board, found {components}")

    boundary = set()
    for x, y in filled:
        for neighbor, a, b in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbor not in filled:
                boundary.update((a, b))
    loop = _convex_hull(boundary)
    if _area(loop) < 0:
        loop.reverse()
    loop = _simplify(loop, TOLERANCE_PX)
    if not _is_convex(loop):
        raise ValueError("Simplified sign silhouette is not convex")
    return loop, len(filled)


def _convex_hull(points):
    points = sorted(points)
    if len(points) < 3:
        raise ValueError("Sign silhouette has fewer than three boundary points")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def _is_convex(points):
    turns = [
        (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        for a, b, c in zip(points, points[1:] + points[:1], points[2:] + points[:2])
    ]
    return bool(turns) and all(turn > 0 for turn in turns)


def _area(points):
    return (
        sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        / 2
    )


def _distance_to_segment(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    if dx == dy == 0:
        return math.dist(p, a)
    t = max(
        0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))
    )
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def _simplify_open(points, tolerance):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    index, distance = max(
        enumerate(points[1:-1], 1), key=lambda item: _distance_to_segment(item[1], a, b)
    )
    if _distance_to_segment(distance, a, b) <= tolerance:
        return [a, b]
    return _simplify_open(points[: index + 1], tolerance)[:-1] + _simplify_open(
        points[index:], tolerance
    )


def _simplify(loop, tolerance):
    split = max(range(1, len(loop)), key=lambda i: math.dist(loop[0], loop[i]))
    result = (
        _simplify_open(loop[: split + 1], tolerance)[:-1]
        + _simplify_open(loop[split:] + loop[:1], tolerance)[:-1]
    )
    if len(result) < 4 or abs(_area(result)) < 1:
        raise ValueError("Sign outline collapsed during simplification")
    return result


def _point(facing, px, py, values, plane):
    u, v = px + values[4], py + values[5]
    if facing == "S":
        y = plane
        x = (u - 64) / 64 + y
    else:
        x = plane
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(p):
    x, y, z = p
    u = 64 + 64 * (x - y)
    v = 224 + 32 * (x + y) - K * z
    return (max(0.0, min(1.0, (u - 0.5) / 127)), max(0.0, min(1.0, (v - 0.5) / 255)))


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _face(mesh, points, material, outward):
    n = _normal(points)
    if sum(n[i] * outward[i] for i in range(3)) < 0:
        points = list(reversed(points))
    uv = (
        [_uv(p) for p in points]
        if material.startswith(PREFIX + "source_")
        else [(0.5, 0.5)] * len(points)
    )
    mesh.face(points, material, uv)


def _front_center(points):
    return tuple(sum(p[i] for p in points) / len(points) for i in range(3))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    spec = SPECS[name]
    facing, attachment = spec["facing"], spec["attachment"]
    expected = {
        "CustomName": "Sign",
        "Facing": facing,
        "GroupName": "KEEP OUT",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "SpriteGridPos": "0,0",
        attachment: "",
    }
    if (
        props != expected
        or list(values) != spec["values"]
        or image.size != (values[2], values[3])
    ):
        raise ValueError(
            f"Source identity/packing changed for {name}: {props}, {values}, {image.size}"
        )
    source = _source_canvas(images, name, values, image)
    edge = _flat(images, PREFIX + "back_" + name, _edge_color(image))
    outline, alpha_pixels = _outline(image)
    front = [_point(facing, x, y, values, FRONT) for x, y in outline]
    back = [(p[0], WALL, p[2]) if facing == "S" else (WALL, p[1], p[2]) for p in front]
    center = _front_center(front)
    back_center = _front_center(back)
    axis = (0, 1, 0) if facing == "S" else (1, 0, 0)
    mesh = Mesh()
    for i in range(len(front)):
        j = (i + 1) % len(front)
        _face(mesh, [center, front[i], front[j]], source, axis)
        _face(mesh, [back_center, back[j], back[i]], edge, tuple(-v for v in axis))
        side = [front[i], back[i], back[j], front[j]]
        side_mid = _front_center(side)
        outward = tuple(side_mid[k] - center[k] for k in range(3))
        outward = tuple(
            0 if k == (1 if facing == "S" else 0) else outward[k] for k in range(3)
        )
        _face(mesh, side, source, outward)
    if mesh.triangles() > 5000:
        raise ValueError(f"Sign exceeds triangle budget: {name}")
    return mesh, (
        f"Finite 0.01-unit rounded sheet-metal wall sign, {facing} facing; original opaque DANGER / KEEP OUT print; "
        f"{len(outline)}-vertex contour simplified within {TOLERANCE_PX:.2f} source pixels; "
        f"back contacts {('Y' if facing == 'S' else 'X')}={WALL}; source mask has {alpha_pixels} pixels"
    )
