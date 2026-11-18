"""Finite, source-contoured wall print for Cathaya's wet emoji."""

from collections import Counter, defaultdict, deque
import hashlib
import json
import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_emoji_wet_"
SPRITES = {
    "cathaya_furniture_03_106": {
        "values": (433, 1897, 64, 144, 8, 37, 128, 256),
        "facing": "E",
        "attachment": "attachedW",
    },
    "cathaya_furniture_03_107": {
        "values": (1034, 1407, 64, 144, 54, 37, 128, 256),
        "facing": "S",
        "attachment": "attachedN",
    },
}
HASHES = {
    "cathaya_furniture_03_106": "715d57c5e8930408a4241d923f870f254b3fe0b57f7f3e98677fd42b4cdd0ff1",
    "cathaya_furniture_03_107": "1416a17d97d74ac83d4fe82c6700108ecd20bb4f95788de78ade5f5f7dbc481e",
}
PROPERTIES = {
    "cathaya_furniture_03_106": {
        "CustomName": "Wet",
        "Facing": "E",
        "ForceSingleItem": "",
        "GroupName": "Emoji",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "20",
        "WallOverlay": "",
        "attachedW": "",
    },
    "cathaya_furniture_03_107": {
        "CustomName": "Wet",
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
CANVAS = (128, 256)
K = 78.383666
WALL = -0.5
FRONT_CLEARANCE = 0.012
GEOMETRY_ALPHA = 9


def _canvas(values, image):
    result = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    result.alpha_composite(image.convert("RGBA"), (values[4], values[5]))
    return result


def _source_hash(values, image):
    return hashlib.sha256(
        json.dumps(values[2:]).encode() + image.convert("RGBa").tobytes()
    ).hexdigest()


def _components(canvas):
    alpha = canvas.getchannel("A")
    width, height = canvas.size
    unseen = {
        (x, y)
        for y in range(height)
        for x in range(width)
        if alpha.getpixel((x, y)) >= GEOMETRY_ALPHA
    }
    components = []
    while unseen:
        start = min(unseen, key=lambda point: (point[1], point[0]))
        unseen.remove(start)
        component = {start}
        queue = deque((start,))
        while queue:
            x, y = queue.popleft()
            for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    component.add(neighbor)
                    queue.append(neighbor)
        components.append(component)
    return sorted(
        components,
        key=lambda part: (-len(part), min(y for _, y in part), min(x for x, _ in part)),
    )


def _contour(component):
    edges = []
    for x, y in component:
        if (x, y - 1) not in component:
            edges.append(((x, y), (x + 1, y)))
        if (x + 1, y) not in component:
            edges.append(((x + 1, y), (x + 1, y + 1)))
        if (x, y + 1) not in component:
            edges.append(((x + 1, y + 1), (x, y + 1)))
        if (x - 1, y) not in component:
            edges.append(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for start, end in edges:
        outgoing[start].append(end)
    if any(len(options) != 1 for options in outgoing.values()):
        raise ValueError(
            "Alpha contour has a diagonal pinch; refine its coverage threshold"
        )
    points = []
    start = min(outgoing, key=lambda point: (point[1], point[0]))
    point = start
    while True:
        options = outgoing.get(point)
        if not options:
            raise ValueError("Alpha contour did not close")
        following = options.pop()
        if not options:
            del outgoing[point]
        points.append(point)
        point = following
        if point == start:
            break
        if len(points) > len(edges):
            raise ValueError("Alpha contour exceeded its boundary edge count")
    if outgoing:
        raise ValueError("Component contains a hole or more than one contour")
    points = _remove_collinear(points)
    if len(points) < 3:
        raise ValueError("Source contour is too small to form a finite printed piece")
    return points


def _remove_collinear(points):
    result = list(points)
    changed = True
    while changed and len(result) >= 3:
        changed = False
        kept = []
        for i, point in enumerate(result):
            previous = result[i - 1]
            following = result[(i + 1) % len(result)]
            if (point[0] - previous[0]) * (following[1] - point[1]) == (
                point[1] - previous[1]
            ) * (following[0] - point[0]):
                changed = True
            else:
                kept.append(point)
        result = kept
    return result


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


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
    if abs(area) < 1e-8:
        raise ValueError("Source contour has zero projected area")
    if area < 0:
        outline.reverse()
    indices = list(range(len(outline)))
    triangles = []
    while len(indices) > 3:
        ear = None
        for i, current in enumerate(indices):
            previous = indices[i - 1]
            following = indices[(i + 1) % len(indices)]
            a, b, c = outline[previous], outline[current], outline[following]
            if _cross(a, b, c) <= 1e-9:
                continue
            if any(
                _inside(outline[other], a, b, c)
                for other in indices
                if other not in (previous, current, following)
            ):
                continue
            ear = i
            triangles.append((previous, current, following))
            break
        if ear is None:
            raise ValueError("Could not triangulate source contour")
        del indices[ear]
    triangles.append(tuple(indices))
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


def _source_uv(u, v):
    return ((u - 0.5) / (CANVAS[0] - 1), (v - 0.5) / (CANVAS[1] - 1))


def _normal(a, b, c):
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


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


def _validate_component(mesh):
    directed = Counter()
    triangles = []
    for points, _, uv in mesh.faces:
        if len(uv) != len(points):
            raise ValueError("Printed component UV count does not match face vertices")
        for a, b in zip(points, points[1:] + points[:1]):
            directed[tuple(round(x, 7) for x in a), tuple(round(x, 7) for x in b)] += 1
        for i in range(1, len(points) - 1):
            triangle = (points[0], points[i], points[i + 1])
            if any(not math.isfinite(value) for point in triangle for value in point):
                raise ValueError("Printed component contains a non-finite vertex")
            normal = _normal(*triangle)
            if sum(value * value for value in normal) <= 1e-18:
                raise ValueError("Printed component contains a degenerate triangle")
            triangles.append(
                tuple(sorted(tuple(round(x, 7) for x in p) for p in triangle))
            )
    undirected = Counter(tuple(sorted(edge)) for edge in directed)
    if any(
        count != 2 or directed[a, b] != directed[b, a]
        for (a, b), count in undirected.items()
    ):
        raise ValueError("Printed component has open or inconsistently directed edges")
    if len(triangles) != len(set(triangles)) or _signed_volume(mesh) <= 0:
        raise ValueError("Printed component has duplicate faces or non-positive volume")
    if any(
        not math.isfinite(value)
        for face in mesh.faces
        for uv in face[2]
        for value in uv
    ):
        raise ValueError("Printed component contains a non-finite texture coordinate")
    if any(
        value < 0 or value > 1 for face in mesh.faces for uv in face[2] for value in uv
    ):
        raise ValueError(
            "Printed component texture coordinates leave the source canvas"
        )


def _median_rgb(pixels, fallback):
    if not pixels:
        return fallback
    return tuple(
        sorted(pixel[channel] for pixel in pixels)[len(pixels) // 2]
        for channel in range(3)
    )


def _component_mesh(component, facing, canvas, art_key, images, part_index):
    outline = _contour(component)
    outline, triangles = _triangulate(outline)
    cells = set(component)
    # Coverage 9 is the lowest tested simple-contour threshold; the full RGBA print retains softer interior edge pixels.
    boundary_cells = {
        (x, y)
        for x, y in cells
        if any(
            neighbor not in cells
            for neighbor in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
    }
    color_pixels = [
        canvas.getpixel((x, y))[:3]
        for x, y in boundary_cells
        if canvas.getpixel((x, y))[3] >= 64
    ]
    edge_rgb = _median_rgb(color_pixels, (38, 93, 119))
    back_rgb = tuple(round(channel * 0.78) for channel in edge_rgb)
    edge_key = f"{PREFIX}{part_index}_edge"
    back_key = f"{PREFIX}{part_index}_back"
    images.setdefault(edge_key, Image.new("RGBA", (8, 8), edge_rgb + (255,)))
    images.setdefault(back_key, Image.new("RGBA", (8, 8), back_rgb + (255,)))

    front = [_wall_point(facing, u, v, FRONT_CLEARANCE) for u, v in outline]
    back = [_wall_point(facing, u, v, 0.0) for u, v in outline]
    front_uv = [_source_uv(u, v) for u, v in outline]
    mesh = Mesh()
    front_axis = 0 if facing == "E" else 1
    for a, b, c in triangles:
        n = _normal(front[a], front[b], front[c])
        if n[front_axis] <= 0:
            raise ValueError("Source print face does not point into the room")
        mesh.face(
            [front[a], front[b], front[c]],
            art_key,
            [front_uv[a], front_uv[b], front_uv[c]],
        )
    for a, b, c in triangles:
        mesh.face([back[c], back[b], back[a]], back_key, [(0.5, 0.5)] * 3)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face(
            [front[i], back[i], back[j], front[j]],
            edge_key,
            [(0.5, 0.5)] * 4,
        )
    _validate_component(mesh)
    wall_values = [point[front_axis] for point in back]
    if any(abs(value - WALL) > 1e-8 for value in wall_values):
        raise ValueError(
            "Rear printed surface does not contact the renderer wall plane"
        )
    if min(point[front_axis] for point in front) <= WALL:
        raise ValueError("Printed surface does not clear its supporting wall")
    return mesh, len(outline)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPRITES:
        return None
    props = {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    }
    spec = SPRITES[name]
    if props != PROPERTIES[name] or tuple(values) != spec["values"]:
        raise ValueError(f"Unexpected audited metadata or source packing for {name}")
    if _source_hash(values, image) != HASHES[name]:
        raise ValueError(f"Approved source image changed for {name}")
    if source_art is None or name not in source_art:
        raise ValueError(
            "The approved full source-art set is required for this wall print"
        )
    if (
        source_art[name][0] != values
        or source_art[name][1].tobytes() != image.tobytes()
    ):
        raise ValueError("Passed source art differs from the audited sprite")

    canvas = _canvas(values, image)
    art_key = PREFIX + name + "_print"
    images.setdefault(art_key, canvas.copy())
    components = _components(canvas)
    if len(components) != 5:
        raise ValueError(
            f"Expected five separate drops/splash components, found {len(components)}"
        )

    result = Mesh()
    contour_vertices = 0
    for index, component in enumerate(components):
        part, contour_count = _component_mesh(
            component, props["Facing"], canvas, art_key, images, index
        )
        contour_vertices += contour_count
        result.faces.extend(part.faces)

    if result.triangles() > 5000:
        raise ValueError(f"{name} exceeds 5000 triangles")
    if not math.isfinite(_signed_volume(result)) or _signed_volume(result) <= 0:
        raise ValueError("Complete emoji print has non-positive volume")
    return result, (
        f"Five separate, finite water-drop/splash print pieces with source-contoured front faces, "
        f"opaque backs, closed sampled-color edges, and rear faces bearing on the {props['Facing']} wall; "
        f"{contour_vertices} contour vertices and {result.triangles()} triangles"
    )
