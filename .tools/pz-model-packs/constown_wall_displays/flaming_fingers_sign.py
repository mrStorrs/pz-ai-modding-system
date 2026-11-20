"""One finite, cell-partitioned Flaming Fingers wall sign."""

from collections import defaultdict
import hashlib
import math

from PIL import Image, ImageFilter

from model_geometry import Mesh
import mesh_clip

OWNER = "Constown42"
NAMES = {
    "pineville_signs_03_52": (0, 0),
    "pineville_signs_03_53": (1, 0),
    "pineville_signs_03_54": (2, 0),
    "pineville_signs_03_55": (3, 0),
}
PREFIX = "constown_flaming_fingers_"
K = 78.383666
BACK_Y = -0.5
FRONT_Y = -0.465
SUPPORT_FRONT_Y = -0.482
WHOLE_SIZE = (320, 352)
_WHOLE_MESHES = {}


def _area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def _simplify(points, tolerance):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    distances = [
        abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / length
        if length
        else math.dist(a, p)
        for p in points[1:-1]
    ]
    if not distances:
        return [a, b]
    index = max(range(len(distances)), key=distances.__getitem__) + 1
    if distances[index - 1] <= tolerance:
        return [a, b]
    return _simplify(points[: index + 1], tolerance)[:-1] + _simplify(
        points[index:], tolerance
    )


def _inside(point, polygon):
    x, y = point
    contained = False
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            contained = not contained
    return contained


def _mask_from_source(source):
    pixels = source.load()
    mask = Image.new("L", source.size, 0)
    out = mask.load()
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = pixels[x, y]
            # The saturated red extrusion and gold inset belong to the lettering;
            # neutral gray support bars and the cast shadow do not.
            red = r > 65 and r > g * 1.14 and r > b * 1.35
            gold = r > 155 and g > 90 and b < 145 and r > g * 1.14
            if a >= 100 and (red or gold):
                out[x, y] = 255
    return mask


def _trace(mask):
    pixels = mask.load()
    filled = {
        (x, y)
        for y in range(mask.height)
        for x in range(mask.width)
        if pixels[x, y] >= 128
    }
    edges = defaultdict(list)
    for x, y in filled:
        for neighbor, a, b in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbor not in filled:
                edges[a].append(b)
    loops = []
    while edges:
        start = min(edges)
        current = start
        loop = [start]
        while True:
            choices = edges[current]
            if not choices:
                raise ValueError("Letter mask has an open contour")
            previous = loop[-2] if len(loop) > 1 else None
            if len(choices) == 1 or previous is None:
                nxt = choices[0]
            else:
                incoming = (current[0] - previous[0], current[1] - previous[1])

                def rank(candidate):
                    outgoing = (candidate[0] - current[0], candidate[1] - current[1])
                    cross = incoming[0] * outgoing[1] - incoming[1] * outgoing[0]
                    dot = incoming[0] * outgoing[0] + incoming[1] * outgoing[1]
                    return (
                        0 if cross < 0 else 1 if cross == 0 and dot > 0 else 2,
                        candidate,
                    )

                nxt = min(choices, key=rank)
            choices.remove(nxt)
            if not choices:
                del edges[current]
            if nxt == start:
                break
            loop.append(nxt)
            current = nxt
        if len(loop) < 3 or abs(_area(loop)) < 1:
            continue
        split = max(range(1, len(loop)), key=lambda i: math.dist(loop[0], loop[i]))
        loop = (
            _simplify(loop[: split + 1], 0.8)[:-1]
            + _simplify(loop[split:] + loop[:1], 0.8)[:-1]
        )
        if len(loop) >= 3 and abs(_area(loop)) >= 1:
            loops.append(loop)

    def probe(poly):
        a, b = poly[0], poly[1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        sign = 1 if _area(poly) > 0 else -1
        return (
            (a[0] + b[0]) / 2 - sign * dy / length * 0.01,
            (a[1] + b[1]) / 2 + sign * dx / length * 0.01,
        )

    result = []
    for loop in loops:
        depth = sum(
            1
            for other in loops
            if other is not loop
            and abs(_area(other)) > abs(_area(loop))
            and _inside(probe(loop), other)
        )
        want_positive = depth % 2 == 0
        if (_area(loop) > 0) != want_positive:
            loop.reverse()
        result.append((loop, depth))
    return result


def _triangulate(outer, holes):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    polygon = list(outer)
    for hole in holes:
        hi = max(range(len(hole)), key=lambda i: (hole[i][0], -hole[i][1]))
        h = hole[hi]
        oi = None
        candidates = sorted(range(len(polygon)), key=lambda i: math.dist(polygon[i], h))
        for candidate in candidates:
            o = polygon[candidate]
            midpoint = ((o[0] + h[0]) / 2, (o[1] + h[1]) / 2)
            if not _inside(midpoint, outer) or any(
                _inside(midpoint, item) for item in holes
            ):
                continue
            intersects = False
            for ring in [polygon] + holes:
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
                oi = candidate
                break
        if oi is None:
            raise ValueError("No valid bridge for source lettering counter")
        bridge = list(hole[hi:]) + list(hole[:hi]) + [hole[hi]]
        polygon = polygon[: oi + 1] + bridge + [polygon[oi]] + polygon[oi + 1 :]

    active = list(range(len(polygon)))
    triangles = []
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
                raise ValueError("Cannot triangulate source letter contour")
    if len(active) == 3 and abs(cross(*(polygon[i] for i in active))) > 1e-9:
        triangles.append(tuple(active))
    expected = _area(outer) + sum(_area(hole) for hole in holes)
    actual = sum(cross(*(polygon[i] for i in tri)) / 2 for tri in triangles)
    if abs(expected - actual) > 1e-5:
        raise ValueError(f"Contour triangulation area mismatch: {expected} vs {actual}")
    return polygon, triangles


def _point(u, v, y):
    x = (u - 64) / 64 + y
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _uv(point, width, height):
    return (
        min(1.0, max(0.0, (point[0] - 0.5) / max(1, width - 1))),
        min(1.0, max(0.0, (point[1] - 0.5) / max(1, height - 1))),
    )


def _side(mesh, a, b, key):
    front_a, front_b = _point(*a, FRONT_Y), _point(*b, FRONT_Y)
    back_a, back_b = _point(*a, BACK_Y), _point(*b, BACK_Y)
    points = [front_a, back_a, back_b, front_b]
    ux, uy, uz = (points[1][i] - points[0][i] for i in range(3))
    vx, vy, vz = (points[2][i] - points[0][i] for i in range(3))
    normal = (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    du, dv = b[0] - a[0], b[1] - a[1]
    target = (0, -(0.5 * du + dv) / K, du / 64)
    if sum(normal[i] * target[i] for i in range(3)) < 0:
        points.reverse()
    mesh.face(points, key, [(0.5, 0.5)] * 4)


def _whole_source(source_art):
    whole = Image.new("RGBA", WHOLE_SIZE, (0, 0, 0, 0))
    for name, (gx, gy) in sorted(NAMES.items(), key=lambda item: sum(item[1])):
        values, packed = source_art[name]
        full = Image.new("RGBA", (values[6], values[7]), (0, 0, 0, 0))
        full.alpha_composite(packed.convert("RGBA"), (values[4], values[5]))
        whole.alpha_composite(full, (64 * (gx - gy), 32 * (gx + gy)))
    return whole


def _add_material_images(source, images):
    source_key = PREFIX + "whole_source"
    edge_key = PREFIX + "letter_edges"
    reverse_key = PREFIX + "letter_reverse"
    support_key = PREFIX + "support_source"
    support_back_key = PREFIX + "support_reverse"
    images[source_key] = source
    images[reverse_key] = Image.new("RGBA", (16, 16), (82, 25, 20, 255))
    images[support_back_key] = Image.new("RGBA", (16, 16), (76, 77, 77, 255))
    rgb = [
        p[:3]
        for p in source.getdata()
        if p[3] >= 120 and p[0] > p[1] * 1.1 and p[0] > p[2] * 1.25
    ]
    edge_rgb = (
        tuple(sorted(c[i] for c in rgb)[len(rgb) // 12] for i in range(3))
        if rgb
        else (95, 24, 17)
    )
    images[edge_key] = Image.new("RGBA", (8, 8), edge_rgb + (255,))
    images[support_key] = Image.new("RGBA", (8, 8), (94, 95, 96, 255))
    return source_key, edge_key, reverse_key, support_key, support_back_key


def _make_whole(source, images):
    source_key, edge_key, reverse_key, support_key, support_back_key = (
        _add_material_images(source, images)
    )
    mask = (
        _mask_from_source(source)
        .filter(ImageFilter.MaxFilter(3))
        .filter(ImageFilter.MinFilter(3))
    )
    rings = _trace(mask)
    if not rings:
        raise ValueError("No saturated source lettering found")

    mesh = Mesh()
    for outer, depth in rings:
        if depth % 2:
            continue
        holes = [
            poly for poly, d in rings if d == depth + 1 and _inside(poly[0], outer)
        ]
        polygon, tris = _triangulate(outer, holes)
        for tri in tris:
            uvpoints = [polygon[i] for i in tri]
            front = [_point(u, v, FRONT_Y) for u, v in uvpoints]
            back = [_point(u, v, BACK_Y) for u, v in uvpoints]
            uv = [_uv(p, source.width, source.height) for p in uvpoints]
            mesh.face(front, source_key, uv)
            mesh.face(back[::-1], reverse_key, uv[::-1])
        for ring in [outer] + holes:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                _side(mesh, a, b, edge_key)

    # Two narrow source-visible steel uprights and the short right-hand brace.
    # Their hidden portions continue behind the solid letters to make real joints.
    for u0, u1, v0, v1 in (
        (191, 196, 96, 174),
        (267, 272, 126, 216),
        (268, 309, 216, 222),
    ):
        uvpoints = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        front = [_point(u, v, SUPPORT_FRONT_Y) for u, v in uvpoints]
        back = [_point(u, v, BACK_Y) for u, v in uvpoints]
        uv = [_uv(p, source.width, source.height) for p in uvpoints]
        mesh.face(front, support_key, [(0.5, 0.5)] * 4)
        mesh.face(back[::-1], support_back_key, uv[::-1])
        for i in range(4):
            a, b = uvpoints[i], uvpoints[(i + 1) % 4]
            fa, fb = _point(*a, SUPPORT_FRONT_Y), _point(*b, SUPPORT_FRONT_Y)
            ba, bb = _point(*a, BACK_Y), _point(*b, BACK_Y)
            points = [fa, ba, bb, fb]
            x1, y1, z1 = (points[1][j] - points[0][j] for j in range(3))
            x2, y2, z2 = (points[2][j] - points[0][j] for j in range(3))
            normal = (y1 * z2 - z1 * y2, z1 * x2 - x1 * z2, x1 * y2 - y1 * x2)
            du, dv = b[0] - a[0], b[1] - a[1]
            target = (0, -(0.5 * du + dv) / K, du / 64)
            if sum(normal[j] * target[j] for j in range(3)) < 0:
                points.reverse()
            mesh.face(points, support_key, [(0.5, 0.5)] * 4)

    return mesh


def _partition_to_source_cell(whole, gx, gy):
    local = whole.transformed(dx=-gx, dy=-gy)
    cells = list(NAMES.values())
    result = Mesh()
    for points, material, uv in local.faces:
        vertices = list(zip(points, uv))
        for cx, cy in cells:
            if (cx, cy) == (gx, gy):
                continue
            dx, dy = cx - gx, cy - gy
            # The observed source canvases place each panel center 8 px left
            # of its grid origin. Shift the cell centers by that measured amount
            # so cuts follow source ownership, not the generic tile midpoint.
            limit = (dx * dx + dy * dy) / 2 - 0.125 * dx
            if (cx, cy) < (gx, gy) and all(
                abs(dx * p[0] + dy * p[1] - limit) < 1e-8 for p, _ in vertices
            ):
                vertices = []
                break
            vertices = mesh_clip.clip_polygon(vertices, dx, dy, limit)
        vertices = mesh_clip.clean_polygon(vertices)
        if len(vertices) >= 3:
            result.face([p for p, _ in vertices], material, [t for _, t in vertices])
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None or set(NAMES) - set(source_art):
        raise ValueError(
            "All four original sprites are required to build the shared sign"
        )
    gx, gy = NAMES[name]
    if props.get("Facing") != "S" or props.get("SpriteGridPos") != f"{gx},{gy}":
        raise ValueError(f"Unexpected source-facing/grid metadata: {name}")
    if props.get("CustomName") != "Sign" or props.get("GroupName") != "Flaming fingers":
        raise ValueError(f"Unexpected sign identity: {name}")
    whole_source = _whole_source(source_art)
    cache_key = hashlib.sha256(whole_source.tobytes()).hexdigest()
    if cache_key not in _WHOLE_MESHES:
        images[PREFIX + "whole_full"] = whole_source
        _WHOLE_MESHES[cache_key] = _make_whole(whole_source, images)
    else:
        images[PREFIX + "whole_full"] = whole_source
        _add_material_images(whole_source, images)
    whole = _WHOLE_MESHES[cache_key]
    part = _partition_to_source_cell(whole, gx, gy)
    if part.triangles() > 5000:
        raise ValueError(
            f"{name} exceeds the per-sprite triangle budget: {part.triangles()}"
        )
    return (
        part,
        "One source-fitted four-cell Flaming Fingers sign, partitioned once among original cells; red/gold lettering is a closed raised relief and gray braces contact the S-facing wall",
    )
