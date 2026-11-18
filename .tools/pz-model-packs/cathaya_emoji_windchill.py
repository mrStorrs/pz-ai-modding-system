"""Finite source-shaped wall sheet for Cathaya's windblown red-and-white flag art."""

from collections import defaultdict
import hashlib
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_emoji_windchill_"
K = 78.383666
WALL = -0.5
THICKNESS = 0.002
PAD = 1
SPRITES = {
    "cathaya_furniture_03_104": {
        "facing": "E",
        "attachment": "attachedW",
        "values": (1726, 980, 63, 151, 9, 41, 128, 256),
        "sha256": "03e9dc4ac93354cc82a44967769aa554bb9323406e7857d6c084e8c5f80553e5",
    },
    "cathaya_furniture_03_105": {
        "facing": "S",
        "attachment": "attachedN",
        "values": (1791, 933, 63, 151, 55, 41, 128, 256),
        "sha256": "cbb67d49b31dafe993c41da7baf01a8b88d57edb0b65abff1d4dd91c3fc01783",
    },
}


def _distance(point, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    t = (
        0.0
        if length2 == 0
        else max(
            0.0, min(1.0, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dy) / length2)
        )
    )
    return math.hypot(point[0] - (a[0] + t * dx), point[1] - (a[1] + t * dy))


def _simplify_open(points, tolerance):
    if len(points) <= 2:
        return points
    index = max(
        range(1, len(points) - 1),
        key=lambda i: _distance(points[i], points[0], points[-1]),
    )
    if _distance(points[index], points[0], points[-1]) <= tolerance:
        return [points[0], points[-1]]
    return _simplify_open(points[: index + 1], tolerance)[:-1] + _simplify_open(
        points[index:], tolerance
    )


def _simplify_closed(points, tolerance):
    n = len(points)
    i, j = max(
        ((i, j) for i in range(n) for j in range(i + 1, n)),
        key=lambda ij: math.dist(points[ij[0]], points[ij[1]]),
    )
    first = _simplify_open(points[i : j + 1], tolerance)
    second = _simplify_open(points[j:] + points[: i + 1], tolerance)
    result = first[:-1] + second[:-1]
    if len(result) < 3:
        raise ValueError("Flag silhouette simplified below a polygon")
    return result


def _main_alpha_contour(art, threshold=1):
    width, height = art.size
    alpha = art.getchannel("A")
    seen = set()
    components = []
    for y in range(height):
        for x in range(width):
            if alpha.getpixel((x, y)) < threshold or (x, y) in seen:
                continue
            todo, component = [(x, y)], []
            seen.add((x, y))
            while todo:
                px, py = todo.pop()
                component.append((px, py))
                for neighbor in (
                    (px + 1, py),
                    (px - 1, py),
                    (px, py + 1),
                    (px, py - 1),
                ):
                    nx, ny = neighbor
                    if (
                        0 <= nx < width
                        and 0 <= ny < height
                        and neighbor not in seen
                        and alpha.getpixel(neighbor) >= threshold
                    ):
                        seen.add(neighbor)
                        todo.append(neighbor)
            components.append(component)
    if not components:
        raise ValueError("Flag has no source-visible silhouette")
    component = max(components, key=len)
    foreground = set(component)
    outgoing = defaultdict(list)
    for x, y in component:
        if (x, y - 1) not in foreground:
            outgoing[(x, y)].append((x + 1, y))
        if (x + 1, y) not in foreground:
            outgoing[(x + 1, y)].append((x + 1, y + 1))
        if (x, y + 1) not in foreground:
            outgoing[(x + 1, y + 1)].append((x, y + 1))
        if (x - 1, y) not in foreground:
            outgoing[(x, y + 1)].append((x, y))
    if any(len(ends) != 1 for ends in outgoing.values()):
        raise ValueError(
            "Alpha outline has a diagonal junction that needs explicit contour handling"
        )
    start = min(outgoing, key=lambda point: (point[1], point[0]))
    points, current = [], start
    while True:
        points.append(current)
        current = outgoing.pop(current)[0]
        if current == start:
            break
        if len(points) > len(component) * 4:
            raise ValueError("Flag silhouette boundary did not close")
    if outgoing:
        raise ValueError("Flag alpha contains an unmodeled hole or detached boundary")
    simplified = _simplify_closed(points, 0.35)
    return simplified, len(component), len(components) - 1, len(points)


def _triangulate(poly):
    if len(poly) < 3:
        raise ValueError("Cannot triangulate a degenerate contour")
    area2 = sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1]
        - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    )
    orientation = 1 if area2 > 0 else -1
    indices = list(range(len(poly)))
    result = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        values = (
            cross(a, b, p) * orientation,
            cross(b, c, p) * orientation,
            cross(c, a, p) * orientation,
        )
        return min(values) >= -1e-9

    guard = len(indices) * len(indices)
    while len(indices) > 3 and guard:
        guard -= 1
        cut = False
        for i, current in enumerate(indices):
            previous = indices[i - 1]
            following = indices[(i + 1) % len(indices)]
            if (
                cross(poly[previous], poly[current], poly[following]) * orientation
                <= 1e-9
            ):
                continue
            if any(
                inside(poly[test], poly[previous], poly[current], poly[following])
                for test in indices
                if test not in (previous, current, following)
            ):
                continue
            result.append((previous, current, following))
            del indices[i]
            cut = True
            break
        if not cut:
            raise ValueError("Could not ear-clip source flag contour")
    if len(indices) == 3:
        result.append(tuple(indices))
    return result


def _canvas(values, art):
    _, _, width, height, ox, oy, original_width, original_height = values
    if art.size != (width, height) or (original_width, original_height) != (128, 256):
        raise ValueError("Flag source dimensions or audited canvas changed")
    canvas = Image.new("RGBA", (original_width, original_height), (0, 0, 0, 0))
    canvas.paste(art, (ox, oy))
    return canvas


def _world(point, facing, axis_position):
    u, v = point
    if facing == "E":
        x = axis_position
        y = x - (u - 64.0) / 64.0
    else:
        y = axis_position
        x = y + (u - 64.0) / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / K
    return x, y, z


def _normal(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _pixel_uv(point, texture_size):
    x, y = point
    width, height = texture_size
    return ((x + PAD - 0.5) / (width - 1), (y + PAD - 0.5) / (height - 1))


def _source_colors(art):
    alpha = art.getchannel("A")
    data = list(art.getdata())
    rim, body = [], []
    for y in range(art.height):
        for x in range(art.width):
            pixel = data[y * art.width + x]
            if pixel[3] < 180:
                continue
            if any(
                not (0 <= nx < art.width and 0 <= ny < art.height)
                or alpha.getpixel((nx, ny)) < 180
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                rim.append(pixel[:3])
            body.append(pixel[:3])
    if not rim or not body:
        raise ValueError("Could not sample source flag finish")
    median = lambda values: tuple(
        sorted(pixel[channel] for pixel in values)[len(values) // 2]
        for channel in range(3)
    )
    return median(rim), median(body)


def _tile(color):
    return Image.new("RGBA", (8, 8), tuple(color) + (255,))


def _build(name, values, art, images):
    spec = SPRITES[name]
    canvas = _canvas(values, art)
    texture_key = PREFIX + name + "_front"
    padded = Image.new(
        "RGBA", (canvas.width + 2 * PAD, canvas.height + 2 * PAD), (0, 0, 0, 0)
    )
    padded.paste(canvas, (PAD, PAD))
    images.setdefault(texture_key, padded)
    edge_color, back_color = _source_colors(art)
    edge_key, rear_key = PREFIX + name + "_edge", PREFIX + name + "_rear"
    images.setdefault(edge_key, _tile(edge_color))
    dark_pixels = [p[:3] for p in art.getdata() if p[3] >= 128 and max(p[:3]) < 60]
    pole_rgb = tuple(
        sorted(p[c] for p in dark_pixels)[len(dark_pixels) // 2] for c in range(3)
    )
    pole_key = PREFIX + name + "_pole_edge"
    images.setdefault(pole_key, _tile(pole_rgb))
    rear_paint = padded.copy()
    rear_paint.putdata(
        [
            (
                pole_rgb + (255,)
                if pixel[3] and max(pixel[:3]) < 60
                else back_color + (255,)
            )
            for pixel in padded.getdata()
        ]
    )
    images.setdefault(rear_key, rear_paint)

    local_contour, component_size, isolated_components, raw_edges = _main_alpha_contour(
        art
    )
    polygon = [(x + values[4], y + values[5]) for x, y in local_contour]
    axis = 0 if spec["facing"] == "E" else 1
    front_plane = WALL + THICKNESS
    front = [_world(point, spec["facing"], front_plane) for point in polygon]
    back = [
        (WALL, y, z) if spec["facing"] == "E" else (x, WALL, z) for x, y, z in front
    ]
    uv = [_pixel_uv(point, padded.size) for point in polygon]

    mesh = Mesh()
    for tri_indices in _triangulate(polygon):
        tri = [front[i] for i in tri_indices]
        tri_uv = [uv[i] for i in tri_indices]
        if _normal(*tri)[axis] < 0:
            tri.reverse()
            tri_uv.reverse()
        mesh.face(tri, texture_key, tri_uv)
        rear_tri = [back[i] for i in reversed(tri_indices)]
        mesh.face(rear_tri, rear_key, [uv[i] for i in reversed(tri_indices)])

    for i in range(len(front)):
        j = (i + 1) % len(front)
        points = [front[i], front[j], back[j], back[i]]
        edge = tuple(front[j][k] - front[i][k] for k in range(3))
        front_normal = tuple(1.0 if k == axis else 0.0 for k in range(3))
        outward = (
            edge[1] * front_normal[2] - edge[2] * front_normal[1],
            edge[2] * front_normal[0] - edge[0] * front_normal[2],
            edge[0] * front_normal[1] - edge[1] * front_normal[0],
        )
        face_normal = _normal(points[0], points[1], points[2])
        if sum(face_normal[k] * outward[k] for k in range(3)) < 0:
            points.reverse()
        midpoint = tuple((polygon[i][a] + polygon[j][a]) / 2 for a in range(2))
        px = min(canvas.width - 1, max(0, int(midpoint[0])))
        py = min(canvas.height - 1, max(0, int(midpoint[1])))
        sample = canvas.getpixel((px, py))
        mesh.face(points, pole_key if sample[3] and max(sample[:3]) < 60 else edge_key)

    if mesh.triangles() > 5000:
        raise ValueError(f"Flag sheet exceeded triangle budget: {mesh.triangles()}")
    if any(abs(point[axis] - WALL) > 1e-8 for point in back):
        raise ValueError("Flag backing does not contact its renderer wall plane")
    description = (
        f"Finite source-silhouette windblown striped flag wall sheet; {len(polygon)} outline corners "
        f"from {raw_edges} source boundary edges after 0.35 px simplification; {component_size} connected alpha pixels "
        f"and {isolated_components} isolated alpha specks excluded as non-structural; {mesh.triangles()} triangles, "
        f"{THICKNESS:.3f} m depth, exact front print, source-sampled rear/rim; wall {spec['facing']} plane {WALL}."
    )
    return mesh, description


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPRITES:
        return None
    props = {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    }
    spec = SPRITES[name]
    expected = {
        "CustomName": "Windchill",
        "Facing": spec["facing"],
        "ForceSingleItem": "",
        "GroupName": "Emoji",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "WallOverlay": "",
        spec["attachment"]: "",
    }
    if props != expected or tuple(values) != spec["values"]:
        raise ValueError(f"Audited flag metadata or source packing changed for {name}")
    if hashlib.sha256(image.tobytes()).hexdigest() != spec["sha256"]:
        raise ValueError(f"Flag source image changed: {name}")
    return _build(name, values, image, images)
