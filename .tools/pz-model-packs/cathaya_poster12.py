"""Thin source-shaped sheets for Cathaya's vintage garden poster."""

import hashlib
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_poster12_"
K = 78.383666
WALL = -0.5
THICKNESS = 0.002
PAD = 1
SPRITES = {
    "cathaya_furniture_02_34": {
        "facing": "E",
        "attachment": "attachedW",
        "values": (2006, 478, 40, 102, 16, 63, 128, 256),
        "sha256": "7667a3adcbce1ec0c157a38e2a73048a7ae33db5b0440992f6292f3d0c0dfb0b",
    },
    "cathaya_furniture_02_35": {
        "facing": "S",
        "attachment": "attachedN",
        "values": (1737, 1805, 41, 103, 71, 64, 128, 256),
        "sha256": "e5bfa27db799470c21066a20d131e0e4b5de957038cd07f24830a20865ed645e",
    },
}


def _hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("Poster artwork has no two-dimensional support")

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
    result = lower[:-1] + upper[:-1]
    if len(result) < 3:
        raise ValueError("Poster silhouette collapsed")
    return result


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
        raise ValueError("Poster silhouette simplified below a polygon")
    return result


def _canvas(values, art):
    _, _, width, height, ox, oy, original_width, original_height = values
    if art.size != (width, height) or (original_width, original_height) != (128, 256):
        raise ValueError("Poster source dimensions or audited canvas changed")
    canvas = Image.new("RGBA", (original_width, original_height), (0, 0, 0, 0))
    canvas.paste(art, (ox, oy))
    return canvas


def _source_hull(art, ox, oy):
    alpha = art.getchannel("A")
    boundary = []
    for y in range(art.height):
        for x in range(art.width):
            if alpha.getpixel((x, y)) > 0:
                boundary.extend(
                    (
                        (x + ox, y + oy),
                        (x + ox + 1, y + oy),
                        (x + ox + 1, y + oy + 1),
                        (x + ox, y + oy + 1),
                    )
                )
    return _simplify_closed(_hull(boundary), 0.35)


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


def _paper_colors(art):
    pixels = list(art.getdata())
    alpha = art.getchannel("A")
    edge, paper = [], []
    for y in range(art.height):
        for x in range(art.width):
            pixel = pixels[y * art.width + x]
            if pixel[3] < 200:
                continue
            if any(
                not (0 <= nx < art.width and 0 <= ny < art.height)
                or alpha.getpixel((nx, ny)) < 200
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                edge.append(pixel[:3])
            if min(pixel[:3]) >= 205 and max(pixel[:3]) - min(pixel[:3]) <= 42:
                paper.append(pixel[:3])
    if not edge or not paper:
        raise ValueError("Could not sample poster edge and paper finish from source")
    return (
        tuple(sorted(p[channel] for p in edge)[len(edge) // 2] for channel in range(3)),
        tuple(
            sorted(p[channel] for p in paper)[len(paper) // 2] for channel in range(3)
        ),
    )


def _tile(color):
    return Image.new("RGBA", (8, 8), tuple(color) + (255,))


def _build(name, values, art, images):
    spec = SPRITES[name]
    canvas = _canvas(values, art)
    print_key = PREFIX + name + "_print"
    padded = Image.new(
        "RGBA", (canvas.width + 2 * PAD, canvas.height + 2 * PAD), (0, 0, 0, 0)
    )
    padded.paste(canvas, (PAD, PAD))
    images.setdefault(print_key, padded)

    edge_color, paper_color = _paper_colors(art)
    edge_key = PREFIX + name + "_paper_edge"
    back_key = PREFIX + name + "_paper_back"
    images.setdefault(edge_key, _tile(edge_color))
    images.setdefault(back_key, _tile(paper_color))

    polygon = _source_hull(art, values[4], values[5])
    axis = 0 if spec["facing"] == "E" else 1
    front_plane = WALL + THICKNESS
    front = [_world(point, spec["facing"], front_plane) for point in polygon]
    back = [
        (WALL, y, z) if spec["facing"] == "E" else (x, WALL, z) for x, y, z in front
    ]
    uv = [_pixel_uv(point, padded.size) for point in polygon]

    center = tuple(sum(point[i] for point in front) / len(front) for i in range(3))
    mesh = Mesh()
    for i in range(1, len(front) - 1):
        tri = [front[0], front[i], front[i + 1]]
        tri_uv = [uv[0], uv[i], uv[i + 1]]
        if _normal(*tri)[axis] < 0:
            tri.reverse()
            tri_uv.reverse()
        mesh.face(tri, print_key, tri_uv)

    rear = list(reversed(back))
    for i in range(1, len(rear) - 1):
        mesh.face([rear[0], rear[i], rear[i + 1]], back_key)

    for i in range(len(front)):
        j = (i + 1) % len(front)
        points = [front[i], front[j], back[j], back[i]]
        normal = _normal(points[0], points[1], points[2])
        midpoint = tuple(sum(point[k] for point in points) / 4.0 for k in range(3))
        outward = tuple(0.0 if k == axis else midpoint[k] - center[k] for k in range(3))
        if sum(normal[k] * outward[k] for k in range(3)) < 0:
            points.reverse()
        mesh.face(points, edge_key)

    if mesh.triangles() > 5000:
        raise ValueError(f"Poster exceeded triangle budget: {mesh.triangles()}")
    if any(abs(point[axis] - WALL) > 1e-8 for point in back):
        raise ValueError("Poster back does not contact its renderer wall plane")
    description = (
        f"Flat source-shaped garden-ad sheet; no added frame or curvature. "
        f"{len(polygon)} simplified source-hull corners, {mesh.triangles()} triangles, "
        f"{THICKNESS:.3f} m paper depth, exact source print, sampled paper back and edges; "
        f"rear on {spec['facing']} wall plane {WALL}."
    )
    return mesh, description


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPRITES:
        return None
    spec = SPRITES[name]
    expected = {
        "CustomName": "Poster12",
        "Facing": spec["facing"],
        "ForceSingleItem": "",
        "GroupName": "Cathaya",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "WallOverlay": "",
        spec["attachment"]: "",
    }
    if {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    } != expected or tuple(values) != spec["values"]:
        raise ValueError(
            f"Audited poster metadata or source packing changed for {name}"
        )
    if hashlib.sha256(image.tobytes()).hexdigest() != spec["sha256"]:
        raise ValueError(f"Poster source image changed: {name}")
    return _build(name, values, image, images)
