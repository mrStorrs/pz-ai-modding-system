"""Original worn sepia wall posters on finite, correctly anchored paper sheets."""

from collections import defaultdict, deque
import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_livingroom_56", "shisan_livingroom_57"}
PREFIX = "mural_poster_"


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def simplify(points, epsilon):
    a, b = points[0], points[-1]
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    length = math.hypot(dx, dy)
    if len(points) < 3:
        return points
    distances = [
        (
            abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / length
            if length
            else math.dist(a, p)
        )
        for p in points[1:-1]
    ]
    i = max(range(len(distances)), key=distances.__getitem__) + 1
    if distances[i - 1] <= epsilon:
        return [a, b]
    return simplify(points[: i + 1], epsilon)[:-1] + simplify(points[i:], epsilon)


def outline(image):
    alpha = image.getchannel("A")
    mask = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if alpha.getpixel((x, y)) >= 101
    }
    components = []
    while mask:
        todo = [mask.pop()]
        part = set(todo)
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q in mask:
                    mask.remove(q)
                    part.add(q)
                    todo.append(q)
        components.append(part)
    pixels = max(components, key=len)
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
        loops.append(poly)
    poly = max(loops, key=lambda p: abs(area(p)))
    j = max(range(1, len(poly)), key=lambda i: math.dist(poly[0], poly[i]))
    poly = simplify(poly[: j + 1], 0.85)[:-1] + simplify(poly[j:] + poly[:1], 0.85)[:-1]
    if area(poly) < 0:
        poly.reverse()
    return poly


def triangles(poly):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    active = list(range(len(poly)))
    out = []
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
                if q not in (a, b, c)
            ):
                continue
            out.append((a, b, c))
            del active[j]
            break
        else:
            raise ValueError("Unable to triangulate original poster outline")
    out.append(tuple(active))
    return out


def finish(images, name, image):
    key = PREFIX + name
    if key in images:
        return key
    # Fill only outside the real paper outline to prevent transparent black edge bleed.
    field = image.copy()
    valid = {
        (x, y)
        for y in range(image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 160
    }
    todo = deque(sorted(valid))
    seen = set(valid)
    while todo:
        x, y = todo.popleft()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < image.width and 0 <= q[1] < image.height and q not in seen:
                field.putpixel(q, field.getpixel((x, y)))
                seen.add(q)
                todo.append(q)
    gain = 1 / 0.79 if name.endswith("56") else 1 / 0.755
    field = field.point(lambda v: min(255, round(v * gain)))
    field.putalpha(255)
    images[key] = field
    pixels = sorted((p[:3] for p in image.getdata() if p[3] > 240), key=sum)
    sample = pixels[len(pixels) * 3 // 4 :]
    rgb = tuple(round(sum(p[j] for p in sample) / len(sample)) for j in range(3))
    images[key + "_paper"] = Image.new(
        "RGBA", (8, 8), tuple(round(v * 0.82) for v in rgb) + (255,)
    )
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    key = finish(images, name, image)
    paper = key + "_paper"
    poly = outline(image)
    m = Mesh()
    west = "attachedW" in props

    def point(p):
        px, py = p[0] + values[4], p[1] + values[5]
        offset = (px - 64) / 64
        x, y = (-0.465, -0.465 - offset) if west else (-0.465 + offset, -0.465)
        return (x, y, (224 + 32 * (x + y) - py) / 78.383666)

    front = [point(p) for p in poly]
    back = [
        (x - 0.003 if west else x, y if west else y - 0.003, z) for x, y, z in front
    ]
    uv = [
        ((p[0] - 0.5) / (image.width - 1), (p[1] - 0.5) / (image.height - 1))
        for p in poly
    ]
    for ids in triangles(poly):
        m.face([front[i] for i in ids], key, [uv[i] for i in ids])
        m.face([back[i] for i in ids[::-1]], paper, [uv[i] for i in ids[::-1]])
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        m.face(
            [front[j], front[i], back[i], back[j]],
            paper,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return (
        m,
        "Thin worn sepia wall poster with original diagrams, printed ornamental border, true paper outline and opaque reverse; attached to original north/west wall plane",
    )
