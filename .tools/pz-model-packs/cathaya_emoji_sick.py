"""Shallow, wall-supported relief for Cathaya's sick emoji tile."""

from PIL import Image
from model_geometry import Mesh

NAME = "cathaya_furniture_03_117"
OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_emoji_sick_"
FRONT_Y = -0.47
BACK_Y = -0.50
ALPHA_CUTOFF = 16


def outline(mask):
    """Trace the exposed pixel-cell boundary and remove straight-run vertices."""
    edges = set()
    w, h = mask.size
    px = mask.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] < ALPHA_CUTOFF:
                continue
            if y == 0 or px[x, y - 1] < ALPHA_CUTOFF:
                edges.add(((x, y), (x + 1, y)))
            if x == w - 1 or px[x + 1, y] < ALPHA_CUTOFF:
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if y == h - 1 or px[x, y + 1] < ALPHA_CUTOFF:
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or px[x - 1, y] < ALPHA_CUTOFF:
                edges.add(((x, y + 1), (x, y)))
    outgoing = {}
    for a, b in edges:
        outgoing.setdefault(a, []).append(b)
    if any(len(v) != 1 for v in outgoing.values()):
        raise ValueError("Source silhouette has a branching boundary")
    start = min(outgoing)
    points = [start]
    current = start
    while True:
        nxt = outgoing[current][0]
        if nxt == start:
            break
        points.append(nxt)
        current = nxt
        if len(points) > len(edges):
            raise ValueError("Source silhouette boundary did not close")
    if len(points) != len(edges):
        raise ValueError("Expected a single filled source silhouette without holes")
    simplified = []
    for i, p in enumerate(points):
        a, b = points[i - 1], points[(i + 1) % len(points)]
        if (p[0] - a[0]) * (b[1] - p[1]) == (p[1] - a[1]) * (b[0] - p[0]):
            continue
        simplified.append(p)
    return simplified


def area(poly):
    return (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        / 2
    )


def triangulate(poly):
    """Ear-clip a simple source contour in its original pixel coordinates."""
    verts = list(range(len(poly)))
    if area(poly) < 0:
        verts.reverse()
    triangles = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])

    def inside(p, a, b, c):
        return (
            cross(a, b, p) >= -1e-8
            and cross(b, c, p) >= -1e-8
            and cross(c, a, p) >= -1e-8
        )

    while len(verts) > 3:
        found = False
        for k, cur in enumerate(verts):
            prev, nxt = verts[k - 1], verts[(k + 1) % len(verts)]
            a, b, c = poly[prev], poly[cur], poly[nxt]
            if cross(a, b, c) <= 1e-8:
                continue
            if any(
                inside(poly[j], a, b, c) for j in verts if j not in (prev, cur, nxt)
            ):
                continue
            triangles.append((prev, cur, nxt))
            del verts[k]
            found = True
            break
        if not found:
            raise ValueError("Could not triangulate source silhouette")
    triangles.append(tuple(verts))
    return triangles


def texture(images, source_art):
    values, trim = source_art[NAME]
    if values != [1529, 1337, 63, 139, 56, 42, 128, 256]:
        raise ValueError("Unexpected source packing; re-inspect before building")
    if trim.size != (63, 139):
        raise ValueError("Unexpected source trim size")
    key = PREFIX + "front_source"
    if key not in images:
        images[key] = trim.copy()
    return key


def world(point, face_y):
    u, v = point
    x = u / 64 - 1 + face_y
    z = (224 + 32 * (x + face_y) - v) / 78.383666
    return (x, face_y, z)


def uv(point):
    u, v = point
    return ((u - 56) / 63, (v - 42) / 139)


def side_color(images, source):
    key = PREFIX + "edge_finish"
    if key not in images:
        # Only the opaque green emoji body supplies the narrow exposed edge.
        pixels = [p for p in source.getdata() if p[3] >= 240 and p[1] > p[0] * 1.16]
        rgb = tuple(sorted(p[c] for p in pixels)[len(pixels) // 2] for c in range(3))
        images[key] = Image.new("RGBA", (4, 4), rgb + (255,))
    return key


def model(source, source_key, images):
    mask = source.getchannel("A")
    poly_local = outline(mask)
    poly = [(x + 56, y + 42) for x, y in poly_local]
    triangles = triangulate(poly)
    m = Mesh()
    # Texture coordinates use the actual serialized OBJ atlas coordinates.
    for a, b, c in triangles:
        pts = [world(poly[i], FRONT_Y) for i in (a, b, c)]
        tex = [uv(poly[i]) for i in (a, b, c)]
        m.face(pts, source_key, tex)
    edge_key = side_color(images, source)
    for a, b, c in triangles:
        pts = [world(poly[i], BACK_Y) for i in (a, c, b)]
        m.face(pts, edge_key)
    for i, a in enumerate(poly):
        b = poly[(i + 1) % len(poly)]
        m.face(
            [world(a, FRONT_Y), world(a, BACK_Y), world(b, BACK_Y), world(b, FRONT_Y)],
            edge_key,
        )
    return m, len(poly)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("Facing") != "S" or props.get("MoveType") != "WallObject":
        raise ValueError("Source properties differ from the inspected wall-facing tile")
    if values != [1529, 1337, 63, 139, 56, 42, 128, 256]:
        raise ValueError("Unexpected source packing")
    if source_art is None or NAME not in source_art:
        raise ValueError("Exact original source art is required")
    key = texture(images, source_art)
    trim = source_art[NAME][1]
    mesh, n = model(trim, key, images)
    return (
        mesh,
        f"closed shallow source-contoured sick emoji wall relief ({n} silhouette corners)",
    )
