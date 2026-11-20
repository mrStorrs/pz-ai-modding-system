"""Finite, source-contoured wall fixture for robin_light_45."""

from collections import Counter

from PIL import Image

from model_geometry import Mesh


PREFIX = "estate_robin_light_45_"
DEPTH = 0.035
FRONT_Y = -0.5 + DEPTH
PRINT_EXPOSURE = 1.25


def _world(px, py, y):
    u, v = px + 69.0, py + 43.0
    x = (u - 64.0) / 64.0 + y
    z = (224.0 + 32.0 * (x + y) - v) / 78.383666
    return x, y, z


def _runs(mask):
    result = []
    for row in mask:
        intervals = []
        start = None
        for x, value in enumerate(list(row) + [False]):
            if value and start is None:
                start = x
            elif not value and start is not None:
                intervals.append((start, x))
                start = None
        result.append(intervals)
    return result


def _surface_patches(mask):
    runs = _runs(mask)
    patches = []
    for y, row in enumerate(runs):
        for x0, x1 in row:
            top_edges = (
                {edge for interval in runs[y - 1] for edge in interval} if y else set()
            )
            bottom_edges = (
                {edge for interval in runs[y + 1] for edge in interval}
                if y + 1 < len(runs)
                else set()
            )
            top = sorted({x0, x1, *(x for x in top_edges if x0 < x < x1)})
            bottom = sorted({x0, x1, *(x for x in bottom_edges if x0 < x < x1)})
            boundary = (
                [(x, y) for x in top]
                + [(x1, y + 1)]
                + [(x, y + 1) for x in reversed(bottom[:-1])]
                + [(x0, y)]
            )
            compact = []
            for point in boundary:
                if not compact or point != compact[-1]:
                    compact.append(point)
            if compact[0] == compact[-1]:
                compact.pop()
            patches.append((compact, ((x0 + x1) / 2, y + 0.5)))
    return patches


def _edge_key(a, b):
    return tuple(sorted((a, b)))


def _normal(points):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    return (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )


def _texture_uv(px, py, size):
    return (
        min(1.0, max(0.0, (px - 0.5) / max(1, size[0] - 1))),
        min(1.0, max(0.0, (py - 0.5) / max(1, size[1] - 1))),
    )


def _feature_image(images, key, rgb):
    name = PREFIX + key
    if name not in images:
        images[name] = Image.new("RGBA", (4, 4), (*rgb, 255))
    return name


def _hole_count(mask):
    height, width = len(mask), len(mask[0])
    seen = set()
    holes = 0
    for y in range(height):
        for x in range(width):
            if mask[y][x] or (x, y) in seen:
                continue
            stack = [(x, y)]
            seen.add((x, y))
            touches_edge = False
            while stack:
                cx, cy = stack.pop()
                touches_edge |= cx in (0, width - 1) or cy in (0, height - 1)
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if (
                        0 <= nx < width
                        and 0 <= ny < height
                        and not mask[ny][nx]
                        and (nx, ny) not in seen
                    ):
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            holes += not touches_edge
    return holes


def _regularize_pixel_joints(image):
    mask = [
        [image.getpixel((x, y))[3] > 0 for x in range(image.width)]
        for y in range(image.height)
    ]

    # Three alpha=1 charcoal flecks are isolated from the fixture and read as
    # cast-shadow residue rather than supported structure.
    seen = set()
    for y in range(image.height):
        for x in range(image.width):
            if not mask[y][x] or (x, y) in seen:
                continue
            stack = [(x, y)]
            seen.add((x, y))
            component = []
            while stack:
                cx, cy = stack.pop()
                component.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if (
                        0 <= nx < image.width
                        and 0 <= ny < image.height
                        and mask[ny][nx]
                        and (nx, ny) not in seen
                    ):
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            if len(component) == 1:
                cx, cy = component[0]
                r, g, b, alpha = image.getpixel((cx, cy))
                if alpha <= 1 and max(r, g, b) < 64:
                    mask[cy][cx] = False

    face = image.copy().convert("RGBA")
    bridges = []
    baseline_holes = _hole_count(mask)
    while True:
        candidates = []
        for y in range(image.height - 1):
            for x in range(image.width - 1):
                cells = (mask[y][x], mask[y][x + 1], mask[y + 1][x], mask[y + 1][x + 1])
                if cells not in (
                    (False, True, True, False),
                    (True, False, False, True),
                ):
                    continue
                if cells[0]:
                    empty = ((x + 1, y), (x, y + 1))
                else:
                    empty = ((x, y), (x + 1, y + 1))
                for px, py in empty:
                    trial = [row[:] for row in mask]
                    trial[py][px] = True
                    holes = _hole_count(trial)
                    neighbors = [
                        (qx, qy)
                        for qx, qy in (
                            (px + dx, py + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
                        )
                        if 0 <= qx < image.width
                        and 0 <= qy < image.height
                        and mask[qy][qx]
                    ]
                    candidates.append(
                        (holes != baseline_holes, -len(neighbors), py, px, holes)
                    )
        if not candidates:
            break
        _changes_holes, _neighbor_score, py, px, holes = min(candidates)
        if len(bridges) >= 64:
            raise ValueError("Too many diagonal alpha joints to regularize safely")
        neighbors = [
            (qx, qy)
            for qx, qy in ((px + dx, py + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            if 0 <= qx < image.width and 0 <= qy < image.height and mask[qy][qx]
        ]
        nearest = min(neighbors, key=lambda p: (p[0] - px) ** 2 + (p[1] - py) ** 2)
        color = image.getpixel(nearest)
        mask[py][px] = True
        face.putpixel((px, py), (color[0], color[1], color[2], 255))
        bridges.append((px, py))
        if holes < baseline_holes:
            raise ValueError("A diagonal bridge closed an observed aperture")

    for py in range(face.height):
        for px in range(face.width):
            r, g, b, alpha = face.getpixel((px, py))
            if alpha:
                face.putpixel(
                    (px, py),
                    (
                        min(255, round(r * PRINT_EXPOSURE)),
                        min(255, round(g * PRINT_EXPOSURE)),
                        min(255, round(b * PRINT_EXPOSURE)),
                        alpha,
                    ),
                )
    return mask, face, bridges


def _extrude_edge(mesh, a, b, material):
    pa = _world(*a, FRONT_Y)
    pb = _world(*b, FRONT_Y)
    qa = _world(*a, -0.5)
    qb = _world(*b, -0.5)
    mesh.face([pb, pa, qa, qb], material)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "Estate 39" or name != "robin_light_45":
        return None
    if tuple(values) != (902, 899, 45, 86, 69, 43, 128, 256):
        raise ValueError("Unexpected robin_light_45 atlas packing")
    if props.get("Facing") != "S" or props.get("MoveType") != "WallObject":
        raise ValueError("Unexpected robin_light_45 placement metadata")
    if image.size != (45, 86):
        raise ValueError("Expected original 45x86 cropped artwork")

    mask, face_image, bridges = _regularize_pixel_joints(image)
    patches = _surface_patches(mask)
    mesh = Mesh()
    front_key = PREFIX + "front_source"
    images[front_key] = face_image

    # Preserve each opaque pixel island and alpha-defined aperture as a true
    # finite shell. Horizontal patches merge adjacent pixels without T-joints.
    front_edges = Counter()
    front_edge_directions = {}
    for boundary, center in patches:
        front_center = _world(*center, FRONT_Y)
        rear_center = _world(*center, -0.5)
        front_vertices = [_world(x, y, FRONT_Y) for x, y in boundary]
        rear_vertices = [_world(x, y, -0.5) for x, y in boundary]
        front_uv = [_texture_uv(x, y, image.size) for x, y in boundary]
        center_uv = _texture_uv(*center, image.size)
        if len(boundary) == 4:
            mesh.face(front_vertices, front_key, front_uv)
            mesh.face(list(reversed(rear_vertices)), PREFIX + "rear_case")
        else:
            for i in range(len(boundary)):
                j = (i + 1) % len(boundary)
                mesh.face(
                    [front_center, front_vertices[i], front_vertices[j]],
                    front_key,
                    [center_uv, front_uv[i], front_uv[j]],
                )
                mesh.face(
                    [rear_center, rear_vertices[j], rear_vertices[i]],
                    PREFIX + "rear_case",
                )
        for a, b in zip(boundary, boundary[1:] + boundary[:1]):
            edge = _edge_key(a, b)
            front_edges[edge] += 1
            front_edge_directions.setdefault(edge, (a, b))

    rim_color = (79, 126, 121)
    back_color = (39, 43, 42)
    rim_key = _feature_image(images, "edge_finish", rim_color)
    _feature_image(images, "rear_case", back_color)
    for edge, count in front_edges.items():
        if count != 1:
            continue
        _extrude_edge(mesh, *front_edge_directions[edge], rim_key)

    triangles = mesh.triangles()
    if triangles > 5000:
        raise ValueError(f"triangle budget exceeded: {triangles}")
    return mesh, (
        "Exact alpha-contoured, 35 mm deep S-facing wall fixture; the source's "
        "opaque grille/pictogram/lettering remains sampled on the finite face, "
        "and its transparent interior gaps are modeled as real apertures. "
        f"Source-lit finish exposure {PRINT_EXPOSURE:.2f}x; "
        f"{len(patches)} front patches; {len(bridges)} subpixel frame/grille joints "
        f"regularized; {triangles} triangles; rear rests at y=-0.5."
    )
