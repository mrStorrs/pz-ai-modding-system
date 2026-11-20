"""Finite source-shaped, west-wall-backed Ro-Miku Arsenal-L lightbox."""

from PIL import Image, ImageEnhance

from model_geometry import Mesh

OWNER = "Estate 39"
NAME = "robin_light_46"
PREFIX = "estate_robin_light_46_"
CANVAS = (128, 256)
WALL_X = -0.5
FACE_X = -0.43
Z_SCALE = 78.383666


def restore(values, image):
    canvas = Image.new("RGBA", CANVAS, (0, 0, 0, 0))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def alpha_contour(image):
    pixels = image.load()
    width, height = image.size
    solid = {
        (x, y) for y in range(height) for x in range(width) if pixels[x, y][3] >= 128
    }
    edges = set()
    for x, y in solid:
        if (x, y - 1) not in solid:
            edges.add(((x, y), (x + 1, y)))
        if (x + 1, y) not in solid:
            edges.add(((x + 1, y), (x + 1, y + 1)))
        if (x, y + 1) not in solid:
            edges.add(((x + 1, y + 1), (x, y + 1)))
        if (x - 1, y) not in solid:
            edges.add(((x, y + 1), (x, y)))
    outgoing = {}
    for a, b in edges:
        outgoing.setdefault(a, []).append(b)
    loops = []
    unused = set(edges)
    while unused:
        start, nxt = min(unused)
        loop = [start]
        a, b = start, nxt
        unused.remove((a, b))
        while b != start:
            loop.append(b)
            options = [p for p in outgoing.get(b, ()) if (b, p) in unused]
            if not options:
                raise ValueError("Source alpha contour is open")
            dx, dy = b[0] - a[0], b[1] - a[1]
            direction = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[(dx, dy)]

            def rank(point):
                step = (point[0] - b[0], point[1] - b[1])
                nxtdir = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[step]
                turn = (nxtdir - direction) % 4
                return ({1: 0, 0: 1, 3: 2, 2: 3}[turn], point)

            c = min(options, key=rank)
            unused.remove((b, c))
            a, b = b, c
        reduced = []
        for i, point in enumerate(loop):
            before, after = loop[i - 1], loop[(i + 1) % len(loop)]
            if (point[0] - before[0]) * (after[1] - point[1]) != (
                point[1] - before[1]
            ) * (after[0] - point[0]):
                reduced.append(point)
        area = (
            sum(
                reduced[i][0] * reduced[(i + 1) % len(reduced)][1]
                - reduced[(i + 1) % len(reduced)][0] * reduced[i][1]
                for i in range(len(reduced))
            )
            / 2
        )
        if area > 0:
            loops.append((area, reduced))
    if not loops:
        raise ValueError("Source alpha has no exterior contour")
    return [loop for area, loop in loops if area >= 4]


def triangulate(poly):
    area = sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1]
        - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    )
    sign = 1 if area > 0 else -1
    ids = list(range(len(poly)))
    result = []
    while len(ids) > 3:
        ear = None
        for j, current in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            pa, pb, pc = poly[a], poly[current], poly[c]
            cross = (
                (pb[0] - pa[0]) * (pc[1] - pb[1]) - (pb[1] - pa[1]) * (pc[0] - pb[0])
            ) * sign
            if cross <= 0:
                continue

            def inside(p):
                edges = ((pa, pb), (pb, pc), (pc, pa))
                return all(
                    ((q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0]))
                    * sign
                    >= 0
                    for q, r in edges
                )

            if any(inside(poly[k]) for k in ids if k not in (a, current, c)):
                continue
            ear = j
            result.append((a, current, c))
            break
        if ear is None:
            raise ValueError("Source contour could not be triangulated")
        ids.pop(ear)
    result.append(tuple(ids))
    return result


def world_from_source(u, v, x):
    y = 1.0 + x - u / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / Z_SCALE
    return x, y, z


def make_mesh(canvas, images):
    contours = alpha_contour(canvas)
    u0, v0, u1, v1 = canvas.getchannel("A").getbbox()
    crop = canvas.crop((u0, v0, u1, v1))
    artwork = ImageEnhance.Brightness(crop).enhance(1.25)
    face_pixels = Image.new("RGBA", crop.size, (20, 22, 21, 255))
    face_pixels.alpha_composite(artwork)
    material = PREFIX + "original_opaque_face"
    dark = PREFIX + "charcoal_back"
    if material not in images:
        images[material] = face_pixels
    if dark not in images:
        images[dark] = Image.new("RGBA", (8, 8), (35, 36, 34, 255))
    uv = lambda p: ((p[0] - u0) / max(1, u1 - u0), (p[1] - v0) / max(1, v1 - v0))
    mesh = Mesh()
    for contour in contours:
        front = [world_from_source(u, v, FACE_X) for u, v in contour]
        back = [world_from_source(u, v, WALL_X) for u, v in contour]
        for tri in triangulate(contour):
            mesh.face([front[i] for i in tri], material, [uv(contour[i]) for i in tri])
            mesh.face([back[i] for i in reversed(tri)], dark)
        for i in range(len(contour)):
            j = (i + 1) % len(contour)
            mesh.face([back[i], back[j], front[j], front[i]], dark)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name != NAME:
        return None
    if props.get("Facing") != "E" or "attachedW" not in props:
        raise ValueError("Unexpected Arsenal-L placement metadata")
    if values[6:8] != [128, 256]:
        raise ValueError("Unexpected source canvas scale")
    canvas = restore(values, image)
    return (
        make_mesh(canvas, images),
        "Finite source-silhouette Arsenal-L wall lightbox with opaque sampled artwork and a west-wall-contacting backing",
    )
