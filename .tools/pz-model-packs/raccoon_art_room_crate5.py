"""One continuous draped crate assembly, exclusively split between its two cells."""

import math
from statistics import median
from PIL import Image
from model_geometry import Mesh

NAMES = ("shisan_rpd7_35", "shisan_rpd7_36")
K = 78.383666
CAM = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
SIDES = 112


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def normal(ps):
    n = cross(
        tuple(ps[1][i] - ps[0][i] for i in range(3)),
        tuple(ps[2][i] - ps[0][i] for i in range(3)),
    )
    d = math.sqrt(dot(n, n))
    return tuple(x / d for x in n)


def project(p):
    x, y, z = p
    return (64 + 64 * (x - y), 224 + 32 * (x + y) - K * z)


def sign(x):
    return -1 if x < 0 else 1


def top(x, y):
    return (
        0.695
        + 0.22 / (1 + math.exp(-(x - 0.65) / 0.10))
        + 0.24 * math.exp(-(((x - 0.05) / 0.27) ** 2) - ((y - 0.01) / 0.22) ** 2)
        + 0.005 * math.sin(x * 13 + y * 8)
    )


def geometry(source):
    mesh = Mesh()
    rings = []
    profiles = (
        (0, 0.825, 0.35),
        (0.055, 0.825, 0.35),
        (0.22, 0.77, 0.30),
        (0.49, 0.75, 0.29),
        (0.56, 0.80, 0.32),
        (0.70, 0.76, 0.28),
        (0.86, 0.75, 0.27),
        (1, 0.73, 0.25),
    )
    for f, hw, hd in profiles:
        row = []
        for i in range(SIDES):
            t = math.tau * i / SIDES
            c = math.cos(t)
            s = math.sin(t)
            cx = sign(c) * abs(c) ** (1 / 3)
            sy = sign(s) * abs(s) ** (1 / 3)
            pleat = (0.016 + 0.014 * (1 - f)) * math.sin(
                14 * t + 0.5
            ) + 0.010 * math.sin(23 * t + 0.7)
            hem = 0.012 * math.exp(-((f / 0.10) ** 2)) * (1 + math.sin(9 * t + 0.3))
            x = 0.60 - 0.025 * (1 - f) ** 2 + (hw + pleat + hem) * cx
            front = max(0, s)
            xn = max(0, min(1, (x + 0.30) / 1.90))
            sweep = (0.20 - 0.40 * xn) * (1 - f) ** 0.7 * front
            flap = (
                0.095
                * math.exp(-(((f - 0.56) / 0.055) ** 2))
                * front
                * math.exp(-(((x - 0.25) / 0.65) ** 4))
            )
            y = 0.05 + (hd + pleat + hem) * sy + sweep + flap
            z = f * top(x, y)
            cape = front * math.exp(-(((x - 0.25) / 0.65) ** 4))
            if f in (0.49, 0.56, 0.70):
                target = {0.49: 0.46, 0.56: 0.50, 0.70: 0.59}[f]
                z = z + cape * (target - z)
            row.append((x, y, z))
        rings.append(row)
    # The visible hem lies on the known floor plane. Recover its measured
    # footprint there, while keeping the unseen rear footprint conservative.
    boundary = []
    for u in range(source.width):
        rows = [v for v in range(source.height) if source.getpixel((u, v))[3] >= 128]
        if rows:
            v = max(rows) + 0.5
            a = (u + 0.5 - 64) / 64
            b = (v - 224) / 32
            boundary.append(((a + b) / 2, (b - a) / 2))

    def cross2(a, b):
        return a[0] * b[1] - a[1] * b[0]

    for i, p in enumerate(rings[0]):
        origin = (0.60, 0.05)
        angle = math.tau * i / SIDES
        direction = (
            0.825 * sign(math.cos(angle)) * abs(math.cos(angle)) ** (1 / 3),
            0.35 * sign(math.sin(angle)) * abs(math.sin(angle)) ** (1 / 3),
        )
        hits = []
        for a, b in zip(boundary, boundary[1:]):
            edge = (b[0] - a[0], b[1] - a[1])
            delta = (a[0] - origin[0], a[1] - origin[1])
            den = cross2(direction, edge)
            if abs(den) < 1e-10:
                continue
            t = cross2(delta, edge) / den
            q = cross2(delta, direction) / den
            if t > 0 and 0 <= q <= 1:
                hits.append(t)
        # Strict angular order keeps the concave hem's floor fan inside its boundary.
        t = (
            max(hits)
            if hits
            else math.hypot(p[0] - origin[0], p[1] - origin[1]) / math.hypot(*direction)
        )
        dx = origin[0] + t * direction[0] - p[0]
        dy = origin[1] + t * direction[1] - p[1]
        for j, (f, hw, hd) in enumerate(profiles):
            weight = max(0, 1 - f / 0.40) ** 1.5
            x, y, z = rings[j][i]
            rings[j][i] = (x + weight * dx, y + weight * dy, z)
    for lo, hi in zip(rings, rings[1:]):
        for i in range(SIDES):
            j = (i + 1) % SIDES
            mesh.face([lo[i], lo[j], hi[j], hi[i]], "cloth")
    outer = rings[-1]
    center = (0.60, 0.05)
    for scale in (0.75, 0.50, 0.25):
        inner = []
        for p in rings[-1]:
            x = center[0] + scale * (p[0] - center[0])
            y = center[1] + scale * (p[1] - center[1])
            inner.append((x, y, top(x, y)))
        for i in range(SIDES):
            j = (i + 1) % SIDES
            mesh.face([outer[i], outer[j], inner[j], inner[i]], "cloth")
        outer = inner
    cap = (center[0], center[1], top(*center))
    for i in range(SIDES):
        mesh.face([outer[i], outer[(i + 1) % SIDES], cap], "cloth")
    bottom = (0.60, 0.05, 0)
    for i in range(SIDES):
        mesh.face([rings[0][(i + 1) % SIDES], rings[0][i], bottom], "bottom")
    # Corner-angle weighting follows the actual triangulated cloth curvature.
    # Split only a genuinely reversed crease normal rather than faceting every fold.
    raw = []
    incident = {}
    for ps, k, uv in mesh.faces:
        for j in range(1, len(ps) - 1):
            points = [ps[0], ps[j], ps[j + 1]]
            n = normal(points)
            raw.append((points, n, k))
            for i, point in enumerate(points):
                u = tuple(points[(i + 1) % 3][a] - point[a] for a in range(3))
                v = tuple(points[(i + 2) % 3][a] - point[a] for a in range(3))
                cosine = dot(u, v) / math.sqrt(dot(u, u) * dot(v, v))
                angle = math.acos(max(-1, min(1, cosine)))
                incident.setdefault((point, k), []).append((n, angle))
    averages = {}
    for key, neighbors in incident.items():
        total = tuple(sum(v[a] * weight for v, weight in neighbors) for a in range(3))
        length = math.sqrt(dot(total, total))
        averages[key] = tuple(c / length for c in total)
    tris = []
    for points, n, k in raw:
        ns = []
        for point in points:
            avg = averages[point, k]
            if dot(avg, n) > 0.05:
                ns.append(avg)
                continue
            neighbors = [(v, w) for v, w in incident[point, k] if dot(v, n) >= 0.20]
            total = tuple(
                sum(v[a] * weight for v, weight in neighbors) for a in range(3)
            )
            length = math.sqrt(dot(total, total))
            ns.append(tuple(c / length for c in total))
        tris.append((points, ns))
    return tris


def bary(p, tri):
    (ax, ay), (bx, by), (cx, cy) = tri
    x, y = p
    d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if abs(d) < 1e-10:
        return None
    a = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / d
    b = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / d
    return (a, b, 1 - a - b)


def composite(art):
    source = Image.new("RGBA", (256, 320))
    for gx, n in enumerate(NAMES):
        v, im = art[n]
        source.alpha_composite(im, (v[4] + gx * 64, v[5] + gx * 32))
    return source


def clip(vertices, right):
    out = []
    for i, p in enumerate(vertices):
        q = vertices[(i + 1) % len(vertices)]
        a = p[0][0] - 0.5
        b = q[0][0] - 0.5
        inside = a >= 0 if right else a <= 0
        if inside:
            out.append(p)
        if (a > 0) != (b > 0) and abs(a - b) > 1e-12:
            t = a / (a - b)
            point = tuple(p[0][k] + t * (q[0][k] - p[0][k]) for k in range(3))
            uv = tuple(p[1][k] + t * (q[1][k] - p[1][k]) for k in range(2))
            n = tuple(p[2][k] + t * (q[2][k] - p[2][k]) for k in range(3))
            d = math.sqrt(dot(n, n))
            out.append((point, uv, tuple(c / d for c in n)))
    cleaned = []
    for v in out:
        if not cleaned or math.dist(v[0], cleaned[-1][0]) > 1e-8:
            cleaned.append(v)
    if len(cleaned) > 1 and math.dist(cleaned[0][0], cleaned[-1][0]) < 1e-8:
        cleaned.pop()
    return cleaned


def emit(mesh, points, key, uv, normals):
    # Keep the inspected triangle diagonal through native polygon loading.
    for j in range(1, len(points) - 1):
        ids = (0, j, j + 1)
        mesh.face(
            [points[i] for i in ids],
            key,
            [uv[i] for i in ids],
            [normals[i] for i in ids],
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    gx = NAMES.index(name)
    if props.get("SpriteGridPos") != f"{gx},0" or props.get("Facing") != "S":
        raise ValueError("Wrong draped crate cells")
    if source_art is None or not set(NAMES).issubset(source_art):
        raise ValueError("Both original cloth sections required")
    source = composite(source_art)
    tris = geometry(source)
    projected = [project(p) for ps, ns in tris for p in ps]
    x0 = math.floor(min(p[0] for p in projected)) - 2
    y0 = math.floor(min(p[1] for p in projected)) - 2
    w = math.ceil(max(p[0] for p in projected)) + 3 - x0
    h = math.ceil(max(p[1] for p in projected)) + 3 - y0
    front_key = "art_crate5_parent_observed_cloth"
    rear_key = "art_crate5_parent_inferred_cloth"
    if front_key not in images:
        patch = source.crop((45, 164, 65, 181))
        valid = [p[:3] for p in patch.getdata() if p[3] >= 200 and min(p[:3]) > 140]
        if not valid:
            raise ValueError("No clean original cloth field")
        base = tuple(median([p[k] for p in valid]) for k in range(3))
        cloth = Image.new("RGBA", patch.size)
        for y in range(patch.height):
            for x in range(patch.width):
                p = patch.getpixel((x, y))
                rgb = p[:3] if p[3] >= 200 and min(p[:3]) > 140 else base
                cloth.putpixel(
                    (x, y),
                    tuple(
                        min(255, round((base[k] + 0.45 * (rgb[k] - base[k])) / 0.94))
                        for k in range(3)
                    )
                    + (255,),
                )
        # Bake de-lighting on the actual visible fabric footprint once. The mesh
        # keeps its real normals and both cells share these bounded material fields.
        depth = {}
        shading = {}
        for ps, ns in tris:
            if dot(normal(ps), CAM) <= 0:
                continue
            xy = [project(p) for p in ps]
            shades = [0.65 + 0.35 * max(0, dot(n, LIGHT)) for n in ns]
            for y in range(
                math.floor(min(p[1] for p in xy)), math.ceil(max(p[1] for p in xy))
            ):
                for x in range(
                    math.floor(min(p[0] for p in xy)), math.ceil(max(p[0] for p in xy))
                ):
                    b = bary((x + 0.5, y + 0.5), xy)
                    if b is None or min(b) < -1e-8:
                        continue
                    d = sum(b[i] * dot(ps[i], CAM) for i in range(3))
                    if d > depth.get((x, y), -1e20):
                        depth[x, y] = d
                        shading[x, y] = sum(b[i] * shades[i] for i in range(3))
        observed = Image.new("RGBA", (w, h))
        inferred = Image.new("RGBA", (w, h))
        for j in range(h):
            for i in range(w):
                x = x0 + i
                y = y0 + j
                own = cloth.getpixel((x % cloth.width, y % cloth.height))
                inferred.putpixel((i, j), own)
                p = (
                    source.getpixel((x, y))
                    if 0 <= x < source.width and 0 <= y < source.height
                    else (0, 0, 0, 0)
                )
                if p[3] >= 96:
                    shade = shading.get((x, y))
                    if shade is None:
                        candidates = [
                            (dx * dx + dy * dy, shading[x + dx, y + dy])
                            for dy in range(-2, 3)
                            for dx in range(-2, 3)
                            if (x + dx, y + dy) in shading
                        ]
                        shade = min(candidates)[1] if candidates else 0.85
                    rgb = tuple(min(255, round(c / shade)) for c in p[:3])
                    observed.putpixel((i, j), rgb + (255,))
                else:
                    observed.putpixel((i, j), own)
        images[front_key] = observed
        images[rear_key] = inferred
    result = Mesh()
    for ps, ns in tris:
        key = front_key if dot(normal(ps), CAM) > 0 else rear_key
        uv = [
            ((u - x0 - 0.5) / (w - 1), (v - y0 - 0.5) / (h - 1))
            for u, v in map(project, ps)
        ]
        vertices = clip(list(zip(ps, uv, ns)), bool(gx))
        if len(vertices) < 3:
            continue
        points = [
            (round(p[0] - gx, 7), round(p[1], 7), round(p[2], 7))
            for p, u, n in vertices
        ]
        if len(set(points)) < 3:
            continue
        emit(
            result,
            points,
            key,
            [u for p, u, n in vertices],
            [n for p, u, n in vertices],
        )
    return (
        result,
        "one closed draped assembly with rounded crown, real fluted curtains, folded front ledge and exclusive smooth-normal cell ownership",
    )
