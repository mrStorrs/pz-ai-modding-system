"""Four-corner planar paper print for the two Poster11 facings."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "cathaya_poster11"
PAPER_GAP = 0.003
K = 78.383666
NAMES = {"cathaya_furniture_02_32", "cathaya_furniture_02_33"}


def _hull(points):
    points = sorted(set(points))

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


def _corners(image):
    points = []
    for v in range(image.height):
        for u in range(image.width):
            if image.getpixel((u, v))[3] >= 64:
                points.extend(((u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)))
    hull = _hull(points)
    best = None
    for a in range(len(hull) - 3):
        for b in range(a + 1, len(hull) - 2):
            for c in range(b + 1, len(hull) - 1):
                for d in range(c + 1, len(hull)):
                    quad = (hull[a], hull[b], hull[c], hull[d])
                    area = abs(
                        sum(
                            quad[i][0] * quad[(i + 1) % 4][1]
                            - quad[(i + 1) % 4][0] * quad[i][1]
                            for i in range(4)
                        )
                    )
                    if best is None or area > best[0]:
                        best = (area, quad)
    if best is None:
        raise ValueError("poster alpha does not define four physical corners")
    return list(best[1])


def _solid(rgb):
    return Image.new("RGBA", (4, 4), tuple(rgb) + (255,))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Cathaya Valley 2.0 B42 version" or name not in NAMES:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("exact source atlas art is required")
    _, _, width, height, ox, oy, canvas_w, canvas_h = values
    if (canvas_w, canvas_h) != (128, 256) or image.size != (width, height):
        raise ValueError(
            f"unexpected source packing for {name}: {values}, {image.size}"
        )
    facing = props.get("Facing")
    if facing not in {"E", "S"}:
        raise ValueError(f"unexpected Poster11 facing: {facing}")

    front_key, back_key, edge_key = (
        PREFIX + suffix + name for suffix in ("_front_", "_back_", "_edge_")
    )
    images.setdefault(front_key, image.copy())
    edge_colors = [
        image.getpixel((u, v))[:3]
        for v in range(height)
        for u in range(width)
        if image.getpixel((u, v))[3] >= 64
        and (u < 2 or v < 2 or u >= width - 2 or v >= height - 2)
    ]
    paper = tuple(
        sorted(color[i] for color in edge_colors)[len(edge_colors) // 2]
        for i in range(3)
    )
    images.setdefault(back_key, _solid(paper))
    images.setdefault(
        edge_key, _solid(tuple(max(0, channel - 28) for channel in paper))
    )

    corners = _corners(image)

    def world(p, rear=False):
        U, V = ox + p[0], oy + p[1]
        if facing == "S":
            y = -0.5 if rear else -0.5 + PAPER_GAP
            x = U / 64.0 - 1.0 + y
        else:
            x = -0.5 if rear else -0.5 + PAPER_GAP
            y = x + 1.0 - U / 64.0
        z = (224.0 + 32.0 * (x + y) - V) / K
        return (x, y, z)

    front, rear = [world(p) for p in corners], [world(p, True) for p in corners]
    uv = [(p[0] / width, p[1] / height) for p in corners]
    expected = (1, 0, 0) if facing == "E" else (0, 1, 0)

    def dot(a, b):
        return sum(x * y for x, y in zip(a, b))

    def polygon_normal(points):
        a, b, c = points[:3]
        ab = [b[i] - a[i] for i in range(3)]
        ac = [c[i] - a[i] for i in range(3)]
        return (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )

    if dot(polygon_normal(front), expected) < 0:
        corners.reverse()
        front.reverse()
        rear.reverse()
        uv.reverse()

    mesh = Mesh()
    front_tris = ((0, 1, 2), (0, 2, 3))
    for tri in front_tris:
        mesh.face([front[i] for i in tri], front_key, [uv[i] for i in tri])
        mesh.face(
            [rear[i] for i in reversed(tri)], back_key, [uv[i] for i in reversed(tri)]
        )
    front_edges = set(
        (tri[k], tri[(k + 1) % 3]) for tri in front_tris for k in range(3)
    )
    for i in range(4):
        j = (i + 1) % 4
        quad, side_uv = [front[i], rear[i], rear[j], front[j]], [
            (0, 0),
            (1, 0),
            (1, 1),
            (0, 1),
        ]
        if (j, i) in front_edges:
            quad.reverse()
            side_uv.reverse()
        mesh.face(quad, edge_key, side_uv)
    return mesh, (
        f"Cathaya four-corner flat paper print, {facing} facing, "
        f"backing at wall -0.5, {PAPER_GAP:.3f} m thickness; "
        "original print with source-sampled plain reverse"
    )
