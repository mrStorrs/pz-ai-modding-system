"""Original four-cell Morea hospital cutout sign, mounted on the west wall."""

import math
from collections import deque
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition
from raccoon_bar_crane import area, inside, triangulate, simplify

P = "hospital_sign1_"
NAMES = {f"shisan_poster_{i}" for i in range(32, 36)}
BACK = -0.5
FRONT = -0.475
K = 78.383666
ORIGIN = 256
PRINT_GAIN = 1 / 0.755


def contours(mask):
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
            simplify(ring[: far + 1], 1.0)[:-1]
            + simplify(ring[far:] + [ring[0]], 1.0)[:-1]
        )
        if len(simple) >= 3:
            loops.append(simple)
    return loops


def project(p):
    x, y, z = p
    return ORIGIN + 64 * (x - y), 224 + 32 * (x + y) - K * z


def point(p, x):
    u, v = p
    y = FRONT - (u - ORIGIN) / 64
    return (x, y, (224 + 32 * (FRONT + y) - v) / K)


def prepare(images, art):
    if P + "front" in images:
        return
    source = Image.new("RGBA", (320, 384))
    for n in sorted(NAMES, reverse=True):
        values, im = art[n]
        gy = 35 - int(n.rsplit("_", 1)[1])
        source.alpha_composite(im, (192 - 64 * gy + values[4], 32 * gy + values[5]))
    # Oversampling permits half-pixel contour fidelity without pixel-sized edge bricks.
    maskim = source.getchannel("A").resize((1280, 1536), Image.Resampling.BILINEAR)
    mask = {
        (x, y)
        for y in range(1536)
        for x in range(1280)
        if maskim.getpixel((x, y)) >= 128
    }
    mask = {p for p in mask if (p[0] - 6, p[1] - 3) in mask}
    loops = [[tuple(v / 4 for v in q) for q in ring] for ring in contours(mask)]
    outer = [r for r in loops if area(r) > 0]
    holes = [r for r in loops if area(r) < 0]
    pieces = []
    for ring in outer:
        if area(ring) < 0.2:
            continue
        hh = [h for h in holes if inside(h[0], ring)]
        poly, ts = triangulate(ring, hh)
        pieces.append((ring, hh, poly, ts))
    colors = source.copy()
    queue = deque()
    seen = set()
    neutral = []
    for y in range(source.height):
        for x in range(source.width):
            r, g, b, a = source.getpixel((x, y))
            if a >= 128:
                queue.append((x, y))
                seen.add((x, y))
                colors.putpixel((x, y), (r, g, b, 255))
            if a >= 200 and max(r, g, b) - min(r, g, b) < 35 and r > 70:
                neutral.append((r, g, b))
    while queue:
        x, y = queue.popleft()
        c = colors.getpixel((x, y))
        for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= q[0] < 320 and 0 <= q[1] < 384 and q not in seen:
                seen.add(q)
                colors.putpixel(q, c)
                queue.append(q)
    colors = colors.point(lambda c: min(255, round(c * PRINT_GAIN)))
    colors.putalpha(255)
    colors.info["pieces"] = pieces
    images[P + "front"] = colors
    neutral.sort(key=sum)
    c = neutral[len(neutral) // 2]
    images[P + "edge"] = Image.new("RGBA", (4, 4), c + (255,))
    images[P + "rear"] = Image.new(
        "RGBA", (4, 4), tuple(round(v * 0.72) for v in c) + (255,)
    )


def build(images):
    m = Mesh()
    uv = lambda p: ((p[0] - 0.5) / 319, (p[1] - 0.5) / 383)
    for outer, holes, poly, ts in images[P + "front"].info["pieces"]:
        for ids in ts:
            ps = [poly[i] for i in ids]
            m.face([point(p, FRONT) for p in ps], P + "front", [uv(p) for p in ps])
            m.face(
                [point(p, BACK) for p in ps[::-1]], P + "rear", [(0, 0), (1, 0), (1, 1)]
            )
        for ring in [outer] + holes:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                m.face(
                    [point(a, FRONT), point(a, BACK), point(b, BACK), point(b, FRONT)],
                    P + "edge",
                    [(0, 0), (0, 1), (1, 1), (1, 0)],
                )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    prepare(images, source_art)
    gy = int(props["SpriteGridPos"].split(",")[1])
    whole = build(images).transformed(dy=-gy)
    p = dict(props, _GridCells=((0, 0), (0, 1), (0, 2), (0, 3)))
    return (
        partition(whole, p),
        "Original Morea hospital medical illustration and open cutout letters, finite metal edges and wall-contact rear X-0.5, uniquely partitioned four-cell sign",
    )
