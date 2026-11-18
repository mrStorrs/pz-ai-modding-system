"""Joined, four-facing white painted bookcase for Erikas_Tiles."""

import math
import hashlib
from collections import deque
from statistics import median

from PIL import Image

from model_geometry import Mesh

OWNER = "Erikas_Tiles"
NAMES = {f"furniture_shelving_erika_01_{i}" for i in range(12, 16)}
PREFIX = "erikas_white_shelves_"
CAMERA = (0.6123724357, 0.6123724357, 0.5)
K = 78.383666
ROTATIONS = {"S": 0, "E": -90, "W": 90, "N": 180}


def _canvas(values, image):
    canvas = Image.new("RGBA", (values[6], values[7]))
    canvas.alpha_composite(image, (values[4], values[5]))
    return canvas


def _boxes():
    x0, x1 = -0.476, 0.476
    inner0, inner1 = -0.392, 0.392
    rear, back_inner, front = -0.430, -0.290, 0.023
    boxes = [
        (x0, inner0, rear, front, 0.0, 2.003),
        (inner1, x1, rear, front, 0.0, 2.003),
        (inner0, inner1, rear, front, 0.0, 0.105),
        (inner0, inner1, rear, front, 1.918, 2.003),
        (inner0, inner1, rear, back_inner, 0.105, 1.918),
    ]
    for low, high in ((0.720, 0.772), (1.379, 1.431)):
        boxes.append((inner0, inner1, back_inner, front, low, high))
    return boxes


def _inside(point, box):
    return all(
        box[2 * axis] - 1e-9 <= point[axis] <= box[2 * axis + 1] + 1e-9
        for axis in range(3)
    )


def _union_mesh(matte_key, boxes=None):
    boxes = _boxes() if boxes is None else boxes
    xs = sorted({value for box in boxes for value in box[0:2]})
    ys = sorted({value for box in boxes for value in box[2:4]})
    zs = sorted({value for box in boxes for value in box[4:6]})
    occupied = set()
    for i, (xa, xb) in enumerate(zip(xs, xs[1:])):
        for j, (ya, yb) in enumerate(zip(ys, ys[1:])):
            for k, (za, zb) in enumerate(zip(zs, zs[1:])):
                center = ((xa + xb) * 0.5, (ya + yb) * 0.5, (za + zb) * 0.5)
                if any(_inside(center, box) for box in boxes):
                    occupied.add((i, j, k))

    mesh = Mesh()
    directions = (
        (
            (1, 0, 0),
            lambda x0, x1, y0, y1, z0, z1: [
                (x1, y0, z0),
                (x1, y1, z0),
                (x1, y1, z1),
                (x1, y0, z1),
            ],
        ),
        (
            (-1, 0, 0),
            lambda x0, x1, y0, y1, z0, z1: [
                (x0, y0, z0),
                (x0, y0, z1),
                (x0, y1, z1),
                (x0, y1, z0),
            ],
        ),
        (
            (0, 1, 0),
            lambda x0, x1, y0, y1, z0, z1: [
                (x0, y1, z0),
                (x0, y1, z1),
                (x1, y1, z1),
                (x1, y1, z0),
            ],
        ),
        (
            (0, -1, 0),
            lambda x0, x1, y0, y1, z0, z1: [
                (x0, y0, z0),
                (x1, y0, z0),
                (x1, y0, z1),
                (x0, y0, z1),
            ],
        ),
        (
            (0, 0, 1),
            lambda x0, x1, y0, y1, z0, z1: [
                (x0, y0, z1),
                (x1, y0, z1),
                (x1, y1, z1),
                (x0, y1, z1),
            ],
        ),
        (
            (0, 0, -1),
            lambda x0, x1, y0, y1, z0, z1: [
                (x0, y0, z0),
                (x0, y1, z0),
                (x1, y1, z0),
                (x1, y0, z0),
            ],
        ),
    )
    for i, j, k in sorted(occupied):
        x0, x1, y0, y1, z0, z1 = xs[i], xs[i + 1], ys[j], ys[j + 1], zs[k], zs[k + 1]
        for (di, dj, dk), corners in directions:
            if (i + di, j + dj, k + dk) in occupied:
                continue
            points = corners(x0, x1, y0, y1, z0, z1)
            mesh.face(points, matte_key, [(0.5, 0.5)] * len(points))
    return mesh


LIGHT = (0.3, 0.4, 0.8660254)
OFFSETS = {
    "furniture_shelving_erika_01_12": (0, 0, 0),
    "furniture_shelving_erika_01_13": (-0.0234375, 0.0078125, 0),
    "furniture_shelving_erika_01_14": (0, 0, 0),
    "furniture_shelving_erika_01_15": (-0.015625, 0.015625, 0),
}
SS = 2
RES = 80


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def normal(ps):
    a, b, c = ps[:3]
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    n = (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )
    l = math.sqrt(dot(n, n))
    return tuple(x / l for x in n)


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def rotate(p, degree):
    c = round(math.cos(math.radians(degree)))
    s = round(math.sin(math.radians(degree)))
    x, y, z = p
    return (c * x - s * y, s * x + c * y, z)


def sample(im, u, v):
    x = u - 0.5
    y = v - 0.5
    ix = math.floor(x)
    iy = math.floor(y)
    fx = x - ix
    fy = y - iy
    if ix < 0 or iy < 0 or ix + 1 >= im.width or iy + 1 >= im.height:
        return None
    qs = [
        im.getpixel((ix + dx, iy + dy)) for dx, dy in [(0, 0), (1, 0), (0, 1), (1, 1)]
    ]
    weights = [(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy]
    rgb = tuple(sum(w * q[i] for w, q in zip(weights, qs)) for i in range(4))
    return (
        tuple(
            sum(w * q[i] * q[3] for w, q in zip(weights, qs)) / rgb[3] for i in range(3)
        )
        if rgb[3] >= 128
        else None
    )


def prepare(
    images, source_art, names, offsets, prefix, facings, fallback_override, boxes=None
):
    cache = prefix + "parent_geometry"
    if cache in images:
        return images[cache].info["data"]
    base = _union_mesh("white", boxes)
    groups = {}
    face_groups = []
    for ps, key, uv in base.faces:
        n = normal(ps)
        axis = max(range(3), key=lambda i: abs(n[i]))
        key = (axis, round(ps[0][axis], 7), 1 if n[axis] > 0 else -1)
        groups.setdefault(key, []).append(ps)
        face_groups.append(key)
    group_ids = {key: i for i, key in enumerate(groups)}
    canvases = {}
    views = {}
    for name in sorted(names):
        vals, im = source_art[name]
        canvas = _canvas(vals, im)
        canvases[name] = canvas
        facing = facings[name]
        degree = ROTATIONS[facing]
        ids = [-1] * (128 * SS * 256 * SS)
        depth = [-1e20] * len(ids)
        for fi, (ps, k, uv) in enumerate(base.faces):
            nn = rotate(normal(ps), degree)
            if dot(nn, CAMERA) <= 0:
                continue
            world = [
                tuple(a + b for a, b in zip(rotate(p, degree), offsets[name]))
                for p in ps
            ]
            for jj in range(1, len(ps) - 1):
                indices = (0, jj, jj + 1)
                tri = [project(world[i]) for i in indices]
                (ax, ay), (bx, by), (cx, cy) = [(SS * x, SS * y) for x, y in tri]
                den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
                if abs(den) < 1e-10:
                    continue
                for y in range(
                    max(0, math.floor(min(ay, by, cy))),
                    min(256 * SS, math.ceil(max(ay, by, cy))),
                ):
                    for x in range(
                        max(0, math.floor(min(ax, bx, cx))),
                        min(128 * SS, math.ceil(max(ax, bx, cx))),
                    ):
                        a = (
                            (by - cy) * (x + 0.5 - cx) + (cx - bx) * (y + 0.5 - cy)
                        ) / den
                        b = (
                            (cy - ay) * (x + 0.5 - cx) + (ax - cx) * (y + 0.5 - cy)
                        ) / den
                        c = 1 - a - b
                        if min(a, b, c) < -1e-8:
                            continue
                        z = sum(
                            w * dot(world[i], CAMERA)
                            for w, i in zip((a, b, c), indices)
                        )
                        offset = y * 128 * SS + x
                        if z > depth[offset]:
                            depth[offset] = z
                            ids[offset] = group_ids[face_groups[fi]]
        views[name] = (degree, ids)
    if fallback_override is None:
        bright = [
            q[:3]
            for canvas in canvases.values()
            for q in canvas.getdata()
            if q[3] >= 220 and min(q[:3]) >= 180 and max(q[:3]) - min(q[:3]) < 40
        ]
        if not bright:
            raise ValueError("No observed white paint")
        tone = tuple(median(q[i] for q in bright) for i in range(3))
        fallback = tuple(round(c / max(tone) * 255) for c in tone) + (255,)
    else:
        fallback = fallback_override
    data = (base, groups, face_groups, group_ids, canvases, views, fallback)
    images[cache] = Image.new("RGBA", (1, 1), (255, 255, 255, 255))
    images[cache].info["data"] = data
    return data


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = {12: "S", 13: "E", 14: "W", 15: "N"}[int(name.rsplit("_", 1)[1])]
    if (
        props.get("Facing") != expected
        or props.get("GroupName") != "White"
        or props.get("CustomName") != "Shelves"
    ):
        raise ValueError("White shelf source identity changed")
    if source_art is None or not NAMES.issubset(source_art):
        raise ValueError("All four observed shelf facings required")
    facings = {
        f"furniture_shelving_erika_01_{i}": facing
        for i, facing in [(12, "S"), (13, "E"), (14, "W"), (15, "N")]
    }
    output = build_bookcase(name, images, source_art, NAMES, OFFSETS, PREFIX, facings)
    return (
        output,
        "Joined three-bay white bookcase with closed back, source-observed surfaces from all four facings, opaque plane-owned paint and finite floor support",
    )


def build_bookcase(
    name,
    images,
    source_art,
    names,
    offsets,
    prefix,
    facings,
    fallback_override=None,
    boxes=None,
):
    expected = facings[name]
    base, groups, face_groups, gids, canvases, views, fallback = prepare(
        images, source_art, names, offsets, prefix, facings, fallback_override, boxes
    )
    paint_cache = images[prefix + "parent_geometry"].info.setdefault(
        "plane_materials", {}
    )
    output = Mesh()
    degree = ROTATIONS[expected]
    mappings = {}
    for group, faces in groups.items():
        axis, plane, sign = group
        dims = [i for i in range(3) if i != axis]
        lo = [min(p[d] for ps in faces for p in ps) for d in dims]
        hi = [max(p[d] for ps in faces for p in ps) for d in dims]
        size = [max(2, math.ceil((b - a) * RES) + 1) for a, b in zip(lo, hi)]
        key = prefix + "parent_" + name + "_" + str(gids[group])
        mappings[group] = (key, dims, lo, hi)
        if (name, group) in paint_cache:
            mappings[group] = (paint_cache[name, group], dims, lo, hi)
            continue
        n = [0, 0, 0]
        n[axis] = sign
        preference = sorted(
            views,
            key=lambda view: (
                view != name,
                -dot(rotate(n, views[view][0]), CAMERA),
                view,
            ),
        )
        tex = Image.new("RGBA", tuple(size), fallback)
        queue = deque()
        seen = set()
        for view in preference:
            r, ids = views[view]
            nn = rotate(n, r)
            if dot(nn, CAMERA) <= 0:
                continue
            for y in range(size[1]):
                for x in range(size[0]):
                    point = [0, 0, 0]
                    point[axis] = plane
                    point[dims[0]] = lo[0] + x / (size[0] - 1) * (hi[0] - lo[0])
                    point[dims[1]] = lo[1] + y / (size[1] - 1) * (hi[1] - lo[1])
                    u, v = project(
                        tuple(a + b for a, b in zip(rotate(point, r), offsets[view]))
                    )
                    ix = math.floor(u * SS)
                    iy = math.floor(v * SS)
                    if (
                        not (0 <= ix < 128 * SS and 0 <= iy < 256 * SS)
                        or ids[iy * 128 * SS + ix] != gids[group]
                    ):
                        continue
                    rgb = sample(canvases[view], u, v)
                    if rgb is None:
                        continue
                    shade = 0.65 + 0.35 * max(0, dot(nn, LIGHT))
                    tex.putpixel(
                        (x, y), tuple(min(255, round(c / shade)) for c in rgb) + (255,)
                    )
                    queue.append((x, y))
                    seen.add((x, y))
            if seen:
                break
        while queue:
            x, y = queue.popleft()
            rgb = tex.getpixel((x, y))
            for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= q[0] < size[0] and 0 <= q[1] < size[1] and q not in seen:
                    tex.putpixel(q, rgb)
                    seen.add(q)
                    queue.append(q)
        if all(lo == hi for lo, hi in tex.getextrema()):
            tex = Image.new("RGBA", (1, 1), tex.getpixel((0, 0)))
        digest = hashlib.sha256(
            (str(tex.size) + tex.mode).encode() + tex.tobytes()
        ).hexdigest()
        key = prefix + "paint_" + digest
        if key not in images:
            images[key] = tex
        paint_cache[name, group] = key
        mappings[group] = (key, dims, lo, hi)
    for fi, (ps, k, st) in enumerate(base.faces):
        key, dims, lo, hi = mappings[face_groups[fi]]
        uv = [
            tuple((p[d] - lo[i]) / (hi[i] - lo[i]) for i, d in enumerate(dims))
            for p in ps
        ]
        output.face(
            [
                tuple(a + b for a, b in zip(rotate(p, degree), offsets[name]))
                for p in ps
            ],
            key,
            uv,
        )
    return output
