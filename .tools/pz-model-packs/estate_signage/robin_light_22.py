"""Source-shaped Ro-Miku LSH wall shelf and raised HOME lettering."""

import hashlib
import json
import math
from collections import defaultdict

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAME = "robin_light_22"
K = 78.383666
FACE_X = -0.465
BACK_X = -0.50
SOURCE_SHA = "f4508213f4fa798cf6a366ab9e11353ee78896c27111cbaa6ceddcaa989b1d59"
VALUES = (0, 46, 122, 137, 4, 65, 128, 256)
PROPERTIES = {
    "ContainerCapacity": "30",
    "ContainerPosition": "High",
    "CustomName": "Shelves",
    "Facing": "E",
    "GroupName": "Ro-Miku LSH",
    "IsHigh": "",
    "IsMoveAble": "",
    "LightRadius": "1",
    "MoveType": "WallObject",
    "PickUpWeight": "20",
    "attachedNW": "",
    "container": "shelves",
    "lightB": "80",
    "lightG": "115",
    "lightR": "130",
}


def source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def area(ring):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) / 2


def inside(point, ring):
    x, y = point
    result = False
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            result = not result
    return result


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def triangulate(outer, holes):
    poly = list(outer)
    for hole in holes:
        choices = []
        for oi, o in enumerate(poly):
            for hi, h in enumerate(hole):
                midpoint = ((o[0] + h[0]) / 2, (o[1] + h[1]) / 2)
                if not inside(midpoint, outer) or any(
                    inside(midpoint, item) for item in holes
                ):
                    continue
                intersects = False
                for ring in [poly] + [list(item) for item in holes]:
                    for a, b in zip(ring, ring[1:] + ring[:1]):
                        if a in (o, h) or b in (o, h):
                            continue
                        if (
                            cross(o, h, a) * cross(o, h, b) < -1e-10
                            and cross(a, b, o) * cross(a, b, h) < -1e-10
                        ):
                            intersects = True
                            break
                    if intersects:
                        break
                if not intersects:
                    choices.append((math.dist(o, h), oi, hi))
        if not choices:
            raise ValueError("Could not bridge lettering aperture")
        _, oi, hi = min(choices)
        chain = list(hole[hi:]) + list(hole[:hi]) + [hole[hi]]
        poly = poly[: oi + 1] + chain + [poly[oi]] + poly[oi + 1 :]

    active = list(range(len(poly)))
    triangles = []
    while len(active) > 3:
        clipped = False
        for j, b in enumerate(active):
            a, c = active[j - 1], active[(j + 1) % len(active)]
            if cross(poly[a], poly[b], poly[c]) < 1e-9:
                continue
            if any(
                all(
                    cross(poly[x], poly[y], poly[q]) >= -1e-9
                    for x, y in ((a, b), (b, c), (c, a))
                )
                for q in active
                if poly[q] not in (poly[a], poly[b], poly[c])
            ):
                continue
            triangles.append((a, b, c))
            del active[j]
            clipped = True
            break
        if not clipped:
            removed = False
            for j, b in enumerate(active):
                if (
                    abs(
                        cross(
                            poly[active[j - 1]],
                            poly[b],
                            poly[active[(j + 1) % len(active)]],
                        )
                    )
                    < 1e-9
                ):
                    del active[j]
                    removed = True
                    break
            if not removed:
                raise ValueError("Could not triangulate source lettering")
    if len(active) == 3:
        triangles.append(tuple(active))
    expected = area(outer) + sum(area(item) for item in holes)
    got = sum(cross(poly[a], poly[b], poly[c]) / 2 for a, b, c in triangles)
    if abs(expected - got) > 1e-5:
        raise ValueError(f"Lettering triangulation area mismatch: {expected} vs {got}")
    return poly, triangles


def mask_loops(mask):
    edges = defaultdict(set)
    for x, y in sorted(mask):
        for neighbour, p, q in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbour not in mask:
                edges[p].add(q)
    loops = []
    while edges:
        start = min(edges)
        current = start
        previous = (start[0] - 1, start[1])
        ring = []
        while True:
            ring.append(current)
            direction = (current[0] - previous[0], current[1] - previous[1])
            choices = edges[current]

            def rank(q):
                step = (q[0] - current[0], q[1] - current[1])
                turn = direction[0] * step[1] - direction[1] * step[0]
                dot = direction[0] * step[0] + direction[1] * step[1]
                return (0 if turn > 0 else 1 if dot > 0 else 2 if turn < 0 else 3, q)

            nxt = min(choices, key=rank)
            choices.remove(nxt)
            if not choices:
                del edges[current]
            previous, current = current, nxt
            if current == start:
                break
        ring = [
            p
            for i, p in enumerate(ring)
            if cross(ring[i - 1], p, ring[(i + 1) % len(ring)]) != 0
        ]
        if len(ring) >= 3 and abs(area(ring)) > 1:
            loops.append(ring)
    return loops


def connected_masks(mask):
    remaining = set(mask)
    result = []
    while remaining:
        seed = min(remaining)
        remaining.remove(seed)
        component = {seed}
        queue = [seed]
        while queue:
            x, y = queue.pop()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    point = (x + dx, y + dy)
                    if point != (x, y) and point in remaining:
                        remaining.remove(point)
                        component.add(point)
                        queue.append(point)
        result.append(component)
    return result


def material(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), (*color, 255))
    return key


def add_box(mesh, bounds, top, side, bottom):
    x0, x1, y0, y1, z0, z1 = bounds
    face_uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    faces = (
        ([(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)], bottom),
        ([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top),
        ([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], side),
        ([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], side),
        ([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], side),
        ([(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)], side),
    )
    for points, key in faces:
        mesh.face(points, key, face_uv)


def sign_canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def letter_masks(source):
    chroma = Image.new("L", source.size)
    pixels = source.load()
    out = chroma.load()
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = pixels[x, y]
            if a > 16 and max(r, g, b) - min(r, g, b) > 30 and x >= 58 and y >= 62:
                out[x, y] = 255
    alpha = source.getchannel("A")
    alpha_pixels = alpha.load()
    source_pixels = source.load()
    return {
        (x, y)
        for y in range(source.height)
        for x in range(source.width)
        if 58 <= x <= 123
        and 62 <= y <= 114
        and alpha_pixels[x, y] > 48
        and (chroma.getpixel((x, y)) > 0 or max(source_pixels[x, y][:3]) < 82)
    }


def letter_point(u, v, x):
    y = x - (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def add_letter_solids(mesh, source_key, source_size, mask, side_key, back_key):
    w, h = source_size
    components = connected_masks(mask)
    for component in components:
        loops = mask_loops(component)
        outers = [ring for ring in loops if area(ring) > 0]
        holes = [ring for ring in loops if area(ring) < 0]
        for outer in outers:
            own_holes = [ring for ring in holes if inside(ring[0], outer)]
            poly, triangles = triangulate(outer, own_holes)
            front = [letter_point(u, v, FACE_X) for u, v in poly]
            back = [letter_point(u, v, BACK_X) for u, v in poly]
            for a, b, c in triangles:
                uv = [(poly[i][0] / (w - 1), poly[i][1] / (h - 1)) for i in (a, b, c)]
                mesh.face([front[a], front[b], front[c]], source_key, uv)
                mesh.face([back[c], back[b], back[a]], back_key, uv[::-1])
            for ring in [outer] + own_holes:
                front_ring = [letter_point(u, v, FACE_X) for u, v in ring]
                back_ring = [letter_point(u, v, BACK_X) for u, v in ring]
                for i in range(len(ring)):
                    j = (i + 1) % len(ring)
                    mesh.face(
                        [front_ring[i], back_ring[i], back_ring[j], front_ring[j]],
                        side_key,
                        [(0, 0), (1, 0), (1, 1), (0, 1)],
                    )
    return len(components)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if source_art is None or name not in source_art:
        raise ValueError("The exact Estate 39 source image is required")
    source_values, source_image = source_art[name]
    if props != PROPERTIES or tuple(values) != VALUES or tuple(source_values) != VALUES:
        raise ValueError("Source properties or canvas packing changed")
    if (
        source_hash(values, image) != SOURCE_SHA
        or source_hash(source_values, source_image) != SOURCE_SHA
    ):
        raise ValueError("Approved original shelf art changed")

    source_canvas = sign_canvas(source_values, source_image)
    rgb = source_canvas.convert("RGB").point(
        lambda channel: min(255, round(channel * 1.36))
    )
    canvas = Image.merge("RGBA", (*rgb.split(), source_canvas.getchannel("A")))
    source_key = "estate_robin_light_22_source_letter_pixels"
    if source_key not in images:
        images[source_key] = canvas
    top = material(images, "estate_robin_light_22_top", (148, 146, 142))
    edge = material(images, "estate_robin_light_22_edge", (42, 40, 39))
    side = material(images, "estate_robin_light_22_letter_side", (58, 154, 149))
    back = material(images, "estate_robin_light_22_letter_back", (42, 40, 39))

    mesh = Mesh()
    add_box(mesh, (-0.54, -0.32, -0.49, 0.42, 1.37, 1.42), top, edge, edge)
    mask = letter_masks(source_canvas)
    component_count = add_letter_solids(mesh, source_key, canvas.size, mask, side, back)
    if mesh.triangles() > 5000:
        raise ValueError("Triangle budget exceeded")
    return (
        mesh,
        f"High wall-mounted shallow shelf slab with gray top, dark finite edges, and {component_count} closed, source-pixel-contoured HOME sign components. The slab's back edge contacts the E-facing wall plane; hidden anchors and lettering supports remain inferred.",
    )
