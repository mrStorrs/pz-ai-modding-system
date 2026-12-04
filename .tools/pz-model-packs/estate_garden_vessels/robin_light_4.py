"""Source-fitted geometry for the four Org-Dec Light02 wall-light strings."""

import hashlib
import math
from statistics import median

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
PREFIX = "estate_robin_light_4_"
K = 78.383666
NAMES = {f"robin_light_{i}" for i in range(4, 8)}
SOURCE = {
    "robin_light_4": {
        "values": [696, 838, 63, 57, 60, 16, 128, 256],
        "hash": "43d9b79951c122652557245159c70fbc10f70b33bbd545244fc079b80413ccfc",
        "facing": "S",
        "endpoints": ((0, 0), (62, 48)),
        "sockets": (
            (8.11, 8.89),
            (11.56, 15.11),
            (15, 19),
            (20.71, 21.57),
            (25.89, 27.11),
            (31, 29),
            (36.71, 33.57),
            (40.33, 37.67),
            (47.33, 41.11),
            (52.91, 45.64),
            (61.6, 48.2),
        ),
        "bulbs": (
            (7.8, 16.6),
            (9.89, 6.11),
            (14, 22.29),
            (24.4, 30.2),
            (24.5, 21.33),
            (34.5, 27.5),
            (40, 40.29),
            (40.2, 32.4),
            (49.8, 39.4),
            (53, 49),
        ),
    },
    "robin_light_5": {
        "values": [0, 995, 69, 26, 59, 29, 128, 256],
        "hash": "55b9e831dbdc08c49f5396ac19b99c9f9360cf3a241904b826d5d9e350188a3d",
        "facing": "S",
        "endpoints": ((0, 6), (68, 20)),
        "sockets": (
            (0.25, 2),
            (5.25, 8.88),
            (13.5, 10),
            (21.14, 17),
            (28.09, 14.55),
            (34.09, 19.64),
            (42.36, 17.64),
            (53.5, 19.5),
        ),
        "bulbs": (
            (1.5, 9.67),
            (3.29, 0.71),
            (13.12, 6.88),
            (31.5, 12),
            (34, 23),
            (44.2, 14.6),
            (55.29, 22.86),
        ),
    },
    "robin_light_6": {
        "values": [529, 994, 64, 26, 0, 29, 128, 256],
        "hash": "f73f38032c7eb9df4c57f1d72b210c85dc58f4b00f0baf39abce0100865f4ff3",
        "facing": "E",
        "endpoints": ((0, 19), (63, 7)),
        "sockets": (
            (12.5, 19.5),
            (23.64, 17.64),
            (31.91, 19.64),
            (37.91, 14.55),
            (44.86, 17),
            (52.5, 10),
            (60.75, 8.88),
        ),
        "bulbs": (
            (10.71, 22.86),
            (21.8, 14.6),
            (32, 23),
            (34.5, 12),
            (52.88, 6.88),
            (62.2, 0.4),
            (63, 10),
        ),
    },
    "robin_light_7": {
        "values": [531, 889, 64, 54, 0, 19, 128, 256],
        "hash": "d3ea639159967d8ed9d99e1e61f6d488bc30e75e282d801e8ae26eed012c0e19",
        "facing": "E",
        "endpoints": ((0, 47), (62, 0)),
        "sockets": (
            (2.67, 44.67),
            (12.09, 42.64),
            (17.67, 38.11),
            (24.67, 34.67),
            (28.29, 30.57),
            (34, 26),
            (39.11, 24.11),
            (44.29, 18.57),
            (50, 16),
            (53.44, 12.11),
            (56.89, 5.89),
        ),
        "bulbs": (
            (0, 43.5),
            (0.8, 51.6),
            (12, 46),
            (15.2, 36.4),
            (24.8, 29.4),
            (25, 37.29),
            (30.5, 24.5),
            (40.5, 18.33),
            (40.6, 27.2),
            (51, 19.29),
            (55.11, 3.11),
            (57.2, 13.6),
        ),
    },
}


def _digest(image):
    return hashlib.sha256(image.convert("RGBA").tobytes()).hexdigest()


def _material(image, key, images, predicate, gain=1.0):
    pixels = [
        p[:3] for p in image.convert("RGBA").getdata() if p[3] > 64 and predicate(p)
    ]
    if not pixels:
        pixels = [p[:3] for p in image.convert("RGBA").getdata() if p[3] > 64]
    from collections import Counter

    rgb = tuple(min(255, round(c * gain)) for c in Counter(pixels).most_common(1)[0][0])
    images.setdefault(key, Image.new("RGBA", (8, 8), rgb + (255,)))
    return key


def _point(name, values, pixel, plane):
    px, py = pixel
    u, v = values[4] + px + 0.5, values[5] + py + 0.5
    facing = SOURCE[name]["facing"]
    if facing == "S":
        y = plane
        x = y + (u - 64) / 64
    else:
        x = plane
        y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return x, y, z


def _unit(v):
    length = math.sqrt(sum(q * q for q in v))
    if length < 1e-10:
        raise ValueError("zero-length wire direction")
    return tuple(q / length for q in v)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _wire(points, normal, radius, material, sides=8):
    mesh = Mesh()
    tangents = []
    for i in range(len(points)):
        if i == 0:
            tangent = [points[1][j] - points[0][j] for j in range(3)]
        elif i == len(points) - 1:
            tangent = [points[-1][j] - points[-2][j] for j in range(3)]
        else:
            before = [points[i][j] - points[i - 1][j] for j in range(3)]
            after = [points[i + 1][j] - points[i][j] for j in range(3)]
            tangent = [before[j] + after[j] for j in range(3)]
        tangents.append(_unit(tangent))
    rings = []
    for point, tangent in zip(points, tangents):
        across = _unit(_cross(normal, tangent))
        rings.append(
            [
                tuple(
                    point[k]
                    + radius
                    * (
                        across[k] * math.cos(i * math.tau / sides)
                        + normal[k] * math.sin(i * math.tau / sides)
                    )
                    for k in range(3)
                )
                for i in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], material)
    mesh.face(rings[-1], material)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], material)
    mesh.smooth({material})
    return mesh


def _convex_hull(points):
    points = sorted(set(points))

    def turn(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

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


def _closest_outline_point(point, outline, center, inset):
    best = None
    for i, start in enumerate(outline):
        end = outline[(i + 1) % len(outline)]
        edge = end[0] - start[0], end[1] - start[1]
        length2 = edge[0] * edge[0] + edge[1] * edge[1]
        t = (
            0.0
            if length2 == 0
            else max(
                0.0,
                min(
                    1.0,
                    ((point[0] - start[0]) * edge[0] + (point[1] - start[1]) * edge[1])
                    / length2,
                ),
            )
        )
        candidate = start[0] + edge[0] * t, start[1] + edge[1] * t
        distance2 = (point[0] - candidate[0]) ** 2 + (point[1] - candidate[1]) ** 2
        if best is None or distance2 < best[0]:
            best = distance2, candidate
    boundary = best[1]
    direction = center[0] - boundary[0], center[1] - boundary[1]
    length = math.hypot(*direction)
    if length < 1e-9:
        return boundary
    return boundary[0] + direction[0] * inset / length, boundary[1] + direction[
        1
    ] * inset / length


def _wall_prism(name, values, outline, front_plane, depth, normal, material):
    front = [_point(name, values, point, front_plane) for point in outline]
    back = [tuple(point[i] - normal[i] * depth for i in range(3)) for point in front]
    mesh = Mesh()
    mesh.face(front, material)
    mesh.face(back[::-1], material)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        mesh.face([front[i], back[i], back[j], front[j]], material)
    return mesh


def _pixel_clusters(image, predicate):
    pixels = image.convert("RGBA")
    width, height = pixels.size
    seen = set()
    clusters = []
    for y in range(height):
        for x in range(width):
            rgba = pixels.getpixel((x, y))
            if not predicate(rgba) or (x, y) in seen:
                continue
            pending = [(x, y)]
            seen.add((x, y))
            points = []
            while pending:
                px, py = pending.pop()
                points.append((px, py))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        q = px + dx, py + dy
                        if not (0 <= q[0] < width and 0 <= q[1] < height) or q in seen:
                            continue
                        color = pixels.getpixel(q)
                        if predicate(color):
                            seen.add(q)
                            pending.append(q)
            cx = sum(point[0] for point in points) / len(points)
            cy = sum(point[1] for point in points) / len(points)
            corners = [
                corner
                for px, py in points
                for corner in (
                    (px - 0.5, py - 0.5),
                    (px + 0.5, py - 0.5),
                    (px + 0.5, py + 0.5),
                    (px - 0.5, py + 0.5),
                )
            ]
            clusters.append(
                {"center": (cx, cy), "outline": _convex_hull(corners), "pixels": points}
            )
    return clusters


def _build(name, values, image, images):
    spec = SOURCE[name]
    mesh = Mesh()
    parts = []
    wire = _material(
        image,
        PREFIX + name + "_wire",
        images,
        lambda p: 30 <= p[0] <= 100 and p[1] < 80 and p[2] < 75 and p[0] > p[2] * 1.1,
    )
    socket_mat = _material(
        image, PREFIX + name + "_socket", images, lambda p: max(p[:3]) < 45
    )
    sockets = list(spec["sockets"])
    bulbs = list(spec["bulbs"])
    gray_clusters = _pixel_clusters(
        image, lambda p: p[3] > 64 and min(p[:3]) >= 90 and max(p[:3]) - min(p[:3]) < 25
    )
    socket_clusters = _pixel_clusters(image, lambda p: p[3] > 64 and max(p[:3]) < 45)
    if len(gray_clusters) != len(bulbs):
        raise ValueError(
            f"gray lamp detail count changed for {name}: {len(gray_clusters)} != {len(bulbs)}"
        )
    if len(socket_clusters) != len(sockets):
        raise ValueError(
            f"socket detail count changed for {name}: {len(socket_clusters)} != {len(sockets)}"
        )
    facing = spec["facing"]
    normal = (0, 1, 0) if facing == "S" else (1, 0, 0)
    wire_plane = -0.492
    # Alternating tiles meet at the high and low points of the installed garland.
    joins = {
        "robin_light_4": ((-0.492, 2.226), (0.432, 1.991)),
        "robin_light_5": ((-0.568, 1.991), (0.508, 2.226)),
        "robin_light_6": ((0.508, 2.226), (-0.492, 2.003)),
        "robin_light_7": ((0.508, 2.003), (-0.492, 2.226)),
    }
    axis = 0 if facing == "S" else 1
    first, last = joins[name]

    def endpoint(tangent, height):
        return (
            (tangent, wire_plane, height)
            if axis == 0
            else (wire_plane, tangent, height)
        )

    path = [endpoint(*first)]
    for x in range(1, image.width - 1, 2):
        cord = []
        for y in range(image.height):
            red, green, blue, alpha = image.getpixel((x, y))
            if (
                alpha > 128
                and 30 <= red <= 100
                and red > green > blue
                and red > blue * 1.1
            ):
                cord.append(y)
        if cord:
            point = _point(name, values, (x, median(cord)), wire_plane)
            if (
                min(first[0], last[0]) + 0.014
                < point[axis]
                < max(first[0], last[0]) - 0.014
            ):
                path.append(point)
    path.append(endpoint(*last))
    cable = _wire(path, normal, 0.008, wire)
    mesh.add(cable)
    parts.append(("round wall cable", cable))

    socket_plane = -0.49
    socket_xyz = [_point(name, values, p, socket_plane) for p in sockets]
    for index, (x, y, z) in enumerate(socket_xyz):
        cluster = min(
            socket_clusters, key=lambda item: math.dist(item["center"], sockets[index])
        )
        socket_clusters.remove(cluster)
        pad = _wall_prism(
            name, values, cluster["outline"], socket_plane, 0.01, normal, socket_mat
        )
        nearest = []
        for start, end in zip(path, path[1:]):
            delta = tuple(b - a for a, b in zip(start, end))
            t = sum((p - a) * d for p, a, d in zip((x, y, z), start, delta)) / sum(
                d * d for d in delta
            )
            nearest.append(
                tuple(a + max(0, min(1, t)) * d for a, d in zip(start, delta))
            )
        contact = min(nearest, key=lambda p: math.dist(p, (x, y, z)))
        if math.dist(contact, (x, y, z)) > 0.009:
            splice = Mesh()
            splice.segment(contact, (x, y, z), 0.005, wire, 6)
            mesh.add(splice)
            parts.append((f"socket wire {index + 1}", splice))
        mesh.add(pad)
        parts.append((f"wall-contact socket {index + 1}", pad))

    bulb_front = -0.435
    for index, bulb_pixel in enumerate(bulbs):
        cluster = min(
            gray_clusters, key=lambda item: math.dist(item["center"], bulb_pixel)
        )
        gray_clusters.remove(cluster)
        socket_index = min(
            range(len(sockets)), key=lambda i: math.dist(bulb_pixel, sockets[i])
        )
        attachment_pixel = _closest_outline_point(
            sockets[socket_index], cluster["outline"], cluster["center"], 0.15
        )
        front_contact = _point(name, values, attachment_pixel, bulb_front)
        bulb_contact = tuple(front_contact[i] - normal[i] * 0.018 for i in range(3))
        stem_start = socket_xyz[socket_index]
        stem = Mesh()
        stem.segment(stem_start, bulb_contact, 0.007, socket_mat, 6)
        mesh.add(stem)
        parts.append((f"lamp lead {index + 1}", stem))

        bulb = Mesh()
        outline = cluster["outline"]
        cx, cy = cluster["center"]
        rim = [_point(name, values, pt, bulb_front - 0.007) for pt in outline]
        rear = [tuple(pt[i] - normal[i] * 0.017 for i in range(3)) for pt in rim]
        crown = [
            _point(
                name, values, (cx + 0.62 * (x - cx), cy + 0.62 * (y - cy)), bulb_front
            )
            for x, y in outline
        ]
        xs, ys = zip(*cluster["pixels"])
        x0, y0 = min(xs), min(ys)
        width, height = max(xs) - x0 + 1, max(ys) - y0 + 1
        finish = PREFIX + name + f"_bulb_{index}"
        patch = Image.new("RGBA", (width + 2, height + 2))
        for u in range(width + 2):
            for v in range(height + 2):
                sample = min(
                    cluster["pixels"],
                    key=lambda pt: math.dist(pt, (x0 + u - 1, y0 + v - 1)),
                )
                patch.putpixel((u, v), (*image.getpixel(sample)[:3], 255))
        images[finish] = patch
        uv = [
            ((x - x0 + 1) / (width + 1), (y - y0 + 1) / (height + 1))
            for x, y in outline
        ]
        bulb.face(crown, finish, uv)
        bulb.face(rear[::-1], finish, uv[::-1])
        for i in range(len(rim)):
            j = (i + 1) % len(rim)
            for front, back in ((crown, rim), (rim, rear)):
                bulb.face(
                    [front[i], back[i], back[j], front[j]],
                    finish,
                    [uv[i], uv[i], uv[j], uv[j]],
                )
        mesh.add(bulb)
        parts.append((f"finite lamp head {index + 1}", bulb))

    mesh.components = parts
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    spec = SOURCE[name]
    if list(values) != spec["values"] or _digest(image) != spec["hash"]:
        raise ValueError("source pixels or atlas placement changed for " + name)
    attachment = "attachedN" if spec["facing"] == "S" else "attachedW"
    expected = {
        "CustomName": "Wall Lamp",
        "GroupName": "Org-Dec Light02",
        "Facing": spec["facing"],
        "MoveType": "WallObject",
        "LightRadius": "3",
        attachment: "",
    }
    if any(props.get(k) != v for k, v in expected.items()):
        raise ValueError("wall-light identity or attachment changed for " + name)
    mesh = _build(name, values, image, images)
    if mesh.triangles() > 5000:
        raise ValueError(f"triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        "Source-fitted round cable with finite socket-backed gray lamp heads, attachedN north-wall contact for S variants and attachedW west-wall contact for E variants",
    )
