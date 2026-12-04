"""Original raised crab/Seafood lettering, exclusively owned by its three source cells."""

import math
from collections import deque
from PIL import Image, ImageFilter
from model_geometry import Mesh
from mesh_clip import clip_polygon, clean_polygon

P = "seafood_sign1_"
K = 78.383666
FRONT = -0.465
SHOULDER = -0.4725
BACK = -0.5
BEVEL = 1.05
U0 = 68
U1 = 300
V0 = 60
V1 = 160
SCALE = 4
NAMES = tuple(f"shisan_poster_{i}" for i in range(56, 59))
CONTEXT = tuple(f"shisan_poster_{i}" for i in range(56, 62))
HASHES = {
    "shisan_poster_56": "efd92d49c3908b8f28a662acb399c5f52380049873709d47dcd7199f37df8cb0",
    "shisan_poster_57": "a70f33f25cb06a7b35e68e46e428ed0ad1db591408a0a7cd3b2a18060a4490cd",
    "shisan_poster_58": "5e186f453c814a1b5e2942e64dfc51f8a6d174c0527360b2a2b5cb449c1d0e3e",
    "shisan_poster_59": "ac6a34b079e092820b0b2ed28d34db21bbf8fbaf95490863826634e6c31a2aae",
    "shisan_poster_60": "61519f63cd7ffcec9f0d02fbcc8983764c1d6f3faf5ec134c9c1d1ace6f17f30",
    "shisan_poster_61": "7b44a68da89e66f0f7a046e2196c73a2bd64984a17c8600023de2ea3db0e05ee",
}
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a = [ps[1][j] - ps[0][j] for j in range(3)]
    b = [ps[2][j] - ps[0][j] for j in range(3)]
    n = tuple(
        a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
        for j in range(3)
    )
    q = math.sqrt(dot(n, n))
    assert q > 1e-12
    return tuple(v / q for v in n)


def project(p):
    x, y, z = p
    return (64 * (x - y) + 64, 224 + 32 * (x + y) - K * z)


def point(u, v, y):
    return ((u - 64) / 64 + FRONT, y, (192 + 64 * FRONT - v) / K)


def sample(src, u, v):
    x = u - 0.5
    y = v + 0.5 * u - 0.5
    ix = math.floor(x)
    iy = math.floor(y)
    fx = x - ix
    fy = y - iy
    out = [0.0, 0.0, 0.0, 0.0]
    for dx, dy, weight in (
        (0, 0, (1 - fx) * (1 - fy)),
        (1, 0, fx * (1 - fy)),
        (0, 1, (1 - fx) * fy),
        (1, 1, fx * fy),
    ):
        if 0 <= ix + dx < src.width and 0 <= iy + dy < src.height:
            c = src.getpixel((ix + dx, iy + dy))
            for j in range(4):
                out[j] += c[j] * weight
    return tuple(out)


def navy(c):
    return c[3] >= 128 and c[2] > 1.25 * max(c[0], c[1]) and c[2] > 20


def red(c):
    return c[3] >= 128 and c[0] > 1.25 * max(c[1], c[2]) and c[0] > 60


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


def contours(mask, tolerance=1.1):
    edges = {}
    for x, y in sorted(mask):
        for neighbour, p, q in (
            ((x, y - 1), (x, y), (x + 1, y)),
            ((x + 1, y), (x + 1, y), (x + 1, y + 1)),
            ((x, y + 1), (x + 1, y + 1), (x, y + 1)),
            ((x - 1, y), (x, y + 1), (x, y)),
        ):
            if neighbour not in mask:
                edges.setdefault(p, set()).add(q)
    loops = []
    while edges:
        start = min(edges)
        current = start
        last = (start[0] - 1, start[1])
        ring = []
        while True:
            ring.append(current)
            d = (current[0] - last[0], current[1] - last[1])
            choices = edges[current]

            def rank(q):
                e = (q[0] - current[0], q[1] - current[1])
                cross = d[0] * e[1] - d[1] * e[0]
                dot = d[0] * e[0] + d[1] * e[1]
                return (0 if cross > 0 else 1 if dot > 0 else 2 if cross < 0 else 3, q)

            nxt = min(choices, key=rank)
            choices.remove(nxt)
            if not choices:
                del edges[current]
            last, current = current, nxt
            if current == start:
                break
        far = max(range(len(ring)), key=lambda i: math.dist(ring[0], ring[i]))
        simple = (
            simplify(ring[: far + 1], tolerance)[:-1]
            + simplify(ring[far:] + [ring[0]], tolerance)[:-1]
        )
        if len(simple) >= 3:
            loops.append(simple)
    return loops


def offset_ring(ring, d):
    result = []
    for a, b, c in zip(ring[-1:] + ring[:-1], ring, ring[1:] + ring[:1]):
        v0 = (b[0] - a[0], b[1] - a[1])
        v1 = (c[0] - b[0], c[1] - b[1])
        l0 = math.hypot(*v0)
        l1 = math.hypot(*v1)
        n0 = (v0[1] / l0, -v0[0] / l0)
        n1 = (v1[1] / l1, -v1[0] / l1)
        bis = (n0[0] + n1[0], n0[1] + n1[1])
        length = math.hypot(*bis)
        if length < 1e-8:
            bis = n0
        else:
            bis = (bis[0] / length, bis[1] / length)
        amount = min(2 * d, d / max(0.25, bis[0] * n0[0] + bis[1] * n0[1]))
        result.append((b[0] + bis[0] * amount, b[1] + bis[1] * amount))
    # Narrow corners need a smaller local miter to keep the offset ring simple.
    for _ in range(2 * len(ring)):
        bad = []
        for i, a in enumerate(ring):
            j = (i + 1) % len(ring)
            b = ring[j]
            e = (b[0] - a[0], b[1] - a[1])
            o = (result[j][0] - result[i][0], result[j][1] - result[i][1])
            if e[0] * o[0] + e[1] * o[1] <= 1e-6 * (e[0] * e[0] + e[1] * e[1]):
                bad.append(i)
        if not bad:
            break
        for j in sorted({q for i in bad for q in (i, (i + 1) % len(ring))}):
            result[j] = tuple(
                ring[j][k] + 0.75 * (result[j][k] - ring[j][k]) for k in (0, 1)
            )
    else:
        raise ValueError("Offset corner did not resolve")
    return result


def source_sheet(art):
    src = Image.new("RGBA", (512, 512))
    for i, n in enumerate(CONTEXT):
        v, im = art[n]
        src.alpha_composite(im, (v[4] + 64 * i, v[5] + 32 * i))
    return src


def prepare(images, art):
    marker = P + "face"
    if marker in images:
        return
    src = source_sheet(art)
    ww = (U1 - U0) * SCALE
    hh = (V1 - V0) * SCALE
    rgba = []
    mask = Image.new("L", (ww, hh))
    data = []
    for y in range(hh):
        for x in range(ww):
            c = sample(src, U0 + (x + 0.5) / SCALE, V0 + (y + 0.5) / SCALE)
            rgba.append(c)
            data.append(255 if navy(c) or red(c) else 0)
    mask.putdata(data)
    mask = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    active = bytearray(1 if q else 0 for q in mask.getdata())
    seen = bytearray(ww * hh)
    # Only enclosed opaque printed details are filled; true source-transparent holes remain open.
    for i in range(ww * hh):
        if active[i] or seen[i]:
            continue
        stack = [i]
        seen[i] = 1
        component = []
        opaque = True
        boundary = False
        while stack:
            q = stack.pop()
            component.append(q)
            x = q % ww
            y = q // ww
            opaque = opaque and rgba[q][3] >= 128
            boundary = boundary or x == 0 or y == 0 or x == ww - 1 or y == hh - 1
            for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= xx < ww and 0 <= yy < hh:
                    j = yy * ww + xx
                    if not active[j] and not seen[j]:
                        seen[j] = 1
                        stack.append(j)
        if opaque and not boundary:
            for q in component:
                active[q] = 1
    pixels = {(i % ww, i // ww) for i, q in enumerate(active) if q}
    rawloops = contours(pixels)
    loops = []
    for ring in rawloops:
        ring = [(U0 + x / SCALE, V0 + y / SCALE) for x, y in ring]
        changed = True
        while changed and len(ring) > 3:
            changed = False
            for j, b in enumerate(ring):
                a, c = ring[j - 1], ring[(j + 1) % len(ring)]
                if (
                    abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]))
                    < 1e-9
                ):
                    del ring[j]
                    changed = True
                    break
        if abs(area(ring)) > 0.10:
            loops.append(ring)
    outers = [q for q in loops if area(q) > 0]
    holes = [q for q in loops if area(q) < 0]
    groups = []
    for outer in outers:
        hs = [
            h
            for h in holes
            if inside(h[0], outer)
            and not any(
                abs(area(o)) < abs(area(outer)) and inside(h[0], o) for o in outers
            )
        ]
        poly, tri = triangulate(outer, hs)
        groups.append((outer, hs, poly, tri))
    # Original front color is extended only under the finite contour, without alpha fringes.
    colors = {}
    queue = deque()
    for i, q in enumerate(active):
        if (
            q
            and rgba[i][3] >= 128
            and (navy(rgba[i]) or red(rgba[i]) or U0 + (i % ww + 0.5) / SCALE < 147)
        ):
            colors[i] = tuple(min(255, round(c / 0.79)) for c in rgba[i][:3]) + (255,)
            queue.append(i)
    while queue:
        i = queue.popleft()
        x = i % ww
        y = i // ww
        for xx, yy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= xx < ww and 0 <= yy < hh:
                j = yy * ww + xx
                if j not in colors:
                    colors[j] = colors[i]
                    queue.append(j)
    high = Image.new("RGBA", (ww, hh))
    high.putdata([colors[i] for i in range(ww * hh)])
    texture = high.resize((ww // 2, hh // 2), Image.Resampling.LANCZOS)
    texture.putalpha(255)
    images[marker] = texture
    images[P + "back"] = Image.new("RGBA", (1, 1), (132, 134, 128, 255))
    faces = []
    samples = []

    def add(ps, key, uv=None):
        if min(project(p)[0] for p in ps) > 252 + 1e-8:
            return
        if uv is None:
            uv = [(0.5, 0.5)] * len(ps)
        for j in range(1, len(ps) - 1):
            faces.append(([ps[0], ps[j], ps[j + 1]], key, [uv[0], uv[j], uv[j + 1]]))

    def edge_color(ps, crab=False):
        nn = normal(ps)
        shade = 0.65 + 0.35 * max(0, dot(nn, LIGHT))
        evidence = []
        if dot(nn, CAM) > 1e-8:
            for s in (0.2, 0.4, 0.6, 0.8):
                for t in (0.2, 0.4, 0.6, 0.8):
                    p = tuple(
                        (1 - s) * (1 - t) * ps[0][j]
                        + s * (1 - t) * ps[1][j]
                        + s * t * ps[2][j]
                        + (1 - s) * t * ps[3][j]
                        for j in range(3)
                    )
                    u, py = project(p)
                    c = sample(src, u, py - 0.5 * u)
                    if (
                        c[3] >= 160
                        and not navy(c)
                        and (not crab or not red(c))
                        and max(c[:3]) > 35
                    ):
                        evidence.append((u, py, c))
        rgb = (
            tuple(
                min(
                    255,
                    round(
                        min(255, sum(c[2][j] for c in evidence) / len(evidence) / shade)
                        / 4
                    )
                    * 4,
                )
                for j in range(3)
            )
            if evidence
            else (204, 205, 198)
        )
        key = P + "edge_" + "_".join(map(str, rgb))
        if key not in images:
            images[key] = Image.new("RGBA", (1, 1), rgb + (255,))
        samples.append(
            {
                "quad": ps,
                "source_samples": [(u, y) for u, y, c in evidence],
                "rgb": rgb,
                "fallback": not bool(evidence),
            }
        )
        return key

    for outer, hs, poly, tri in groups:
        letter = min(q[0] for q in outer) > 140 and any(
            navy(
                sample(
                    src,
                    sum(poly[i][0] for i in ids) / 3,
                    sum(poly[i][1] for i in ids) / 3,
                )
            )
            for ids in tri
        )
        for ids in tri:
            ps = [point(*poly[i], FRONT) for i in ids]
            uv = [
                ((poly[i][0] - U0) / (U1 - U0), (poly[i][1] - V0) / (V1 - V0))
                for i in ids
            ]
            add(ps, marker, uv)
            if not letter:
                add([(x, BACK, z) for x, y, z in ps[::-1]], P + "back")
        if letter:
            expanded = [offset_ring(r, BEVEL) for r in [outer] + hs]
            assert area(expanded[0]) > 0 and all(area(h) < 0 for h in expanded[1:])
            ep, et = triangulate(expanded[0], expanded[1:])
            for ids in et:
                add([point(*ep[i], BACK) for i in ids[::-1]], P + "back")
            for ring, edge in zip([outer] + hs, expanded):
                for j, a in enumerate(ring):
                    k = (j + 1) % len(ring)
                    b = ring[k]
                    aa = point(*a, FRONT)
                    bb = point(*b, FRONT)
                    ea = point(*edge[j], SHOULDER)
                    eb = point(*edge[k], SHOULDER)
                    for ps in (
                        [aa, ea, eb, bb],
                        [ea, (ea[0], BACK, ea[2]), (eb[0], BACK, eb[2]), eb],
                    ):
                        if min(project(p)[0] for p in ps) <= 252 + 1e-8:
                            add(ps, edge_color(ps))
        else:
            for ring in [outer] + hs:
                for a, b in zip(ring, ring[1:] + ring[:1]):
                    aa = point(*a, FRONT)
                    bb = point(*b, FRONT)
                    ps = [aa, (aa[0], BACK, aa[2]), (bb[0], BACK, bb[2]), bb]
                    if min(project(p)[0] for p in ps) <= 252 + 1e-8:
                        add(ps, edge_color(ps, True))
    texture.info.update(
        faces=faces,
        loops=loops,
        edge_samples=samples,
        groups=len(groups),
        holes=len(holes),
        mask_pixels=len(pixels),
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    from match_semantics import art_hash

    assert art_hash(values, image) == HASHES[name], "Original source drift"
    assert source_art is not None and all(
        n in source_art for n in CONTEXT
    ), "Pass original six-cell context for the shared f contour"
    for n in CONTEXT:
        assert art_hash(*source_art[n]) == HASHES[n], "Context source drift"
    prepare(images, source_art)
    index = NAMES.index(name)
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    assert (gx, gy) == (index, 0) and props["Facing"] == "S"
    low = None if index == 0 else (60 + 64 * index)
    high = 124 + 64 * index
    out = Mesh()
    for ps, key, uv in images[P + "face"].info["faces"]:
        verts = list(zip(ps, uv))
        if low is not None:
            verts = clip_polygon(verts, -1, 1, -(low - 64) / 64)
        verts = clip_polygon(verts, 1, -1, (high - 64) / 64)
        verts = clean_polygon(verts)
        if len(verts) >= 3:
            points = [(p[0] - gx, p[1], p[2]) for p, u in verts]
            uvs = [u for p, u in verts]
            if (
                math.dist(points[0], points[1]) > 1e-8
                and sum(v * v for v in normal(points)) > 0
            ):
                out.face(points, key, uvs)
    assert out.triangles() <= 5000
    return (
        out,
        "Original raised crab and partial Seafood lettering, source-u partitioned across three north-wall cells with true holes and shared open f continuation",
    )
