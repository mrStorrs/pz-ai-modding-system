"""Source-fitted wall paintings with closed wood frames for Estate 39."""

import hashlib
import math

from PIL import Image

from model_geometry import Mesh


OWNER = "Estate 39"
NAMES = {"robin_20": "E", "robin_21": "S"}
VALUES = {
    "robin_20": (857, 609, 51, 96, 8, 35, 128, 256),
    "robin_21": (622, 878, 51, 96, 67, 35, 128, 256),
}
HASHES = {
    "robin_20": "79f219d85c33ebbf3745e0c582244936f745a8c0722591859bacd702b422a5ea",
    "robin_21": "d218cde67e3df58468b2db82b7ad8ce9056b8163a221c8b9291a0126bfda7c2a",
}
PREFIX = "estate_robin20_painting_"
WALL_BACK = -0.5
FRAME_FRONT = -0.475
ART_FRONT = -0.478
PROJECTION_Z = 78.383666
ART_GAIN = {"E": 1.35, "S": 1.29}


def _canvas(values, image):
    result = Image.new("RGBA", tuple(values[-2:]), (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("Painting outline is degenerate")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for point in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    for point in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1] + upper[:-1]


def _simplify_open(points, tolerance):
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
    return _simplify_open(points[: index + 1], tolerance)[:-1] + _simplify_open(
        points[index:], tolerance
    )


def _outline(points):
    points = _hull(points)
    a, b = max(
        ((i, j) for i in range(len(points)) for j in range(i + 1, len(points))),
        key=lambda pair: math.dist(points[pair[0]], points[pair[1]]),
    )
    arcs = (points[a : b + 1], points[b:] + points[: a + 1])
    for tolerance in (0.55, 0.8, 1.1, 1.5, 2.0, 3.0):
        result = (
            _simplify_open(arcs[0], tolerance)[:-1]
            + _simplify_open(arcs[1], tolerance)[:-1]
        )
        if len(result) == 4:
            return result
    raise ValueError(f"Expected four source frame corners, found {len(result)}")


def _source_points(canvas, predicate):
    pixels = []
    for y in range(canvas.height):
        for x in range(canvas.width):
            pixel = canvas.getpixel((x, y))
            if pixel[3] >= 128 and predicate(pixel[:3]):
                pixels.append((x, y))
    return pixels


def _align_inner(outer, inner):
    if len(outer) != 4 or len(inner) != 4:
        raise ValueError("Painting frame and printed area must each have four corners")
    candidates = [inner[i:] + inner[:i] for i in range(4)]
    aligned = min(
        candidates,
        key=lambda candidate: sum(
            (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 for a, b in zip(outer, candidate)
        ),
    )
    if any(math.dist(a, b) <= 1.0 for a, b in zip(outer, aligned)):
        raise ValueError("Painting frame inset collapsed")
    return aligned


def _world(u, v, facing, depth):
    if facing == "E":
        x, y = depth, depth - (u - 64) / 64
    elif facing == "S":
        x, y = depth + (u - 64) / 64, depth
    else:
        raise ValueError(f"Unsupported painting facing {facing}")
    z = (224 + 32 * (x + y) - v) / PROJECTION_Z
    return x, y, z


def _point(canvas_xy, facing, depth):
    x, y = canvas_xy
    return _world(x + 0.5, y + 0.5, facing, depth)


def _uv(canvas_xy, values):
    x, y = canvas_xy
    return ((x - values[4]) / (values[2] - 1), (y - values[5]) / (values[3] - 1))


def _normal(points):
    a, b, c = points[:3]
    u = tuple(b[i] - a[i] for i in range(3))
    v = tuple(c[i] - a[i] for i in range(3))
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def _face(mesh, points, material, uv, target):
    normal = _normal(points)
    if sum(normal[i] * target[i] for i in range(3)) < 0:
        points, uv = list(reversed(points)), list(reversed(uv))
    mesh.face(points, material, uv)


def _mean(points):
    return tuple(sum(point[i] for point in points) / len(points) for i in range(3))


def _frame_colors(canvas, outer):
    brown = [
        canvas.getpixel((x, y))[:3]
        for x, y in outer
        if canvas.getpixel((x, y))[3] >= 128
    ]
    brown = [rgb for rgb in brown if rgb[0] > rgb[1] + 18 and rgb[1] > rgb[2] + 10]
    if not brown:
        raise ValueError("Source painting has no sampled wood frame pixels")
    rgb = tuple(sorted(c[i] for c in brown)[len(brown) // 2] for i in range(3))
    light = tuple(min(255, round(value * 1.25 + 8)) for value in rgb)
    rear = tuple(round(value * 0.62) for value in rgb)
    return rgb, light, rear


def _solid(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def _baked_art(crop, facing):
    gain = ART_GAIN[facing]
    result = crop.convert("RGBA").copy()
    result.putdata(
        [
            tuple(min(255, round(channel * gain)) for channel in pixel[:3])
            + (pixel[3],)
            for pixel in result.getdata()
        ]
    )
    return result


def _build(values, source, crop, facing, name, images):
    alpha_pixels = _source_points(source, lambda rgb: True)
    outer = _outline(alpha_pixels)
    inner_pixels = _source_points(
        source, lambda rgb: not (rgb[0] > rgb[1] + 20 and rgb[1] > rgb[2] + 10)
    )
    inner = _align_inner(outer, _outline(inner_pixels))
    edge_rgb, inner_rgb, back_rgb = _frame_colors(source, outer)
    prefix = PREFIX + name
    art_key = prefix + "art"
    images.setdefault(art_key, _baked_art(crop, facing))
    edge = _solid(images, prefix + "frame", edge_rgb)
    inner_edge = _solid(images, prefix + "inner_frame", inner_rgb)
    back = _solid(images, prefix + "back", back_rgb)
    axis = (1, 0, 0) if facing == "E" else (0, 1, 0)
    outer_front = [_point(point, facing, FRAME_FRONT) for point in outer]
    inner_front = [_point(point, facing, FRAME_FRONT) for point in inner]
    outer_back = [_point(point, facing, WALL_BACK) for point in outer]
    inner_art = [_point(point, facing, ART_FRONT) for point in inner]
    mesh = Mesh()
    center = _mean(outer_front)
    inner_center = _mean(inner_art)

    for i in range(4):
        j = (i + 1) % 4
        uv_ring = [(0, 0), (1, 0), (1, 1), (0, 1)]
        _face(
            mesh,
            [outer_front[i], outer_front[j], inner_front[j], inner_front[i]],
            edge,
            uv_ring,
            axis,
        )
        side = [outer_front[i], outer_back[i], outer_back[j], outer_front[j]]
        edge_mid = _mean([outer_front[i], outer_front[j]])
        target = tuple(edge_mid[k] - center[k] for k in range(3))
        _face(mesh, side, edge, uv_ring, target)
        reveal = [inner_front[i], inner_front[j], inner_art[j], inner_art[i]]
        inner_mid = _mean([inner_art[i], inner_art[j]])
        target = tuple(inner_center[k] - inner_mid[k] for k in range(3))
        _face(mesh, reveal, inner_edge, uv_ring, target)
    _face(mesh, outer_back, back, [(0, 0)] * 4, tuple(-value for value in axis))
    art_uv = [_uv(point, values) for point in inner]
    _face(mesh, inner_art, art_key, art_uv, axis)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if tuple(values) != VALUES[name] or props.get("Facing") != NAMES[name]:
        raise ValueError(f"Unexpected Ro-Bath painting source for {name}")
    if props.get("MoveType") != "WallObject" or "WallOverlay" not in props:
        raise ValueError(f"Painting is not a wall overlay: {name}")
    if (
        props.get("CustomName") != "Painting"
        or props.get("GroupName") != "Ro-Bath AP01"
    ):
        raise ValueError(f"Unexpected Ro-Bath painting metadata for {name}")
    source = _canvas(values, image)
    if hashlib.sha256(source.tobytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Painting source artwork drift for {name}")
    mesh = _build(values, source, image, NAMES[name], name, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"Painting exceeds the triangle budget: {name}")
    return (
        mesh,
        "Source-textured abstract blue painting in a finite closed brown frame touching its facing wall",
    )
