"""Flat, source-fitted four-cell Dutch advertisement sheets."""

import math

from PIL import Image

from model_geometry import Mesh

OWNER = "Cathaya Valley 2.0 B42 version"
PREFIX = "cathaya_poster16_"
K = 78.383666
WALL = -0.5
FRONT_WALL = -0.497
SPRITES = {
    f"cathaya_furniture_02_{i}": (0, 3 - (i - 48), "E", "attachedW")
    for i in range(48, 52)
}
SPRITES.update(
    {f"cathaya_furniture_02_{i}": (i - 52, 0, "S", "attachedN") for i in range(52, 56)}
)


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


def _cross(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _inside(p, a, b, c):
    v = (_cross(a, b, p), _cross(b, c, p), _cross(c, a, p))
    return min(v) > 1e-8 or max(v) < -1e-8


def _triangulate(poly):
    ids = list(range(len(poly)))
    if _area(poly) < 0:
        ids.reverse()
    tris = []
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
            tris.append((a, b, c))
            del ids[k]
            break
        else:
            raise ValueError("Could not triangulate the whole poster silhouette")
    tris.append(tuple(ids))
    return tris


def _clip(poly, lo, hi):
    out = list(poly)
    for axis, limit, keep_ge in ((0, lo, True), (0, hi, False)):
        src = out
        out = []
        if not src:
            break
        prev = src[-1]
        pin = prev[axis] >= limit - 1e-9 if keep_ge else prev[axis] <= limit + 1e-9
        for cur in src:
            cin = cur[axis] >= limit - 1e-9 if keep_ge else cur[axis] <= limit + 1e-9
            if cin != pin:
                t = (limit - prev[axis]) / (cur[axis] - prev[axis])
                out.append((limit, prev[1] + t * (cur[1] - prev[1])))
            if cin:
                out.append(cur)
            prev, pin = cur, cin
    compact = []
    for p in out:
        if not compact or math.dist(p, compact[-1]) > 1e-8:
            compact.append(p)
    if len(compact) > 1 and math.dist(compact[0], compact[-1]) < 1e-8:
        compact.pop()
    return compact


def _whole(facing, source_art, images):
    key = PREFIX + "whole_" + facing
    if key in images:
        vals = [source_art[n][0] for n, spec in SPRITES.items() if spec[2] == facing]
        us = []
        vs = []
        for n in (n for n, spec in SPRITES.items() if spec[2] == facing):
            gx, gy, _, _ = SPRITES[n]
            v, im = source_art[n]
            us.append(v[4] + 64 * (gx - gy))
            vs.append(v[5] + 32 * (gx + gy))
        u0 = min(us)
        v0 = min(vs)
        return images[key], u0, v0
    names = [n for n, spec in SPRITES.items() if spec[2] == facing]
    if any(n not in source_art for n in names):
        raise ValueError(
            "All four approved facing sections are required to compose the poster"
        )
    layers = []
    minu = minv = 10**9
    maxu = maxv = -(10**9)
    for n in names:
        gx, gy, _, _ = SPRITES[n]
        values, image = source_art[n]
        u = values[4] + 64 * (gx - gy)
        v = values[5] + 32 * (gx + gy)
        layers.append((gx + gy, gx, gy, n, u, v, image))
        minu = min(minu, u)
        minv = min(minv, v)
        maxu = max(maxu, u + image.width)
        maxv = max(maxv, v + image.height)
    layers.sort(key=lambda r: r[:4])
    whole = Image.new("RGBA", (maxu - minu, maxv - minv))
    for _, _, _, _, u, v, image in layers:
        whole.alpha_composite(image.convert("RGBA"), (u - minu, v - minv))
    images[key] = whole
    edge = PREFIX + facing + "_edge"
    back = PREFIX + facing + "_back"
    rgba = whole.load()
    w, h = whole.size
    pixels = []
    for y in range(h):
        for x in range(w):
            p = rgba[x, y]
            if p[3] >= 32 and (x < 2 or y < 2 or x >= w - 2 or y >= h - 2):
                pixels.append(p[:3])
    if not pixels:
        pixels = [(104, 63, 43)]
    color = tuple(sorted(p[i] for p in pixels)[len(pixels) // 2] for i in range(3))
    images.setdefault(edge, Image.new("RGBA", (8, 8), color + (255,)))
    rear_image = Image.new(
        "RGBA", whole.size, tuple(round(c * 0.68) for c in color) + (255,)
    )
    images.setdefault(back, rear_image)
    return whole, minu, minv


def _uv(x, y, image):
    return (
        max(0, min(1, (x - 0.5) / max(1, image.width - 1))),
        max(0, min(1, (y - 0.5) / max(1, image.height - 1))),
    )


def _wall_point(facing, u, v, plane):
    if facing == "S":
        y = plane
        x = y + (u - 64) / 64
    else:
        x = plane
        y = x + 1 - u / 64
    z = (224 + 32 * (x + y) - v) / K
    return (x, y, z)


def _is_outer_edge(a, b, outline):
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    return any(
        _distance(mid, p, outline[(i + 1) % len(outline)]) < 1e-4
        for i, p in enumerate(outline)
    )


def _fit_sheet_outline(image, u0, v0):
    alpha = image.getchannel("A")
    width, height = image.size
    columns = []
    for x in range(width):
        ys = [y for y in range(height) if alpha.getpixel((x, y)) >= 16]
        if ys:
            columns.append((x + 0.5, min(ys), max(ys) + 1))

    def fit(index):
        xs = [p[0] for p in columns]
        ys = [p[index] for p in columns]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum(
            (x - mx) ** 2 for x in xs
        )
        return my - slope * mx, slope, xs, ys

    ti, ts, tx, ty = fit(1)
    bi, bs, bx, by = fit(2)
    slope = (ts + bs) / 2
    ti = min(y - slope * x for x, y in zip(tx, ty)) - 1.25
    bi = max(y - slope * x for x, y in zip(bx, by)) + 1.25
    top0 = max(0, min(height, ti))
    top1 = max(0, min(height, ti + slope * width))
    bottom0 = max(0, min(height, bi))
    bottom1 = max(0, min(height, bi + slope * width))
    return [
        (u0, v0 + top0),
        (u0 + width, v0 + top1),
        (u0 + width, v0 + bottom1),
        (u0, v0 + bottom0),
    ]


def _source_interval(name, source_art, cells):
    ordered = sorted(cells, key=lambda n: 64 * (cells[n][0] - cells[n][1]))
    bounds = []
    for n in ordered:
        values, art = source_art[n]
        gx, gy = cells[n]
        box = art.getchannel("A").getbbox()
        if box is None:
            raise ValueError("Missing source section silhouette")
        offset = values[4] + 64 * (gx - gy)
        bounds.append((offset + box[0], offset + box[2]))
    seams = [(left[1] + right[0]) / 2 for left, right in zip(bounds, bounds[1:])]
    if seams != sorted(set(seams)):
        raise ValueError("Source seams are not ordered")
    index = ordered.index(name)
    return (
        None if index == 0 else seams[index - 1],
        None if index == len(ordered) - 1 else seams[index],
    )


def make(owner, name, props, values, image, images, source_art=None):
    spec = SPRITES.get(name)
    if owner != OWNER or spec is None:
        return None
    gx, gy, facing, attachment = spec
    if (
        props.get("Facing") != facing
        or props.get("CustomName") != "Poster16"
        or props.get(attachment) != ""
    ):
        raise ValueError(f"Unexpected Poster16 metadata for {name}: {props}")
    try:
        actual_grid = tuple(map(int, props.get("SpriteGridPos", "").split(",")))
    except ValueError as exc:
        raise ValueError(f"Missing grid ownership for {name}") from exc
    if actual_grid != (gx, gy):
        raise ValueError(f"Unexpected source grid for {name}: {actual_grid}")
    if image.size != (values[2], values[3]) or tuple(values[6:8]) != (128, 256):
        raise ValueError("Source packing changed")
    if not source_art:
        raise ValueError(
            "The four source sections are needed for whole-print UV mapping"
        )
    whole, u0, v0 = _whole(facing, source_art, images)
    global_outline = _fit_sheet_outline(whole, u0, v0)
    if _area(global_outline) < 0:
        global_outline.reverse()
    cells = {n: spec[:2] for n, spec in SPRITES.items() if spec[2] == facing}
    low, high = _source_interval(name, source_art, cells)
    u_lo = min(u for u, v in global_outline) if low is None else low
    u_hi = max(u for u, v in global_outline) if high is None else high
    cell_poly = _clip(global_outline, u_lo, u_hi)
    if len(cell_poly) < 3 or abs(_area(cell_poly)) < 1:
        raise ValueError(f"Empty Poster16 section {name}")
    if _area(cell_poly) < 0:
        cell_poly.reverse()
    grid_u = 64 * (gx - gy)
    grid_v = 32 * (gx + gy)
    material = PREFIX + "whole_" + facing
    edge = PREFIX + facing + "_edge"
    rear = PREFIX + facing + "_back"
    mesh = Mesh()
    for tri in _triangulate(global_outline):
        triangle = [global_outline[i] for i in tri]
        piece = _clip(triangle, u_lo, u_hi)
        if len(piece) < 3 or abs(_area(piece)) < 1e-8:
            continue
        if _area(piece) < 0:
            piece.reverse()
        local = [(u - grid_u, v - grid_v) for u, v in piece]
        front = [_wall_point(facing, u, v, FRONT_WALL) for u, v in local]
        back = [
            (p[0], WALL, p[2]) if facing == "S" else (WALL, p[1], p[2]) for p in front
        ]
        uv = [_uv(u - u0, v - v0, whole) for u, v in piece]
        for i in range(1, len(piece) - 1):
            ids = (0, i, i + 1)
            mesh.face([front[j] for j in ids], material, [uv[j] for j in ids])
            mesh.face(
                [back[j] for j in reversed(ids)], rear, [uv[j] for j in reversed(ids)]
            )
    for i in range(len(cell_poly)):
        j = (i + 1) % len(cell_poly)
        if _is_outer_edge(cell_poly[i], cell_poly[j], global_outline):
            a = _wall_point(
                facing, cell_poly[i][0] - grid_u, cell_poly[i][1] - grid_v, FRONT_WALL
            )
            b = _wall_point(
                facing, cell_poly[j][0] - grid_u, cell_poly[j][1] - grid_v, FRONT_WALL
            )
            ar = (a[0], WALL, a[2]) if facing == "S" else (WALL, a[1], a[2])
            br = (b[0], WALL, b[2]) if facing == "S" else (WALL, b[1], b[2])
            mesh.face([b, a, ar, br], edge)
    if mesh.triangles() > 5000:
        raise ValueError(f"Poster section exceeds triangle budget: {name}")
    return (
        mesh,
        f"Flat source-fitted {facing}-wall poster section at grid {gx},{gy}, clipped to exclusive U ownership [{u_lo:.3f},{u_hi:.3f}], {mesh.triangles()} triangles",
    )
