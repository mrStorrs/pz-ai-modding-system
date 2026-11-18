"""Thin, source-contoured wall-mounted Drunk emoji cutouts."""

import hashlib
import json
from collections import Counter, defaultdict

from PIL import Image
from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
NAMES = {"cathaya_furniture_03_92", "cathaya_furniture_03_93"}
PREFIX = "cathaya_emoji_drunk_"
VALUES = {
    "cathaya_furniture_03_92": (1204, 1872, 62, 140, 11, 41, 128, 256),
    "cathaya_furniture_03_93": (1364, 1711, 62, 140, 56, 41, 128, 256),
}
HASHES = {
    "cathaya_furniture_03_92": "5930c1df3bd8ff896a67440d664216b10ccece59b2ce5ccf1a5331ea1dad8c20",
    "cathaya_furniture_03_93": "c5968769958c0df9bf651c0c74651e7b5c10e412829b6802408321f41b73b87d",
}
PROPS = {
    "cathaya_furniture_03_92": {
        "CustomName": "Drunk",
        "Facing": "E",
        "ForceSingleItem": "",
        "GroupName": "Emoji",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "WallOverlay": "",
        "attachedW": "",
    },
    "cathaya_furniture_03_93": {
        "CustomName": "Drunk",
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
THICKNESS = 0.001
PIXEL_HEIGHT = 78.383666


def source_canvas(values, image):
    canvas = Image.new("RGBA", (values[-2], values[-1]))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def contour(mask, threshold=2):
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
    if len(loops) != 1 or len(loops[0]) < 3:
        raise ValueError(
            f"Expected one connected source contour, found {[len(q) for q in loops]}"
        )
    return loops[0]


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
            first = active[cursor - 1]
            last = active[(cursor + 1) % len(active)]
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
            raise ValueError("Cannot triangulate the source head silhouette")
    triangles.append(tuple(active))
    expected = polygon_area(points)
    actual = sum(cross(*(points[i] for i in tri)) / 2 for tri in triangles)
    if abs(expected - actual) > 1e-6:
        raise ValueError(
            f"Silhouette triangulation area mismatch: {expected} != {actual}"
        )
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
    alpha = image.getchannel("A")
    pixels = image.load()
    boundary = []
    for y in range(1, image.height - 1):
        for x in range(1, image.width - 1):
            if alpha.getpixel((x, y)) < 128:
                continue
            if any(
                alpha.getpixel((x + dx, y + dy)) < 128
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            ):
                boundary.append(pixels[x, y][:3])
    return tuple(sorted(channel)[len(boundary) // 2] for channel in zip(*boundary))


def volume(mesh):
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
    directed = Counter()
    triangles = []
    for points, _, _ in mesh.faces:
        for a, b in zip(points, points[1:] + points[:1]):
            a = tuple(round(q, 7) for q in a)
            b = tuple(round(q, 7) for q in b)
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
    if len(triangles) != len(set(triangles)):
        raise ValueError("Duplicate triangles in wall artwork")
    if volume(mesh) <= 0:
        raise ValueError("Wall artwork has non-positive signed volume")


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
    if front_key not in images:
        images[front_key] = canvas
    skin = median_rgb(
        canvas,
        lambda p: 130 <= p[0] <= 245
        and 80 <= p[1] <= 205
        and 45 <= p[2] <= 165
        and p[0] - p[1] >= 12
        and p[1] - p[2] >= 5,
    )
    edge = boundary_rgb(canvas)
    images.setdefault(back_key, Image.new("RGBA", (8, 8), skin + (255,)))
    images.setdefault(edge_key, Image.new("RGBA", (8, 8), edge + (255,)))

    outline = contour(canvas.getchannel("A"))
    triangles = triangulate(outline)
    front = [world_point(u, v, props["Facing"], True) for u, v in outline]
    back = [world_point(u, v, props["Facing"], False) for u, v in outline]
    mesh = Mesh()
    cap_uv = [(u / 128, v / 256) for u, v in outline]
    for tri in triangles:
        ids = list(tri)
        mesh.face([front[i] for i in ids], front_key, [cap_uv[i] for i in ids])
        mesh.face([back[i] for i in ids[::-1]], back_key, [(0.5, 0.5)] * 3)
    for index, a in enumerate(outline):
        j = (index + 1) % len(outline)
        quad = [front[index], back[index], back[j], front[j]]
        mesh.face(quad, edge_key, [(0, 0), (1, 0), (1, 1), (0, 1)])

    if volume(mesh) < 0:
        mesh.faces = [
            (points[::-1], material, uv[::-1]) for points, material, uv in mesh.faces
        ]
    validate_closed(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name}: exceeded 5000 triangle budget")
    expected_wall = -0.5
    normal_axis = 0 if props["Facing"] == "E" else 1
    if any(abs(p[normal_axis] - expected_wall) > 1e-8 for p in back):
        raise ValueError("Artwork backing does not contact its actual wall plane")
    return (
        mesh,
        "Thin, closed source-contoured emoji wall cutout with exact printed face, sampled edge and flush wall backing",
    )
