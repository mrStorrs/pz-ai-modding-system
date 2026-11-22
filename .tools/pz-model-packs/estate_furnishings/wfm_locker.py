"""Source-shaped, wall-supported fox mask for Estate 39 WFM sprites."""

import hashlib
import math
from collections import defaultdict

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = ("robin_decoration01_12", "robin_decoration01_13")
CAMERA_K = 78.383666
FRONT = -0.46875
WALL = -0.5
ALPHA_CUTOFF = 96
CONTOUR_TOLERANCE = 0.55
TEXTURE_PADDING = 6


def _alpha_mask(image, cutoff):
    alpha = image.getchannel("A")
    return [
        [alpha.getpixel((x, y)) >= cutoff for x in range(image.width)]
        for y in range(image.height)
    ]


def _components(mask):
    height, width = len(mask), len(mask[0])
    seen = [[False] * width for _ in range(height)]
    result = []
    for y in range(height):
        for x in range(width):
            if not mask[y][x] or seen[y][x]:
                continue
            points = [(x, y)]
            seen[y][x] = True
            for x0, y0 in points:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x0 + dx, y0 + dy
                    if (
                        0 <= nx < width
                        and 0 <= ny < height
                        and mask[ny][nx]
                        and not seen[ny][nx]
                    ):
                        seen[ny][nx] = True
                        points.append((nx, ny))
            result.append(points)
    return sorted(result, key=len, reverse=True)


def _bridge_diagonal_contacts(mask, image):
    alpha = image.getchannel("A")
    while True:
        additions = set()
        for y in range(image.height - 1):
            for x in range(image.width - 1):
                nw, ne = mask[y][x], mask[y][x + 1]
                sw, se = mask[y + 1][x], mask[y + 1][x + 1]
                if nw and se and not ne and not sw:
                    choices = ((x + 1, y), (x, y + 1))
                elif ne and sw and not nw and not se:
                    choices = ((x, y), (x + 1, y + 1))
                else:
                    continue
                additions.add(
                    max(choices, key=lambda p: (alpha.getpixel(p), -p[1], -p[0]))
                )
        if not additions:
            return mask
        for x, y in additions:
            mask[y][x] = True


def _inset_front_mask(mask, facing):
    du = round(64 * (WALL - FRONT) * (1 if facing == "E" else -1))
    dv = round(32 * (WALL - FRONT))
    height, width = len(mask), len(mask[0])
    return [
        [
            mask[y][x]
            and 0 <= x + du < width
            and 0 <= y + dv < height
            and mask[y + dv][x + du]
            for x in range(width)
        ]
        for y in range(height)
    ]


def _outline(mask):
    height, width = len(mask), len(mask[0])
    edges = set()
    for y in range(height):
        for x in range(width):
            if not mask[y][x]:
                continue
            if y == 0 or not mask[y - 1][x]:
                edges.add(((x, y), (x + 1, y)))
            if x == width - 1 or not mask[y][x + 1]:
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if y == height - 1 or not mask[y + 1][x]:
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or not mask[y][x - 1]:
                edges.add(((x, y + 1), (x, y)))

    directions = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}
    outgoing = defaultdict(list)
    for start, end in edges:
        outgoing[start].append(end)
    unused = set(edges)
    loops = []
    while unused:
        first = min(unused, key=lambda edge: (edge[0][1], edge[0][0], edge[1]))
        start, current = first
        previous = start
        loop = [start]
        unused.remove(first)
        remaining = len(edges)
        while current != start and remaining:
            loop.append(current)
            remaining -= 1
            options = [
                (current, candidate)
                for candidate in outgoing[current]
                if (current, candidate) in unused
            ]
            if not options:
                break
            old_direction = directions[
                (current[0] - previous[0], current[1] - previous[1])
            ]

            def turn_order(edge):
                new_direction = directions[
                    (edge[1][0] - edge[0][0], edge[1][1] - edge[0][1])
                ]
                turn = (new_direction - old_direction) % 4
                return ({1: 0, 0: 1, 3: 2, 2: 3}[turn], edge[1][1], edge[1][0])

            chosen = min(options, key=turn_order)
            unused.remove(chosen)
            previous, current = chosen
        if current == start and len(loop) >= 4:
            loops.append(loop)
    if not loops:
        raise ValueError("No closed silhouette contour")
    return max(loops, key=lambda loop: abs(_area(loop)))


def _area(points):
    return (
        sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        / 2
    )


def _simplify(points, tolerance):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    distances = [
        abs(dx * (a[1] - point[1]) - (a[0] - point[0]) * dy) / length
        if length
        else math.dist(a, point)
        for point in points[1:-1]
    ]
    if not distances:
        return [a, b]
    split = max(range(len(distances)), key=distances.__getitem__) + 1
    if distances[split - 1] <= tolerance:
        return [a, b]
    return _simplify(points[: split + 1], tolerance)[:-1] + _simplify(
        points[split:], tolerance
    )


def _simplify_closed(points, tolerance):
    pair = max(
        ((i, j) for i in range(len(points)) for j in range(i + 1, len(points))),
        key=lambda ij: math.dist(points[ij[0]], points[ij[1]]),
    )
    first, last = pair
    a = points[first : last + 1]
    b = points[last:] + points[: first + 1]
    return _simplify(a, tolerance)[:-1] + _simplify(b, tolerance)[:-1]


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _inside_triangle(point, a, b, c):
    return (
        _cross(a, b, point) >= -1e-8
        and _cross(b, c, point) >= -1e-8
        and _cross(c, a, point) >= -1e-8
    )


def _triangulate(points):
    ring = list(points)
    if _area(ring) < 0:
        ring.reverse()
    active = list(range(len(ring)))
    triangles = []
    while len(active) > 3:
        for position, current in enumerate(active):
            before = active[position - 1]
            after = active[(position + 1) % len(active)]
            a, b, c = ring[before], ring[current], ring[after]
            if _cross(a, b, c) <= 1e-8:
                continue
            if any(
                _inside_triangle(ring[other], a, b, c)
                for other in active
                if other not in (before, current, after)
            ):
                continue
            triangles.append((before, current, after))
            del active[position]
            break
        else:
            collinear = [
                (
                    abs(
                        _cross(
                            ring[active[i - 1]],
                            ring[index],
                            ring[active[(i + 1) % len(active)]],
                        )
                    ),
                    i,
                )
                for i, index in enumerate(active)
            ]
            amount, position = min(collinear)
            if amount > 1e-7:
                raise ValueError("Could not ear-clip source mask contour")
            del active[position]
    if len(active) != 3 or _cross(*(ring[i] for i in active)) <= 1e-8:
        raise ValueError("Degenerate final mask triangle")
    triangles.append(tuple(active))
    return ring, triangles


def _surface_depth(u, v, width, height):
    def gaussian(cx, cy, rx, ry):
        return math.exp(-(((u - cx) / rx) ** 2) - ((v - cy) / ry) ** 2)

    face = 0.046 * gaussian(24.5, 40.5, 14.0, 18.0)
    cheeks = 0.012 * (gaussian(17.5, 39.0, 5.0, 7.0) + gaussian(31.5, 39.0, 5.0, 7.0))
    muzzle = 0.018 * gaussian(24.5, 51.0, 5.0, 7.0)
    nose = 0.026 * gaussian(24.5, 55.0, 2.7, 2.5)

    ear_relief = 0.0
    for cx, cy in ((13.0, 14.0), (36.0, 12.0)):
        radius = math.sqrt(((u - cx) / 7.0) ** 2 + ((v - cy) / 11.0) ** 2)
        ear_relief += 0.020 * math.exp(-(((radius - 0.72) / 0.30) ** 2))
        ear_relief -= 0.004 * math.exp(-((radius / 0.48) ** 2))

    ornament = 0.008 * (
        gaussian(4.0, 51.0, 3.5, 10.0) + gaussian(45.0, 48.0, 3.5, 10.0)
    )
    return 0.7 * (0.003 + face + cheeks + muzzle + nose + ear_relief + ornament)


def _front_point(pixel, values, facing, depth):
    u, v = pixel
    full_u = values[4] + u
    full_v = values[5] + v
    if facing == "E":
        y = FRONT + 1.0 - full_u / 64.0
        z = (224.0 + 32.0 * (FRONT + y) - full_v) / CAMERA_K
        x = FRONT + depth
    else:
        x = FRONT - 1.0 + full_u / 64.0
        z = (224.0 + 32.0 * (x + FRONT) - full_v) / CAMERA_K
        y = FRONT + depth
    if facing == "E":
        y += depth
    else:
        x += depth
    return (x, y, z + 64.0 * depth / CAMERA_K)


def _source_finish(image, base):
    pad = TEXTURE_PADDING
    out = Image.new(
        "RGBA", (image.width + 2 * pad, image.height + 2 * pad), (*base, 255)
    )
    source = image.load()
    dest = out.load()
    br, bg, bb = base
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, alpha = source[x, y]
            inverse = 255 - alpha
            dest[x + pad, y + pad] = (
                (r * alpha + br * inverse + 127) // 255,
                (g * alpha + bg * inverse + 127) // 255,
                (b * alpha + bb * inverse + 127) // 255,
                255,
            )
    return out


def _sample_colors(image):
    cream, edge = [], []
    px = image.load()
    alpha = image.getchannel("A").load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b = px[x, y][:3]
            a = alpha[x, y]
            if a >= 192 and r > 170 and g > 150 and b > 135 and r - b < 85:
                cream.append((r, g, b))
            if a >= 160 and r < 125 and g < 90 and b < 70:
                edge.append((r, g, b))
    if not cream or not edge:
        raise ValueError("Source lacks expected cream mask and dark painted outline")
    cream.sort()
    edge.sort()
    return cream[len(cream) // 2], edge[len(edge) // 2]


def _swatch(color, seed):
    image = Image.new("RGBA", (16, 16))
    digest = hashlib.sha256(seed.encode()).digest()
    for y in range(16):
        for x in range(16):
            variation = digest[(y * 16 + x) % len(digest)] % 3 - 1
            image.putpixel(
                (x, y),
                tuple(max(0, min(255, c + variation)) for c in color) + (255,),
            )
    return image


def _uv_for_world(point, values, image):
    x, y, z = point
    source_u = 64.0 + 64.0 * (x - y) - values[4]
    source_v = 224.0 + 32.0 * (x + y) - CAMERA_K * z - values[5]
    return (
        (source_u + TEXTURE_PADDING - 0.5) / (image.width + 2 * TEXTURE_PADDING - 1),
        (source_v + TEXTURE_PADDING - 0.5) / (image.height + 2 * TEXTURE_PADDING - 1),
    )


def _back_point(point, values, facing, depth):
    x, y, z = _front_point(point, values, facing, depth)
    offset = WALL - FRONT
    return (x + offset, y, z) if facing == "E" else (x, y + offset, z)


def _inner_finish(image, cream):
    interior = Image.new("RGBA", image.size)
    for v in range(image.height):
        for u in range(image.width):
            relief = _surface_depth(u, v, *image.size)
            grain = math.sin(u * 1.51 - v * 0.84) * 0.016
            tint = 0.81 - relief * 4.2 + grain
            interior.putpixel((u, v), (*(round(c * tint) for c in cream), 255))
    return _source_finish(interior, cream)


def _render_mesh(image, values, props, name, images):
    facing = props.get("Facing")
    if facing not in ("E", "S"):
        raise ValueError(f"Unexpected facing for {name}: {facing!r}")
    source_mask = _alpha_mask(image, ALPHA_CUTOFF)
    mask = _bridge_diagonal_contacts(_inset_front_mask(source_mask, facing), image)
    components = []
    for points in _components(mask):
        if len(points) < 12:
            continue
        part_mask = [[False] * image.width for _ in range(image.height)]
        for x, y in points:
            part_mask[y][x] = True
        outline = _simplify_closed(_outline(part_mask), CONTOUR_TOLERANCE)
        if len(outline) < 4:
            raise ValueError("Mask contour simplified below the required detail level")
        outline, triangles = _triangulate(outline)
        components.append((len(points), outline, triangles))
    if not components:
        raise ValueError("No physical mask components found in source art")

    front_key = f"estate_wfm_locker_front_{name}"
    back_key = f"estate_wfm_locker_back_{name}"
    edge_key = f"estate_wfm_locker_edge_{name}"
    cream, edge_color = _sample_colors(image)
    if front_key not in images:
        images[front_key] = _source_finish(image, cream)
    if back_key not in images:
        images[back_key] = _inner_finish(image, cream)
    if edge_key not in images:
        images[edge_key] = _swatch(edge_color, edge_key)

    mesh = Mesh()
    size = image.size
    component_count = len(components)
    for _, outline, triangles in components:
        front_ring = [
            _front_point(p, values, facing, _surface_depth(*p, *size)) for p in outline
        ]
        back_ring = [
            _back_point(p, values, facing, 0.22 * _surface_depth(*p, *size))
            for p in outline
        ]

        for a, b, c in triangles:
            pa, pb, pc = outline[a], outline[b], outline[c]
            center = ((pa[0] + pb[0] + pc[0]) / 3, (pa[1] + pb[1] + pc[1]) / 3)
            pcen = _front_point(center, values, facing, _surface_depth(*center, *size))
            uvs = [
                _uv_for_world(front_ring[index], values, image) for index in (a, b, c)
            ]
            uv_center = _uv_for_world(pcen, values, image)
            for points, texcoords in (
                ([front_ring[a], front_ring[b], pcen], [uvs[0], uvs[1], uv_center]),
                ([front_ring[b], front_ring[c], pcen], [uvs[1], uvs[2], uv_center]),
                ([front_ring[c], front_ring[a], pcen], [uvs[2], uvs[0], uv_center]),
            ):
                mesh.face(points, front_key, texcoords)

            inner_center = _back_point(
                center, values, facing, 0.85 * _surface_depth(*center, *size)
            )
            for i, j, uv_i, uv_j in (
                (b, a, uvs[1], uvs[0]),
                (c, b, uvs[2], uvs[1]),
                (a, c, uvs[0], uvs[2]),
            ):
                mesh.face(
                    [back_ring[i], back_ring[j], inner_center],
                    back_key,
                    [uv_i, uv_j, uv_center],
                )

        for i, p in enumerate(outline):
            j = (i + 1) % len(outline)
            # The winding closes the front boundary and points the edge outward.
            mesh.face([front_ring[i], back_ring[i], back_ring[j]], edge_key)
            mesh.face([front_ring[i], back_ring[j], front_ring[j]], edge_key)

    mesh.smooth({front_key})
    for index, (points, material, _) in enumerate(mesh.faces):
        if material != front_key:
            continue
        first = tuple(points[1][axis] - points[0][axis] for axis in range(3))
        second = tuple(points[2][axis] - points[0][axis] for axis in range(3))
        normal = (
            first[1] * second[2] - first[2] * second[1],
            first[2] * second[0] - first[0] * second[2],
            first[0] * second[1] - first[1] * second[0],
        )
        length = math.sqrt(sum(value * value for value in normal))
        flat = tuple(value / length for value in normal)
        if any(
            sum(flat[axis] * candidate[axis] for axis in range(3)) <= 0
            for candidate in mesh.face_normals[index]
        ):
            mesh.face_normals[index] = [flat, flat, flat]
    return mesh, component_count, front_key, back_key, edge_key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    mesh, components, _, _, _ = _render_mesh(image, values, props, name, images)
    description = (
        f"Closed curved fox-mask shell with {components} source-connected silhouette part(s), "
        "source-shaped ears, cheek/muzzle/nose relief, "
        "painted source detail, recessed molded interior and dark source-sampled edge; rear rim "
        "contacts the facing-specific wall plane"
    )
    return mesh, description
