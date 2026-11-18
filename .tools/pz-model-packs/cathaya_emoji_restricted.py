"""Finite wall reliefs for the source-painted ball, chain and open shackle icons."""

from collections import Counter, defaultdict, deque
import math
import random

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_emoji_restricted_"
SPRITES = {
    "cathaya_furniture_03_122": {
        "values": (1660, 1314, 63, 125, 8, 48, 128, 256),
        "facing": "E",
        "attachment": "attachedW",
    },
    "cathaya_furniture_03_123": {
        "values": (1139, 1840, 63, 125, 55, 48, 128, 256),
        "facing": "S",
        "attachment": "attachedN",
    },
}
K = 78.383666
WALL = -0.5
MASK_ALPHA = 32


def _canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _components(canvas):
    alpha = canvas.getchannel("A").load()
    unseen = {
        (x, y) for y in range(256) for x in range(128) if alpha[x, y] >= MASK_ALPHA
    }
    result = []
    while unseen:
        start = min(unseen, key=lambda p: (p[1], p[0]))
        unseen.remove(start)
        queue = deque([start])
        pixels = []
        while queue:
            x, y = queue.popleft()
            pixels.append((x, y))
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if q in unseen:
                    unseen.remove(q)
                    queue.append(q)
        if len(pixels) >= 100:
            result.append(pixels)
    return sorted(result, key=len, reverse=True)


def _area(loop):
    return (
        sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1])) * 0.5
    )


def _simplify_collinear(loop):
    points = list(loop)
    changed = True
    while changed and len(points) >= 3:
        changed = False
        kept = []
        for i, point in enumerate(points):
            a, b = points[i - 1], points[(i + 1) % len(points)]
            ux, uy = point[0] - a[0], point[1] - a[1]
            vx, vy = b[0] - point[0], b[1] - point[1]
            if ux * vy == uy * vx and ux * vx + uy * vy > 0:
                changed = True
            else:
                kept.append(point)
        points = kept
    return points


def _loops(pixels):
    occupied = set(pixels)
    edges = set()
    for x, y in occupied:
        if (x, y - 1) not in occupied:
            edges.add(((x, y), (x + 1, y)))
        if (x + 1, y) not in occupied:
            edges.add(((x + 1, y), (x + 1, y + 1)))
        if (x, y + 1) not in occupied:
            edges.add(((x + 1, y + 1), (x, y + 1)))
        if (x - 1, y) not in occupied:
            edges.add(((x, y + 1), (x, y)))
    outgoing = defaultdict(set)
    for a, b in edges:
        outgoing[a].add(b)
    direction = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}
    loops = []
    while edges:
        first = min(edges)
        start, point = first
        previous = start
        loop = [start]
        while True:
            edge = previous, point
            if edge not in edges:
                raise ValueError("Component contour reused an edge before closing")
            edges.remove(edge)
            outgoing[previous].remove(point)
            if not outgoing[previous]:
                del outgoing[previous]
            if point == start:
                break
            loop.append(point)
            incoming = direction[(point[0] - previous[0], point[1] - previous[1])]
            choices = outgoing.get(point, set())
            if not choices:
                raise ValueError("Source contour did not close")

            def turn(q):
                d = direction[(q[0] - point[0], q[1] - point[1])]
                return ((d - incoming) % 4, d)

            rank = {1: 0, 0: 1, 3: 2, 2: 3}
            following = min(choices, key=lambda q: (rank[turn(q)[0]], turn(q)[1]))
            previous, point = point, following
            if len(loop) > len(pixels) * 4 + 4:
                raise ValueError("Component contour exceeded its cell-edge bound")
        loop = _simplify_collinear(loop)
        if len(loop) >= 3 and abs(_area(loop)) > 1e-7:
            loops.append(loop)
    return loops


def _split_repeated_vertices(loop):
    occurrences = defaultdict(list)
    for index, point in enumerate(loop):
        occurrences[point].append(index)
    repeated = next(
        (indices for indices in occurrences.values() if len(indices) > 1), None
    )
    if repeated is None:
        return [loop]
    i, j = repeated[:2]
    first, second = loop[i:j], loop[j:] + loop[:i]
    result = []
    for part in (first, second):
        if len(part) >= 3 and abs(_area(part)) > 1e-7:
            result.extend(_split_repeated_vertices(part))
    return result


def _separate_touching_holes(loops, inset=0.125):
    occurrences = Counter(point for loop in loops for point in loop)
    result = []
    for loop in loops:
        area2 = sum(
            a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1])
        )
        if area2 >= 0:
            result.append(list(loop))
            continue
        cx = sum(
            (a[0] + b[0]) * (a[0] * b[1] - b[0] * a[1])
            for a, b in zip(loop, loop[1:] + loop[:1])
        ) / (3 * area2)
        cy = sum(
            (a[1] + b[1]) * (a[0] * b[1] - b[0] * a[1])
            for a, b in zip(loop, loop[1:] + loop[:1])
        ) / (3 * area2)
        adjusted = []
        for x, y in loop:
            dx, dy = cx - x, cy - y
            length = math.hypot(dx, dy) or 1.0
            if occurrences[(x, y)] > 1:
                adjusted.append((x + inset * dx / length, y + inset * dy / length))
            else:
                adjusted.append((x, y))
        result.append(adjusted)
    return result


def _crossings(loops, y):
    result = []
    for loop in loops:
        for a, b in zip(loop, loop[1:] + loop[:1]):
            if min(a[1], b[1]) < y < max(a[1], b[1]):
                x = a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
                result.append((x, a, b))
    result.sort(key=lambda item: item[0])
    return result


def _x_at(edge, y):
    _, a, b = edge
    return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])


def _wall_point(facing, u, v, depth):
    if facing == "E":
        x = WALL + depth
        y = x + 1 - u / 64
    else:
        y = WALL + depth
        x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _signed_volume(mesh):
    total = 0.0
    for points, _, _ in mesh.faces:
        for i in range(1, len(points) - 1):
            a, b, c = points[0], points[i], points[i + 1]
            total += (
                a[0] * (b[1] * c[2] - b[2] * c[1])
                + a[1] * (b[2] * c[0] - b[0] * c[2])
                + a[2] * (b[0] * c[1] - b[1] * c[0])
            ) / 6
    return total


def _orient(mesh):
    volume = _signed_volume(mesh)
    if abs(volume) <= 1e-10:
        raise ValueError("Emoji part has zero signed volume")
    if volume < 0:
        mesh.faces = [
            (points[::-1], material, uv[::-1]) for points, material, uv in mesh.faces
        ]
    return mesh


def _point_depth(kind, u, v, bounds, loops):
    if kind == "ball":
        x0, y0, x1, y1 = bounds
        cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
        rx, ry = max(1, (x1 - x0) * 0.56), max(1, (y1 - y0) * 0.52)
        r = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2
        return 0.018 + 0.10 * max(0.0, 1 - r)
    if kind == "chain":
        return 0.047 + 0.008 * math.sin((v - 84) * math.pi / 12 + u * 0.1)
    return 0.045 + 0.018 * max(
        0.0,
        1
        - abs(u - (bounds[0] + bounds[2]) * 0.5)
        / max(1, (bounds[2] - bounds[0]) * 0.5),
    )


def _surface_mesh(kind, loops, bounds, facing, art_key, edge_key, rear_key):
    mesh = Mesh()
    levels = sorted({point[1] for loop in loops for point in loop})
    camera_normal_length = math.sqrt(2 + (64 / K) ** 2)
    camera_normal = (
        1 / camera_normal_length,
        1 / camera_normal_length,
        (64 / K) / camera_normal_length,
    )
    level_x = {
        y: sorted(
            {point[0] for loop in loops for point in loop if abs(point[1] - y) < 1e-9}
        )
        for y in levels
    }
    source_uv = lambda p: ((p[0] - 0.5) / 127, (p[1] - 0.5) / 255)
    for y0, y1 in zip(levels, levels[1:]):
        if y1 - y0 < 1e-9:
            continue
        crossings = _crossings(loops, (y0 + y1) * 0.5)
        if len(crossings) % 2:
            raise ValueError(
                f"Odd source contour crossings in {kind} at {(y0 + y1) * .5}"
            )
        for left, right in zip(crossings[::2], crossings[1::2]):
            xl0, xr0 = _x_at(left, y0), _x_at(right, y0)
            xl1, xr1 = _x_at(left, y1), _x_at(right, y1)
            top = sorted(
                {xl0, xr0} | {x for x in level_x[y0] if xl0 + 1e-8 < x < xr0 - 1e-8}
            )
            bottom = sorted(
                {xl1, xr1} | {x for x in level_x[y1] if xl1 + 1e-8 < x < xr1 - 1e-8},
                reverse=True,
            )
            boundary = [(x, y0) for x in top] + [(x, y1) for x in bottom]
            center = ((xl0 + xr0 + xl1 + xr1) * 0.25, (y0 + y1) * 0.5)
            fc = _wall_point(
                facing, *center, _point_depth(kind, *center, bounds, loops)
            )
            bc = _wall_point(facing, *center, 0.0)
            for p, q in zip(boundary, boundary[1:] + boundary[:1]):
                fpoints = [
                    fc,
                    _wall_point(facing, *p, _point_depth(kind, *p, bounds, loops)),
                    _wall_point(facing, *q, _point_depth(kind, *q, bounds, loops)),
                ]
                bpoints = [
                    bc,
                    _wall_point(facing, *q, 0.0),
                    _wall_point(facing, *p, 0.0),
                ]
                mesh.face(
                    fpoints,
                    art_key,
                    [source_uv(center), source_uv(p), source_uv(q)],
                    [camera_normal] * 3,
                )
                mesh.face(bpoints, rear_key)
    for loop in loops:
        for a, b in zip(loop, loop[1:] + loop[:1]):
            if abs(a[1] - b[1]) < 1e-9:
                xs = sorted(
                    {a[0], b[0]}
                    | {
                        x
                        for x in level_x.get(a[1], ())
                        if min(a[0], b[0]) < x < max(a[0], b[0])
                    }
                )
                if b[0] < a[0]:
                    xs.reverse()
                split = [(x, a[1]) for x in xs]
            else:
                split = [
                    (a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y)
                    for y in levels
                    if min(a[1], b[1]) - 1e-9 <= y <= max(a[1], b[1]) + 1e-9
                ]
                split.sort(key=lambda p: (p[1] - a[1]) / (b[1] - a[1]))
            for p, q in zip(split, split[1:]):
                fa = _wall_point(facing, *p, _point_depth(kind, *p, bounds, loops))
                fb = _wall_point(facing, *q, _point_depth(kind, *q, bounds, loops))
                ba = _wall_point(facing, *p, 0.0)
                bb = _wall_point(facing, *q, 0.0)
                mesh.face([fa, ba, bb, fb], edge_key)
    _orient(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"Part budget exceeded for {kind}: {mesh.triangles()}")
    return mesh


def _material(images, key, pixels, darken):
    if key in images:
        return
    rgb = (
        tuple(
            sorted(p[channel] for p in pixels)[len(pixels) // 2] for channel in range(3)
        )
        if pixels
        else (70, 70, 70)
    )
    rgb = tuple(max(0, min(255, round(channel * darken))) for channel in rgb)
    rng = random.Random(key)
    tile = Image.new("RGBA", (8, 8))
    for y in range(8):
        for x in range(8):
            delta = rng.randrange(-2, 3)
            tile.putpixel(
                (x, y), tuple(max(0, min(255, c + delta)) for c in rgb) + (255,)
            )
    images[key] = tile


def _build(name, props, values, image, images):
    spec = SPRITES[name]
    canvas = _canvas(values, image)
    components = _components(canvas)
    if len(components) != 3:
        raise ValueError(
            f"Expected ball, chain, and open shackle source components; found {len(components)}"
        )
    # Source size and placement distinguish a heavy ball from the chain and the open cuff.
    labels = ("ball", "chain", "shackle")
    if [len(c) for c in components] != sorted(
        (len(c) for c in components), reverse=True
    ):
        raise AssertionError("Component ordering changed")
    source_key = PREFIX + name + "_source"
    images.setdefault(source_key, canvas.copy())
    pixels = canvas.load()
    meshes = Mesh()
    stats = []
    for kind, component in zip(labels, components):
        xs, ys = [p[0] for p in component], [p[1] for p in component]
        bounds = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
        loops = [
            part
            for loop in _loops(component)
            for part in _split_repeated_vertices(loop)
        ]
        if kind == "chain":
            loops = _separate_touching_holes(loops)
        if not any(_area(loop) > 0 for loop in loops):
            raise ValueError(f"Missing source outer contour on {kind}")
        hole_count = sum(_area(loop) < 0 for loop in loops)
        if kind == "chain" and hole_count < 3:
            raise ValueError(f"Chain negative-space loops were lost: {hole_count}")
        component_pixels = [pixels[x, y][:3] for x, y in component]
        edge_key = PREFIX + name + "_" + kind + "_edge"
        rear_key = PREFIX + name + "_" + kind + "_rear"
        _material(images, edge_key, component_pixels, 0.82)
        _material(images, rear_key, component_pixels, 0.66)
        part = _surface_mesh(
            kind, loops, bounds, spec["facing"], source_key, edge_key, rear_key
        )
        meshes.add(part)
        stats.append(
            f"{kind}: {len(component)} threshold-32 source pixels, {len(loops)} boundary loops ({hole_count} openings), {part.triangles()} triangles"
        )
    if meshes.triangles() > 5000:
        raise ValueError(f"Sprite triangle budget exceeded: {meshes.triangles()}")
    axis = 0 if spec["facing"] == "E" else 1
    contact = [
        p[axis] for ps, _, _ in meshes.faces for p in ps if abs(p[axis] - WALL) < 2e-7
    ]
    if not contact or max(abs(p - WALL) for p in contact) > 2e-7:
        raise ValueError(
            f"{name} has no exact back-face contact with its renderer wall plane"
        )
    return (
        meshes,
        "Wall-mounted source-shaped ball-and-chain relief with a closed rounded ball, perforated real chain-link silhouette, open source-shaped cuff, and exact wall-bearing backs; "
        + "; ".join(stats),
    )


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
        "CustomName": "Restricted movement",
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
        raise ValueError(
            f"Audited restricted-emoji metadata/source packing changed for {name}"
        )
    if source_art is None or not SPRITES.keys() <= source_art.keys():
        raise ValueError("Both original facing images are required")
    return _build(name, props, values, image, images)
