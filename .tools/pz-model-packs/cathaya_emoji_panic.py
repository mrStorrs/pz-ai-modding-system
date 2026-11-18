"""Source-contoured Panic emoji wall cutouts."""

import hashlib
import json
import math
from collections import Counter, defaultdict

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_84", "cathaya_furniture_03_85"}
PREFIX = "cathaya_emoji_panic_"
VALUES = {
    "cathaya_furniture_03_84": (1301, 1503, 63, 141, 11, 43, 128, 256),
    "cathaya_furniture_03_85": (939, 1867, 63, 141, 54, 43, 128, 256),
}
HASHES = {
    "cathaya_furniture_03_84": "52168ccc4ef1411bec7a2c3f3e285d0614b2ce2b5f01a5b61f86ab6d52888cdf",
    "cathaya_furniture_03_85": "f3a9476b234f1f78a1681ec1fedba5ca09ed78a7168bd1c0094d7b26d3b3ccad",
}
PROPS = {
    "cathaya_furniture_03_84": {
        "CustomName": "Panic",
        "Facing": "E",
        "ForceSingleItem": "",
        "GroupName": "Emoji",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "WallOverlay": "",
        "attachedW": "",
    },
    "cathaya_furniture_03_85": {
        "CustomName": "Panic",
        "Facing": "S",
        "ForceSingleItem": "",
        "GroupName": "Emoji",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "WallOverlay": "",
        "attachedN": "",
    },
}
THICKNESS = 0.0001
PIXEL_HEIGHT = 78.383666
CONTOUR_ALPHA = 2
MAX_CONTOUR_ERROR = 0.49


def source_canvas(values, image):
    canvas = Image.new("RGBA", (values[-2], values[-1]))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def contour(mask, threshold=CONTOUR_ALPHA):
    pixels = {
        (x, y)
        for y in range(mask.height)
        for x in range(mask.width)
        if mask.getpixel((x, y)) >= threshold
    }
    edges = defaultdict(list)
    for x, y in pixels:
        for neighbor, start, end in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbor not in pixels:
                edges[start].append(end)
    loops = []
    while edges:
        start = min(edges)
        points = [start]
        current = start
        while True:
            if not edges[current]:
                raise ValueError("Open alpha silhouette boundary")
            following = edges[current].pop()
            if not edges[current]:
                del edges[current]
            if following == start:
                break
            points.append(following)
            current = following
        turns = []
        for index, point in enumerate(points):
            before = points[index - 1]
            after = points[(index + 1) % len(points)]
            cross = (point[0] - before[0]) * (after[1] - point[1]) - (
                point[1] - before[1]
            ) * (after[0] - point[0])
            if cross:
                turns.append(point)
        loops.append(turns)
    areas = [polygon_area(loop) for loop in loops]
    outer = [loop for loop, area in zip(loops, areas) if area > 0]
    if len(outer) != 1 or any(len(loop) < 3 for loop in loops):
        raise ValueError(
            f"Expected one connected outer alpha contour, found areas {areas}"
        )
    if len(outer[0]) < 3:
        raise ValueError("Malformed alpha boundary loop")
    return outer[0]


def point_segment_distance(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length2 = dx * dx + dy * dy
    if length2 == 0:
        return math.dist(point, start)
    t = max(
        0.0,
        min(1.0, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length2),
    )
    return math.hypot(point[0] - start[0] - t * dx, point[1] - start[1] - t * dy)


def simplify_open(points, tolerance):
    if len(points) <= 2:
        return points
    start, end = points[0], points[-1]
    distances = [point_segment_distance(point, start, end) for point in points[1:-1]]
    if not distances or max(distances) <= tolerance:
        return [start, end]
    split = distances.index(max(distances)) + 1
    return simplify_open(points[: split + 1], tolerance)[:-1] + simplify_open(
        points[split:], tolerance
    )


def simplify_closed(points, tolerance=MAX_CONTOUR_ERROR):
    anchors = sorted(
        {
            min(range(len(points)), key=lambda i: points[i][0]),
            max(range(len(points)), key=lambda i: points[i][0]),
            min(range(len(points)), key=lambda i: points[i][1]),
            max(range(len(points)), key=lambda i: points[i][1]),
        }
    )
    result = []
    for index, first in enumerate(anchors):
        last = anchors[(index + 1) % len(anchors)]
        arc = [
            points[i % len(points)]
            for i in range(first, last + (len(points) if last <= first else 0) + 1)
        ]
        result.extend(simplify_open(arc, tolerance)[:-1])
    if len(set(result)) < 3:
        raise ValueError("Contour simplification collapsed the source silhouette")
    return result


def max_contour_error(source, simplified):
    forward = max(
        min(
            point_segment_distance(point, a, b)
            for a, b in zip(simplified, simplified[1:] + simplified[:1])
        )
        for point in source
    )
    reverse = 0.0
    for start, end in zip(simplified, simplified[1:] + simplified[:1]):
        steps = max(1, math.ceil(math.dist(start, end) / 0.05))
        for step in range(steps + 1):
            point = tuple(
                start[axis] + (end[axis] - start[axis]) * step / steps
                for axis in range(2)
            )
            reverse = max(
                reverse,
                min(
                    point_segment_distance(point, a, b)
                    for a, b in zip(source, source[1:] + source[:1])
                ),
            )
    return max(forward, reverse)


def polygon_area(points):
    return (
        sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        / 2
    )


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def point_in_triangle(point, a, b, c):
    return all(cross(q, r, point) >= -1e-9 for q, r in ((a, b), (b, c), (c, a)))


def triangulate(points):
    if polygon_area(points) <= 0:
        raise ValueError("Source contour must be clockwise in image coordinates")
    active = list(range(len(points)))
    triangles = []
    while len(active) > 3:
        for cursor, middle in enumerate(active):
            first, last = active[cursor - 1], active[(cursor + 1) % len(active)]
            a, b, c = points[first], points[middle], points[last]
            if cross(a, b, c) <= 1e-9:
                continue
            if any(
                point_in_triangle(points[candidate], a, b, c)
                for candidate in active
                if candidate not in (first, middle, last)
            ):
                continue
            triangles.append((first, middle, last))
            del active[cursor]
            break
        else:
            raise ValueError("Cannot triangulate the simplified source silhouette")
    triangles.append(tuple(active))
    if (
        abs(
            polygon_area(points)
            - sum(cross(*(points[i] for i in tri)) / 2 for tri in triangles)
        )
        > 1e-6
    ):
        raise ValueError("Silhouette triangulation area mismatch")
    return triangles


def world_point(u, v, facing, front=True):
    offset = -0.5 + THICKNESS if front else -0.5
    if facing == "E":
        x = offset
        y = x + 1 - u / 64
        z = (224 + 32 * (x + y) - v) / PIXEL_HEIGHT
    else:
        y = offset
        x = y - 1 + u / 64
        z = (224 + 32 * (x + y) - v) / PIXEL_HEIGHT
    return (x, y, z)


def median_rgb(image, predicate):
    pixels = [p[:3] for p in image.getdata() if p[3] > 200 and predicate(p)]
    if not pixels:
        pixels = [p[:3] for p in image.getdata() if p[3] > 200]
    return tuple(sorted(channel)[len(pixels) // 2] for channel in zip(*pixels))


def boundary_rgb(image):
    alpha, pixels = image.getchannel("A"), image.load()
    boundary = []
    for y in range(1, image.height - 1):
        for x in range(1, image.width - 1):
            if alpha.getpixel((x, y)) >= 128 and any(
                alpha.getpixel((x + dx, y + dy)) < 128
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            ):
                boundary.append(pixels[x, y][:3])
    return tuple(sorted(channel)[len(boundary) // 2] for channel in zip(*boundary))


def signed_volume(mesh):
    total = 0.0
    for points, _, _ in mesh.faces:
        for index in range(1, len(points) - 1):
            a, b, c = points[0], points[index], points[index + 1]
            total += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return total


def validate_closed(mesh):
    directed, triangles = Counter(), []
    for points, _, _ in mesh.faces:
        for a, b in zip(points, points[1:] + points[:1]):
            a, b = tuple(round(q, 7) for q in a), tuple(round(q, 7) for q in b)
            directed[a, b] += 1
        for index in range(1, len(points) - 1):
            triangles.append(
                tuple(
                    sorted(
                        tuple(round(q, 7) for q in p)
                        for p in (points[0], points[index], points[index + 1])
                    )
                )
            )
    undirected = Counter(tuple(sorted(edge)) for edge in directed)
    if any(
        count != 2 or directed[a, b] != directed[b, a]
        for (a, b), count in undirected.items()
    ):
        raise ValueError("Open edge or inconsistent directed face pair")
    if len(triangles) != len(set(triangles)) or signed_volume(mesh) <= 0:
        raise ValueError("Duplicate triangles or non-positive signed volume")


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    props = {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    }
    if (
        tuple(values) != VALUES[name]
        or props != PROPS[name]
        or source_hash(values, image) != HASHES[name]
    ):
        raise ValueError(f"{name}: source metadata or artwork changed")
    if props.get("MoveType") != "WallObject" or ("attachedW" in props) == (
        "attachedN" in props
    ):
        raise ValueError(f"{name}: unsupported attachment plane")

    canvas = source_canvas(values, image)
    prefix = PREFIX + name + "_"
    front_key, back_key, edge_key = prefix + "art", PREFIX + "back", PREFIX + "edge"
    images.setdefault(front_key, canvas)
    skin = median_rgb(
        canvas,
        lambda p: 130 <= p[0] <= 245
        and 80 <= p[1] <= 205
        and 45 <= p[2] <= 165
        and p[0] - p[1] >= 12
        and p[1] - p[2] >= 5,
    )
    images.setdefault(back_key, Image.new("RGBA", (8, 8), skin + (255,)))
    images.setdefault(
        edge_key, Image.new("RGBA", (8, 8), boundary_rgb(canvas) + (255,))
    )

    raw_outline = contour(canvas.getchannel("A"))
    outline = simplify_closed(raw_outline)
    error = max_contour_error(raw_outline, outline)
    if error > MAX_CONTOUR_ERROR + 1e-9:
        raise ValueError(
            f"Contour simplification error {error:.4f}px exceeds subpixel tolerance"
        )
    triangles = triangulate(outline)
    front = [world_point(u, v, props["Facing"], True) for u, v in outline]
    back = [world_point(u, v, props["Facing"], False) for u, v in outline]
    mesh = Mesh()
    uv = [(u / 128, v / 256) for u, v in outline]
    for tri in triangles:
        ids = list(tri)
        mesh.face([front[i] for i in ids], front_key, [uv[i] for i in ids])
        mesh.face([back[i] for i in ids[::-1]], back_key, [(0.5, 0.5)] * 3)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face(
            [front[i], back[i], back[j], front[j]],
            edge_key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    if signed_volume(mesh) < 0:
        mesh.faces = [
            (points[::-1], material, face_uv[::-1])
            for points, material, face_uv in mesh.faces
        ]
    validate_closed(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name}: exceeded 5000 triangle budget")
    axis = 0 if props["Facing"] == "E" else 1
    if any(abs(p[axis] + 0.5) > 1e-8 for p in back):
        raise ValueError("Artwork backing misses its attachment wall plane")
    return (
        mesh,
        f"Thin closed Panic emoji cutout; exact source print; alpha-{CONTOUR_ALPHA} contour simplified to {len(outline)} corners within {error:.3f}px; flush wall backing",
    )
