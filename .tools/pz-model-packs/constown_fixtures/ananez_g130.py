"""Finite, source-fitted G130 guitar shells and its observed pickguard."""

import math

from PIL import Image

from model_geometry import Mesh
from community_domed_garbage_bin import orient_components


OWNER = "Constown42"
PREFIX = "constown_ananez_g130_"
WALL = -0.5
MASK_ALPHA = 32
SPECS = {
    "pineville_tiles_03_34": {
        "facing": "S",
        "attachments": ("attachedN", "attachedS"),
        "values": (731, 642, 30, 119, 74, 38, 128, 256),
        "neck_end": 62,
        "body_start": 74,
        "pickguard": True,
    },
    "pineville_tiles_03_35": {
        "facing": "E",
        "attachments": ("attachedN",),
        "values": (862, 490, 31, 121, 18, 38, 128, 256),
        "neck_end": 56,
        "body_start": 68,
        "pickguard": False,
    },
}


def contour(mask):
    w, h = mask.size
    px = mask.load()
    edges = set()
    for y in range(h):
        for x in range(w):
            if px[x, y] < MASK_ALPHA:
                continue
            if y == 0 or px[x, y - 1] < MASK_ALPHA:
                edges.add(((x, y), (x + 1, y)))
            if x == w - 1 or px[x + 1, y] < MASK_ALPHA:
                edges.add(((x + 1, y), (x + 1, y + 1)))
            if y == h - 1 or px[x, y + 1] < MASK_ALPHA:
                edges.add(((x + 1, y + 1), (x, y + 1)))
            if x == 0 or px[x - 1, y] < MASK_ALPHA:
                edges.add(((x, y + 1), (x, y)))
    outgoing = {}
    for a, b in edges:
        outgoing.setdefault(a, []).append(b)
    loops = []
    while edges:
        a, b = next(iter(edges))
        edges.remove((a, b))
        loop = [a, b]
        while loop[-1] != loop[0]:
            choices = [q for q in outgoing[loop[-1]] if (loop[-1], q) in edges]
            if not choices:
                raise ValueError("open alpha contour")
            old = loop[-2]
            d0 = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[
                (loop[-1][0] - old[0], loop[-1][1] - old[1])
            ]

            def turn(q):
                d1 = {(1, 0): 0, (0, 1): 1, (-1, 0): 2, (0, -1): 3}[
                    (q[0] - loop[-1][0], q[1] - loop[-1][1])
                ]
                return {1: 0, 0: 1, 3: 2, 2: 3}[(d1 - d0) % 4]

            q = min(choices, key=turn)
            edges.remove((loop[-1], q))
            loop.append(q)
        if len(loop) > 4:
            loops.append(loop[:-1])
    if not loops:
        raise ValueError("empty guitar silhouette")
    outline = max(loops, key=lambda p: abs(area(p)))
    # The source alpha occasionally has a one-pixel diagonal touch. Split the
    # pinched tracing and retain its meaningful outer contour, not a one-pixel
    # triangle that cannot represent a physical guitar feature.
    while len(set(outline)) < len(outline):
        repeated = next(p for i, p in enumerate(outline) if p in outline[:i])
        first = outline.index(repeated)
        second = outline.index(repeated, first + 1)
        candidates = (outline[first:second], outline[second:] + outline[:first])
        valid = [p for p in candidates if len(p) >= 4 and abs(area(p)) >= 2]
        if not valid:
            raise ValueError("degenerate pinched guitar silhouette")
        outline = max(valid, key=lambda p: abs(area(p)))
    return simplify(outline, 0.22)


def area(poly):
    return (
        sum(
            poly[i][0] * poly[(i + 1) % len(poly)][1]
            - poly[(i + 1) % len(poly)][0] * poly[i][1]
            for i in range(len(poly))
        )
        / 2
    )


def simplify(points, tolerance):
    out = list(points)
    changed = True
    while changed and len(out) > 3:
        changed = False
        for i, b in enumerate(out):
            a, c = out[i - 1], out[(i + 1) % len(out)]
            dx, dy = c[0] - a[0], c[1] - a[1]
            d2 = max(dx * dx + dy * dy, 1e-12)
            t = max(0, min(1, ((b[0] - a[0]) * dx + (b[1] - a[1]) * dy) / d2))
            if math.hypot(b[0] - a[0] - t * dx, b[1] - a[1] - t * dy) <= tolerance:
                del out[i]
                changed = True
                break
    start = min(range(len(out)), key=lambda i: out[i])
    return out[start:] + out[:start]


def triangulate(poly):
    ids = list(reversed(range(len(poly)))) if area(poly) < 0 else list(range(len(poly)))
    result = []

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def inside(p, a, b, c):
        x, y, z = cross(a, b, p), cross(b, c, p), cross(c, a, p)
        return x >= -1e-8 and y >= -1e-8 and z >= -1e-8

    while len(ids) > 3:
        found = False
        for q in range(len(ids)):
            ia, ib, ic = ids[q - 1], ids[q], ids[(q + 1) % len(ids)]
            a, b, c = poly[ia], poly[ib], poly[ic]
            if cross(a, b, c) <= 1e-8:
                continue
            if any(inside(poly[i], a, b, c) for i in ids if i not in (ia, ib, ic)):
                continue
            result.append((ia, ib, ic))
            ids.pop(q)
            found = True
            break
        if not found:
            raise ValueError("could not triangulate guitar surface")
    result.append(tuple(ids))
    return result


def connected_components(mask):
    w, h = mask.size
    px = mask.load()
    seen = set()
    comps = []
    for y in range(h):
        for x in range(w):
            if px[x, y] < MASK_ALPHA or (x, y) in seen:
                continue
            todo = [(x, y)]
            seen.add((x, y))
            comp = []
            while todo:
                a, b = todo.pop()
                comp.append((a, b))
                for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                    if (
                        0 <= q[0] < w
                        and 0 <= q[1] < h
                        and px[q[0], q[1]] >= MASK_ALPHA
                        and q not in seen
                    ):
                        seen.add(q)
                        todo.append(q)
            comps.append(comp)
    return comps


def source_uv(p, image):
    return (
        max(0.0, min(1.0, (p[0] - 0.5) / max(image.width - 1, 1))),
        max(0.0, min(1.0, (p[1] - 0.5) / max(image.height - 1, 1))),
    )


def source_edge(image, outline):
    pixels = [
        (x, y, image.getpixel((x, y)))
        for y in range(image.height)
        for x in range(image.width)
        if image.getpixel((x, y))[3] >= 128
    ]
    strip = []
    for i, a in enumerate(outline):
        b = outline[(i + 1) % len(outline)]
        cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        x, y, p = min(
            pixels, key=lambda q: (q[0] + 0.5 - cx) ** 2 + (q[1] + 0.5 - cy) ** 2
        )
        strip.append(tuple(max(0, round(c * 0.86)) for c in p[:3]) + (255,))
    strip.append(strip[0])
    out = Image.new("RGBA", (len(strip), 2))
    out.putdata(strip + strip)
    return out


def material_back(image):
    dark = [p[:3] for p in image.getdata() if p[3] >= 128 and max(p[:3]) < 90]
    if not dark:
        dark = [p[:3] for p in image.getdata() if p[3] >= 128]
    color = tuple(sorted(p[i] for p in dark)[len(dark) // 2] for i in range(3))
    return Image.new(
        "RGBA", (8, 8), tuple(max(0, round(c * 0.82)) for c in color) + (255,)
    )


def paint_contour(image, spec):
    mask = Image.new("L", image.size)
    out = mask.load()
    src = image.load()
    for y in range(spec["neck_end"] + 4, image.height):
        for x in range(image.width):
            r, g, b, a = src[x, y]
            if a >= MASK_ALPHA and min(r, g, b) >= 75:
                out[x, y] = 255
    comps = [c for c in connected_components(mask) if len(c) >= 12]
    if not comps:
        return None
    pixels = max(comps, key=len)
    comp_mask = Image.new("L", image.size)
    for x, y in pixels:
        comp_mask.putpixel((x, y), 255)
    return simplify(contour(comp_mask), 0.24)


def normal(a, b, c):
    u = [b[i] - a[i] for i in range(3)]
    v = [c[i] - a[i] for i in range(3)]
    return (
        u[1] * v[2] - u[2] * v[1],
        u[2] * v[0] - u[0] * v[2],
        u[0] * v[1] - u[1] * v[0],
    )


def oriented(mesh, pts, material, uv, axis, sign):
    if normal(pts[0], pts[1], pts[2])[axis] * sign < 0:
        pts = list(reversed(pts))
        uv = list(reversed(uv))
    mesh.face(pts, material, uv)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in SPECS:
        return None
    spec = SPECS[name]
    expected = {
        "CustomName": "G130",
        "Facing": spec["facing"],
        "ForceSingleItem": "",
        "GroupName": "Ananez",
        "IsMoveAble": "",
        "MoveType": "WallObject",
        "PickUpWeight": "40",
        "SpriteGridPos": "0,0",
        **{a: "" for a in spec["attachments"]},
    }
    if {
        k: v
        for k, v in props.items()
        if k not in ("_GridCells", "_GridBounds", "_StandingPlaneFixed")
    } != expected:
        raise ValueError(f"G130 source properties changed for {name}: {props}")
    if tuple(values) != spec["values"] or image.size != tuple(values[2:4]):
        raise ValueError(f"G130 source packing changed for {name}: {values}")

    facing = spec["facing"]
    axis = 0 if facing == "E" else 1
    key = PREFIX + name
    front_key, edge_key, rear_key = (
        key + "_front",
        key + "_sampled_edge",
        key + "_sampled_back",
    )
    if front_key not in images:
        images[front_key] = image.convert("RGBA").copy()
        images[edge_key] = source_edge(image, contour(image.getchannel("A")))
        images[rear_key] = material_back(image)

    spec_outline = contour(image.getchannel("A"))
    source_x, source_y = values[4], values[5]

    def thickness(v):
        if v < 20:
            return 0.027
        if v < spec["neck_end"]:
            return 0.020
        if v < spec["body_start"]:
            return (
                0.020
                + (v - spec["neck_end"])
                / max(spec["body_start"] - spec["neck_end"], 1)
                * 0.025
            )
        return 0.045

    def point(p, depth):
        U, V = source_x + p[0], source_y + p[1]
        if facing == "E":
            x = depth
            y = x - (U - 64) / 64
        else:
            y = depth
            x = y + (U - 64) / 64
        z = (224 + 32 * (x + y) - V) / 78.383666
        return x, y, z

    front = [point(p, WALL + thickness(p[1])) for p in spec_outline]
    back = [point(p, WALL) for p in spec_outline]
    # Triangulate in the source plane: depth profiling can make the derived
    # world-space (Y,Z) projection non-simple even though source UV remains exact.
    triangles = triangulate(spec_outline)
    mesh = Mesh()
    for tri in triangles:
        ids = tri if axis == 0 else (tri[0], tri[2], tri[1])
        tex = [source_uv(spec_outline[i], image) for i in ids]
        oriented(mesh, [front[i] for i in ids], front_key, tex, axis, 1)
        oriented(
            mesh,
            [back[i] for i in reversed(ids)],
            rear_key,
            list(reversed(tex)),
            axis,
            -1,
        )
    for i, p in enumerate(front):
        j = (i + 1) % len(front)
        a, b, c, d = back[i], back[j], front[j], front[i]
        u0, u1 = i / len(front), (i + 1) / len(front)
        uvs = ((u0, 0.5), (u1, 0.5), (u1, 0.5), (u0, 0.5))
        mid = tuple((a[k] + b[k] + c[k] + d[k]) / 4 for k in range(3))
        center = tuple(sum(q[k] for q in front) / len(front) for k in range(3))
        out = tuple(0 if k == axis else mid[k] - center[k] for k in range(3))
        pts = [(a, b, c), (a, c, d)]
        tuv = [(uvs[0], uvs[1], uvs[2]), (uvs[0], uvs[2], uvs[3])]
        if sum(normal(a, b, c)[k] * out[k] for k in range(3)) < 0:
            pts = [tuple(reversed(q)) for q in pts]
            tuv = [tuple(reversed(q)) for q in tuv]
        for q, uv in zip(pts, tuv):
            mesh.face(q, edge_key, uv)

    plate_count = 0
    if spec["pickguard"]:
        guard = paint_contour(image, spec)
        if guard:
            guard_tris = triangulate(guard)
            plate_front = [point(p, WALL + thickness(p[1]) + 0.002) for p in guard]
            plate_back = [point(p, WALL + thickness(p[1]) - 0.001) for p in guard]
            plate_front_key = key + "_pickguard_front"
            plate_edge_key = key + "_pickguard_edge"
            plate_back_key = key + "_pickguard_back"
            if plate_front_key not in images:
                images[plate_front_key] = image.convert("RGBA").copy()
                images[plate_edge_key] = source_edge(image, guard)
                images[plate_back_key] = Image.new("RGBA", (4, 4), (78, 79, 78, 255))
            for tri in guard_tris:
                ids = tri if axis == 0 else (tri[0], tri[2], tri[1])
                uv = [source_uv(guard[i], image) for i in ids]
                oriented(
                    mesh, [plate_front[i] for i in ids], plate_front_key, uv, axis, 1
                )
                oriented(
                    mesh,
                    [plate_back[i] for i in reversed(ids)],
                    plate_back_key,
                    list(reversed(uv)),
                    axis,
                    -1,
                )
            for i in range(len(guard)):
                j = (i + 1) % len(guard)
                u0, u1 = i / len(guard), (i + 1) / len(guard)
                a, b, c, d = (
                    plate_back[i],
                    plate_back[j],
                    plate_front[j],
                    plate_front[i],
                )
                q = [(a, b, c), (a, c, d)]
                uvq = [
                    ((u0, 0.5), (u1, 0.5), (u1, 0.5)),
                    ((u0, 0.5), (u1, 0.5), (u0, 0.5)),
                ]
                mid = tuple((a[k] + b[k] + c[k] + d[k]) / 4 for k in range(3))
                center = tuple(
                    sum(q[k] for q in plate_front) / len(plate_front) for k in range(3)
                )
                out = tuple(0 if k == axis else mid[k] - center[k] for k in range(3))
                for tri, uv in zip(q, uvq):
                    if sum(normal(*tri)[k] * out[k] for k in range(3)) < 0:
                        tri, uv = tuple(reversed(tri)), tuple(reversed(uv))
                    mesh.face(tri, plate_edge_key, uv)
            plate_count = len(guard_tris) * 2 + len(guard) * 2

    if mesh.triangles() > 5000:
        raise ValueError(f"G130 model exceeds triangle budget: {mesh.triangles()}")
    wall_axis = "X" if axis == 0 else "Y"
    orient_components(mesh)
    return mesh, (
        f"G130 black electric guitar; per-facing measured alpha contour ({len(spec_outline)} vertices), source-owned front detail and variable-depth body/neck/headstock shell; "
        f"source-sampled black rear; wall contact {wall_axis}=-0.5; "
        + (
            f"34 front pickguard is a source-region-derived closed plate embedded 0.001 into the body ({plate_count} pickguard triangles)."
            if plate_count
            else "35 view has no separately distinguishable pickguard plate."
        )
    )
