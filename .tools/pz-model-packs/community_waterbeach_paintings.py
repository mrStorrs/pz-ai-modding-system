"""Source-faithful, finite framed paintings for Waterbeach Hills."""

import math
from statistics import median

from PIL import Image

from model_geometry import Mesh
from cathaya_radioactive_barrel import padded, field_uv, expose


OWNER = "UnofficialMappersCommunityTilePack"
PREFIX = "DylansWallDeco01_"
NAMES = {f"{PREFIX}{i}" for i in range(32)}
TEXTURE_PREFIX = "community_waterbeach_paintings_"
SCREEN_HEIGHT = 78.383666
FRAME_FRONT = -0.47
WALL_PLANE = -0.5
OUTLINE_SIMPLIFICATION_PIXELS = 0.45


def restore_canvas(values, image):
    _, _, _, _, ox, oy, width, height = values
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    canvas.paste(image.convert("RGBA"), (ox, oy))
    return canvas


def corners(bounds, facing):
    x0, y0, x1, y1 = bounds
    width = x1 - x0
    half = width / 2
    if facing == "S":
        return (
            (x0, y0),
            (x1, y0 + half),
            (x1, y1),
            (x0, y1 - half),
        )
    if facing == "E":
        return (
            (x0, y0 + half),
            (x1, y0),
            (x1, y1 - half),
            (x0, y1),
        )
    raise ValueError("Only observed S and E print facings are supported")


def convex_hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("Painting silhouette is degenerate")

    def turn(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for point in points:
        while len(lower) >= 2 and turn(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    upper = []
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
                0, min(1, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / denom)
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


def simplify_closed(points, tolerance):
    pair = max(
        ((i, j) for i in range(len(points)) for j in range(i + 1, len(points))),
        key=lambda ij: math.dist(points[ij[0]], points[ij[1]]),
    )
    a, b = pair
    paths = [points[a : b + 1], points[b:] + points[: a + 1]]
    merged = (
        simplify_open(paths[0], tolerance)[:-1]
        + simplify_open(paths[1], tolerance)[:-1]
    )
    out = []
    for point in merged:
        if not out or math.dist(point, out[-1]) > 1e-6:
            out.append(point)
    if len(out) > 2 and math.dist(out[0], out[-1]) <= 1e-6:
        out.pop()
    return out


def silhouette_loop(canvas, facing, tolerance=OUTLINE_SIMPLIFICATION_PIXELS):
    mask = canvas.getchannel("A").point(lambda a: 255 if a > 128 else 0)
    x0, y0, x1, y1 = mask.getbbox()
    remaining = {
        (x, y) for y in range(y0, y1) for x in range(x0, x1) if mask.getpixel((x, y))
    }
    components = []
    while remaining:
        todo = [next(iter(remaining))]
        component = set()
        while todo:
            point = todo.pop()
            if point not in remaining:
                continue
            remaining.remove(point)
            component.add(point)
            x, y = point
            todo.extend(
                (x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy
            )
        components.append(component)
    main = max(components, key=len)
    boundary = []
    for x, y in sorted(main):
        boundary.extend(((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)))
    loop = simplify_closed(convex_hull(boundary), tolerance)
    area = sum(
        loop[i][0] * loop[(i + 1) % len(loop)][1]
        - loop[(i + 1) % len(loop)][0] * loop[i][1]
        for i in range(len(loop))
    )
    if area < 0:
        loop.reverse()
    bounds = (x0, y0, x1, y1)
    start = corners(bounds, facing)[0]
    first = min(range(len(loop)), key=lambda i: math.dist(loop[i], start))
    loop = loop[first:] + loop[:first]
    return loop


def frame_quad(loop, facing):
    x0 = min(point[0] for point in loop)
    x1 = max(point[0] for point in loop)
    slope = 0.5 if facing == "S" else -0.5
    vertical = [point[1] - slope * (point[0] - x0) for point in loop]
    top, bottom = min(vertical), max(vertical)
    return (
        (x0, top),
        (x1, top + slope * (x1 - x0)),
        (x1, bottom + slope * (x1 - x0)),
        (x0, bottom),
    )


def bilerp(quad, u, v):
    tl, tr, br, bl = quad
    return tuple(
        (1 - u) * (1 - v) * tl[i]
        + u * (1 - v) * tr[i]
        + u * v * br[i]
        + (1 - u) * v * bl[i]
        for i in range(2)
    )


def rectified_source(canvas, quad, width=64, height=52, underlay=(78, 50, 30)):
    """Sample pixel centers from the true source-space frame quadrilateral."""
    out = Image.new("RGBA", (width, height))
    src = canvas.load()
    dst = out.load()
    for y in range(height):
        v = (y + 0.5) / height
        for x in range(width):
            u = (x + 0.5) / width
            sx, sy = bilerp(quad, u, v)
            color = src[
                max(0, min(canvas.width - 1, math.floor(sx))),
                max(0, min(canvas.height - 1, math.floor(sy))),
            ]
            alpha = color[3] / 255
            dst[x, y] = tuple(
                round(color[i] * alpha + underlay[i] * (1 - alpha)) for i in range(3)
            ) + (255,)
    return out


def edge_material(canvas, quad):
    pixels = []
    for y in range(canvas.height):
        for x in range(canvas.width):
            u, v = param_for_source(quad, (x + 0.5, y + 0.5))
            if not (0 <= u <= 1 and 0 <= v <= 1):
                continue
            if min(u, v, 1 - u, 1 - v) > 0.045:
                continue
            r, g, b, a = canvas.getpixel((x, y))
            if a > 200 and max(r, g, b) < 170:
                pixels.append((r, g, b))
    if not pixels:
        raise ValueError("No source-sampled frame pixels")
    rgb = tuple(round(median(pixel[i] for pixel in pixels)) for i in range(3))
    return Image.new("RGBA", (8, 8), rgb + (255,))


def param_for_source(quad, point):
    tl, tr, br, bl = quad
    ax, ay = tr[0] - tl[0], tr[1] - tl[1]
    bx, by = bl[0] - tl[0], bl[1] - tl[1]
    px, py = point[0] - tl[0], point[1] - tl[1]
    det = ax * by - ay * bx
    if abs(det) < 1e-9:
        raise ValueError("Degenerate source painting outline")
    u = (px * by - py * bx) / det
    v = (ax * py - ay * px) / det
    return u, v


def source_point(quad, u, v, facing, front=FRAME_FRONT):
    sx, sy = bilerp(quad, u, v)
    if facing == "S":
        y = front
        x = (sx - 64) / 64 + y
    else:
        x = front
        y = x - (sx - 64) / 64
    z = (224 + 32 * (x + y) - sy) / SCREEN_HEIGHT
    return (x, y, z)


def source_texture_key(name):
    return TEXTURE_PREFIX + name.rsplit("_", 1)[1] + "_face"


def clip_convex(subject, clip):
    def cross(a, b, p):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])

    out = list(subject)
    for a, b in zip(clip, clip[1:] + clip[:1]):
        previous = out[-1]
        pd = cross(a, b, previous)
        result = []
        for current in out:
            cd = cross(a, b, current)
            if (pd >= 0) != (cd >= 0):
                t = pd / (pd - cd)
                result.append(
                    tuple(
                        previous[i] + t * (current[i] - previous[i]) for i in range(2)
                    )
                )
            if cd >= 0:
                result.append(current)
            previous, pd = current, cd
        out = result
        if not out:
            raise ValueError("Frame thickness consumed source panel")
    clean = []
    for point in out:
        if not clean or math.dist(point, clean[-1]) > 1e-7:
            clean.append(point)
    if math.dist(clean[0], clean[-1]) < 1e-7:
        clean.pop()
    return clean


def edge_field(canvas, points, normal, fallback):
    projected = [
        (64 + 64 * (x - y), 224 + 32 * (x + y) - SCREEN_HEIGHT * z)
        for x, y, z in points
    ]
    left = math.floor(min(u for u, v in projected)) - 2
    top = math.floor(min(v for u, v in projected)) - 2
    right = math.ceil(max(u for u, v in projected)) + 2
    bottom = math.ceil(max(v for u, v in projected)) + 2
    w, h = right - left, bottom - top
    field = Image.new("RGBA", (w, h))
    pixels = []
    for y in range(top, bottom):
        for x in range(left, right):
            p = (
                canvas.getpixel((x, y))
                if 0 <= x < 128 and 0 <= y < 256
                else (0, 0, 0, 0)
            )
            alpha = p[3] / 255
            rgb = tuple(p[i] * alpha + fallback[i] * (1 - alpha) for i in range(3))
            pixels.append(expose(rgb, normal))
    field.putdata(pixels)
    return field, [
        ((u - left - 0.5) / (w - 1), (v - top - 0.5) / (h - 1)) for u, v in projected
    ]


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("CustomName") != "Painting" or props.get("MoveType") != "WallObject":
        raise ValueError("Unexpected Waterbeach painting metadata")
    facing = props.get("Facing")
    expected_attachment = {"S": "attachedN", "E": "attachedW"}.get(facing)
    if expected_attachment is None or expected_attachment not in props:
        raise ValueError(f"Unexpected wall attachment for {name}: {facing}")

    art = image if source_art is None else source_art[name][1]
    restored = restore_canvas(values, art)
    mask = restored.getchannel("A").point(lambda a: 255 if a > 128 else 0)
    bbox = mask.getbbox()
    if bbox is None:
        raise ValueError("Painting source has no visible object")
    outer_loop = silhouette_loop(restored, facing)
    shift = (
        64 * (FRAME_FRONT - WALL_PLANE) * (1 if facing == "S" else -1),
        -32 * (FRAME_FRONT - WALL_PLANE),
    )
    outer_loop = clip_convex(
        outer_loop, [(x - shift[0], y - shift[1]) for x, y in outer_loop]
    )
    outer_quad = frame_quad(outer_loop, facing)
    key = source_texture_key(name)
    if key not in images:
        border_rgb = tuple(edge_material(restored, outer_quad).getpixel((0, 0))[:3])
        field = rectified_source(restored, outer_quad, underlay=border_rgb)
        normal = (0, 1, 0) if facing == "S" else (1, 0, 0)
        field.putdata([expose(p[:3], normal) for p in field.getdata()])
        images[key] = padded(field)
        images[key + "_edge"] = edge_material(restored, outer_quad)
    surface, edge = key, key + "_edge"

    outer_world = [
        source_point(outer_quad, *param_for_source(outer_quad, point), facing)
        for point in outer_loop
    ]
    back_world = []
    for x, y, z in outer_world:
        if facing == "S":
            back_world.append((x, WALL_PLANE, z))
        else:
            back_world.append((WALL_PLANE, y, z))
    m = Mesh()
    back_center = tuple(
        sum(point[k] for point in back_world) / len(back_world) for k in range(3)
    )
    for i in range(len(back_world)):
        j = (i + 1) % len(back_world)
        m.face(
            [back_center, back_world[j], back_world[i]],
            edge,
            [(0.5, 0.5), (0, 0), (1, 1)],
        )
    for i in range(len(outer_world)):
        j = (i + 1) % len(outer_world)
        points = [outer_world[j], outer_world[i], back_world[i], back_world[j]]
        a, b, c = points[:3]
        u = tuple(b[k] - a[k] for k in range(3))
        v = tuple(c[k] - a[k] for k in range(3))
        normal = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        length = math.sqrt(sum(q * q for q in normal))
        normal = tuple(q / length for q in normal)
        if (
            sum(normal[k] * q for k, q in enumerate((0.6123724357, 0.6123724357, 0.5)))
            > 0
        ):
            edge_key = key + "_edge_" + str(i)
            field, uv = edge_field(
                restored, points, normal, images[edge].getpixel((0, 0))[:3]
            )
            images[edge_key] = field
            m.face(points, edge_key, uv)
        else:
            m.face(points, edge, [(0, 0), (1, 0), (1, 1), (0, 1)])

    front_center = source_point(outer_quad, 0.5, 0.5, facing)
    for i in range(len(outer_world)):
        j = (i + 1) % len(outer_world)
        uv_i = param_for_source(outer_quad, outer_loop[i])
        uv_j = param_for_source(outer_quad, outer_loop[j])
        m.face(
            [front_center, outer_world[i], outer_world[j]],
            surface,
            [field_uv(u, v, 64, 52) for u, v in [(0.5, 0.5), uv_i, uv_j]],
        )

    description = (
        "Full original landscape and painted wood frame on a finite opaque picture panel; "
        "source-sampled edge finish and backing reach the attached wall plane"
    )
    return m, description
