"""Source-shaped, grounded 肯德基 channel letters with real perforations and rear links."""

from pathlib import Path
from collections import deque
import sys, math
from PIL import Image

TOOLS = next(
    p / ".tools/pz-model-packs"
    for p in Path(__file__).resolve().parents
    if (p / ".tools/pz-model-packs").is_dir()
)
sys.path.insert(0, str(TOOLS))
from model_geometry import Mesh

NAMES = {"shisan_kfc_" + str(i) for i in (8, 9, 10)}
PREFIX = "kfc_k_"
K = 78.383666


def components(mask):
    remaining = set(mask)
    groups = []
    while remaining:
        group = {min(remaining)}
        remaining.difference_update(group)
        queue = deque(group)
        while queue:
            x, y = queue.popleft()
            for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if p in remaining:
                    remaining.remove(p)
                    group.add(p)
                    queue.append(p)
        groups.append(group)
    return sorted(groups, key=lambda g: (-len(g), min(g)))


def geometry(values, image):
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))
    rect = canvas.transform(
        (256, 512),
        Image.Transform.AFFINE,
        (0.5, 0, 0, -0.25, 0.5, 0),
        Image.Resampling.NEAREST,
    )
    white = {
        (x, y)
        for y in range(rect.height)
        for x in range(rect.width)
        if (lambda c: c[3] > 200 and min(c[:3]) > 170)(rect.getpixel((x, y)))
    }
    full = {
        (x, y)
        for y in range(rect.height)
        for x in range(rect.width)
        if rect.getpixel((x, y))[3] > 200
    }
    sweep = set(white)
    scores = []
    for n in range(1, 25):
        sweep.update((x - n, y - n) for x, y in white)
        if n >= 3:
            scores.append((len(sweep & full) / len(sweep | full), n))
    fit, n = max(scores)
    depth = n / 128
    loops = contours(white)
    floor_v = max(v for ring in loops for u, v in ring)
    front = (floor_v / 2 - 256) / 64
    groups = components(white)
    root = max(range(len(groups)), key=lambda i: max(y for x, y in groups[i]))
    back_groups = [{(x - n, y - n) for x, y in group} for group in groups]
    allowed = {p for p in full if p[1] < floor_v - n}
    connected = set(back_groups[root])
    rear = set()
    links = 0
    paths = []
    for index in sorted(
        (i for i in range(len(groups)) if i != root), key=lambda i: min(groups[i])
    ):
        goal = {
            p
            for p in back_groups[index]
            if all(
                (p[0] + dx, p[1] + dy) in back_groups[index]
                for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
            )
        } & allowed
        seeds = {
            p
            for p in connected
            if all(
                (p[0] + dx, p[1] + dy) in connected
                for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
            )
        } & allowed
        queue = deque(sorted(seeds))
        previous = {p: None for p in queue}
        end = None
        while queue:
            p = queue.popleft()
            if p in goal:
                end = p
                break
            x, y = p
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if q in allowed and q not in previous:
                    previous[q] = p
                    queue.append(q)
        if end is None:
            raise ValueError(
                "No supported rear link inside the observed dark silhouette"
            )
        chain = []
        while end is not None:
            rear.add(end)
            chain.append((end[0] + n + 0.5, end[1] + n + 0.5))
            end = previous[end]
        paths.append(chain)
        connected.update(rear)
        connected.update(back_groups[index])
        links += 1
    rear = {(x + n, y + n) for x, y in rear}
    # Web endpoints overlap the real rear body over one cell, removing their internal interface caps.
    return {
        "mask": frozenset(white),
        "web": frozenset(rear),
        "front": front,
        "depth": depth,
        "fit": fit,
        "components": len(groups),
        "links": links,
        "floor_v": floor_v,
        "original_alpha": frozenset(full),
        "paths": paths,
        "loops": loops,
    }


def materials(images, art):
    if PREFIX + "front" in images:
        return
    if not art or not NAMES.issubset(art):
        raise ValueError("KFC lettering requires all3 original source sprites")
    colors = {
        "front": (217, 217, 214),
        "left": (29, 29, 26),
        "right": (41, 42, 39),
        "top": (55, 56, 53),
        "bottom": (26, 27, 24),
        "rear": (39, 40, 37),
    }
    for key, col in colors.items():
        images[PREFIX + key] = Image.new("RGBA", (4, 4), col + (255,))
    images[PREFIX + "front"].info["glyphs"] = {
        name: geometry(*art[name]) for name in sorted(NAMES)
    }


def simplify(points, tolerance):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    length = math.dist(a, b)
    distances = [
        (
            abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / length
            if length
            else math.dist(a, p)
        )
        for p in points
    ]
    i = max(range(len(points)), key=lambda i: distances[i])
    if distances[i] > tolerance:
        return simplify(points[: i + 1], tolerance)[:-1] + simplify(
            points[i:], tolerance
        )
    return [a, b]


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
            simplify(ring[: far + 1], 2.25)[:-1]
            + simplify(ring[far:] + [ring[0]], 2.25)[:-1]
        )
        if len(simple) >= 3:
            loops.append(simple)
    return loops


def cap_trapezoids(loops):
    levels = sorted({v for ring in loops for u, v in ring})
    segments = [
        (a, b)
        for ring in loops
        for a, b in zip(ring, ring[1:] + ring[:1])
        if a[1] != b[1]
    ]
    for low, high in zip(levels, levels[1:]):
        mid = (low + high) / 2
        crossings = []
        for a, b in segments:
            if min(a[1], b[1]) < mid < max(a[1], b[1]):

                def at(v):
                    return a[0] + (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1])

                crossings.append((at(mid), at(low), at(high)))
        crossings.sort()
        assert len(crossings) % 2 == 0
        for left, right in zip(crossings[::2], crossings[1::2]):
            raw = [(left[1], low), (right[1], low), (right[2], high), (left[2], high)]
            poly = []
            for p in raw:
                if not poly or math.dist(p, poly[-1]) > 1e-9:
                    poly.append(p)
            if len(poly) > 1 and math.dist(poly[0], poly[-1]) < 1e-9:
                poly.pop()
            if len(poly) >= 3:
                yield poly


def glyph(data):
    m = Mesh()
    front = data["front"]
    back = front - data["depth"]
    floor = data["floor_v"] / 2
    loops = data["loops"]

    def point(u, v, x):
        return (x, front + 1 - u / 128, (floor - v / 2) / K)

    for poly in cap_trapezoids(loops):
        m.face([point(u, v, front) for u, v in poly], PREFIX + "front")
        m.face([point(u, v, back) for u, v in poly[::-1]], PREFIX + "rear")
    for ring in loops:
        for p, q in zip(ring, ring[1:] + ring[:1]):
            du, dv = q[0] - p[0], q[1] - p[1]
            key = (
                ("right" if dv > 0 else "left")
                if abs(dv) > abs(du)
                else ("top" if du > 0 else "bottom")
            )
            m.face(
                [point(*q, front), point(*p, front), point(*p, back), point(*q, back)],
                PREFIX + key,
            )
    for path in data["paths"]:
        path = simplify(path, 0.1)
        for a, b in zip(path, path[1:]):
            m.segment(
                point(*a, back - 0.002),
                point(*b, back - 0.002),
                0.003,
                PREFIX + "rear",
                6,
            )
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    materials(images, source_art)
    data = images[PREFIX + "front"].info["glyphs"][name]
    mesh = glyph(data)
    return (
        mesh,
        "Source-shaped grounded 肯德基 channel letter with white front, dark extruded sides, open counters and concealed rear structural links",
    )
