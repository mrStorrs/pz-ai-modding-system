"""Source-shaped, shallow 3D wall reliefs for Cathaya's cold-face emoji."""

from collections import defaultdict, deque
import math
import random

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_emoji_cold_"
SPRITES = {
    "cathaya_furniture_03_114": {
        "values": (1431, 1647, 62, 138, 9, 42, 128, 256),
        "facing": "E",
        "grid": "0,0",
        "attachment": "attachedW",
    },
    "cathaya_furniture_03_115": {
        "values": (1269, 1782, 62, 138, 56, 43, 128, 256),
        "facing": "S",
        "grid": "0,0",
        "attachment": "attachedN",
    },
}
K = 78.383666
WALL = -0.5
GEOMETRY_ALPHA = 32


def _canvas(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return canvas


def _outline(canvas):
    alpha = canvas.getchannel("A")
    width, height = canvas.size
    source = alpha.load()
    seen = set()
    largest = []
    for y in range(height):
        for x in range(width):
            if source[x, y] < GEOMETRY_ALPHA or (x, y) in seen:
                continue
            queue = deque([(x, y)])
            seen.add((x, y))
            component = []
            while queue:
                px, py = queue.popleft()
                component.append((px, py))
                for qx, qy in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                    if (
                        0 <= qx < width
                        and 0 <= qy < height
                        and (qx, qy) not in seen
                        and source[qx, qy] >= GEOMETRY_ALPHA
                    ):
                        seen.add((qx, qy))
                        queue.append((qx, qy))
            if len(component) > len(largest):
                largest = component
    if len(largest) < 1000:
        raise ValueError(
            f"Expected one source-supported emoji face, found only {len(largest)} contour pixels"
        )

    occupied = set(largest)
    edges = []
    for x, y in occupied:
        if (x, y - 1) not in occupied:
            edges.append(((x, y), (x + 1, y)))
        if (x + 1, y) not in occupied:
            edges.append(((x + 1, y), (x + 1, y + 1)))
        if (x, y + 1) not in occupied:
            edges.append(((x + 1, y + 1), (x, y + 1)))
        if (x - 1, y) not in occupied:
            edges.append(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for start, end in edges:
        outgoing[start].append(end)
    loops = []
    while outgoing:
        start = min(outgoing)
        point = start
        loop = [start]
        while True:
            options = outgoing.get(point, [])
            if not options:
                raise ValueError("Source silhouette contour did not close")
            # At diagonal pixel contacts, keep the turn around the outside boundary.
            following = options.pop(0)
            if not options:
                del outgoing[point]
            point = following
            if point == start:
                break
            loop.append(point)
            if len(loop) > len(edges):
                raise ValueError("Source silhouette contour exceeded its edge count")
        loops.append(loop)
    outline = max(loops, key=len)
    outline = _remove_collinear(outline)
    outline = _simplify(outline, 1.25)
    if len(outline) < 8:
        raise ValueError("Source silhouette simplified below a usable contour")
    return outline


def _remove_collinear(points):
    result = list(points)
    changed = True
    while changed and len(result) >= 3:
        changed = False
        kept = []
        for i, point in enumerate(result):
            previous = result[i - 1]
            following = result[(i + 1) % len(result)]
            ax, ay = point[0] - previous[0], point[1] - previous[1]
            bx, by = following[0] - point[0], following[1] - point[1]
            if ax * by == ay * bx:
                changed = True
            else:
                kept.append(point)
        result = kept
    return result


def _simplify(points, tolerance):
    result = list(points)
    while len(result) > 240:
        best = None
        for i, point in enumerate(result):
            a, b = result[i - 1], result[(i + 1) % len(result)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            length = math.hypot(dx, dy)
            if length < 1e-9:
                distance = 0.0
            else:
                distance = abs(dx * (a[1] - point[1]) - (a[0] - point[0]) * dy) / length
            if distance <= tolerance and (best is None or distance < best[0]):
                best = (distance, i)
        if best is None:
            break
        result.pop(best[1])
    return result


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def _inside(point, a, b, c):
    values = (_cross(a, b, point), _cross(b, c, point), _cross(c, a, point))
    return all(value >= -1e-9 for value in values) or all(
        value <= 1e-9 for value in values
    )


def _triangulate(points):
    outline = list(points)
    area = sum(
        outline[i][0] * outline[(i + 1) % len(outline)][1]
        - outline[(i + 1) % len(outline)][0] * outline[i][1]
        for i in range(len(outline))
    )
    if area < 0:
        outline.reverse()
    vertices = list(range(len(outline)))
    triangles = []
    while len(vertices) > 3:
        ear = None
        for i, current in enumerate(vertices):
            previous, following = vertices[i - 1], vertices[(i + 1) % len(vertices)]
            a, b, c = outline[previous], outline[current], outline[following]
            if _cross(a, b, c) <= 1e-9:
                continue
            if any(
                _inside(outline[other], a, b, c)
                for other in vertices
                if other not in (previous, current, following)
            ):
                continue
            ear = i
            triangles.append((previous, current, following))
            break
        if ear is None:
            raise ValueError("Could not triangulate the concave source face outline")
        del vertices[ear]
    triangles.append(tuple(vertices))
    return outline, triangles


def _wall_point(facing, u, v, depth):
    if facing == "E":
        x = WALL + depth
        y = x + 1 - u / 64
    else:
        y = WALL + depth
        x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _depth(u, v, bounds):
    x0, y0, x1, y1 = bounds
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    rx, ry = max(1.0, (x1 - x0) * 0.52), max(1.0, (y1 - y0) * 0.52)
    radial = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2
    dome = max(0.0, 1.0 - radial)
    nose = 0.026 * math.exp(
        -(((u - cx) / 3.0) ** 2 + ((v - (cy + 8)) / 4.5) ** 2) * 0.5
    )
    return 0.010 + 0.026 * dome**0.8 + nose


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


def _orient(mesh):
    if abs(_signed_volume(mesh)) <= 1e-10:
        raise ValueError("Emoji relief has zero signed volume")
    if _signed_volume(mesh) < 0:
        mesh.faces = [
            (points[::-1], material, uv[::-1]) for points, material, uv in mesh.faces
        ]
    return mesh


def _sampled_tile(images, key, pixels, fallback):
    if key in images:
        return key
    if not pixels:
        pixels = [fallback]
    base = tuple(
        sorted(pixel[channel] for pixel in pixels)[len(pixels) // 2]
        for channel in range(3)
    )
    rng = random.Random("cold-emoji-edge:" + key)
    tile = Image.new("RGBA", (16, 16))
    for y in range(16):
        for x in range(16):
            delta = rng.randrange(-3, 4)
            tile.putpixel(
                (x, y),
                tuple(max(0, min(255, channel + delta)) for channel in base) + (255,),
            )
    images[key] = tile
    return key


def _mesh(name, props, values, image, images):
    spec = SPRITES[name]
    facing = spec["facing"]
    canvas = _canvas(values, image)
    outline, triangles = _triangulate(_outline(canvas))
    bounds = (
        min(p[0] for p in outline),
        min(p[1] for p in outline),
        max(p[0] for p in outline),
        max(p[1] for p in outline),
    )
    pixels = canvas.load()
    edge_pixels = []
    for x, y in outline:
        sx, sy = max(0, min(127, x)), max(0, min(255, y))
        if pixels[sx, sy][3] >= 32:
            edge_pixels.append(pixels[sx, sy][:3])
    edge = _sampled_tile(images, PREFIX + name + "_edge", edge_pixels, (45, 91, 65))
    rear = _sampled_tile(
        images,
        PREFIX + name + "_rear",
        [tuple(round(c * 0.74) for c in p) for p in edge_pixels],
        (32, 68, 48),
    )
    art = PREFIX + name + "_source"
    images.setdefault(art, canvas.copy())

    front = [_wall_point(facing, u, v, _depth(u, v, bounds)) for u, v in outline]
    back = [_wall_point(facing, u, v, 0.0) for u, v in outline]
    mesh = Mesh()
    front_uv = [((u - 0.5) / 127, (v - 0.5) / 255) for u, v in outline]
    for a, b, c in triangles:
        mesh.face(
            [front[a], front[b], front[c]], art, [front_uv[a], front_uv[b], front_uv[c]]
        )
    for a, b, c in triangles:
        mesh.face([back[c], back[b], back[a]], rear)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([front[i], back[i], back[j], front[j]], edge)
    _orient(mesh)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded: {mesh.triangles()}")
    # Metadata wall plane is the exact back face; every rear contour vertex bears on it.
    wall_axis = 0 if facing == "E" else 1
    wall_values = [point[wall_axis] for point in back]
    if any(abs(value - WALL) > 1e-8 for value in wall_values):
        raise ValueError(f"{name} back profile misses its renderer wall plane")
    if props.get(spec["attachment"]) != "":
        raise ValueError(f"{name} is not attached to the audited wall")
    return (
        mesh,
        f"one pixel-contour cold-face wall relief with a shallow source-printed dome and a closed rear profile contacting the {facing}-facing wall; {len(outline)} outline vertices, {mesh.triangles()} triangles",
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
        "CustomName": "Has a cold",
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
        raise ValueError(f"Audited emoji metadata or source packing changed for {name}")
    if source_art is None or name not in source_art:
        raise ValueError("The approved source art is required for this emoji")
    return _mesh(name, props, values, image, images)
