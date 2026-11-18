"""Source-registered finite autumn leaf scatters with shallow folded surfaces."""

import math
from collections import defaultdict
from PIL import Image
from model_geometry import Mesh
from raccoon_juke_box import area, inside, simplify, triangulate

NAMES = {f"shisan_plant_{i}" for i in range(24, 38)}
K = 78.383666
PREFIX = "fallen_leaves_"


def outlines(image):
    w, h = image.size
    pixels = {
        (x, y) for y in range(h) for x in range(w) if image.getpixel((x, y))[3] >= 45
    }
    edges = defaultdict(list)
    for x, y in sorted(pixels):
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
        p = [start]
        cur = start
        while True:
            choices = edges[cur]
            # Keep diagonal-only leaf contacts as separate contours.
            if len(choices) > 1:
                prev = p[-2] if len(p) > 1 else (cur[0] - 1, cur[1])
                dx, dy = cur[0] - prev[0], cur[1] - prev[1]
                nxt = max(
                    choices,
                    key=lambda b: math.atan2(
                        dx * (b[1] - cur[1]) - dy * (b[0] - cur[0]),
                        dx * (b[0] - cur[0]) + dy * (b[1] - cur[1]),
                    ),
                )
            else:
                nxt = choices[0]
            choices.remove(nxt)
            if not choices:
                del edges[cur]
            if nxt == start:
                break
            p.append(nxt)
            cur = nxt
        pending = [p]
        while pending:
            ring = pending.pop()
            seen = {}
            split = False
            for i, q in enumerate(ring):
                if q in seen:
                    j = seen[q]
                    pending.extend((ring[j:i], ring[:j] + ring[i:]))
                    split = True
                    break
                seen[q] = i
            if split:
                continue
            if len(ring) < 3 or abs(area(ring)) < 1:
                continue
            j = max(range(1, len(ring)), key=lambda i: math.dist(ring[0], ring[i]))
            eps = 1.0 if image.size == (127, 43) else 0.8
            ring = (
                simplify(ring[: j + 1], eps)[:-1]
                + simplify(ring[j:] + ring[:1], eps)[:-1]
            )
            if len(ring) > 2:
                loops.append(ring)
    return loops


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    key = PREFIX + name
    if key not in images:
        im = image.copy().convert("RGBA")
        gain = 1 / (0.65 + 0.35 * 0.8660254)
        im.putdata(
            [
                tuple(min(255, round(c * gain)) for c in p[:3]) + (p[3],)
                for p in im.getdata()
            ]
        )
        images[key] = im
    loops = outlines(image)
    outers = [p for p in loops if area(p) > 0]
    holes = [p for p in loops if area(p) < -8]
    m = Mesh()
    w, h = image.size

    def uv(p):
        return (
            max(0, min(1, (p[0] - 0.5) / (w - 1))),
            max(0, min(1, (p[1] - 0.5) / (h - 1))),
        )

    def point(p, z):
        sx = p[0] + values[4] - 0.5
        sy = p[1] + values[5] - 0.5
        d = (sx - 64) / 64
        s = (sy - 224 + K * z) / 32
        return ((s + d) / 2, (s - d) / 2, z)

    for outer in outers:
        hs = [q for q in holes if inside(q[0], outer)]
        cx = sum(p[0] for p in outer) / len(outer)
        cy = sum(p[1] for p in outer) / len(outer)

        def inset(ring):
            return [(cx + (x - cx) * 0.999, cy + (y - cy) * 0.999) for x, y in ring]

        # Separate diagonal-only contacts by less than a tenth of a source pixel.
        outer = inset(outer)
        hs = [inset(q) for q in hs]

        def hole_clearance(ring):
            hx = sum(p[0] for p in ring) / len(ring)
            hy = sum(p[1] for p in ring) / len(ring)
            return [(hx + (x - hx) * 0.72, hy + (y - hy) * 0.72) for x, y in ring]

        hs = [hole_clearance(q) for q in hs]
        poly, tris = triangulate(outer, hs)
        border = set(tuple(p) for q in [outer] + hs for p in q)

        def height(p):
            dist = min(math.dist(p, b) for b in border)
            return 0.0006 + min(0.008, dist * 0.0015)

        for tri in tris:
            ps = [poly[i] for i in tri]
            c = tuple(sum(p[i] for p in ps) / 3 for i in range(2))
            z = height(c)
            for a, b in zip(ps, ps[1:] + ps[:1]):
                m.face(
                    [point(a, height(a)), point(b, height(b)), point(c, z)],
                    key,
                    [uv(a), uv(b), uv(c)],
                )
            m.face(
                [point(p, 0) for p in reversed(ps)], key, [uv(p) for p in reversed(ps)]
            )
        for ring in [outer] + hs:
            for a, b in zip(ring, ring[1:] + ring[:1]):
                m.face(
                    [
                        point(a, 0),
                        point(b, 0),
                        point(b, height(b)),
                        point(a, height(a)),
                    ],
                    key,
                    [uv(a), uv(b), uv(b), uv(a)],
                )
    return (
        m,
        "Original distinct autumn-leaf scatter; finite source-shaped low folded leaves, actual floor-contact undersides, original sampled colors and alpha; no invented branches.",
    )
