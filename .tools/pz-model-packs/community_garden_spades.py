"""Build the two source-defined standing spades as joined physical parts."""

from collections import defaultdict
import math
import statistics

from PIL import Image
from model_geometry import Mesh

OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {"DylansGardenStuff01_36": "left", "DylansGardenStuff01_37": "right"}
K = 78.383666
CONTOUR_TOLERANCE = 0.55
PART_ROWS = {
    "grip": (0, 23),
    "wood": (23, 46),
    "shaft": (46, 68),
    "blade": (68, 101),
}
PART_THICKNESS = {"grip": 0.050, "wood": 0.044, "shaft": 0.025, "blade": 0.026}
PART_FRONT_DEPTH = {"grip": 0.0, "wood": 0.0, "shaft": 0.0, "blade": 0.0}
SOURCE_Z_PER_PIXEL = 1.133 / 101
SOURCE_SUM_PER_PIXEL = (1 - K * SOURCE_Z_PER_PIXEL) / 32
CAMERA_NORMAL = (0.687, 0.687, 0.232)
CAMERA_LENGTH = math.sqrt(sum(value * value for value in CAMERA_NORMAL))
CAMERA_NORMAL = tuple(value / CAMERA_LENGTH for value in CAMERA_NORMAL)
SOURCE_BASE_Y = 100
BASE_Z = CAMERA_NORMAL[2] * PART_THICKNESS["blade"]


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])


def _area2(loop):
    return sum(
        loop[i][0] * loop[(i + 1) % len(loop)][1]
        - loop[(i + 1) % len(loop)][0] * loop[i][1]
        for i in range(len(loop))
    )


def _segment_distance(point, start, end):
    dx, dy = end[0] - start[0], end[1] - start[1]
    length2 = dx * dx + dy * dy
    if length2 < 1e-16:
        return math.dist(point, start)
    t = max(
        0.0,
        min(1.0, ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy) / length2),
    )
    return math.hypot(point[0] - start[0] - t * dx, point[1] - start[1] - t * dy)


def _rdp(points, tolerance):
    if len(points) <= 2:
        return points
    i = max(
        range(1, len(points) - 1),
        key=lambda n: _segment_distance(points[n], points[0], points[-1]),
    )
    if _segment_distance(points[i], points[0], points[-1]) <= tolerance:
        return [points[0], points[-1]]
    return _rdp(points[: i + 1], tolerance)[:-1] + _rdp(points[i:], tolerance)


def _simplify_closed(loop, tolerance):
    first, opposite = max(
        ((i, j) for i in range(len(loop)) for j in range(i + 1, len(loop))),
        key=lambda pair: math.dist(loop[pair[0]], loop[pair[1]]),
    )
    arcs = (loop[first : opposite + 1], loop[opposite:] + loop[: first + 1])
    simplified = _rdp(arcs[0], tolerance)[:-1] + _rdp(arcs[1], tolerance)[:-1]
    error = max(
        min(
            _segment_distance(
                point, simplified[i], simplified[(i + 1) % len(simplified)]
            )
            for i in range(len(simplified))
        )
        for point in loop
    )
    if error > tolerance + 1e-8:
        raise ValueError(f"Contour simplification error {error:.3f}px")
    return simplified, error


def _mask_loops(mask):
    height, width = len(mask), len(mask[0])
    edges = []
    for y, row in enumerate(mask):
        for x, active in enumerate(row):
            if not active:
                continue
            if y == 0 or not mask[y - 1][x]:
                edges.append(((x, y), (x + 1, y)))
            if x + 1 == width or not row[x + 1]:
                edges.append(((x + 1, y), (x + 1, y + 1)))
            if y + 1 == height or not mask[y + 1][x]:
                edges.append(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or not row[x - 1]:
                edges.append(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for a, b in edges:
        outgoing[a].append(b)
    loops = []
    while outgoing:
        start = min(outgoing)
        point = start
        loop = [start]
        while True:
            ends = outgoing.get(point)
            if not ends:
                raise ValueError("Mask contour does not close")
            following = ends.pop(0)
            if not ends:
                del outgoing[point]
            point = following
            if point == start:
                break
            loop.append(point)
            if len(loop) > len(edges):
                raise ValueError("Mask contour exceeded its edge count")
        loops.append(loop)
    return loops


def _point_in_triangle(p, a, b, c):
    values = (_cross(a, b, p), _cross(b, c, p), _cross(c, a, p))
    return all(value >= -1e-9 for value in values) or all(
        value <= 1e-9 for value in values
    )


def _triangulate(loop):
    if _area2(loop) < 0:
        loop = list(reversed(loop))
    keep = [
        i
        for i, p in enumerate(loop)
        if abs(_cross(loop[i - 1], p, loop[(i + 1) % len(loop)])) > 1e-9
    ]
    points = [loop[i] for i in keep]
    if len(points) < 3:
        raise ValueError("Degenerate polygon")
    vertices = list(range(len(points)))
    triangles = []
    while len(vertices) > 3:
        ear = None
        for j, current in enumerate(vertices):
            previous, following = vertices[j - 1], vertices[(j + 1) % len(vertices)]
            a, b, c = points[previous], points[current], points[following]
            if _cross(a, b, c) <= 1e-9:
                continue
            if any(
                _point_in_triangle(points[k], a, b, c)
                for k in vertices
                if k not in (previous, current, following)
            ):
                continue
            ear = j
            triangles.append((points[previous], points[current], points[following]))
            break
        if ear is None:
            raise ValueError("Could not triangulate source part contour")
        del vertices[ear]
    triangles.append(tuple(points[i] for i in vertices))
    return triangles


def _ray_intersections(loop, center, theta):
    direction = (math.cos(theta), math.sin(theta))
    hits = []
    for a, b in zip(loop, loop[1:] + loop[:1]):
        edge = (b[0] - a[0], b[1] - a[1])
        q = (a[0] - center[0], a[1] - center[1])
        den = direction[0] * edge[1] - direction[1] * edge[0]
        if abs(den) < 1e-10:
            continue
        radius = (q[0] * edge[1] - q[1] * edge[0]) / den
        t = (q[0] * direction[1] - q[1] * direction[0]) / den
        if radius >= -1e-8 and -1e-8 <= t <= 1 + 1e-8:
            hits.append(radius)
    return sorted(hits)


def _ring_samples(outer, inner, count=24):
    center = (
        sum(x for x, _ in inner) / len(inner),
        sum(y for _, y in inner) / len(inner),
    )
    result_outer, result_inner = [], []
    for index in range(count):
        theta = index * math.tau / count
        a, b = _ray_intersections(outer, center, theta), _ray_intersections(
            inner, center, theta
        )
        if not a or not b:
            raise ValueError("D-grip hole cannot be ray-sampled")
        result_outer.append(
            (center[0] + max(a) * math.cos(theta), center[1] + max(a) * math.sin(theta))
        )
        result_inner.append(
            (center[0] + min(b) * math.cos(theta), center[1] + min(b) * math.sin(theta))
        )
    return result_outer, result_inner


def _uv(x, y, width, height):
    return max(0.0, min(1.0, (x - 0.5) / (width - 1))), max(
        0.0, min(1.0, (y - 0.5) / (height - 1))
    )


def _front_point(name, values, point, depth):
    ox, oy = values[4], values[5]
    floor_v = oy + SOURCE_BASE_Y
    sum_xy = (floor_v - 224 + K * BASE_Z) / 32 + SOURCE_SUM_PER_PIXEL * (
        point[1] - SOURCE_BASE_Y
    )
    screen_u = ox + point[0]
    diff_xy = (screen_u - 64) / 64
    x, y = (sum_xy + diff_xy) * 0.5, (sum_xy - diff_xy) * 0.5
    z = BASE_Z - SOURCE_Z_PER_PIXEL * (point[1] - SOURCE_BASE_Y)
    return (
        x + depth * CAMERA_NORMAL[0],
        y + depth * CAMERA_NORMAL[1],
        z + depth * CAMERA_NORMAL[2],
    )


def _back_point(front, thickness):
    return tuple(front[i] - thickness * CAMERA_NORMAL[i] for i in range(3))


def _inset_back(loop, margin):
    cx = sum(x for x, _ in loop) / len(loop)
    cy = sum(y for _, y in loop) / len(loop)
    min_x, max_x = min(x for x, _ in loop), max(x for x, _ in loop)
    min_y, max_y = min(y for _, y in loop), max(y for _, y in loop)
    sx = max(0.05, (max_x - min_x - 2 * margin) / max(1e-9, max_x - min_x))
    sy = max(0.05, (max_y - min_y - 2 * margin) / max(1e-9, max_y - min_y))
    return [(cx + (x - cx) * sx, cy + (y - cy) * sy + margin) for x, y in loop]


def _part_mask(source, part):
    width, height = source.size
    alpha = source.getchannel("A")
    y0, y1 = PART_ROWS[part]
    mask = [
        [y0 <= y < y1 and alpha.getpixel((x, y)) >= 128 for x in range(width)]
        for y in range(height)
    ]
    return mask


def _part_color(source, mask):
    colors = [
        source.getpixel((x, y))[:3]
        for y, row in enumerate(mask)
        for x, active in enumerate(row)
        if active
    ]
    if not colors:
        raise ValueError("Part has no source pixels")
    return tuple(
        round(statistics.median(color[channel] for color in colors))
        for channel in range(3)
    )


def _put(mesh, points, material, uv=None):
    mesh.face(points, material, uv)


def _compensated_front(source):
    normal_scale = math.sqrt(2 * SOURCE_Z_PER_PIXEL**2 + SOURCE_SUM_PER_PIXEL**2)
    normal = (
        SOURCE_Z_PER_PIXEL / normal_scale,
        SOURCE_Z_PER_PIXEL / normal_scale,
        SOURCE_SUM_PER_PIXEL / normal_scale,
    )
    light = (0.3, 0.4, 0.8660254)
    factor = 0.65 + 0.35 * max(0.0, sum(normal[i] * light[i] for i in range(3)))
    output = source.copy()
    clipped = opaque_channels = 0
    px = output.load()
    for y in range(output.height):
        for x in range(output.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            rgb = (r, g, b)
            clipped += sum(channel / factor > 255 for channel in rgb) if a >= 128 else 0
            opaque_channels += 3 if a >= 128 else 0
            px[x, y] = tuple(min(255, round(channel / factor)) for channel in rgb) + (
                a,
            )
    from nearest_pixels import nearest_pixels

    seeds = [
        (x, y)
        for y in range(source.height)
        for x in range(source.width)
        if source.getpixel((x, y))[3] >= 128
    ]
    nearest = nearest_pixels(seeds, source.width, source.height)
    for y in range(source.height):
        for x in range(source.width):
            if source.getpixel((x, y))[3] < 128:
                q = nearest[y * source.width + x]
                rgb = output.getpixel(q)[:3]
            else:
                rgb = output.getpixel((x, y))[:3]
            output.putpixel((x, y), rgb + (255,))
    return output, clipped / max(1, opaque_channels), factor


def _round_handle(name, values, source, images, part, mask):
    from projected_surface_finishes import finish_projected_surfaces
    import numpy as np

    rows = []
    for y, row in enumerate(mask):
        xs = [x for x, active in enumerate(row) if active]
        if xs:
            rows.append((y, (min(xs) + max(xs) + 1) / 2, (max(xs) - min(xs) + 1) / 2))
    selected = [rows[0], rows[len(rows) // 2], rows[-1]]
    centers = [
        np.array(_front_point(name, values, (x, y + 0.5), -PART_THICKNESS[part] / 2))
        for y, x, r in selected
    ]
    axis = centers[-1] - centers[0]
    axis /= np.linalg.norm(axis)
    a = np.array((1.0, -1.0, 0.0))
    a -= axis * (a @ axis)
    a /= np.linalg.norm(a)
    b = np.cross(axis, a)
    rings = []
    for index, ((y, x, r), center) in enumerate(zip(selected, centers)):
        # A finite overlap joins the separately closed grip, wood, socket and blade.
        center = center + axis * (-0.009 if index == 0 else 0.009 if index == 2 else 0)
        rings.append(
            [
                tuple(
                    center
                    + a * (r / (64 * math.sqrt(2)) * math.cos(i * math.tau / 12))
                    + b * (PART_THICKNESS[part] / 2 * math.sin(i * math.tau / 12))
                )
                for i in range(12)
            ]
        )
    key = f"community_spade_round_{name}_{part}"
    rgb = _part_color(source, mask)
    images[key] = Image.new("RGBA", (1, 1), rgb + (255,))
    m = Mesh()
    m.face(rings[0][::-1], key)
    for lo, hi in zip(rings, rings[1:]):
        for i in range(12):
            j = (i + 1) % 12
            m.face([lo[i], lo[j], hi[j], hi[i]], key)
    m.face(rings[-1], key)
    # The row order follows the artwork downward, so reverse the complete sweep.
    if _volume(m) < 0:
        m.faces = [(list(reversed(ps)), k, list(reversed(uv))) for ps, k, uv in m.faces]
    source_key = key + "_original"
    images[source_key] = source.copy()
    finish_projected_surfaces(
        m, source_key, {key}, values, images, texture_prefix=key, hidden_is_albedo=True
    )
    return m


def _make_simple_part(name, values, source, images, part, mask):
    if part in {"wood", "shaft"}:
        mesh = _round_handle(name, values, source, images, part, mask)
        return mesh, 0, 0, 0

    loops = _mask_loops(mask)
    if len(loops) != 1:
        raise ValueError(
            f"{name} {part} should have one outside contour, found {len(loops)}"
        )
    contour, contour_error = _simplify_closed(loops[0], CONTOUR_TOLERANCE)
    if _area2(contour) < 0:
        contour.reverse()
    front_key = f"community_garden_spade_front_{name}"
    back_key = f"community_garden_spade_{part}_back"
    if front_key not in images:
        images[front_key], _, _ = _compensated_front(source)
    if back_key not in images:
        color = _part_color(source, mask)
        images[back_key] = Image.new("RGBA", (8, 8), color + (255,))
    mesh = Mesh()
    depth = PART_FRONT_DEPTH[part]
    thickness = PART_THICKNESS[part]
    back_contour = _inset_back(
        contour,
        0.5 * abs(64 * CAMERA_NORMAL[0] - K * CAMERA_NORMAL[2]) * thickness + 0.25,
    )
    for triangle in _triangulate(contour):
        front = [_front_point(name, values, point, depth) for point in triangle]
        _put(mesh, front, front_key, [_uv(*point, *source.size) for point in triangle])
    for triangle in _triangulate(back_contour):
        back = [
            _back_point(_front_point(name, values, point, depth), thickness)
            for point in reversed(triangle)
        ]
        _put(mesh, back, back_key, [(0.5, 0.5)] * 3)
    for i, (a, b) in enumerate(zip(contour, contour[1:] + contour[:1])):
        ba, bb = back_contour[i], back_contour[(i + 1) % len(back_contour)]
        af, bf = _front_point(name, values, a, depth), _front_point(
            name, values, b, depth
        )
        ab, bback = _back_point(
            _front_point(name, values, ba, depth), thickness
        ), _back_point(_front_point(name, values, bb, depth), thickness)
        _put(mesh, [bf, af, ab, bback], back_key, [(0.5, 0.5)] * 4)
    return mesh, len(loops[0]), len(contour), contour_error


def _make_grip(name, values, source, images, mask):
    loops = _mask_loops(mask)
    if len(loops) != 2:
        raise ValueError(
            f"D-grip should preserve exactly one opening, found {len(loops)} contours"
        )
    outer = max(loops, key=lambda loop: abs(_area2(loop)))
    inner = min(loops, key=lambda loop: abs(_area2(loop)))
    if _area2(outer) < 0:
        outer.reverse()
    if _area2(inner) > 0:
        inner.reverse()
    outer, inner = _ring_samples(outer, inner)
    front_key = f"community_garden_spade_front_{name}"
    back_key = "community_garden_spade_grip_back"
    if front_key not in images:
        images[front_key], _, _ = _compensated_front(source)
    if back_key not in images:
        color = _part_color(source, mask)
        images[back_key] = Image.new("RGBA", (8, 8), color + (255,))
    mesh = Mesh()
    depth, thickness = PART_FRONT_DEPTH["grip"], PART_THICKNESS["grip"]
    margin = 0.5 * abs(64 * CAMERA_NORMAL[0] - K * CAMERA_NORMAL[2]) * thickness + 0.25
    back_outer = _inset_back(outer, margin)
    back_inner = _inset_back(inner, -margin)
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        quad = (outer[i], outer[j], inner[j], inner[i])
        front = [_front_point(name, values, point, depth) for point in quad]
        front_uv = [_uv(*point, *source.size) for point in quad]
        _put(mesh, [front[0], front[1], front[2]], front_key, front_uv[:3])
        _put(
            mesh,
            [front[0], front[2], front[3]],
            front_key,
            [front_uv[k] for k in (0, 2, 3)],
        )
        back_quad = (back_outer[i], back_outer[j], back_inner[j], back_inner[i])
        back = [
            _back_point(_front_point(name, values, point, depth), thickness)
            for point in back_quad
        ]
        _put(mesh, [back[2], back[1], back[0]], back_key, [(0.5, 0.5)] * 3)
        _put(mesh, [back[3], back[2], back[0]], back_key, [(0.5, 0.5)] * 3)
    for front_loop, back_loop, is_outer in (
        (outer, back_outer, True),
        (list(reversed(inner)), list(reversed(back_inner)), False),
    ):
        for i, (a, b) in enumerate(zip(front_loop, front_loop[1:] + front_loop[:1])):
            ba, bb = back_loop[i], back_loop[(i + 1) % len(back_loop)]
            af, bf = _front_point(name, values, a, depth), _front_point(
                name, values, b, depth
            )
            ab, bback = _back_point(
                _front_point(name, values, ba, depth), thickness
            ), _back_point(_front_point(name, values, bb, depth), thickness)
            side = [bf, af, ab, bback]
            _put(mesh, side, back_key, [(0.5, 0.5)] * 4)
    return mesh, len(outer)


def _volume(mesh):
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


def _build(name, values, source, images):
    meshes = []
    contour_stats = {}
    for part in ("grip", "wood", "shaft", "blade"):
        mask = _part_mask(source, part)
        if part == "grip":
            mesh, count = _make_grip(name, values, source, images, mask)
            contour_stats[part] = {
                "contours": 2,
                "outer_samples": count,
                "triangles": mesh.triangles(),
            }
        else:
            mesh, raw, simplified, error = _make_simple_part(
                name, values, source, images, part, mask
            )
            contour_stats[part] = {
                "raw_boundary_vertices": raw,
                "simplified_vertices": simplified,
                "max_error_px": error,
                "triangles": mesh.triangles(),
            }
        volume = _volume(mesh)
        if volume < 0:
            reversed_mesh = Mesh()
            for points, material, uv in mesh.faces:
                reversed_mesh.face(list(reversed(points)), material, list(reversed(uv)))
            mesh = reversed_mesh
            volume = _volume(mesh)
        if volume <= 0:
            raise ValueError(f"{name} {part} has nonpositive volume {volume}")
        meshes.append(mesh)
        contour_stats[part]["positive_volume"] = volume
    result = Mesh()
    for mesh in meshes:
        result.add(mesh)
    result.faces = [
        ([(x, y, 0.0 if z < 0.007 else z) for x, y, z in ps], key, uv)
        for ps, key, uv in result.faces
    ]
    if result.triangles() > 5000:
        raise ValueError(f"{name} exceeds 5,000 triangles: {result.triangles()}")
    low = min(
        point[2] for mesh in meshes for face, _, _ in mesh.faces for point in face
    )
    if low < -0.001 or low > 0.02:
        raise ValueError(f"{name} spade does not meet the floor: lowest z={low}")
    return result, contour_stats


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if (
        props.get("CustomName") != "Spade"
        or "IsLow" not in props
        or "BlocksPlacement" not in props
    ):
        raise ValueError(f"Unexpected spade metadata: {name}")
    if source_art is None or name not in source_art:
        raise ValueError("Exact source artwork is required")
    actual_values, source = source_art[name]
    if tuple(actual_values) != tuple(values) or source.size != image.size:
        raise ValueError("Source art/value mismatch")
    mesh, stats = _build(name, values, source, images)
    volume = sum(part["positive_volume"] for part in stats.values())
    _, clipped_fraction, light_factor = _compensated_front(source)
    return (
        mesh,
        f"Grounded, joined spade assembly with through-opening D grip, wood handle, steel shaft and shaped blade; {mesh.triangles()} triangles, positive component volume {volume:.6f}; front-light factor {light_factor:.4f}, clipped opaque channels {clipped_fraction:.2%}; component geometry: {stats!r}",
    )
