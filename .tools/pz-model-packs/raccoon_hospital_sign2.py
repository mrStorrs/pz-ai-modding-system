"""Original connected raised clinic lettering on its actual host wall."""

import math
from collections import defaultdict, deque
from PIL import Image, ImageChops
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

NAMES = {f"shisan_poster_{i}" for i in range(36, 40)}
PREFIX = "hospital_sign2_"
K = 78.383666
BACK = -0.5
FRONT = -0.46875
T0 = 128
ORIGIN = -192
# Preserve the original assembled source placement on the host wall.
LIFT = 0.0


def source(art):
    out = Image.new("RGBA", (256, 384))
    for n, (v, im) in sorted(art.items()):
        if n not in NAMES:
            continue
        gy = 39 - int(n.rsplit("_", 1)[1])
        out.alpha_composite(im, (v[4] - 64 * gy - ORIGIN, v[5] + 32 * gy))
    return out


def rectify(art):
    src = source(art)
    rect = src.transform(
        (512, 208),
        Image.Transform.AFFINE,
        (0.5, 0, 0, -0.25, 0.5, T0 - ORIGIN * 0.5),
        Image.Resampling.BICUBIC,
    )
    alpha = rect.getchannel("A").point(lambda v: 255 if v >= 128 else 0)
    shifted = Image.new("L", alpha.size)
    shifted.paste(alpha, (4, 4))
    return rect, ImageChops.darker(alpha, shifted)


def cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def area(r):
    return sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(r, r[1:] + r[:1])) / 2


def simplify(r, tol=0.80):
    def rdp(points):
        a, b = points[0], points[-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        if length < 1e-10:
            return points
        distances = [
            abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / length for p in points[1:-1]
        ]
        if not distances or max(distances) <= tol:
            return [a, b]
        i = 1 + distances.index(max(distances))
        return rdp(points[: i + 1])[:-1] + rdp(points[i:])

    j = max(range(1, len(r)), key=lambda i: math.dist(r[0], r[i]))
    return rdp(r[: j + 1])[:-1] + rdp(r[j:] + [r[0]])[:-1]


def contours(mask):
    edges = set()
    w, h = mask.size

    def filled(x, y):
        return 0 <= x < w and 0 <= y < h and mask.getpixel((x, y)) > 0

    for y in range(h):
        for x in range(w):
            if not filled(x, y):
                continue
            if not filled(x, y - 1):
                edges.add(((x, y), (x + 1, y)))
            if not filled(x + 1, y):
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if not filled(x, y + 1):
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if not filled(x - 1, y):
                edges.add(((x, y + 1), (x, y)))
    links = defaultdict(list)
    for a, b in edges:
        links[a].append(b)
    rings = []
    while edges:
        a, b = min(edges)
        first = a
        ring = [a]
        edges.remove((a, b))
        while b != first:
            ring.append(b)
            choices = [c for c in links[b] if (b, c) in edges]
            assert choices, "open source outline"
            dx, dy = b[0] - a[0], b[1] - a[1]
            c = max(
                choices,
                key=lambda c: math.atan2(
                    dx * (c[1] - b[1]) - dy * (c[0] - b[0]),
                    dx * (c[0] - b[0]) + dy * (c[1] - b[1]),
                ),
            )
            edges.remove((b, c))
            a, b = b, c
        r = simplify(ring)
        if abs(area(r)) > 1:
            rings.append(r)
    counts = defaultdict(int)
    for r in rings:
        for p in r:
            counts[p] += 1
    for r in rings:
        original = r[:]
        for i, p in enumerate(original):
            if counts[p] < 2:
                continue
            a, b = original[i - 1], original[(i + 1) % len(original)]
            u = (p[0] - a[0], p[1] - a[1])
            v = (b[0] - p[0], b[1] - p[1])
            lu = math.hypot(*u)
            lv = math.hypot(*v)
            n = (-u[1] / lu - v[1] / lv, u[0] / lu + v[0] / lv)
            length = math.hypot(*n)
            if length:
                r[i] = (p[0] + 0.05 * n[0] / length, p[1] + 0.05 * n[1] / length)
    return [[(u / 2, v / 2) for u, v in r] for r in rings]


def ear(r):
    ids = list(range(len(r)))
    out = []
    while len(ids) > 3:
        for j, b in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            if cross(r[a], r[b], r[c]) <= 1e-10:
                continue
            if any(
                all(
                    cross(r[t], r[u], r[v]) >= -1e-10
                    for t, u in ((a, b), (b, c), (c, a))
                )
                for v in ids
                if v not in (a, b, c) and r[v] not in (r[a], r[b], r[c])
            ):
                continue
            out.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Non-simple glyph contour")
    return out + [tuple(ids)]


def contains(r, p):
    inside = False
    for a, b in zip(r, r[1:] + r[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            inside = not inside
    return inside


def bridge(outer, holes):
    edges = [
        (a, b) for ring in [outer] + holes for a, b in zip(ring, ring[1:] + ring[:1])
    ]

    def visible(a, b):
        middle = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if not contains(outer, middle) or any(contains(h, middle) for h in holes):
            return False
        for c, d in edges:
            if a in (c, d) or b in (c, d):
                continue
            if (
                cross(a, b, c) * cross(a, b, d) < -1e-10
                and cross(c, d, a) * cross(c, d, b) < -1e-10
            ):
                return False
        return True

    result = outer[:]
    for hole in holes:
        j = min(range(len(hole)), key=lambda j: (hole[j][0], hole[j][1]))
        b = hole[j]
        candidates = sorted((math.dist(a, b), i) for i, a in enumerate(result))
        i = next((i for distance, i in candidates if visible(result[i], b)), None)
        assert i is not None, "No visible glyph counter bridge"
        path = hole[j:] + hole[:j]
        result = result[: i + 1] + path + [path[0], result[i]] + result[i + 1 :]
    return result


def materials(images, art, rect, mask):
    if PREFIX + "print" in images:
        return
    tex = rect.copy()
    valid = []
    for y in range(tex.height):
        for x in range(tex.width):
            if mask.getpixel((x, y)) and tex.getpixel((x, y))[3] >= 128:
                valid.append((x, y))
    assert valid
    pixels = {
        p: tuple(min(255, round(c / 0.755)) for c in tex.getpixel(p)[:3]) + (255,)
        for p in valid
    }
    todo = deque(valid)
    while todo:
        x, y = todo.popleft()
        for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= p[0] < tex.width and 0 <= p[1] < tex.height and p not in pixels:
                pixels[p] = pixels[x, y]
                todo.append(p)
    tex.putdata([pixels[x, y] for y in range(tex.height) for x in range(tex.width)])
    tex.info["source_seeds"] = valid
    images[PREFIX + "print"] = tex
    # Only the observed pale dimensional edge supplies the unseen metal finish.
    pale = [
        p
        for p in rect.getdata()
        if p[3] > 220 and min(p[:3]) > 90 and max(p[:3]) - min(p[:3]) < 45
    ]
    assert pale
    rgb = tuple(round(sum(p[j] for p in pale) / len(pale)) for j in range(3))
    images[PREFIX + "edge"] = Image.new(
        "RGBA", (2, 2), tuple(min(255, round(c * 1.2)) for c in rgb) + (255,)
    )
    images[PREFIX + "back"] = Image.new("RGBA", (2, 2), rgb + (255,))


def whole(art, images):
    rect, mask = rectify(art)
    rings = contours(mask)
    materials(images, art, rect, mask)
    m = Mesh()

    def point(p, x):
        px = p[0] + ORIGIN
        return (
            x,
            (64 + 64 * FRONT - px) / 64,
            (256 + 64 * FRONT - (T0 + p[1])) / K + LIFT,
        )

    def uv(p):
        return (
            (2 * p[0] - 0.5) / (rect.width - 1),
            (2 * p[1] - 0.5) / (rect.height - 1),
        )

    def face(ps, key, coords):
        a, b, c = ps[:3]
        u = tuple(b[j] - a[j] for j in range(3))
        v = tuple(c[j] - a[j] for j in range(3))
        n = (
            u[1] * v[2] - u[2] * v[1],
            u[2] * v[0] - u[0] * v[2],
            u[0] * v[1] - u[1] * v[0],
        )
        length = math.sqrt(sum(q * q for q in n))
        n = tuple(q / length for q in n)
        for i in range(1, len(ps) - 1):
            m.face(
                [ps[0], ps[i], ps[i + 1]],
                PREFIX + key,
                [coords[0], coords[i], coords[i + 1]],
                [n] * 3,
            )

    for outer in [r for r in rings if area(r) > 0]:
        holes = [h for h in rings if area(h) < 0 and contains(outer, h[0])]
        ring = bridge(outer, holes)
        for ids in ear(ring):
            ps = [ring[i] for i in ids]
            face([point(p, FRONT) for p in ps], "print", [uv(p) for p in ps])
            face([point(p, BACK) for p in ps[::-1]], "back", [(0.5, 0.5)] * 3)
    for ring in rings:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            face(
                [point(a, FRONT), point(a, BACK), point(b, BACK), point(b, FRONT)],
                "edge",
                [(0, 0), (1, 0), (1, 1), (0, 1)],
            )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four original grid sections are required")
    m = whole(source_art, images)
    gy = int(props["SpriteGridPos"].split(",")[1])
    out = Mesh()
    low = (4 - 64 * gy - 64) / 64
    high = (68 - 64 * gy - 64) / 64
    for fi, (ps, key, uv) in enumerate(m.faces):
        verts = list(zip(ps, uv))
        if gy > 0:
            verts = clip_polygon(verts, 1, -1, high)
        if gy < 3:
            verts = clip_polygon(verts, -1, 1, -low)
        verts = clean_polygon(verts)
        for i in range(1, len(verts) - 1):
            cells = [verts[0], verts[i], verts[i + 1]]
            out.face(
                [(p[0], p[1] - gy, p[2]) for p, u in cells],
                key,
                [u for p, u in cells],
                [m.face_normals[fi][0]] * 3,
            )
    return (
        out,
        "Original weathered turquoise raised clinic glyphs with finite pale metal edges on actual west wall, exclusive original grid section",
    )
