"""Original gilded Casino crest: finite embossed wall plaque and true piercings."""

import math
from collections import defaultdict, deque
from functools import lru_cache
from PIL import Image, ImageDraw, ImageChops, ImageFilter
from model_geometry import Mesh
from mesh_clip import clean_polygon

NAMES = {f"shisan_bar_{i}" for i in range(108, 112)}
PREFIX = "casino_logo_"
GROUPS = {
    "S": ("shisan_bar_108", "shisan_bar_109"),
    "E": ("shisan_bar_111", "shisan_bar_110"),
}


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


def refine_surface(poly, tris, limit=40):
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
        marked = {e for e in edges if math.dist(vertices[e[0]], vertices[e[1]]) > limit}
        if not marked:
            break
        midpoint = {}
        for a, b in sorted(marked):
            p = tuple((vertices[a][j] + vertices[b][j]) / 2 for j in range(2))
            if p not in lookup:
                lookup[p] = len(vertices)
                vertices.append(p)
            midpoint[a, b] = lookup[p]
        refined = []
        for t in tris:
            cuts = [
                k for k in range(3) if tuple(sorted((t[k], t[(k + 1) % 3]))) in marked
            ]
            if not cuts:
                refined.append(t)
                continue
            if len(cuts) == 1:
                k = cuts[0]
                a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
                m = midpoint[tuple(sorted((a, b)))]
                refined.extend(((a, m, c), (m, b, c)))
            elif len(cuts) == 2:
                k = next(k for k in range(3) if k in cuts and (k + 1) % 3 in cuts)
                a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]
                m = midpoint[tuple(sorted((a, b)))]
                n = midpoint[tuple(sorted((b, c)))]
                refined.extend(((b, n, m), (a, m, c), (m, n, c)))
            else:
                a, b, c = t
                m = midpoint[tuple(sorted((a, b)))]
                n = midpoint[tuple(sorted((b, c)))]
                q = midpoint[tuple(sorted((c, a)))]
                refined.extend(((a, m, q), (m, b, n), (q, n, c), (m, n, q)))
        tris = refined
    return vertices, tris


def source_canvas(art, face):
    canvas = Image.new("RGBA", (256, 320))
    for name in GROUPS[face]:
        values, image = art[name]
        index = int(name.rsplit("_", 1)[1])
        gx, gy = (0, 0) if index in (108, 111) else ((1, 0) if index == 109 else (0, 1))
        canvas.alpha_composite(
            image, (64 + values[4] + 64 * (gx - gy), values[5] + 32 * (gx + gy))
        )
    return canvas


def loops_for(canvas):
    alpha = (
        canvas.getchannel("A")
        .resize((512, 640), Image.Resampling.BILINEAR)
        .point(lambda x: 255 if x >= 110 else 0)
    )
    pixels = {(x, y) for y in range(640) for x in range(512) if alpha.getpixel((x, y))}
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
        current = start
        poly = [start]
        while True:
            nxt = edges[current].pop()
            if not edges[current]:
                del edges[current]
            if nxt == start:
                break
            poly.append(nxt)
            current = nxt
        if len(poly) < 4 or abs(area(poly)) < 10:
            continue
        j = max(range(1, len(poly)), key=lambda i: math.dist(poly[0], poly[i]))
        poly = (
            simplify(poly[: j + 1], 0.9)[:-1] + simplify(poly[j:] + poly[:1], 0.9)[:-1]
        )
        if len(poly) > 2 and abs(area(poly)) > 4:
            loops.append([(x / 2, y / 2) for x, y in poly])
    return loops


def finishes(images, face, canvas):
    key = PREFIX + face
    if key in images:
        return key
    # Only actual crest foreground supplies recovered edge colors.
    valid = {
        (x, y)
        for y in range(320)
        for x in range(256)
        if canvas.getpixel((x, y))[3] > 245
    }
    field = canvas.copy()
    queue = deque(sorted(valid))
    seen = set(valid)
    while queue:
        x, y = queue.popleft()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < 256 and 0 <= q[1] < 320 and q not in seen:
                field.putpixel(q, field.getpixel((x, y)))
                seen.add(q)
                queue.append(q)
    gain = 1 / (0.65 + 0.35 * (0.4 if face == "S" else 0.3))
    field = field.point(lambda v: min(255, round(v * gain)))
    field.putalpha(255)
    images[key] = field
    pixels = [canvas.getpixel(p)[:3] for p in sorted(valid)]
    gold = [
        p
        for p in pixels
        if p[0] > 120 and p[1] > 65 and p[0] > p[2] * 1.5 and p[1] > p[2] * 1.4
    ]
    rgb = tuple(round(sum(p[j] for p in gold) / len(gold)) for j in range(3))
    images[key + "_edge"] = Image.new("RGBA", (8, 8), rgb + (255,))
    images[key + "_rear"] = Image.new("RGBA", (8, 8), (93, 61, 22, 255))
    return key


def relief_depth(u, v, face):
    sign = 1 if face == "S" else -1
    q = v - sign * 0.5 * (u - 128)
    center = 164 if face == "S" else 91
    # Distinct raised crown, convex shield and carved scrolls share a continuous metal back.
    ellipse = ((u - center) / 46) ** 2 + ((q - 113) / 59) ** 2
    shield = max(0, 1 - ellipse)
    crown = max(0, min(1, (72 - q) / 12))
    scroll = max(0, 1 - abs(q - 127) / 61) * max(0, min(1, (abs(u - center) - 31) / 16))
    return 0.040 + 0.070 * shield + 0.032 * crown + 0.035 * scroll


def improve_triangles(poly, tris):
    def cross(a, b, c):
        return (poly[b][0] - poly[a][0]) * (poly[c][1] - poly[a][1]) - (
            poly[b][1] - poly[a][1]
        ) * (poly[c][0] - poly[a][0])

    def quality(t):
        a, b, c = t
        den = sum(math.dist(poly[t[k]], poly[t[(k + 1) % 3]]) ** 2 for k in range(3))
        return cross(a, b, c) / den

    tris = list(tris)
    for _ in range(40):
        owners = defaultdict(list)
        for i, t in enumerate(tris):
            for k in range(3):
                owners[tuple(sorted((t[k], t[(k + 1) % 3])))].append(
                    (i, t[k], t[(k + 1) % 3], t[(k + 2) % 3])
                )
        changed = set()
        for rows in owners.values():
            if len(rows) != 2:
                continue
            (i, a, b, c), (j, bb, aa, d) = rows
            if i in changed or j in changed or len({a, b, c, d}) < 4:
                continue
            one = (c, d, b)
            two = (d, c, a)
            if cross(*one) <= 1e-8 or cross(*two) <= 1e-8:
                continue
            if (
                min(quality(one), quality(two))
                <= min(quality(tris[i]), quality(tris[j])) + 1e-8
            ):
                continue
            tris[i] = one
            tris[j] = two
            changed.update((i, j))
        if not changed:
            break
    return tris


@lru_cache(maxsize=4)
def surface_tessellation(alpha_bytes):
    canvas = Image.new("RGBA", (256, 320))
    canvas.putalpha(Image.frombytes("L", (256, 320), alpha_bytes))
    loops = loops_for(canvas)
    outers = [p for p in loops if area(p) > 0]
    holes = [p for p in loops if area(p) < 0]
    result = []
    for outer in outers:
        inner = [h for h in holes if inside(h[0], outer)]
        poly, tris = triangulate(outer, inner)
        poly, tris = refine_surface(poly, tris)
        tris = improve_triangles(poly, tris)
        result.append((tuple(poly), tuple(tris)))
    return tuple(result)


def whole(art, face, images):
    from collections import Counter

    canvas = source_canvas(art, face)
    key = finishes(images, face, canvas)
    mesh = Mesh()

    def point(p, depth):
        u, v = p
        offset = (u - 128) / 64
        d = -0.5 + depth
        x, y = (d + offset, d) if face == "S" else (d, d - offset)
        return (x, y, (224 + 32 * (x + y) - v) / 78.383666)

    for poly, tris in surface_tessellation(canvas.getchannel("A").tobytes()):
        front = [point(p, relief_depth(*p, face)) for p in poly]
        back = [point(p, 0) for p in poly]
        uv = [((u - 0.5) / 255, (v - 0.5) / 319) for u, v in poly]
        counts = Counter(
            tuple(sorted((t[k], t[(k + 1) % 3]))) for t in tris for k in range(3)
        )
        reverse = False
        for t in tris:
            ids = t[::-1] if reverse else t
            mesh.face([front[i] for i in ids], key, [uv[i] for i in ids])
            mesh.face([back[i] for i in ids[::-1]], key + "_rear")
            for k in range(3):
                a, b = ids[k], ids[(k + 1) % 3]
                if counts[tuple(sorted((a, b)))] == 1:
                    mesh.face(
                        [front[b], front[a], back[a], back[b]],
                        key + "_edge",
                        [(0, 0), (1, 0), (1, 1), (0, 1)],
                    )
    mesh.smooth({key})
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Casino crest requires its original two-cell source assembly")
    face = props["Facing"]
    mesh = whole(source_art, face, images)
    cut = 0.46875 if face == "S" else -0.53125
    # The original source cells split the plaque at a screen column, not its physical midpoint.
    axis = 0 if face == "S" else 1
    snapped = []
    for i, (points, mat, uv) in enumerate(mesh.faces):
        row = []
        for p in points:
            difference = p[0] - p[1] - cut
            row.append(
                tuple(
                    p[j]
                    + (
                        (-difference if axis == 0 else difference)
                        if j == axis and abs(difference) < 0.0001
                        else 0
                    )
                    for j in range(3)
                )
            )
        snapped.append((row, mat, uv))
    mesh.faces = snapped
    keep_low = name in ("shisan_bar_108", "shisan_bar_110")
    direction = 1 if keep_low else -1
    result = Mesh()
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    for fi, (points, mat, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(fi)
        vertices = [
            (p, tuple(t) + (tuple(normals[i]) if normals else ()))
            for i, (p, t) in enumerate(zip(points, uv))
        ]
        clipped = []
        previous = vertices[-1]
        before = direction * (previous[0][0] - previous[0][1] - cut)
        for current in vertices:
            now = direction * (current[0][0] - current[0][1] - cut)
            if (before <= 0) != (now <= 0):
                t = before / (before - now)
                clipped.append(
                    (
                        tuple(
                            previous[0][j] + t * (current[0][j] - previous[0][j])
                            for j in range(3)
                        ),
                        tuple(
                            previous[1][j] + t * (current[1][j] - previous[1][j])
                            for j in range(len(current[1]))
                        ),
                    )
                )
            if now <= 0:
                clipped.append(current)
            previous, before = current, now
        clipped = clean_polygon(clipped)
        for i in range(1, len(clipped) - 1):
            triangle = [clipped[j] for j in (0, i, i + 1)]
            ps = [(p[0] - gx, p[1] - gy, p[2]) for p, a in triangle]
            tex = [a[:2] for p, a in triangle]
            ns = None
            if normals:
                ns = []
                for p, a in triangle:
                    n = a[2:]
                    length = math.sqrt(sum(v * v for v in n))
                    ns.append(tuple(v / length for v in n))
            result.face(ps, mat, tex, ns)
    return (
        result,
        "Gilded Casino crown-and-shield relief plaque with original nameboard/artwork, pierced scrollwork, finite gold edges and planar wall-contact reverse; exclusive original two-cell section",
    )
