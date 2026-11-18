"""Finite, flat wall-mounted printed sheets for Cathaya's Poster8 tiles."""

from collections import defaultdict
import math

from PIL import Image, ImageDraw

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
SPRITES = {
    "cathaya_furniture_02_26": {
        "facing": "S",
        "attachment": "attachedN",
        "custom": "Poster8",
    },
    "cathaya_furniture_02_27": {
        "facing": "S",
        "attachment": "attachedN",
        "custom": "Poster8",
    },
}
PREFIX = "cathaya_poster8_"
K = 78.383666
WALL = -0.5
FRONT = -0.497
SIMPLIFY = 0.30


def _area(poly):
    return (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        / 2
    )


def _distance(p, a, b):
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    den = dx * dx + dy * dy
    t = (
        0
        if den == 0
        else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / den))
    )
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _rdp(points, tol):
    if len(points) <= 2:
        return points
    k = max(
        range(1, len(points) - 1),
        key=lambda i: _distance(points[i], points[0], points[-1]),
    )
    if _distance(points[k], points[0], points[-1]) <= tol:
        return [points[0], points[-1]]
    return _rdp(points[: k + 1], tol)[:-1] + _rdp(points[k:], tol)


def _simplify_closed(points):
    i = max(
        range(len(points)),
        key=lambda j: (points[j][0] - points[0][0]) ** 2
        + (points[j][1] - points[0][1]) ** 2,
    )
    j = max(
        range(len(points)),
        key=lambda k: (points[k][0] - points[i][0]) ** 2
        + (points[k][1] - points[i][1]) ** 2,
    )
    a = points[i : j + 1] if i < j else points[i:] + points[: j + 1]
    b = points[j:] + points[: i + 1] if i < j else points[j : i + 1]
    out = _rdp(a, SIMPLIFY)[:-1] + _rdp(b, SIMPLIFY)[:-1]
    compact = []
    for p in out:
        if not compact or p != compact[-1]:
            compact.append(p)
    return compact


def _contours(mask):
    a = mask.load()
    w, h = mask.size
    edges = []
    for y in range(h):
        for x in range(w):
            if a[x, y] < 16:
                continue
            if y == 0 or a[x, y - 1] < 16:
                edges.append(((x, y), (x + 1, y)))
            if x == w - 1 or a[x + 1, y] < 16:
                edges.append(((x + 1, y), (x + 1, y + 1)))
            if y == h - 1 or a[x, y + 1] < 16:
                edges.append(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or a[x - 1, y] < 16:
                edges.append(((x, y + 1), (x, y)))
    outgoing = defaultdict(list)
    for i, (p, _) in enumerate(edges):
        outgoing[p].append(i)
    unused = set(range(len(edges)))
    loops = []
    while unused:
        first = min(unused)
        start = edges[first][0]
        current = first
        poly = []
        while current in unused:
            unused.remove(current)
            p, q = edges[current]
            poly.append(p)
            if q == start:
                break
            options = [i for i in outgoing[q] if i in unused]
            if not options:
                raise ValueError("Poster source alpha has an open outline")
            d = (q[0] - p[0], q[1] - p[1])
            order = [(d[1], -d[0]), d, (-d[1], d[0]), (-d[0], -d[1])]
            current = min(
                options,
                key=lambda i: order.index(
                    (edges[i][1][0] - edges[i][0][0], edges[i][1][1] - edges[i][0][1])
                ),
            )
        if len(poly) >= 3:
            loops.append(poly)
    return loops


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _inside(p, a, b, c):
    q = (_cross(a, b, p), _cross(b, c, p), _cross(c, a, p))
    return min(q) >= -1e-9 or max(q) <= 1e-9


def _triangulate(poly):
    ids = list(range(len(poly)))
    if _area(poly) < 0:
        ids.reverse()
    triangles = []
    while len(ids) > 3:
        for k, b in enumerate(ids):
            a, c = ids[k - 1], ids[(k + 1) % len(ids)]
            if _cross(poly[a], poly[b], poly[c]) <= 1e-9:
                continue
            if any(
                _inside(poly[q], poly[a], poly[b], poly[c])
                for q in ids
                if q not in (a, b, c)
            ):
                continue
            triangles.append((a, b, c))
            del ids[k]
            break
        else:
            raise ValueError("Could not triangulate poster silhouette")
    triangles.append(tuple(ids))
    return triangles


def _uv(px, py, image):
    # Atlas.uv supplies the half-texel center; this maps source edge coordinates consistently.
    return (
        max(0, min(1, (px - 0.5) / max(1, image.width - 1))),
        max(0, min(1, (py - 0.5) / max(1, image.height - 1))),
    )


def _point(px, py, values, y):
    u = values[4] + px
    v = values[5] + py
    x = y + (u - 64) / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _sampled_edge(image, mask):
    alpha = mask.load()
    src = image.convert("RGBA").load()
    w, h = image.size
    pixels = []
    for y in range(h):
        for x in range(w):
            if alpha[x, y] < 16:
                continue
            if any(
                nx < 0 or ny < 0 or nx >= w or ny >= h or alpha[nx, ny] < 16
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            ):
                if src[x, y][3] >= 64:
                    pixels.append(src[x, y][:3])
    if not pixels:
        return (91, 62, 43)
    return tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))


def make(owner, name, props, values, image, images, source_art=None):
    spec = SPRITES.get(name)
    if owner != OWNER or spec is None:
        return None
    if image.size != (values[2], values[3]) or tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected source packing for {name}: {image.size} {values}")
    if (
        props.get("Facing") != spec["facing"]
        or props.get("CustomName") != spec["custom"]
        or props.get(spec["attachment"]) != ""
    ):
        raise ValueError(f"Unexpected poster metadata for {name}: {props}")
    rgba = image.convert("RGBA")
    alpha = rgba.getchannel("A")
    loops = _contours(alpha)
    loops = [_simplify_closed(loop) for loop in loops]
    loops = [loop for loop in loops if len(loop) >= 3 and abs(_area(loop)) >= 2]
    if len(loops) != 1:
        raise ValueError(f"Expected one poster outline for {name}, got {len(loops)}")
    outline = loops[0]
    if _area(outline) < 0:
        outline.reverse()
    triangles = _triangulate(outline)
    art = PREFIX + name + "_front_art"
    if art not in images:
        images[art] = rgba.copy()
    edge_rgb = _sampled_edge(rgba, alpha)
    rear_rgb = tuple(round(c * 0.72) for c in edge_rgb)
    edge = PREFIX + name + "_paper_edge"
    rear = PREFIX + name + "_paper_back"
    images.setdefault(edge, Image.new("RGBA", (8, 8), edge_rgb + (255,)))
    images.setdefault(rear, Image.new("RGBA", (8, 8), rear_rgb + (255,)))
    front = [_point(x, y, values, FRONT) for x, y in outline]
    back = [_point(x, y, values, WALL) for x, y in outline]
    uv = [_uv(x, y, rgba) for x, y in outline]
    mesh = Mesh()
    for a, b, c in triangles:
        mesh.face([front[a], front[b], front[c]], art, [uv[a], uv[b], uv[c]])
    for a, b, c in triangles:
        mesh.face([back[c], back[b], back[a]], rear)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        mesh.face([front[j], front[i], back[i], back[j]], edge)
    if mesh.triangles() > 5000:
        raise ValueError(f"Poster exceeds triangle budget: {mesh.triangles()}")
    if max(abs(p[1] - WALL) for p in back) > 1e-9:
        raise ValueError("Poster backing misses north wall plane")
    return (
        mesh,
        f"Flat finite alpha-contour print, {len(outline)} outline vertices, {mesh.triangles()} triangles, {spec['facing']} facing; original source art preserved",
    )
