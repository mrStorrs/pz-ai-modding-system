"""Original raised Seafood City lettering, the source's three-cell second portion."""

import math
from functools import lru_cache
from collections import deque
from PIL import Image, ImageFilter
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon
from raccoon_bar_crane import area, inside, simplify, triangulate

NAMES = {"shisan_poster_" + str(i) for i in range(59, 62)}
CONTEXT = {"shisan_poster_" + str(i) for i in range(56, 62)}
PREFIX = "seafood_sign2_"
K = 78.383666
FRONT = -0.465
BACK = -0.5
SHOULDER = -0.4725
BEVEL = 1.05
UMIN, UMAX, VMIN, VMAX = 30, 258, 80, 160
SCALE = 4


def blue(c):
    return c[3] >= 128 and c[2] > 1.25 * max(c[0], c[1]) and c[2] > 20


def source_canvas(art):
    if not CONTEXT.issubset(art):
        raise ValueError(
            "Original56..61 artwork is required to retain the shared f continuation"
        )
    out = Image.new("RGBA", (464, 448))
    for i in range(56, 62):
        v, im = art["shisan_poster_" + str(i)]
        gx = i - 59
        out.alpha_composite(im, (192 + v[4] + 64 * gx, 96 + v[5] + 32 * gx))
    return out


def sample(canvas, u, py):
    x, y = u + 192 - 0.5, py + 96 - 0.5
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    if ix < 0 or iy < 0 or ix + 1 >= canvas.width or iy + 1 >= canvas.height:
        return (0, 0, 0, 0)
    p = [
        canvas.getpixel((ix, iy)),
        canvas.getpixel((ix + 1, iy)),
        canvas.getpixel((ix, iy + 1)),
        canvas.getpixel((ix + 1, iy + 1)),
    ]
    return tuple(
        p[0][j] * (1 - fx) * (1 - fy)
        + p[1][j] * fx * (1 - fy)
        + p[2][j] * (1 - fx) * fy
        + p[3][j] * fx * fy
        for j in range(4)
    )


def contours(pixels):
    edges = {}
    for x, y in sorted(pixels):
        for n, a, b in [
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ]:
            if n not in pixels:
                edges.setdefault(a, set()).add(b)
    loops = []
    while edges:
        first = min(edges)
        at = first
        last = (first[0] - 1, first[1])
        ring = []
        while True:
            ring.append(at)
            d = (at[0] - last[0], at[1] - last[1])

            def rank(q):
                e = (q[0] - at[0], q[1] - at[1])
                cross = d[0] * e[1] - d[1] * e[0]
                dot = d[0] * e[0] + d[1] * e[1]
                return (0 if cross > 0 else 1 if dot > 0 else 2 if cross < 0 else 3, q)

            nxt = min(edges[at], key=rank)
            edges[at].remove(nxt)
            if not edges[at]:
                del edges[at]
            last, at = at, nxt
            if at == first:
                break
        far = max(range(len(ring)), key=lambda i: math.dist(ring[0], ring[i]))
        p = (
            simplify(ring[: far + 1], 1.1)[:-1]
            + simplify(ring[far:] + ring[:1], 1.1)[:-1]
        )
        if len(p) >= 3 and abs(area(p)) > 1:
            loops.append([(UMIN + x / SCALE, VMIN + y / SCALE) for x, y in p])
    return loops


@lru_cache(maxsize=4)
def source_shapes(data):
    canvas = Image.frombytes("RGBA", (464, 448), data)
    w, h = (UMAX - UMIN) * SCALE, (VMAX - VMIN) * SCALE
    mask = Image.new("L", (w, h))
    for y in range(h):
        q = VMIN + (y + 0.5) / SCALE
        for x in range(w):
            u = UMIN + (x + 0.5) / SCALE
            if blue(sample(canvas, u, q + 0.5 * u)):
                mask.putpixel((x, y), 255)
    mask = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    pixels = {(x, y) for y in range(h) for x in range(w) if mask.getpixel((x, y))}
    loops = contours(pixels)
    shapes = []
    for outer in sorted(
        (p for p in loops if area(p) > 0),
        key=lambda p: (min(q[0] for q in p), min(q[1] for q in p)),
    ):
        if area(outer) < 0.25:
            continue
        holes = [p for p in loops if area(p) < 0 and inside(p[0], outer)]
        poly, tris = triangulate(outer, holes)
        shapes.append((poly, tris, [outer] + holes))
    return shapes


def point(u, q, y=FRONT):
    return ((u - 64) / 64 + FRONT, y, (192 + 64 * FRONT - q) / K)


def source_projection(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def normal(ps):
    a = [ps[1][j] - ps[0][j] for j in range(3)]
    b = [ps[2][j] - ps[0][j] for j in range(3)]
    n = (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )
    length = math.sqrt(sum(v * v for v in n))
    return tuple(v / length for v in n)


def light(n):
    return 0.65 + 0.35 * max(0, 0.3 * n[0] + 0.4 * n[1] + 0.8660254 * n[2])


def offset_ring(ring, distance):
    out = []
    for i, p in enumerate(ring):
        a, b = ring[i - 1], ring[(i + 1) % len(ring)]
        e0 = (p[0] - a[0], p[1] - a[1])
        e1 = (b[0] - p[0], b[1] - p[1])
        l0 = math.hypot(*e0)
        l1 = math.hypot(*e1)
        n0 = (e0[1] / l0, -e0[0] / l0)
        n1 = (e1[1] / l1, -e1[0] / l1)
        v = (n0[0] + n1[0], n0[1] + n1[1])
        length = math.hypot(*v)
        if length < 1e-10:
            out.append((p[0] + distance * n0[0], p[1] + distance * n0[1]))
            continue
        v = (v[0] / length, v[1] / length)
        amount = min(2 * distance, distance / max(0.25, v[0] * n0[0] + v[1] * n0[1]))
        out.append((p[0] + v[0] * amount, p[1] + v[1] * amount))
    for _ in range(2 * len(ring)):
        bad = set()
        for i, a in enumerate(ring):
            j = (i + 1) % len(ring)
            b = ring[j]
            e = (b[0] - a[0], b[1] - a[1])
            f = (out[j][0] - out[i][0], out[j][1] - out[i][1])
            if e[0] * f[0] + e[1] * f[1] <= 1e-6 * (e[0] * e[0] + e[1] * e[1]):
                bad.update((i, j))
        if not bad:
            break
        for j in bad:
            out[j] = tuple(
                ring[j][k] + 0.75 * (out[j][k] - ring[j][k]) for k in range(2)
            )
    else:
        raise ValueError("Nonconvergent source bevel corner repair")
    return out


def build_context(images, art):
    canvas = source_canvas(art)
    shapes = source_shapes(canvas.tobytes())
    frontkey = PREFIX + "original_navy"
    w, h = UMAX - UMIN, VMAX - VMIN
    if frontkey not in images:
        valid = {}
        for y in range(h):
            for x in range(w):
                u, q = UMIN + x + 0.5, VMIN + y + 0.5
                c = sample(canvas, u, q + 0.5 * u)
                if blue(c):
                    valid[x, y] = tuple(min(255, round(v / 0.79)) for v in c[:3])
        if not valid:
            raise ValueError("No original navy face finish")
        queue = deque(valid)
        while queue:
            x, y = queue.popleft()
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                p = x + dx, y + dy
                if 0 <= p[0] < w and 0 <= p[1] < h and p not in valid:
                    valid[p] = valid[x, y]
                    queue.append(p)
        out = Image.new("RGBA", (w, h))
        for p, c in valid.items():
            out.putpixel(p, (*c, 255))
        images[frontkey] = out
    backkey = PREFIX + "rear_silver"
    if backkey not in images:
        images[backkey] = Image.new("RGBA", (2, 2), (132, 134, 128, 255))
    m = Mesh()
    parts = []
    for gi, (poly, tris, rings) in enumerate(shapes):
        first = len(m.faces)
        for tri in tris:
            coords = [poly[i] for i in tri]
            uv = [
                ((u - UMIN - 0.5) / (w - 1), (q - VMIN - 0.5) / (h - 1))
                for u, q in coords
            ]
            m.face([point(u, q) for u, q in coords], frontkey, uv)
        expanded = [offset_ring(r, BEVEL) for r in rings]
        backpoly, backtris = triangulate(expanded[0], expanded[1:])
        for tri in backtris:
            m.face(
                [point(*backpoly[j], BACK) for j in tri[::-1]],
                backkey,
                [(0.5, 0.5)] * 3,
            )
        side_quads = []
        for ring, outer in zip(rings, expanded):
            for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
                oa, ob = outer[i], outer[(i + 1) % len(outer)]
                side_quads.append(
                    [point(*a), point(*oa, SHOULDER), point(*ob, SHOULDER), point(*b)]
                )
                side_quads.append(
                    [
                        point(*oa, SHOULDER),
                        point(*oa, BACK),
                        point(*ob, BACK),
                        point(*ob, SHOULDER),
                    ]
                )
        for ps in side_quads:
            nn = normal(ps)
            samples = []
            if nn[0] * 0.612372 + nn[1] * 0.612372 + nn[2] * 0.5 > 0:
                for ti in range(1, 5):
                    for si in range(1, 5):
                        s, t = si / 5, ti / 5
                        p = tuple(
                            ps[0][j] * (1 - s) * (1 - t)
                            + ps[1][j] * s * (1 - t)
                            + ps[2][j] * s * t
                            + ps[3][j] * (1 - s) * t
                            for j in range(3)
                        )
                        u, py = source_projection(p)
                        c = sample(canvas, u, py)
                        if c[3] >= 160 and not blue(c) and max(c[:3]) > 35:
                            samples.append(c)
            rgb = (
                tuple(
                    min(
                        255,
                        round(sum(c[j] for c in samples) / len(samples) / light(nn)),
                    )
                    for j in range(3)
                )
                if samples
                else (204, 205, 198)
            )
            # Four-level quantization shares small finish tiles without changing the original edge field visibly.
            rgb = tuple(min(255, round(v / 4) * 4) for v in rgb)
            key = PREFIX + "silver_" + "_".join(map(str, rgb))
            if key not in images:
                images[key] = Image.new("RGBA", (2, 2), (*rgb, 255))
            m.face(ps[:3], key, [(0.5, 0.5)] * 3)
            m.face([ps[0], ps[2], ps[3]], key, [(0.5, 0.5)] * 3)
        parts.append(("source_glyph_" + str(gi), first, len(m.faces)))
    m.authored_parts = parts
    return m


def clip_source(mesh, lower=None, upper=None):
    out = Mesh()
    parts = []
    openparts = []
    for label, start, end in mesh.authored_parts:
        first = len(out.faces)
        before = []
        for ps, key, uv in mesh.faces[start:end]:
            before.extend(64 * (p[0] - p[1]) + 64 for p in ps)
            vertices = list(zip(ps, uv))
            if lower is not None:
                vertices = clip_polygon(vertices, -1, 1, -(lower - 64) / 64)
            if upper is not None:
                vertices = clip_polygon(vertices, 1, -1, (upper - 64) / 64)
            vertices = clean_polygon(vertices)
            if len(vertices) >= 3:
                out.face([p for p, u in vertices], key, [u for p, u in vertices])
        if len(out.faces) > first:
            parts.append((label, first, len(out.faces)))
            if lower is not None and min(before) < lower < max(before):
                openparts.append(label)
    out.authored_parts = parts
    out.open_join_parts = openparts
    return out


def build_whole(images, art):
    return clip_source(build_context(images, art), lower=60)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if props.get("Facing") != "S":
        raise ValueError("Unexpected source facing")
    if source_art is None:
        raise ValueError("Verified source context required")
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    whole = build_whole(images, source_art)
    lower = 60 + gx * 64
    upper = lower + 64 if gx < 2 else None
    out = clip_source(whole, lower, upper).transformed(dx=-gx)
    return (
        out,
        "Original raised navy Seafood City lettering continuation: finite source-shaped silver edges, real letter counter holes, backY−.5 north-wall contact, exclusive source-u ownership and uncapped shared f join",
    )
