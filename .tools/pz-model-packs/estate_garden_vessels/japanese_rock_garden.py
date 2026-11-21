"""Finite, source-fitted rock and pebble assemblies for Estate 39 Ro-JRG."""

import math
from collections import defaultdict, deque

from PIL import Image

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = tuple(f"robin_garden02_{i}" for i in range(22))
ROUNDED_NAMES = {f"robin_garden02_{i}" for i in (2, 3, 6, 7, 9, 11, 13, 15, 16, 17, 18, 19, 20, 21)}
CAMERA_K = 78.383666
PIXEL_HEIGHT = CAMERA_K
ALPHA_THRESHOLD = 96
MIN_COMPONENT_PIXELS = 12
CONTOUR_TOLERANCE = 0.9
TEXTURE_PAD = 4
RAY = (1 / math.sqrt(2 + (64 / CAMERA_K) ** 2),) * 2 + (
    64 / CAMERA_K / math.sqrt(2 + (64 / CAMERA_K) ** 2),
)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def _scale(a, s):
    return tuple(x * s for x in a)


def _area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def _mask(image):
    alpha = image.getchannel("A")
    return [
        [alpha.getpixel((x, y)) >= ALPHA_THRESHOLD for x in range(image.width)]
        for y in range(image.height)
    ]


def _bridge_diagonals(mask, image):
    alpha = image.getchannel("A")
    h, w = len(mask), len(mask[0])
    while True:
        additions = set()
        for y in range(h - 1):
            for x in range(w - 1):
                nw, ne, sw, se = (
                    mask[y][x],
                    mask[y][x + 1],
                    mask[y + 1][x],
                    mask[y + 1][x + 1],
                )
                if nw and se and not ne and not sw:
                    options = ((x + 1, y), (x, y + 1))
                elif ne and sw and not nw and not se:
                    options = ((x, y), (x + 1, y + 1))
                else:
                    continue
                additions.add(
                    max(options, key=lambda p: (alpha.getpixel(p), -p[1], -p[0]))
                )
        if not additions:
            return mask
        for x, y in additions:
            mask[y][x] = True


def _components(mask):
    h, w = len(mask), len(mask[0])
    seen = [[False] * w for _ in range(h)]
    result = []
    for y in range(h):
        for x in range(w):
            if not mask[y][x] or seen[y][x]:
                continue
            points = [(x, y)]
            seen[y][x] = True
            for px, py in points:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = px + dx, py + dy
                    if (
                        0 <= nx < w
                        and 0 <= ny < h
                        and mask[ny][nx]
                        and not seen[ny][nx]
                    ):
                        seen[ny][nx] = True
                        points.append((nx, ny))
            if len(points) >= MIN_COMPONENT_PIXELS:
                result.append(points)
    return sorted(
        result, key=lambda ps: (-len(ps), min(p[1] for p in ps), min(p[0] for p in ps))
    )


def _outline(mask):
    h, w = len(mask), len(mask[0])
    edges = set()
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if y == 0 or not mask[y - 1][x]:
                edges.add(((x, y), (x + 1, y)))
            if x == w - 1 or not mask[y][x + 1]:
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if y == h - 1 or not mask[y + 1][x]:
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or not mask[y][x - 1]:
                edges.add(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for a, b in edges:
        outgoing[a].append(b)
    unused, loops = set(edges), []
    directions = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}
    while unused:
        first = min(unused, key=lambda e: (e[0][1], e[0][0], e[1]))
        start, current = first
        previous = start
        loop = [start]
        unused.remove(first)
        while current != start:
            loop.append(current)
            choices = [
                (current, p) for p in outgoing[current] if (current, p) in unused
            ]
            if not choices:
                break
            old = directions[(current[0] - previous[0], current[1] - previous[1])]

            def key(edge):
                new = directions[(edge[1][0] - edge[0][0], edge[1][1] - edge[0][1])]
                turn = (new - old) % 4
                return ({1: 0, 0: 1, 3: 2, 2: 3}[turn], edge[1][1], edge[1][0])

            chosen = min(choices, key=key)
            unused.remove(chosen)
            previous, current = chosen
        if current == start and len(loop) >= 4:
            loops.append(loop)
    if not loops:
        raise ValueError("source component has no closed outer contour")
    return max(loops, key=lambda p: abs(_area(p)))


def _simplify(points, tolerance):
    if len(points) <= 3:
        return points
    first, last = points[0], points[-1]
    dx, dy = last[0] - first[0], last[1] - first[1]
    length = math.hypot(dx, dy)
    distances = [
        abs(dx * (first[1] - p[1]) - (first[0] - p[0]) * dy) / length
        if length
        else math.dist(first, p)
        for p in points[1:-1]
    ]
    if not distances:
        return [first, last]
    split = max(range(len(distances)), key=distances.__getitem__) + 1
    if distances[split - 1] <= tolerance:
        return [first, last]
    return _simplify(points[: split + 1], tolerance)[:-1] + _simplify(
        points[split:], tolerance
    )


def _simplify_closed(points, tolerance):
    i, j = max(
        ((i, j) for i in range(len(points)) for j in range(i + 1, len(points))),
        key=lambda pair: math.dist(points[pair[0]], points[pair[1]]),
    )
    return (
        _simplify(points[i : j + 1], tolerance)[:-1]
        + _simplify(points[j:] + points[: i + 1], tolerance)[:-1]
    )


def _remove_collinear(points):
    ring = list(points)
    changed = True
    while changed and len(ring) > 3:
        changed = False
        kept = []
        for i, b in enumerate(ring):
            a, c = ring[i - 1], ring[(i + 1) % len(ring)]
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if abs(cross) < 1e-10:
                changed = True
            else:
                kept.append(b)
        if len(kept) >= 3:
            ring = kept
        else:
            break
    return ring


def _inside(p, a, b, c):
    def cr(x, y, z):
        return (y[0] - x[0]) * (z[1] - x[1]) - (y[1] - x[1]) * (z[0] - x[0])

    return cr(a, b, p) >= -1e-8 and cr(b, c, p) >= -1e-8 and cr(c, a, p) >= -1e-8


def _triangulate(poly):
    ring = list(poly)
    if _area(ring) < 0:
        ring.reverse()
    active, triangles = list(range(len(ring))), []
    while len(active) > 3:
        for at, current in enumerate(active):
            before, after = active[at - 1], active[(at + 1) % len(active)]
            a, b, c = ring[before], ring[current], ring[after]
            cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cross <= 1e-8:
                continue
            if any(
                _inside(ring[k], a, b, c)
                for k in active
                if k not in (before, current, after)
            ):
                continue
            triangles.append((before, current, after))
            del active[at]
            break
        else:
            position = min(
                range(len(active)),
                key=lambda k: abs(
                    (ring[active[k]][0] - ring[active[k - 1]][0])
                    * (ring[active[(k + 1) % len(active)]][1] - ring[active[k]][1])
                    - (ring[active[k]][1] - ring[active[k - 1]][1])
                    * (ring[active[(k + 1) % len(active)]][0] - ring[active[k]][0])
                ),
            )
            del active[position]
    triangles.append(tuple(active))
    return ring, triangles


def _front_point(u, v, component, values):
    _, y0, _, y1 = component["bbox"]
    height = component["height"]
    span = max(1.0, y1 - y0)
    ground_band = component.get("ground_band", 0.0)
    z = height * max(
        0.0, min(1.0, (y1 - v - ground_band) / max(1.0, span - ground_band))
    )
    z = max(0.001, z)
    source_u = values[4] + u
    source_v = values[5] + v
    a = (source_u - 64.0) / 64.0
    b = (source_v - 224.0) / 32.0
    q = CAMERA_K / 32.0
    return ((a + b + q * z) / 2.0, (-a + b + q * z) / 2.0, z)


def _texture(image, base):
    pad = TEXTURE_PAD
    out = Image.new(
        "RGBA", (image.width + pad * 2, image.height + pad * 2), (*base, 255)
    )
    source, target = image.load(), out.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, alpha = source[x, y]
            inv = 255 - alpha
            target[x + pad, y + pad] = (
                (r * alpha + base[0] * inv + 127) // 255,
                (g * alpha + base[1] * inv + 127) // 255,
                (b * alpha + base[2] * inv + 127) // 255,
                255,
            )
    return out


def _median_color(image, points):
    pixels = image.load()
    colors = [pixels[x, y][:3] for x, y in points]
    if not colors:
        return (120, 120, 118)
    colors.sort()
    return colors[len(colors) // 2]


def _source_uv(point, crop, texture_size):
    u, v = point
    x0, y0, x1, y1 = crop
    w, h = texture_size
    return (
        (u - x0 + TEXTURE_PAD - 0.5) / (w - 1),
        (v - y0 + TEXTURE_PAD - 0.5) / (h - 1),
    )


def _outward_normals(mesh, smooth_material):
    faces = []
    for points, material, uvs in mesh.faces:
        a, b, c = points[:3]
        n = _cross(_sub(b, a), _sub(c, a))
        length = math.sqrt(_dot(n, n))
        if length <= 1e-10:
            continue
        n = _scale(n, 1.0 / length)
        faces.append((points, material, uvs))
    mesh.faces = faces
    mesh.face_normals = {}
    mesh.smooth({smooth_material})
    for i, (points, material, _) in enumerate(mesh.faces):
        a, b, c = points[:3]
        normal = _cross(_sub(b, a), _sub(c, a))
        length = math.sqrt(_dot(normal, normal))
        flat = _scale(normal, 1 / length)
        current = mesh.face_normals.get(i)
        if current is None or any(_dot(flat, n) <= 1e-7 for n in current):
            mesh.face_normals[i] = [flat] * len(points)


def _component_record(points, image):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    bbox = (min(xs), min(ys), max(xs) + 1, max(ys) + 1)
    width, height_px = bbox[2] - bbox[0], bbox[3] - bbox[1]
    inferred = max(0.035, (height_px - width * 0.46) / PIXEL_HEIGHT)
    inferred = min(inferred, 1.15)
    return {
        "points": points,
        "bbox": bbox,
        "height": inferred,
        "color": _median_color(image, points),
    }


def _rock(mesh, comp, image, values, front_key, images, name, index):
    mask = [[False] * image.width for _ in range(image.height)]
    for x, y in comp["points"]:
        mask[y][x] = True
    outline = _simplify_closed(_outline(mask), CONTOUR_TOLERANCE)
    outline = _remove_collinear(outline)
    if len(outline) < 4:
        raise ValueError(f"{name} component {index} contour collapsed")
    triangulated, cap_tris = _triangulate(outline)
    cx, cy = (
        sum(p[0] for p in outline) / len(outline),
        sum(p[1] for p in outline) / len(outline),
    )
    front = [_front_point(p[0], p[1], comp, values) for p in outline]
    width = (comp["bbox"][2] - comp["bbox"][0]) / (64 * math.sqrt(2))
    back = []
    for point in front:
        fraction = min(1, point[2] / comp["height"])
        depth = width * (0.25 + 0.35 * math.sin(math.pi * fraction))
        x, y, z = _sub(point, _scale(RAY, depth))
        back.append((x, y, max(0, z)))
    outline_index = {p: i for i, p in enumerate(outline)}
    front_points = [front[outline_index[p]] for p in triangulated]
    front_uvs = [
        _source_uv(p, comp["crop"], images[front_key].size) for p in triangulated
    ]
    front_start = len(mesh.faces)
    front_triangles = list(cap_tris)
    front_orientation = sum(
        _dot(
            _cross(
                _sub(front_points[b], front_points[a]),
                _sub(front_points[c], front_points[a]),
            ),
            RAY,
        )
        for a, b, c in front_triangles
    )
    if front_orientation < 0:
        front_triangles = [(a, c, b) for a, b, c in front_triangles]
    for ia, ib, ic in front_triangles:
        mesh.face(
            [front_points[ia], front_points[ib], front_points[ic]],
            front_key,
            [front_uvs[ia], front_uvs[ib], front_uvs[ic]],
        )
    cap_edge_uses = defaultdict(list)
    for points, _, _ in mesh.faces[front_start:]:
        for a, b in zip(points, points[1:] + points[:1]):
            a, b = tuple(a), tuple(b)
            cap_edge_uses[tuple(sorted((a, b)))].append(1 if a < b else -1)

    back_ring, triangles = _triangulate(outline)
    if back_ring != outline:
        mapping = {p: i for i, p in enumerate(outline)}
        rear_ids = [mapping[p] for p in back_ring]
        back_triangles = [tuple(rear_ids[k] for k in tri) for tri in triangles]
    else:
        back_triangles = triangles
    back_orientation = sum(
        _dot(_cross(_sub(back[b], back[a]), _sub(back[c], back[a])), _scale(RAY, -1))
        for a, b, c in back_triangles
    )
    if back_orientation < 0:
        back_triangles = [(a, c, b) for a, b, c in back_triangles]
    rear_uvs = [
        _source_uv((u + (cx - u) * 0.14, v + (cy - v) * 0.14),
                   comp["crop"], images[front_key].size)
        for u, v in outline
    ]
    for a, b, c in back_triangles:
        mesh.face([back[a], back[b], back[c]], front_key,
                  [rear_uvs[a], rear_uvs[b], rear_uvs[c]])
    shoulder = []
    for near, base in zip(front, back):
        centerline = tuple(0.58 * a + 0.42 * b for a, b in zip(near, base))
        depth = min(0.045 * comp["height"], centerline[2] * 0.12)
        # Recede along the source camera ray to retain the measured silhouette.
        shoulder.append(_sub(centerline, _scale(RAY, depth)))
    rings = (front, shoulder, back)
    ring_uvs = [
        [
            _source_uv(
                (u + (cx - u) * inset, v + (cy - v) * inset),
                comp["crop"],
                images[front_key].size,
            )
            for u, v in outline
        ]
        for inset in (0, 0.18, 0.43)
    ]
    for i in range(len(front)):
        j = (i + 1) % len(front)
        segment_key = tuple(sorted((tuple(front[i]), tuple(front[j]))))
        cap_dir = cap_edge_uses[segment_key][0] * (
            1 if tuple(front[i]) < tuple(front[j]) else -1
        )
        for r, (upper, lower) in enumerate(zip(rings, rings[1:])):
            points = [upper[i], lower[i], lower[j], upper[j]]
            uv = [ring_uvs[r][i], ring_uvs[r + 1][i], ring_uvs[r + 1][j], ring_uvs[r][j]]
            if cap_dir < 0:
                points.reverse()
                uv.reverse()
            for a, b, c in ((0, 1, 2), (0, 2, 3)):
                mesh.face([points[a], points[b], points[c]], front_key, [uv[a], uv[b], uv[c]])


def _rear_finish(name, index, image, comp, images):
    colors = sorted((image.getpixel(p)[:3] for p in comp["points"]), key=sum)
    colors = colors[len(colors) // 7 : len(colors) * 6 // 7]
    key = f"jrg_{name}_{index}_stone"
    texture = Image.new("RGBA", (16, 16))
    for y in range(texture.height):
        for x in range(texture.width):
            mottling = 0.55 + 0.20 * math.sin(x * 0.26 + y * 0.49) + 0.14 * math.sin(x * 1.7 - y * 0.83)
            sample = colors[min(len(colors) - 1, int(mottling * len(colors)))]
            texture.putpixel((x, y), (*sample, 255))
    images[key] = texture
    return key


def _paint_field(image, comp, key, images):
    left, top, right, bottom = comp["bbox"]
    padded = Image.new("RGBA", (right - left, bottom - top))
    grow = deque()
    for x, y in comp["points"]:
        point = (x - left, y - top)
        padded.putpixel(point, (*image.getpixel((x, y))[:3], 255))
        grow.append(point)
    while grow:
        x, y = grow.popleft()
        color = padded.getpixel((x, y))
        for dx, dy in ((1, 0), (-1, 0), (0, -1), (0, 1)):
            a, b = x + dx, y + dy
            if 0 <= a < padded.width and 0 <= b < padded.height and not padded.getpixel((a, b))[3]:
                padded.putpixel((a, b), color)
                grow.append((a, b))
    images[key] = padded


def _rounded_pebble(mesh, comp, image, values, front_key, images, name, index):
    left, top, right, bottom = comp["bbox"]
    width, height = right - left, bottom - top
    aspect = height / width
    pixels = comp["points"]
    # Keep the crown aligned with the upper source outline on tall stones.
    high_band = [x for x, y in pixels if y < top + height * 0.24]
    shift = ((sum(high_band) / len(high_band) - left) / width - 0.5) * 1.32
    peak = max(0.19, min(0.68, 0.61 - aspect * 0.31))
    count = 10
    rings = []
    shoulder = 0.63 if aspect > 1.25 else 0.81
    for tier, (z, radius) in enumerate(((0.0, 0.72), (0.28, 1.0), (0.75, shoulder), (1.0, peak))):
        level = []
        for i in range(count):
            theta = i * math.tau / count + 0.13
            edge = radius * (1.0 + math.sin(i * 7.7 + index * 1.4) * 0.08)
            lift = (0 if tier == 0 else math.sin(i * 3.1 + index * 1.9) * min(z * 0.18, 0.105))
            level.append((
                edge * math.cos(theta) + z * shift,
                edge * math.sin(theta) * 0.85 - z * shift,
                z + lift,
            ))
        rings.append(level)

    def project(point):
        x, y, z = point
        return 64 + 64 * (x - y), 224 + 32 * (x + y) - CAMERA_K * z

    flat = [p for ring in rings for p in ring]
    projected = [project(p) for p in flat]
    lo, hi = min(p[0] for p in projected), max(p[0] for p in projected)
    radius_scale = width / (hi - lo)
    dx = ((left + right) / 2 + values[4] - (64 + ((lo + hi) / 2 - 64) * radius_scale)) / 128

    def fit_vertical(scale):
        return [224 + 32 * radius_scale * (x + y) - CAMERA_K * z * scale for x, y, z in flat]

    low, high = min(0.023, comp["height"]), max(0.1, height / CAMERA_K * 1.6)
    for _ in range(20):
        mid = (low + high) / 2
        view = fit_vertical(mid)
        if max(view) - min(view) < height:
            low = mid
        else:
            high = mid
    zscale = high
    dy = (bottom + values[5] - max(fit_vertical(zscale))) / 64
    rings = [
        [(x * radius_scale + dx + dy, y * radius_scale - dx + dy, z * zscale) for x, y, z in ring]
        for ring in rings
    ]
    stone = _rear_finish(name, index, image, comp, images)
    front = f"{front_key}_{index}"
    _paint_field(image, comp, front, images)

    def visible_uv(point):
        u, v = project(point)
        return (
            min(1, max(0, (u - values[4] - left - 0.5) / (width - 1))),
            min(1, max(0, (v - values[5] - top - 0.5) / (height - 1))),
        )

    def facet(points, use_source=True):
        orientation = _cross(_sub(points[1], points[0]), _sub(points[2], points[0]))
        if use_source and _dot(orientation, RAY) > 0:
            mesh.face(points, front, [visible_uv(p) for p in points])
        else:
            mesh.face(points, stone)

    facet(rings[0][::-1], False)
    cover = tuple(sum(p[axis] for p in rings[-1]) / count for axis in range(3))
    for i in range(count):
        j = (i + 1) % count
        facet([rings[-1][i], rings[-1][j], cover])
        for lower, upper in zip(rings, rings[1:]):
            facet([lower[i], lower[j], upper[j]])
            facet([lower[i], upper[j], upper[i]])


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    mask = _mask(image)
    _bridge_diagonals(mask, image)
    point_sets = _components(mask)
    if not point_sets:
        raise ValueError(f"No physical stone or pebble components in {name}")
    components = [_component_record(points, image) for points in point_sets]
    for comp in components:
        ratio = (
            0.0
            if name == "robin_garden02_2"
            else 0.10
            if name == "robin_garden02_18"
            else 0.30
            if name == "robin_garden02_12"
            else 0.42
        )
        comp["ground_band"] = min(3.0, (comp["bbox"][3] - comp["bbox"][1]) * ratio)
    x0 = max(0, min(c["bbox"][0] for c in components) - TEXTURE_PAD)
    y0 = max(0, min(c["bbox"][1] for c in components) - TEXTURE_PAD)
    x1 = min(image.width, max(c["bbox"][2] for c in components) + TEXTURE_PAD)
    y1 = min(image.height, max(c["bbox"][3] for c in components) + TEXTURE_PAD)
    crop_box = (x0, y0, x1, y1)
    colors = [c["color"] for c in components]
    base = tuple(sorted(c[i] for c in colors)[len(colors) // 2] for i in range(3))
    front_key = f"jrg_{name}_source_front"
    rounded = name in ROUNDED_NAMES
    if not rounded and front_key not in images:
        crop = image.crop(crop_box)
        front = _texture(crop, base)
        for comp in components:
            comp["crop"] = crop_box
        images[front_key] = front
    elif not rounded:
        for comp in components:
            comp["crop"] = crop_box
    mesh = Mesh()
    component_ranges = []
    add_stone = _rounded_pebble if rounded else _rock
    for index, comp in enumerate(components):
        start = len(mesh.faces)
        add_stone(mesh, comp, image, values, front_key, images, name, index)
        component_ranges.append((start, len(mesh.faces)))
    _outward_normals(mesh, front_key)
    mesh.component_ranges = component_ranges
    # All shell pieces use outward geometric faces; color-mapped front normals remain geometric.
    description = f"{len(components)} source-visible faceted stone/pebble volumes, individually closed and grounded; source-projected stone finish and textured tapered sides"
    if rounded:
        description = f"{len(components)} individually grounded pebble volumes with fitted source-facing colors and rounded, mottled backs"
    return mesh, description
