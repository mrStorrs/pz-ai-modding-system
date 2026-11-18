"""Source-shaped, paper-thin wall print for the two Poster3 facings."""

import math

from PIL import Image

from model_geometry import Mesh


PREFIX = "cathaya_poster3"
DEPTH = 0.003
K = 78.383666


def _hull(points):
    points = sorted(set(points))
    if len(points) < 3:
        raise ValueError("poster source has no area")

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower = []
    for p in points:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    upper = []
    for p in reversed(points):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def _outline(image):
    edges = set()
    for v in range(image.height):
        for u in range(image.width):
            if image.getpixel((u, v))[3] < 64:
                continue
            for a, b in (
                ((u, v), (u + 1, v)),
                ((u + 1, v), (u + 1, v + 1)),
                ((u + 1, v + 1), (u, v + 1)),
                ((u, v + 1), (u, v)),
            ):
                if (b, a) in edges:
                    edges.remove((b, a))
                else:
                    edges.add((a, b))
    outgoing = {}
    for a, b in edges:
        outgoing.setdefault(a, []).append(b)
    if not edges or any(len(destinations) != 1 for destinations in outgoing.values()):
        raise ValueError("source poster boundary branches or is fragmented")
    start = min(outgoing)
    points = [start]
    current = start
    while True:
        current = outgoing[current][0]
        if current == start:
            break
        if current in points:
            raise ValueError("source poster boundary self-intersects")
        points.append(current)
    if len(points) != len(edges):
        raise ValueError("poster has multiple boundary loops")
    changed = True
    while changed and len(points) > 3:
        changed = False
        compact = []
        for i, point in enumerate(points):
            before, after = points[i - 1], points[(i + 1) % len(points)]
            if (point[0] - before[0]) * (after[1] - point[1]) == (
                point[1] - before[1]
            ) * (after[0] - point[0]):
                changed = True
            else:
                compact.append(point)
        points = compact
    return points


def _triangulate(poly):
    area = sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1]
        - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    )
    ids = list(range(len(poly)))
    if area < 0:
        ids.reverse()
    triangles = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])

    def inside(p, a, b, c):
        return min(cross(a, b, p), cross(b, c, p), cross(c, a, p)) >= -1e-8

    while len(ids) > 3:
        for index, current in enumerate(ids):
            prev, nxt = ids[index - 1], ids[(index + 1) % len(ids)]
            a, b, c = poly[prev], poly[current], poly[nxt]
            if cross(a, b, c) <= 1e-8:
                continue
            if any(
                inside(poly[other], a, b, c)
                for other in ids
                if other not in (prev, current, nxt)
            ):
                continue
            triangles.append((prev, current, nxt))
            ids.pop(index)
            break
        else:
            raise ValueError("could not triangulate source outline")
    triangles.append(tuple(ids))
    if area < 0:
        triangles = [tuple(reversed(t)) for t in triangles]
    return triangles


def _rgb_image(rgb):
    return Image.new("RGBA", (4, 4), tuple(rgb) + (255,))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Cathaya Valley 2.0 B42 version" or name not in {
        "cathaya_furniture_02_16",
        "cathaya_furniture_02_17",
    }:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("exact source atlas art is required")
    x_atlas, y_atlas, width, height, ox, oy, canvas_w, canvas_h = values
    if (canvas_w, canvas_h) != (128, 256) or image.size != (width, height):
        raise ValueError(
            f"unexpected source packing for {name}: {values}, {image.size}"
        )
    facing = props.get("Facing")
    if facing not in {"E", "S"}:
        raise ValueError(f"unexpected poster facing: {facing}")

    texture = PREFIX + "_front_" + name
    back = PREFIX + "_back_" + name
    side = PREFIX + "_edge_" + name
    images.setdefault(texture, image.copy())
    border = [image.getpixel((u, v))[:3] for u in range(width) for v in (0, height - 1)]
    border += [
        image.getpixel((u, v))[:3] for v in range(height) for u in (0, width - 1)
    ]
    paper = tuple(sorted(c[i] for c in border)[len(border) // 2] for i in range(3))
    images.setdefault(back, _rgb_image(paper))
    images.setdefault(side, _rgb_image(tuple(max(0, c - 24) for c in paper)))

    outline = _outline(image)
    triangles = _triangulate(outline)

    def world(point, rear=False):
        u, v = point
        U, V = ox + u, oy + v
        if facing == "S":
            y = -0.5 if rear else -0.5 + DEPTH
            x = U / 64.0 - 1.0 + y
        else:
            x = -0.5 if rear else -0.5 + DEPTH
            y = x + 1.0 - U / 64.0
        z = (224.0 + 32.0 * (x + y) - V) / K
        return (x, y, z)

    front = [world(p) for p in outline]
    rear = [world(p, True) for p in outline]
    center_src = (
        sum(p[0] for p in outline) / len(outline),
        sum(p[1] for p in outline) / len(outline),
    )
    center = world(center_src)
    center_back = world(center_src, True)
    uv = [(p[0] / width, p[1] / height) for p in outline]
    center_uv = (center_src[0] / width, center_src[1] / height)

    # Source hull is CCW in image coordinates (y-down); check world winding
    # against the expected visible normal, then reverse the full polygon as needed.
    def normal(poly):
        a, b, c = poly[:3]
        ab = [b[i] - a[i] for i in range(3)]
        ac = [c[i] - a[i] for i in range(3)]
        return (
            ab[1] * ac[2] - ab[2] * ac[1],
            ab[2] * ac[0] - ab[0] * ac[2],
            ab[0] * ac[1] - ab[1] * ac[0],
        )

    expected = (0, 1, 0) if facing == "S" else (1, 0, 0)
    n = normal(front)
    if sum(n[i] * expected[i] for i in range(3)) < 0:
        outline.reverse()
        front.reverse()
        rear.reverse()
        uv.reverse()
        triangles = [tuple(len(outline) - 1 - i for i in t) for t in triangles]

    mesh = Mesh()
    front_edges = set()
    for tri in triangles:
        mesh.face([front[i] for i in tri], texture, [uv[i] for i in tri])
        front_edges.update((tri[k], tri[(k + 1) % 3]) for k in range(3))
        mesh.face(
            [rear[i] for i in reversed(tri)], back, [uv[i] for i in reversed(tri)]
        )
    for i in range(len(front)):
        j = (i + 1) % len(front)
        quad = [front[i], rear[i], rear[j], front[j]]
        side_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if (j, i) in front_edges:
            quad.reverse()
            side_uv.reverse()
        mesh.face(quad, side, side_uv)
    return mesh, (
        f"Cathaya source-shaped flat paper print, {facing} facing, "
        f"{len(outline)} outline vertices, backing at wall -0.5, "
        f"{DEPTH:.3f} m thickness; original print with source-sampled plain reverse"
    )
