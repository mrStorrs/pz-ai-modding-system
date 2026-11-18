"""Source-shaped leafy tree, hollow gray planter and three folded support panels."""

import math, hashlib, random
from PIL import Image, ImageDraw
from model_geometry import Mesh

P = "plant10_"
NAME = "shisan_plant_47"
CX = 0.0859375
CY = 0.0390625
K = 78.383666
_CACHE = {}


def project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def unproject(px, py, s=0):
    delta = (px - (64 + 64 * (CX - CY))) / 64
    return (
        CX + (s + delta) / 2,
        CY + (s - delta) / 2,
        (224 + 32 * (CX + CY + s) - py) / K,
    )


def floorpoint(px, py, z):
    d = (px - 64) / 64
    s = (py - 224 + K * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, s):
    return tuple(v * s for v in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def unit(a):
    return mul(a, 1 / math.sqrt(dot(a, a)))


def tube(mesh, points, radii, key, sides):
    rows = []
    for i, p in enumerate(points):
        tangent = unit(sub(points[min(i + 1, len(points) - 1)], points[max(0, i - 1)]))
        ref = (1, 0, 0) if abs(tangent[0]) < 0.8 else (0, 1, 0)
        u = unit(cross(tangent, ref))
        v = cross(tangent, u)
        rows.append(
            [
                add(
                    p,
                    mul(
                        add(
                            mul(u, math.cos(j * math.tau / sides)),
                            mul(v, math.sin(j * math.tau / sides)),
                        ),
                        radii[i],
                    ),
                )
                for j in range(sides)
            ]
        )
    mesh.face(rows[0][::-1], P + key)
    mesh.face(rows[-1], P + key)
    for a, b in zip(rows, rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([a[i], a[j], b[j], b[i]], P + key)


def lathe(mesh, profile, key, sides=20):
    rows = [
        [
            (
                CX + r * math.cos(i * math.tau / sides),
                CY + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for r, z in profile
    ]
    for j, a in enumerate(rows):
        b = rows[(j + 1) % len(rows)]
        r0, r1 = profile[j][0], profile[(j + 1) % len(rows)][0]
        if r0 == r1 == 0:
            continue
        for i in range(sides):
            n = (i + 1) % sides
            if r0 == 0:
                mesh.face([a[i], b[n], b[i]], P + key)
            elif r1 == 0:
                mesh.face([a[i], a[n], b[i]], P + key)
            else:
                mesh.face([a[i], a[n], b[n], b[i]], P + key)


def panel(mesh, screen, key):
    ps = [floorpoint(x, y, z) for x, y, z in screen]
    n = unit(cross(sub(ps[1], ps[0]), sub(ps[2], ps[0])))
    if dot(n, (0.612372, 0.612372, 0.5)) < 0:
        ps = ps[::-1]
        n = mul(n, -1)
    back = [
        (
            p[0] - n[0] * 0.016,
            p[1] - n[1] * 0.016,
            0 if abs(p[2]) < 1e-9 else p[2] - n[2] * 0.016,
        )
        for p in ps
    ]
    mesh.face(ps, P + key)
    mesh.face(back[::-1], P + key)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([ps[j], ps[i], back[i], back[j]], P + key)
    return ps, n


def path_point(points, t):
    return (
        lerp(points[0], points[1], t * 2)
        if t <= 0.5
        else lerp(points[1], points[2], (t - 0.5) * 2)
    )


def polygon_pixels(poly):
    xs, ys = zip(*poly)
    x0, y0 = math.floor(min(xs)), math.floor(min(ys))
    x1, y1 = math.ceil(max(xs)) + 1, math.ceil(max(ys)) + 1
    im = Image.new("L", (x1 - x0, y1 - y0))
    ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in poly], fill=255)
    return [
        (x + x0, y + y0)
        for y in range(im.height)
        for x in range(im.width)
        if im.getpixel((x, y)) and 0 <= x + x0 < 128 and 0 <= y + y0 < 256
    ]


def layout(source):
    digest = hashlib.sha256(source.tobytes()).hexdigest()
    if digest in _CACHE:
        return _CACHE[digest]
    rng = random.Random(47010)
    core = []
    allowed = set()
    for y in range(56, 176):
        for x in range(128):
            r, g, b, a = source.getpixel((x, y))
            if a >= 100 and g > r * 0.97 and g > b * 1.12 and g > 16:
                allowed.add((x, y))
            if a >= 160 and g > r * 1.05 and g > b * 1.20 and g > 28:
                core.append((x, y))
    if len(core) < 100:
        raise ValueError("Plant10 foliage mask is missing")
    starts = [
        (66, 198, 0),
        (66, 188, -0.005),
        (66.5, 178, -0.01),
        (68, 166, 0),
        (70, 152, 0.02),
        (68, 137, 0.04),
        (65, 121, 0.02),
        (64, 104, -0.03),
        (65, 88, -0.04),
        (64, 73, -0.03),
    ]
    trunk = [unproject(*p) for p in starts]
    radii = [0.024, 0.0175, 0.017, 0.016, 0.014, 0.012, 0.010, 0.008, 0.006, 0.004]
    # Farthest-point sampling keeps the asymmetric source lobes and isolated edge sprays.
    endpoints = []
    dist = [1e9] * len(core)
    first = min(range(len(core)), key=lambda i: (core[i][1], abs(core[i][0] - 64)))
    nextindex = first
    for _ in range(45):
        p = core[nextindex]
        endpoints.append(p)
        for i, (x, y) in enumerate(core):
            dist[i] = min(dist[i], (x - p[0]) ** 2 + (y - p[1]) ** 2)
        nextindex = max(range(len(core)), key=lambda i: dist[i])
    branches = []
    leaves = []
    covered = set()
    for i, (ex, ey) in enumerate(endpoints):
        parent = min(
            range(len(starts)), key=lambda j: abs(starts[j][1] - min(166, ey + 14))
        )
        root = lerp(trunk[parent], trunk[max(0, parent - 1)], 0.10)
        s = rng.uniform(-0.60, 0.60)
        tip = unproject(ex, ey, s)
        mid = lerp(root, tip, 0.5)
        points = [root, mid, tip]
        rr = [min(0.0055, radii[parent] * 0.7), 0.0035, 0.0025]
        branches.append({"points": points, "radii": rr, "parent": parent})
        for t in (
            (0.20, 0.37, 0.54, 0.62, 0.70, 0.85, 0.97)
            if i < 20
            else (0.20, 0.37, 0.54, 0.70, 0.85, 0.97)
        ):
            base = path_point(points, t)
            bx, by = project(base)
            best = None
            for length in (8.5, 11, 13):
                for angle in range(0, 360, 30):
                    a = math.radians(angle + rng.uniform(-5, 5))
                    dx, dy = math.cos(a), math.sin(a)
                    width = length * 0.47
                    poly = [
                        (bx, by),
                        (
                            bx + dx * length * 0.15 - dy * width * 0.13,
                            by + dy * length * 0.15 + dx * width * 0.13,
                        ),
                        (
                            bx + dx * length * 0.52 - dy * width * 0.5,
                            by + dy * length * 0.52 + dx * width * 0.5,
                        ),
                        (bx + dx * length, by + dy * length),
                        (
                            bx + dx * length * 0.52 + dy * width * 0.5,
                            by + dy * length * 0.52 - dx * width * 0.5,
                        ),
                        (
                            bx + dx * length * 0.15 + dy * width * 0.13,
                            by + dy * length * 0.15 - dx * width * 0.13,
                        ),
                    ]
                    pixels = polygon_pixels(poly)
                    inside = sum(p in allowed for p in pixels)
                    outside = len(pixels) - inside
                    if not pixels or outside > max(2, len(pixels) * 0.22):
                        continue
                    score = (
                        sum(p not in covered and p in allowed for p in pixels) * 2
                        + inside * 0.1
                        - outside * 3
                        + rng.random() * 0.3
                    )
                    if best is None or score > best[0]:
                        best = (score, poly, pixels)
            if best is None:
                continue
            score, poly, pixels = best
            s0 = base[0] + base[1] - CX - CY
            st = s0 + rng.uniform(-0.10, 0.10)
            outline = []
            vx = poly[3][0] - bx
            vy = poly[3][1] - by
            vl = math.hypot(vx, vy)
            slope = rng.uniform(-0.08, 0.08)
            for j, (x, y) in enumerate(poly):
                fraction = (0, 0.15, 0.52, 1, 0.52, 0.15)[j]
                ss = (
                    s0
                    + (st - s0) * fraction
                    + slope * ((x - bx) * (-vy) + (y - by) * vx) / vl
                )
                outline.append(unproject(x, y, ss))
            outline[0] = base
            center = tuple(sum(p[j] for p in outline) / 6 for j in range(3))
            area = (0, 0, 0)
            for a, b in zip(outline, outline[1:] + outline[:1]):
                area = add(area, cross(sub(a, center), sub(b, center)))
            n = unit(area)
            if dot(n, (0.612372, 0.612372, 0.5)) < 0:
                outline = [outline[0]] + outline[:0:-1]
                n = mul(n, -1)
            center = tuple(sum(p[j] for p in outline) / 6 for j in range(3))
            leaves.append(
                {"outline": outline, "normal": n, "center": center, "branch": i, "t": t}
            )
            covered.update(p for p in pixels if p in allowed)
    result = {
        "trunk": trunk,
        "trunk_radii": radii,
        "branches": branches,
        "leaves": leaves,
        "source_green_count": len(core),
        "covered_source_pixels": len(covered),
        "digest": digest,
    }
    _CACHE.clear()
    _CACHE[digest] = result
    return result


def build(data):
    m = Mesh()
    lathe(
        m,
        [
            (0, 0.105),
            (0.105, 0.105),
            (0.125, 0.26),
            (0.145, 0.34),
            (0.150, 0.382),
            (0.155, 0.395),
            (0.155, 0.412),
            (0.138, 0.412),
            (0.136, 0.295),
            (0, 0.295),
        ],
        "pot",
    )
    lathe(m, [(0, 0.293), (0.124, 0.293), (0.1384, 0.398), (0, 0.398)], "soil", 16)
    panels = [
        [(61, 207, 0.285), (69, 211, 0.285), (64, 231, 0), (59, 232, 0)],
        [(53, 203, 0.285), (56, 204, 0.285), (56, 223, 0), (53, 222, 0)],
        [(74, 204, 0.285), (81, 205, 0.285), (81, 229, 0), (73, 227, 0)],
    ]
    panels_data = []
    for i, points in enumerate(panels):
        panels_data.append(panel(m, points, "panel" + str(i)))
    tube(m, data["trunk"], data["trunk_radii"], "trunk", 8)
    for i, b in enumerate(data["branches"]):
        tube(m, b["points"], b["radii"], "branch" + str(i), 4)
    for i, leaf in enumerate(data["leaves"]):
        outline = leaf["outline"]
        center = leaf["center"]
        normal = leaf["normal"]
        front = add(center, mul(normal, 0.0018))
        back = sub(center, mul(normal, 0.0015))
        key = P + "leaf" + str(i)
        for j in range(6):
            k = (j + 1) % 6
            m.face([front, outline[j], outline[k]], key)
            m.face([back, outline[k], outline[j]], key)
    out = Mesh()
    for ps, key, uv in m.faces:
        for j in range(1, len(ps) - 1):
            out.face([ps[0], ps[j], ps[j + 1]], key, [(0, 0)] * 3)
    out.smooth(
        {
            key
            for ps, key, uv in out.faces
            if key in (P + "trunk", P + "pot") or key.startswith(P + "branch")
        }
    )
    return out, panels_data


def bounds(mesh):
    out = {}
    for ps, key, uv in mesh.faces:
        q = [project(p) for p in ps]
        xs, ys = zip(*q)
        b = (
            math.floor(min(xs)) - 1,
            math.floor(min(ys)) - 1,
            math.ceil(max(xs)) + 2,
            math.ceil(max(ys)) + 2,
        )
        if key in out:
            a = out[key]
            b = (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))
        out[key] = b
    return out


def finishes(images, source, data, mesh):
    if P + "pot" in images:
        return
    ranges = bounds(mesh)
    depth = [-1e9] * 32768
    owners = [None] * 32768
    for ps, key, uv in mesh.faces:
        a, b, c = ps
        n = cross(sub(b, a), sub(c, a))
        if dot(n, (0.612372, 0.612372, 0.5)) <= 0:
            continue
        (ax, ay), (bx, by), (cx, cy) = [project(p) for p in ps]
        den = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if abs(den) < 1e-10:
            continue
        dz = [dot(p, (0.612372, 0.612372, 0.5)) for p in ps]
        for y in range(
            max(0, math.floor(min(ay, by, cy))),
            min(256, math.ceil(max(ay, by, cy)) + 1),
        ):
            for x in range(
                max(0, math.floor(min(ax, bx, cx))),
                min(128, math.ceil(max(ax, bx, cx)) + 1),
            ):
                dx, dy = x + 0.5 - ax, y + 0.5 - ay
                v = (dx * (cy - ay) - dy * (cx - ax)) / den
                w = ((bx - ax) * dy - (by - ay) * dx) / den
                u = 1 - v - w
                if min(u, v, w) < -1e-8:
                    continue
                z = u * dz[0] + v * dz[1] + w * dz[2]
                index = y * 128 + x
                if z > depth[index]:
                    depth[index] = z
                    owners[index] = key
    foliage = []
    wood = []
    gray = []
    earth = []
    for y in range(58, 233):
        for x in range(128):
            r, g, b, a = source.getpixel((x, y))
            if a < 180:
                continue
            if y < 175 and g > r * 1.05 and g > b * 1.2:
                foliage.append((x, y, (r, g, b, 255)))
            if 165 < y < 198 and 63 <= x <= 69 and r > g * 1.10 and g > b * 1.1:
                wood.append((x, y, (r, g, b, 255)))
            if y >= 201 and abs(r - g) < 30 and abs(g - b) < 30 and max(r, g, b) > 25:
                gray.append((x, y, (r, g, b, 255)))
            if 189 <= y <= 203 and r > g * 1.2 and g > b * 1.2:
                earth.append((x, y, (r, g, b, 255)))
    for key, (x0, y0, x1, y1) in ranges.items():
        samples = []
        for y in range(max(0, y0), min(256, y1)):
            for x in range(max(0, x0), min(128, x1)):
                if owners[y * 128 + x] != key:
                    continue
                r, g, b, a = source.getpixel((x, y))
                if a < 160:
                    continue
                okay = (
                    (g > r * 0.97 and g > b * 1.1)
                    if key.startswith(P + "leaf")
                    else (
                        (r > g * 1.08 and g > b * 1.05)
                        if key == P + "trunk" or key.startswith(P + "branch")
                        else (
                            (r > g * 1.2 and g > b * 1.2)
                            if key == P + "soil"
                            else (
                                abs(r - g) < 35
                                and abs(g - b) < 35
                                and max(r, g, b) > 20
                            )
                        )
                    )
                )
                if okay:
                    samples.append((x, y, (r, g, b, 255)))
        if not samples:
            samples = (
                foliage
                if key.startswith(P + "leaf")
                else (
                    wood
                    if key == P + "trunk" or key.startswith(P + "branch")
                    else earth if key == P + "soil" else gray
                )
            )
        if not samples:
            raise ValueError("No original surface finish for " + key)
        image = Image.new("RGBA", (x1 - x0, y1 - y0))
        for y in range(y0, y1):
            for x in range(x0, x1):
                _, _, c = min(samples, key=lambda q: (q[0] - x) ** 2 + (q[1] - y) ** 2)
                image.putpixel((x - x0, y - y0), c)
        images[key] = image


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    source = Image.new("RGBA", (128, 256))
    source.alpha_composite(image, (values[4], values[5]))
    data = layout(source)
    mesh, panels = build(data)
    finishes(images, source, data, mesh)
    ranges = bounds(mesh)
    for i, (ps, key, uv) in enumerate(mesh.faces):
        x0, y0, x1, y1 = ranges[key]
        mesh.faces[i] = (
            ps,
            key,
            [
                ((x - x0 - 0.5) / (x1 - x0 - 1), (y - y0 - 0.5) / (y1 - y0 - 1))
                for x, y in map(project, ps)
            ],
        )
    return (
        mesh,
        "Source-shaped dense leafy ornamental tree with finite pointed leaves on connected branching wood, original green/bark/gray finishes, hollow soil-filled planter and three folded support panels with real lower openings",
    )
