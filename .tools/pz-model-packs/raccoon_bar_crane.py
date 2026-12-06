"""Observed red/gold stretched organic sculptures, preserving both original forms."""

import math, statistics
from functools import lru_cache
from collections import defaultdict, deque, Counter
from PIL import Image, ImageDraw, ImageChops, ImageFilter
from fitted_parts import weathered
from model_geometry import Mesh

NAMES = {"shisan_bar_30", "shisan_bar_31"}
PREFIX = "bar_crane_"
CAM = (0.6123724357, 0.6123724357, 0.5)
PARTS = {
    30: {
        "upper": [(8, 95), (8, 68), (24, 41), (52, 10), (52, 58), (39, 93)],
        "arm": [(34, 113), (35, 91), (70, 43), (113, 48), (114, 103), (83, 107)],
        "body": [
            (29, 144),
            (40, 147),
            (75, 100),
            (79, 103),
            (83, 141),
            (63, 184),
            (49, 213),
            (38, 199),
            (34, 180),
        ],
        "raised_leg": [
            (42, 211),
            (39, 194),
            (66, 164),
            (101, 153),
            (114, 153),
            (114, 172),
            (76, 202),
            (55, 214),
        ],
        "support_leg": [
            (47, 170),
            (77, 177),
            (111, 207),
            (123, 175),
            (127, 225),
            (113, 227),
            (76, 197),
            (48, 183),
        ],
    },
    31: {
        "upper": [
            (18, 25),
            (122, 25),
            (119, 97),
            (86, 117),
            (65, 137),
            (94, 148),
            (94, 174),
            (66, 174),
            (17, 150),
        ],
        "bent_leg": [(52, 129), (72, 144), (87, 160), (86, 179), (65, 189), (58, 169)],
        "long_leg": [(44, 136), (64, 136), (74, 216), (65, 232), (49, 233)],
    },
}


def point(px, py, depth=0):
    return (
        (depth + (px - 64) / 64) / 2,
        (depth - (px - 64) / 64) / 2,
        (224 + 32 * depth - py) / 78.383666,
    )


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def simplify(points, eps):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    length = math.hypot(dx, dy)
    ds = [
        (
            abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / length
            if length
            else math.dist(a, p)
        )
        for p in points[1:-1]
    ]
    i = max(range(len(ds)), key=ds.__getitem__) + 1
    if ds[i - 1] <= eps:
        return [a, b]
    return simplify(points[: i + 1], eps)[:-1] + simplify(points[i:], eps)


def inside(p, poly):
    result = False
    x, y = p
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            result = not result
    return result


@lru_cache(maxsize=24)
def contours(alpha_bytes, roi):
    alpha = Image.frombytes("L", (128, 256), alpha_bytes)
    mask = Image.new("L", (128, 256))
    ImageDraw.Draw(mask).polygon(roi, fill=255)
    mask = (
        ImageChops.multiply(mask, alpha)
        .resize((512, 1024), Image.Resampling.BILINEAR)
        .point(lambda a: 255 if a > 100 else 0)
        .filter(ImageFilter.MaxFilter(3))
        .filter(ImageFilter.MinFilter(3))
    )
    box = mask.getbbox()
    pixels = {
        (x, y)
        for y in range(box[1], box[3])
        for x in range(box[0], box[2])
        if mask.getpixel((x, y))
    }
    edges = defaultdict(list)
    for x, y in pixels:
        for q, a, b in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if q not in pixels:
                edges[a].append(b)
    loops = []
    while edges:
        start = min(edges)
        poly = [start]
        current = start
        while True:
            nxt = edges[current].pop()
            if not edges[current]:
                del edges[current]
            if nxt == start:
                break
            poly.append(nxt)
            current = nxt
        if len(poly) < 4 or abs(area(poly)) < 8:
            continue
        j = max(range(1, len(poly)), key=lambda i: math.dist(poly[0], poly[i]))
        poly = (
            simplify(poly[: j + 1], 2.6)[:-1] + simplify(poly[j:] + poly[:1], 2.6)[:-1]
        )
        if len(poly) > 2 and abs(area(poly)) > 2:
            loops.append(tuple((x / 4, y / 4) for x, y in poly))
    return tuple(loops)


def triangulate(outer, holes):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    poly = list(outer)
    for hole in holes:
        candidates = []
        for i, o in enumerate(poly):
            for j, h in enumerate(hole):
                mid = ((o[0] + h[0]) / 2, (o[1] + h[1]) / 2)
                if not inside(mid, outer) or any(inside(mid, q) for q in holes):
                    continue
                intersects = False
                for ring in [poly] + [list(q) for q in holes]:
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
                    candidates.append((math.dist(o, h), i, j))
        if not candidates:
            raise ValueError("No valid membrane hole bridge")
        _, i, j = min(candidates)
        chain = list(hole[j:]) + list(hole[:j]) + [hole[j]]
        poly = poly[: i + 1] + chain + [poly[i]] + poly[i + 1 :]
    active = list(range(len(poly)))
    result = []
    while len(active) > 3:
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
            result.append((a, b, c))
            del active[j]
            break
        else:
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
                    break
            else:
                raise ValueError("Cannot triangulate source membrane")
    if len(active) == 3 and abs(cross(*(poly[i] for i in active))) > 1e-9:
        result.append(tuple(active))
    expected = area(list(outer)) + sum(area(list(h)) for h in holes)
    actual = sum(cross(poly[a], poly[b], poly[c]) / 2 for a, b, c in result)
    assert abs(expected - actual) < 1e-5, (expected, actual)
    return poly, result


def connect(mesh, rows, key):
    for a, b in zip(rows, rows[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            mesh.face([a[i], a[j], b[j], b[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for row, reverse in ((rows[0], True), (rows[-1], False)):
        center = tuple(sum(p[j] for p in row) / len(row) for j in range(3))
        for i in range(len(row)):
            points = [center, row[i], row[(i + 1) % len(row)]]
            if reverse:
                points = points[::-1]
            mesh.face(points, key, [(0.5, 0.5), (0, 1), (1, 1)])


def sweep(mesh, sections, key, sides=10, fold=0, footprint=None):
    rows = []
    last_u = None
    for k, (center, rx, ry) in enumerate(sections):
        previous = sections[max(0, k - 1)][0]
        following = sections[min(len(sections) - 1, k + 1)][0]
        axis = [following[j] - previous[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in axis))
        axis = [v / length for v in axis]
        if last_u is None:
            ref = (1, 0, 0) if abs(axis[0]) < 0.85 else (0, 1, 0)
            u = [
                axis[1] * ref[2] - axis[2] * ref[1],
                axis[2] * ref[0] - axis[0] * ref[2],
                axis[0] * ref[1] - axis[1] * ref[0],
            ]
        else:
            dot = sum(last_u[j] * axis[j] for j in range(3))
            u = [last_u[j] - dot * axis[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in u))
        u = [v / length for v in u]
        last_u = u
        v = [
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        ]
        scale = 1
        if footprint is not None:

            def fits(factor):
                return all(
                    footprint(
                        tuple(
                            center[j]
                            + factor
                            * (rx * math.cos(a) * u[j] + ry * math.sin(a) * v[j])
                            for j in range(3)
                        )
                    )
                    for a in [i * math.tau / 24 for i in range(24)]
                )

            if not fits(1):
                lo, hi = 0.0, 1.0
                for _ in range(10):
                    mid = (lo + hi) / 2
                    if fits(mid):
                        lo = mid
                    else:
                        hi = mid
                scale = max(0.04, lo * 0.98)
        row = []
        for i in range(sides):
            a = i * math.tau / sides
            f = 1 + fold * math.cos(6 * a + k * 0.5)
            row.append(
                tuple(
                    center[j]
                    + scale * f * (rx * math.cos(a) * u[j] + ry * math.sin(a) * v[j])
                    for j in range(3)
                )
            )
        rows.append(row)
    connect(mesh, rows, key)


def carved_normals(mesh):
    # Tight folds keep their crease so corner normals remain outward.
    neighbors = {}
    normals = []
    for points, material, uv in mesh.faces:
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        length = math.sqrt(sum(q * q for q in n))
        if length < 1e-12:
            raise ValueError("Degenerate carved surface")
        n = tuple(q / length for q in n)
        normals.append(n)
        for point in points:
            neighbors.setdefault((material, point), []).append(n)
    threshold = math.cos(math.radians(70))
    for i, (points, material, uv) in enumerate(mesh.faces):
        result = []
        face = normals[i]
        for point in points:
            aligned = [
                n
                for n in neighbors[(material, point)]
                if sum(n[j] * face[j] for j in range(3)) >= threshold
            ]
            n = [sum(item[j] for item in aligned) for j in range(3)]
            length = math.sqrt(sum(q * q for q in n))
            result.append(tuple(q / length for q in n))
        mesh.face_normals[i] = result


def finish_part(images, variant, label, canvas, roi):
    base = PREFIX + str(variant) + "_" + label
    bounds = (
        max(0, math.floor(min(p[0] for p in roi)) - 1),
        max(0, math.floor(min(p[1] for p in roi)) - 1),
        min(128, math.ceil(max(p[0] for p in roi)) + 2),
        min(256, math.ceil(max(p[1] for p in roi)) + 2),
    )
    if base in images:
        return base, bounds
    mask = Image.new("L", (128, 256))
    ImageDraw.Draw(mask).polygon(roi, fill=255)
    field = canvas.crop(bounds)
    valid = {
        (x, y)
        for y in range(field.height)
        for x in range(field.width)
        if mask.getpixel((x + bounds[0], y + bounds[1]))
        and field.getpixel((x, y))[3] > 245
    }
    if not valid:
        raise ValueError("Missing physical finish footprint: " + label)
    colors = [field.getpixel(p) for p in valid]
    rgb = tuple(round(statistics.median(p[j] for p in colors) * 1.10) for j in range(3))
    images[base] = Image.new("RGBA", (8, 8), tuple(min(255, v) for v in rgb) + (255,))
    todo = deque(sorted(valid))
    seen = set(valid)
    while todo:
        x, y = todo.popleft()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < field.width and 0 <= q[1] < field.height and q not in seen:
                field.putpixel(q, field.getpixel((x, y)))
                seen.add(q)
                todo.append(q)
    field = field.point(lambda v: min(255, round(v * 1.12)))
    field.putalpha(255)
    images[base + "_front"] = field
    return base, bounds


def add_reverse_finish(images, base, seed):
    front = images[base + "_front"]
    # Reshuffling strips breaks up the baked front highlights on the unseen surface.
    size = (min(front.width, 32), min(front.height, 64))
    reverse = weathered(front, *size, seed)
    images[base + "_back"] = Image.blend(
        images[base].resize(size, Image.Resampling.NEAREST), reverse, 0.45
    )


def decorate(part, base, bounds, reverse_finish=False):
    out = Mesh()
    tri = Mesh()
    for face_index, (ps, key, uv) in enumerate(part.faces):
        supplied = part.face_normals.get(face_index)
        for i in range(1, len(ps) - 1):
            tri.face(
                [ps[0], ps[i], ps[i + 1]],
                key,
                [uv[0], uv[i], uv[i + 1]],
                normals=[supplied[j] for j in (0, i, i + 1)] if supplied else None,
            )
    supplied = dict(tri.face_normals)
    carved_normals(tri)
    tri.face_normals.update(supplied)
    for i, (ps, key, uv) in enumerate(tri.faces):
        a = [ps[1][j] - ps[0][j] for j in range(3)]
        b = [ps[2][j] - ps[0][j] for j in range(3)]
        normal = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        projected = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z) for x, y, z in ps
        ]
        key = base
        toward_source = sum(normal[j] * CAM[j] for j in range(3)) > 0
        if (toward_source or reverse_finish) and all(
            bounds[0] - 1 <= x <= bounds[2] + 1 and bounds[1] - 1 <= y <= bounds[3] + 1
            for x, y in projected
        ):
            key = base + ("_front" if toward_source else "_back")
            uv = [
                (
                    max(0, min(1, (x - bounds[0] - 0.5) / (bounds[2] - bounds[0] - 1))),
                    max(0, min(1, (y - bounds[1] - 0.5) / (bounds[3] - bounds[1] - 1))),
                )
                for x, y in projected
            ]
        out.face(ps, key, uv, normals=tri.face_normals[i])
    return out


def refine_surface(poly, tris, limit=12):
    vertices = []
    lookup = {}
    remap = []
    for p in poly:
        if p not in lookup:
            lookup[p] = len(vertices)
            vertices.append(p)
        remap.append(lookup[p])
    tris = [tuple(remap[i] for i in t) for t in tris]
    while True:
        edges = {tuple(sorted((t[k], t[(k + 1) % 3]))) for t in tris for k in range(3)}
        edge = max(edges, key=lambda e: math.dist(vertices[e[0]], vertices[e[1]]))
        if math.dist(vertices[edge[0]], vertices[edge[1]]) <= limit:
            break
        midpoint = tuple(
            (vertices[edge[0]][j] + vertices[edge[1]][j]) / 2 for j in range(2)
        )
        index = lookup.get(midpoint)
        if index is None:
            index = len(vertices)
            lookup[midpoint] = index
            vertices.append(midpoint)
        refined = []
        for t in tris:
            for k in range(3):
                a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
                if tuple(sorted((a, b))) == edge:
                    refined.extend(((a, index, c), (index, b, c)))
                    break
            else:
                refined.append(t)
        tris = refined
    return vertices, tris


def membrane(variant, label, canvas, images, depth):
    roi = PARTS[variant][label]
    base, bounds = finish_part(images, variant, label, canvas, roi)
    add_reverse_finish(images, base, variant)
    original_depth = depth

    def curved_depth(x, y):
        u = (x - bounds[0]) / (bounds[2] - bounds[0])
        v = (y - bounds[1]) / (bounds[3] - bounds[1])
        amplitude = 0.08 if variant == 31 and label == "upper" else 0.05
        return original_depth(x, y) + amplitude * math.sin(math.pi * u) * math.sin(
            math.pi * v
        )

    depth = curved_depth
    loops = [list(p) for p in contours(canvas.getchannel("A").tobytes(), tuple(roi))]
    outers = [p for p in loops if area(p) > 0]
    holes = [p for p in loops if area(p) < 0]
    part = Mesh()
    if variant == 30 and label == "body":
        # Small ROI islands repeat pixels already carried by the continuous arm.
        outers = [max(outers, key=lambda poly: abs(area(poly)))]
    for outer in outers:
        inner = [h for h in holes if inside(h[0], outer)]
        poly, tris = triangulate(outer, inner)
        poly, tris = refine_surface(poly, tris)
        front = [point(x, y, depth(x, y)) for x, y in poly]
        back = [tuple(p[j] - 0.014 * CAM[j] for j in range(3)) for p in front]
        edge_count = Counter(
            tuple(sorted((t[k], t[(k + 1) % 3]))) for t in tris for k in range(3)
        )
        for ids in tris:
            part.face([front[i] for i in ids], base + "_surface")
            part.face([back[i] for i in ids[::-1]], base + "_reverse")
            for k in range(3):
                a, b = ids[k], ids[(k + 1) % 3]
                if edge_count[tuple(sorted((a, b)))] == 1:
                    part.face([front[b], front[a], back[a], back[b]], base + "_rim")
    return decorate(part, base, bounds, reverse_finish=True)


def solid_path(variant, label, canvas, images, roi, stations, sides=10):
    base, bounds = finish_part(images, variant, label, canvas, roi)
    part = Mesh()
    mask = Image.new("L", (128, 256))
    ImageDraw.Draw(mask).polygon(roi, fill=255)

    def valid_xy(x, y):
        return (
            0 <= x < 128
            and 0 <= y < 256
            and mask.getpixel((x, y))
            and canvas.getpixel((x, y))[3] > 100
        )

    valid = [
        (x, y)
        for y in range(bounds[1], bounds[3])
        for x in range(bounds[0], bounds[2])
        if valid_xy(x, y)
    ]
    fitted = []
    for x, y, d, rx, ry in stations:
        if label != "upper_tip" and not valid_xy(round(x), round(y)):
            x, y = min(valid, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
        fitted.append((point(x, y, d), rx, ry))

    def footprint(p):
        return valid_xy(
            round(64 * (p[0] - p[1]) + 64),
            round(224 + 32 * (p[0] + p[1]) - 78.383666 * p[2]),
        )

    sweep(
        part, fitted, base, sides, footprint=footprint if label != "upper_tip" else None
    )
    if label == "torso":
        add_reverse_finish(images, base, variant)
    part = decorate(part, base, bounds, reverse_finish=label == "torso")
    offset = (
        0.12
        if variant == 30 and label in ("raised_arm", "hand")
        else (
            -0.06
            if variant == 30 and label == "upper_tip"
            else 0.15 if variant == 31 and label == "upper_core" else 0
        )
    )
    if offset:
        # Translate along the source camera ray to join cores without shearing them.
        part = part.transformed(
            dx=offset / 2, dy=offset / 2, dz=32 * offset / 78.383666
        )
    return part


def foot(variant, canvas, images, px, py, depth, rx, ry, rz):
    roi = [(px - 8, py - 10), (px + 8, py - 10), (px + 8, py + 5), (px - 8, py + 5)]
    base, bounds = finish_part(images, variant, "foot", canvas, roi)
    center = point(px, py, depth)
    part = Mesh()
    rows = []
    for z, scale in (
        (0, 0.65),
        (rz * 0.45, 0.95),
        (rz, 1),
        (rz * 1.55, 0.75),
        (rz * 1.85, 0.35),
    ):
        rows.append(
            [
                (
                    center[0] + rx * scale * math.cos(i * math.tau / 12),
                    center[1] + ry * scale * math.sin(i * math.tau / 12),
                    z,
                )
                for i in range(12)
            ]
        )
    connect(part, rows, base)
    return decorate(part, base, bounds)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    variant = int(name.rsplit("_", 1)[1])
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    m = Mesh()
    if variant == 30:
        m.add(
            solid_path(
                30,
                "torso",
                canvas,
                images,
                [
                    (4, 98),
                    (40, 98),
                    (46, 126),
                    (52, 183),
                    (48, 212),
                    (32, 205),
                    (13, 154),
                    (4, 130),
                ],
                [
                    (24, 98, -0.04, 0.04, 0.04),
                    (22, 104, -0.04, 0.16, 0.12),
                    (21, 112, -0.05, 0.20, 0.15),
                    (24, 122, -0.04, 0.21, 0.15),
                    (22, 140, 0, 0.16, 0.13),
                    (29, 160, 0.03, 0.12, 0.09),
                    (42, 184, 0.02, 0.075, 0.07),
                    (46, 202, 0, 0.055, 0.06),
                ],
                12,
            )
        )
        m.add(
            solid_path(
                30,
                "upper_core",
                canvas,
                images,
                [(8, 52), (43, 35), (52, 65), (31, 107), (10, 107)],
                [
                    (25, 100, -0.02, 0.04, 0.04),
                    (22, 94, 0, 0.038, 0.038),
                    (16, 82, 0.01, 0.058, 0.058),
                    (20, 67, 0.02, 0.05, 0.05),
                    (29, 48, 0.03, 0.03, 0.035),
                ],
                10,
            )
        )
        m.add(
            solid_path(
                30,
                "raised_arm",
                canvas,
                images,
                [
                    (2, 25),
                    (22, 24),
                    (29, 37),
                    (24, 55),
                    (29, 72),
                    (24, 100),
                    (14, 94),
                    (11, 61),
                    (3, 50),
                ],
                [
                    (22, 96, -0.14, 0.035, 0.035),
                    (18, 76, -0.16, 0.035, 0.035),
                    (17, 57, -0.19, 0.032, 0.032),
                    (14, 45, -0.2, 0.045, 0.045),
                ],
                10,
            )
        )
        hand_roi = [(0, 24), (24, 24), (30, 39), (23, 52), (0, 52)]
        m.add(
            solid_path(
                30,
                "hand",
                canvas,
                images,
                hand_roi,
                [
                    (18, 54, -0.2, 0.035, 0.035),
                    (15, 48, -0.2, 0.065, 0.055),
                    (16, 43, -0.2, 0.07, 0.055),
                    (13, 39, -0.2, 0.045, 0.04),
                ],
                10,
            )
        )
        fingers = [
            [(13, 43), (9, 35), (6, 29)],
            [(15, 42), (12, 34), (9, 27)],
            [(17, 42), (15, 35), (13, 28)],
            [(19, 43), (18, 36), (17, 31)],
            [(13, 47), (7, 46), (3, 44)],
        ]
        for i, path in enumerate(fingers):
            m.add(
                solid_path(
                    30,
                    "hand",
                    canvas,
                    images,
                    hand_roi,
                    [
                        (
                            x,
                            y,
                            -0.20,
                            0.010 if j < 2 else 0.005,
                            0.010 if j < 2 else 0.005,
                        )
                        for j, (x, y) in enumerate(path)
                    ],
                    6,
                )
            )
        m.add(
            solid_path(
                30,
                "outstretched_arm",
                canvas,
                images,
                [(28, 91), (112, 81), (115, 107), (34, 118)],
                [
                    (33, 110, 0.01, 0.08, 0.065),
                    (50, 105, 0.04, 0.045, 0.04),
                    (76, 102, 0.11, 0.032, 0.03),
                    (103, 98, 0.15, 0.025, 0.027),
                ],
                10,
            )
        )
        for path in (
            [(102, 99), (107, 96), (110, 89)],
            [(104, 97), (108, 92), (109, 84)],
            [(100, 98), (105, 93), (105, 85)],
        ):
            m.add(
                solid_path(
                    30,
                    "outstretched_arm",
                    canvas,
                    images,
                    [(28, 91), (112, 81), (115, 107), (34, 118)],
                    [(x, y, 0.15, 0.009, 0.009) for x, y in path],
                    5,
                )
            )
        m.add(
            solid_path(
                30,
                "raised_leg_core",
                canvas,
                images,
                [(37, 179), (101, 151), (115, 153), (115, 178), (56, 215), (37, 212)],
                [
                    (46, 202, 0.03, 0.05, 0.05),
                    (61, 197, 0.06, 0.045, 0.04),
                    (84, 181, 0.10, 0.035, 0.035),
                    (105, 161, 0.15, 0.035, 0.05),
                ],
                10,
            )
        )
        m.add(
            solid_path(
                30,
                "support_leg_core",
                canvas,
                images,
                [
                    (42, 165),
                    (80, 169),
                    (127, 207),
                    (127, 226),
                    (111, 226),
                    (76, 198),
                    (44, 184),
                ],
                [
                    (43, 174, 0.03, 0.065, 0.05),
                    (66, 183, -0.03, 0.043, 0.04),
                    (91, 199, -0.12, 0.025, 0.03),
                    (118, 216, -0.1875, 0.022, 0.022),
                    (121, 220, -0.03125, 0.022, 0.022),
                ],
                10,
            )
        )
        m.add(foot(30, canvas, images, 121, 223, -0.03125, 0.03, 0.05, 0.025))
        m.add(
            solid_path(
                30,
                "upper_tip",
                canvas,
                images,
                PARTS[30]["upper"],
                [
                    (47.8, 16.5, 0.02, 0.004, 0.006),
                    (49.2, 12.5, 0.02, 0.0025, 0.003),
                    (50, 11, 0.02, 0.0007, 0.001),
                ],
                6,
            )
        )
        depths = {
            "upper": lambda x, y: 0.02 + 0.001 * (y - 70),
            "arm": lambda x, y: 0.04 + 0.0025 * (x - 40),
            "body": lambda x, y: 0.02 + 0.0005 * (y - 160),
            "raised_leg": lambda x, y: 0.06 + 0.002 * (x - 50),
            "support_leg": lambda x, y: max(
                0.04 - 0.003 * (x - 50), (y - 224) / 32 + 0.025
            ),
        }
    else:
        m.add(
            solid_path(
                31,
                "upper_core",
                canvas,
                images,
                [
                    (21, 30),
                    (63, 27),
                    (91, 59),
                    (73, 127),
                    (92, 169),
                    (61, 173),
                    (22, 148),
                ],
                [
                    (41, 42, -0.22, 0.045, 0.045),
                    (35, 66, -0.20, 0.055, 0.05),
                    (31, 92, -0.15, 0.045, 0.04),
                    (27, 124, -0.09, 0.035, 0.035),
                    (32, 139, -0.06, 0.045, 0.04),
                    (58, 151, -0.02, 0.04, 0.04),
                    (84, 163, 0, 0.03, 0.035),
                ],
                12,
            )
        )
        m.add(
            solid_path(
                31,
                "long_leg_core",
                canvas,
                images,
                [(42, 121), (70, 131), (77, 217), (64, 247), (46, 248), (47, 202)],
                [
                    (54, 130, 0.12, 0.065, 0.06),
                    (55, 158, 0.22, 0.055, 0.05),
                    (55, 185, 0.35, 0.04, 0.04),
                    (55, 213, 0.50, 0.035, 0.035),
                    (55, 240, 0.65, 0.03, 0.035),
                ],
                10,
            )
        )
        m.add(
            solid_path(
                31,
                "bent_leg_core",
                canvas,
                images,
                [(51, 128), (73, 140), (91, 162), (87, 184), (65, 188), (58, 170)],
                [
                    (55, 133, 0.08, 0.05, 0.05),
                    (68, 156, 0.07, 0.045, 0.045),
                    (80, 170, 0.06, 0.04, 0.04),
                    (71, 177, 0.08, 0.04, 0.04),
                ],
                10,
            )
        )
        m.add(foot(31, canvas, images, 55, 245.5, 0.671875, 0.04, 0.07, 0.035))
        depths = {
            "upper": lambda x, y: -0.12 + 0.0015 * (y - 35) + 0.001 * (x - 45),
            "bent_leg": lambda x, y: 0.09 + 0.0005 * (y - 150),
            "long_leg": lambda x, y: 0.16 + 0.0045 * (y - 140),
        }
    for label, depth in depths.items():
        m.add(membrane(variant, label, canvas, images, depth))
    return (
        m,
        "Glossy red-and-gold stretched organic sculpture with real rounded limb cores, raised hand where visible, bent legs and finite irregular spiked membranes; original observed variant preserved",
    )
