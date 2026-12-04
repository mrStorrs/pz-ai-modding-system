"""Cut source-shaped, finite metal reliefs for the two-cell Rusty Rifle sign."""

from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {"robin_light_12", "robin_light_13"}
PREFIX = "estate_rusty_rifle_sign_"
EXPECTED = {
    "robin_light_12": (
        (415, 618, 71, 198, 53, 21, 128, 256),
        "f276749d4d48f9e8686982e7344349b3c5c6fe36ae54950db1d3f388fa773a21",
    ),
    "robin_light_13": (
        (637, 520, 68, 200, 60, 19, 128, 256),
        "4cce3790bad79e7ab4104f7fcf4d883076f0e568070a1f9f80f6d270d9e6ed6a",
    ),
}
PROPERTIES = {
    "robin_light_12": {
        "CustomName": "Sign",
        "Facing": "S",
        "GroupName": "Rusty Rifle",
        "IsHigh": "",
        "IsMoveAble": "",
        "LightRadius": "3",
        "MoveType": "WallObject",
        "PickUpWeight": "1",
        "SpriteGridPos": "0,0",
        "attachedN": "",
        "lightB": "80",
        "lightG": "115",
        "lightR": "130",
        "lightswitch": "",
    },
    "robin_light_13": {
        "CustomName": "Sign",
        "Facing": "S",
        "GroupName": "Rusty Rifle",
        "IsHigh": "",
        "IsMoveAble": "",
        "LightRadius": "3",
        "MoveType": "WallObject",
        "PickUpWeight": "1",
        "SpriteGridPos": "1,0",
        "attachedN": "",
        "lightB": "80",
        "lightG": "115",
        "lightR": "130",
        "lightswitch": "",
    },
}
THRESHOLD = 128
SIMPLIFY_PIXELS = 1.0
WALL = -0.5
FRONT = -0.495
SCREEN_HEIGHT = 78.383666


def _hash(values, image):
    return hashlib.sha256(
        json.dumps(list(values[2:])).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def _canvas(values, crop):
    out = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
    out.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    return out


def _color(image, predicate, fallback):
    colors = [p[:3] for p in image.getdata() if p[3] >= THRESHOLD and predicate(p[:3])]
    if not colors:
        return fallback
    colors.sort(key=lambda p: (sum(p), p))
    return colors[len(colors) // 2]


def _solid(images, key, color):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(color) + (255,))
    return key


def _projected_field(source, exposure, fallback):
    field = Image.new("RGBA", source.size, tuple(fallback) + (255,))
    field.alpha_composite(source)
    field.putdata(
        [
            tuple(min(255, round(c * exposure)) for c in p[:3]) + (255,)
            for p in field.getdata()
        ]
    )
    return field


def _components(mask):
    remaining = set(mask)
    components = []
    while remaining:
        start = min(remaining, key=lambda p: (p[1], p[0]))
        remaining.remove(start)
        q = [start]
        component = {start}
        while q:
            x, y = q.pop()
            for neighbor in ((x, y - 1), (x + 1, y), (x, y + 1), (x - 1, y)):
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.add(neighbor)
                    q.append(neighbor)
        components.append(component)
    return sorted(
        components, key=lambda c: (-len(c), min(p[1] for p in c), min(p[0] for p in c))
    )


def _turn_direction(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[(dx, dy)]


def _boundary_loops(component):
    edges = set()
    for x, y in component:
        if (x, y - 1) not in component:
            edges.add(((x, y), (x + 1, y)))
        if (x + 1, y) not in component:
            edges.add(((x + 1, y), (x + 1, y + 1)))
        if (x, y + 1) not in component:
            edges.add(((x + 1, y + 1), (x, y + 1)))
        if (x - 1, y) not in component:
            edges.add(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for a, b in edges:
        outgoing[a].append(b)
    loops = []
    while edges:
        start_edge = min(edges, key=lambda e: (e[0][1], e[0][0], e[1][1], e[1][0]))
        start, current = start_edge
        edges.remove(start_edge)
        points = [start]
        while current != start:
            points.append(current)
            candidates = [end for end in outgoing[current] if (current, end) in edges]
            if not candidates:
                raise ValueError("Open source contour in Rusty Rifle art")
            previous = points[-2]
            direction = _turn_direction(previous, current)
            candidates.sort(
                key=lambda end: (
                    (_turn_direction(current, end) - direction) % 4 in (1, 0, 3, 2),
                    (1, 0, 3, 2).index((_turn_direction(current, end) - direction) % 4),
                )
            )
            following = candidates[0]
            edges.remove((current, following))
            current = following
        loops.append(_simplify_closed(points, SIMPLIFY_PIXELS))
    if any(len(loop) < 3 for loop in loops):
        raise ValueError("Degenerate source contour")
    return loops


def _area(points):
    return (
        sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        / 2
    )


def _inside(point, polygon):
    x, y = point
    result = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            result = not result
    return result


def _triangulate(outer, holes):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    polygon = list(outer)
    for hole in holes:
        candidates = []
        for i, outside in enumerate(polygon):
            for j, inside in enumerate(hole):
                midpoint = ((outside[0] + inside[0]) / 2, (outside[1] + inside[1]) / 2)
                if not _inside(midpoint, outer) or any(
                    _inside(midpoint, other) for other in holes
                ):
                    continue
                blocked = False
                for ring in [polygon] + [list(q) for q in holes]:
                    for a, b in zip(ring, ring[1:] + ring[:1]):
                        if a in (outside, inside) or b in (outside, inside):
                            continue
                        if (
                            cross(outside, inside, a) * cross(outside, inside, b)
                            < -1e-10
                            and cross(a, b, outside) * cross(a, b, inside) < -1e-10
                        ):
                            blocked = True
                            break
                    if blocked:
                        break
                if not blocked:
                    candidates.append((math.dist(outside, inside), i, j))
        if not candidates:
            raise ValueError("No valid visible bridge for Rusty Rifle source hole")
        _, i, j = min(candidates)
        chain = list(hole[j:]) + list(hole[:j]) + [hole[j]]
        polygon = polygon[: i + 1] + chain + [polygon[i]] + polygon[i + 1 :]
    active, triangles = list(range(len(polygon))), []
    while len(active) > 3:
        for j, b in enumerate(active):
            a, c = active[j - 1], active[(j + 1) % len(active)]
            if cross(polygon[a], polygon[b], polygon[c]) < 1e-9:
                continue
            if any(
                all(
                    cross(polygon[x], polygon[y], polygon[q]) >= -1e-9
                    for x, y in ((a, b), (b, c), (c, a))
                )
                for q in active
                if polygon[q] not in (polygon[a], polygon[b], polygon[c])
            ):
                continue
            triangles.append((a, b, c))
            del active[j]
            break
        else:
            for j, b in enumerate(active):
                if (
                    abs(
                        cross(
                            polygon[active[j - 1]],
                            polygon[b],
                            polygon[active[(j + 1) % len(active)]],
                        )
                    )
                    < 1e-9
                ):
                    del active[j]
                    break
            else:
                raise ValueError("Cannot triangulate Rusty Rifle outline")
    if len(active) == 3 and abs(cross(*(polygon[i] for i in active))) > 1e-9:
        triangles.append(tuple(active))
    expected = _area(outer) + sum(_area(hole) for hole in holes)
    actual = sum(cross(polygon[a], polygon[b], polygon[c]) / 2 for a, b, c in triangles)
    if abs(expected - actual) > 1e-5:
        raise ValueError(f"Rusty Rifle cap area drift: {expected} vs {actual}")
    return polygon, triangles


def _point_segment_distance(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    denom = dx * dx + dy * dy
    t = (
        0
        if denom == 0
        else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / denom))
    )
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _simplify_open(points, tolerance):
    if len(points) <= 2:
        return points
    distances = [
        _point_segment_distance(p, points[0], points[-1]) for p in points[1:-1]
    ]
    maximum = max(distances, default=0)
    if maximum <= tolerance:
        return [points[0], points[-1]]
    split = distances.index(maximum) + 1
    return _simplify_open(points[: split + 1], tolerance)[:-1] + _simplify_open(
        points[split:], tolerance
    )


def _simplify_closed(points, tolerance):
    anchor = min(range(len(points)), key=lambda i: (points[i][1], points[i][0]))
    ordered = points[anchor:] + points[:anchor]
    farthest = max(
        range(1, len(ordered)),
        key=lambda i: (
            (ordered[i][0] - ordered[0][0]) ** 2 + (ordered[i][1] - ordered[0][1]) ** 2
        ),
    )
    first = _simplify_open(ordered[: farthest + 1], tolerance)
    second = _simplify_open(ordered[farthest:] + [ordered[0]], tolerance)
    result = first[:-1] + second[:-1]
    return result


def _world(u, v, y):
    x = (u - 64.0) / 64.0 + y
    z = (224.0 + 32.0 * (x + y) - v) / SCREEN_HEIGHT
    return (x, y, z)


def _uv(u, v):
    return u / 127, v / 255


def _signed_volume(mesh):
    volume = 0.0
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            volume += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return volume


def _check_closed(mesh):
    edges = defaultdict(list)
    for i, (points, _, _) in enumerate(mesh.faces):
        for a, b in zip(points, points[1:] + points[:1]):
            edges[tuple(sorted((a, b)))].append((a, b, i))
    bad = [
        uses
        for uses in edges.values()
        if len(uses) != 2 or uses[0][:2] != uses[1][:2][::-1]
    ]
    if bad:
        raise ValueError(
            f"Rusty Rifle relief has open/misdirected/nonmanifold edges: {bad[:4]}"
        )
    volume = _signed_volume(mesh)
    if volume <= 0:
        raise ValueError(f"Rusty Rifle relief must be positive outward: {volume}")


def _build_component(mesh, loops, print_key, edge_key):
    outers = [loop for loop in loops if _area(loop) > 0]
    holes = [loop for loop in loops if _area(loop) < 0]
    if len(outers) != 1:
        raise ValueError(f"Expected one outer source contour, found {len(outers)}")
    outer = outers[0]
    polygon, triangles = _triangulate(outer, holes)
    part = Mesh()
    for i, j, k in triangles:
        uv = [polygon[i], polygon[j], polygon[k]]
        front = [_world(u, v, FRONT) for u, v in uv]
        a, b, c = front
        area = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
        if area < 0:
            uv.reverse()
            front.reverse()
        part.face(front, print_key, [_uv(*p) for p in uv])
        back = [(p[0], WALL, p[2]) for p in front]
        part.face(back[::-1], edge_key, [_uv(*p) for p in uv[::-1]])
    for loop in loops:
        for a, b in zip(loop, loop[1:] + loop[:1]):
            fa, fb = _world(*a, FRONT), _world(*b, FRONT)
            quad = [fa, fb, (fb[0], WALL, fb[2]), (fa[0], WALL, fa[2])]
            normal = (
                (quad[1][1] - quad[0][1]) * (quad[2][2] - quad[0][2])
                - (quad[1][2] - quad[0][2]) * (quad[2][1] - quad[0][1]),
                (quad[1][2] - quad[0][2]) * (quad[2][0] - quad[0][0])
                - (quad[1][0] - quad[0][0]) * (quad[2][2] - quad[0][2]),
                (quad[1][0] - quad[0][0]) * (quad[2][1] - quad[0][1])
                - (quad[1][1] - quad[0][1]) * (quad[2][0] - quad[0][0]),
            )
            du, dv = b[0] - a[0], b[1] - a[1]
            out_x = dv / 64.0
            out_z = (32 * out_x + du) / SCREEN_HEIGHT
            if normal[0] * out_x + normal[2] * out_z < 0:
                quad.reverse()
            part.face(quad, edge_key)
    _check_closed(part)
    mesh.add(part)
    return len(loops), len(triangles), _signed_volume(part)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected_values, expected_hash = EXPECTED[name]
    if tuple(values) != expected_values or _hash(values, image) != expected_hash:
        raise ValueError(f"Rusty Rifle source drift: {name}")
    if props != PROPERTIES[name]:
        raise ValueError(f"Rusty Rifle property drift: {name} {props}")
    if source_art is not None:
        for other in NAMES:
            if other not in source_art:
                raise ValueError(f"Missing paired Rusty Rifle source art: {other}")
            other_values, other_image = source_art[other]
            other_values_expected, other_hash = EXPECTED[other]
            if (
                tuple(other_values) != other_values_expected
                or _hash(other_values, other_image) != other_hash
            ):
                raise ValueError(f"Paired Rusty Rifle source drift: {other}")
    canvas = _canvas(values, image)
    texture_key = PREFIX + name + "_front"
    if texture_key not in images:
        images[texture_key] = _projected_field(canvas, 1.25, (30, 29, 26))
    donor = source_art["robin_light_12"][1] if source_art is not None else canvas
    dark = _solid(images, PREFIX + "edge", _color(donor, lambda c: max(c) < 80, (31, 30, 27)))
    mask = {
        (x, y)
        for y in range(canvas.height)
        for x in range(canvas.width)
        if canvas.getpixel((x, y))[3] >= THRESHOLD
    }
    components = _components(mask)
    if not components:
        raise ValueError("Rusty Rifle source contains no opaque sign geometry")
    mesh = Mesh()
    stats = []
    for component in components:
        loops = _boundary_loops(component)
        stats.append(_build_component(mesh, loops, texture_key, dark))
    for i, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = ([(x * 0.996, y, z) for x, y, z in points], material, uv)
    if mesh.triangles() > 5000:
        raise ValueError(
            f"Rusty Rifle section exceeds 5000 triangles: {name} {mesh.triangles()}"
        )
    if any(
        abs(point[1] - WALL) > 1e-8
        for points, _, _ in mesh.faces
        for point in points
        if point[1] <= WALL + 1e-8
    ):
        raise ValueError(
            "Rusty Rifle relief is not anchored on the attachedN wall plane"
        )
    return (
        mesh,
        f"Source-contoured Rusty Rifle sign relief: {len(components)} closed metallic artwork components, {sum(s[0] for s in stats)} source rows, {mesh.triangles()} triangles, rear on y=-0.5 wall plane",
    )
