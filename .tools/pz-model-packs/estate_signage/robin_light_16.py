"""Source-faithful framed, wall-backed four-cell Ro-Miku LSGT sign."""

from PIL import Image, ImageEnhance

from model_geometry import Mesh

OWNER = "Estate 39"
NAMES = {f"robin_light_{i}" for i in range(16, 20)}
PREFIX = "estate_robin_light_16_"
WALL_X = -0.5
FACE_X = -0.43
Z_SCALE = 78.383666


def restore(values, image):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def contours(image):
    rgba = image.load()
    solid = {(x, y) for y in range(256) for x in range(128) if rgba[x, y][3] >= 128}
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
    unused, loops = set(edges), []
    while unused:
        start, nxt = min(unused)
        unused.remove((start, nxt))
        loop = [start]
        a, b = start, nxt
        while b != start:
            loop.append(b)
            choices = [p for p in outgoing[b] if (b, p) in unused]
            if not choices:
                raise ValueError("Open source silhouette contour")
            direction = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[
                (b[0] - a[0], b[1] - a[1])
            ]

            def order(p):
                step = (p[0] - b[0], p[1] - b[1])
                d = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[step]
                return ({1: 0, 0: 1, 3: 2, 2: 3}[(d - direction) % 4], p)

            c = min(choices, key=order)
            unused.remove((b, c))
            a, b = b, c
        reduced = []
        for i, p in enumerate(loop):
            before, after = loop[i - 1], loop[(i + 1) % len(loop)]
            if (p[0] - before[0]) * (after[1] - p[1]) != (p[1] - before[1]) * (
                after[0] - p[0]
            ):
                reduced.append(p)
        area = (
            sum(
                reduced[i][0] * reduced[(i + 1) % len(reduced)][1]
                - reduced[(i + 1) % len(reduced)][0] * reduced[i][1]
                for i in range(len(reduced))
            )
            / 2
        )
        if area >= 4:
            loops.append((area, reduced))
    return [p for _, p in loops]


def triangulate(poly):
    area = sum(
        poly[i][0] * poly[(i + 1) % len(poly)][1]
        - poly[(i + 1) % len(poly)][0] * poly[i][1]
        for i in range(len(poly))
    )
    sign = 1 if area > 0 else -1
    ids, result = list(range(len(poly))), []
    while len(ids) > 3:
        ear = None
        for j, idx in enumerate(ids):
            a, c = ids[j - 1], ids[(j + 1) % len(ids)]
            pa, pb, pc = poly[a], poly[idx], poly[c]
            cross = (
                (pb[0] - pa[0]) * (pc[1] - pb[1]) - (pb[1] - pa[1]) * (pc[0] - pb[0])
            ) * sign
            if cross <= 0:
                continue

            def inside(p):
                return all(
                    ((q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0]))
                    * sign
                    >= 0
                    for q, r in ((pa, pb), (pb, pc), (pc, pa))
                )

            if any(inside(poly[k]) for k in ids if k not in (a, idx, c)):
                continue
            result.append((a, idx, c))
            ids.pop(j)
            ear = j
            break
        if ear is None:
            raise ValueError("Could not triangulate source contour")
    result.append(tuple(ids))
    return result


def source_world(u, v, x):
    y = 1.0 + x - u / 64.0
    z = (224.0 + 32.0 * (x + y) - v) / Z_SCALE
    return (x, y, z)


def bulb_centers(name, canvas):
    if name not in ("robin_light_16", "robin_light_19"):
        return []
    pixels = canvas.load()
    xs = range(13, 29) if name.endswith("16") else range(54, 74)
    ys = range(30, 206) if name.endswith("16") else range(20, 196)
    rows = []
    for y in ys:
        points = [
            x
            for x in xs
            if (
                lambda p: (
                    p[3] >= 128 and min(p[:3]) > 165 and max(p[:3]) - min(p[:3]) < 55
                )
            )(pixels[x, y])
        ]
        if points:
            rows.append((y, points))
    clusters = []
    for y, points in rows:
        if not clusters or y > clusters[-1][-1][0] + 1:
            clusters.append([])
        clusters[-1].append((y, points))
    out = []
    for group in clusters:
        count = sum(len(p) for y, p in group)
        if count < 8:
            continue
        cx = sum(x for y, points in group for x in points) / count
        cy = sum(y * len(points) for y, points in group) / count
        out.append((cx, cy))
    return out


def build(canvas, name, images):
    loops = contours(canvas)
    u0, v0, u1, v1 = canvas.getchannel("A").getbbox()
    crop = canvas.crop((u0, v0, u1, v1))
    artwork = ImageEnhance.Brightness(crop).enhance(1.25)
    face = Image.new("RGBA", crop.size, (10, 12, 12, 255))
    face.alpha_composite(artwork)
    artmat = PREFIX + name + "_source_face"
    sidemat = PREFIX + "charcoal_edge"
    images.setdefault(artmat, face)
    images.setdefault(sidemat, Image.new("RGBA", (8, 8), (39, 41, 39, 255)))
    uv = lambda p: ((p[0] - u0) / max(1, u1 - u0), (p[1] - v0) / max(1, v1 - v0))
    mesh = Mesh()
    for loop in loops:
        front = [source_world(u, v, FACE_X) for u, v in loop]
        back = [source_world(u, v, WALL_X) for u, v in loop]
        for tri in triangulate(loop):
            mesh.face([front[i] for i in tri], artmat, [uv(loop[i]) for i in tri])
            mesh.face([back[i] for i in reversed(tri)], sidemat)
        for i in range(len(loop)):
            j = (i + 1) % len(loop)
            mesh.face([back[i], back[j], front[j], front[i]], sidemat)
    bulbmat = PREFIX + "bulb"
    images.setdefault(bulbmat, Image.new("RGBA", (8, 8), (191, 194, 185, 255)))
    for u, v in bulb_centers(name, canvas):
        center = source_world(u, v, FACE_X + 0.012)
        mesh.ellipsoid(*center, 0.022, 0.022, 0.018, bulbmat, 8, 3)
    for i, (points, material, uv) in enumerate(mesh.faces):
        mesh.faces[i] = ([(x, y * 0.996, z) for x, y, z in points], material, uv)
    return mesh


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("Facing") != "E" or "attachedW" not in props:
        raise ValueError("Unexpected LSGT wall metadata")
    if values[6:8] != [128, 256]:
        raise ValueError("Unexpected source canvas size")
    canvas = restore(values, image)
    mesh = build(canvas, name, images)
    return (
        mesh,
        "Source-contoured, opaque four-cell LSGT lightbox section with individual wall-back contact and modeled edge bulbs",
    )
