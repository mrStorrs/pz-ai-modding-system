"""Source-shaped worn magenta electronic jukebox, preserving both observed sides."""

import math
from collections import deque
from PIL import Image, ImageDraw
from model_geometry import Mesh
from mesh_clip import clean_polygon

NAMES = {f"shisan_bar_{i}" for i in range(80, 84)}
PREFIX = "juke_box_"
GROUPS = {
    "S": ("shisan_bar_80", "shisan_bar_81"),
    "E": ("shisan_bar_83", "shisan_bar_82"),
}
FRONT = 0.4025
SLOPE = 0.19
ROIS = {
    "S_front": [(112, 36), (212, 85), (192, 219), (93, 169)],
    "E_front": [(44, 85), (143, 36), (162, 169), (63, 219)],
    "S_base": [(99, 174), (194, 222), (194, 269), (99, 222)],
    "E_base": [(61, 222), (156, 174), (156, 222), (61, 269)],
    "S_top": [(120, 37), (157, 18), (255, 65), (216, 85)],
    "E_top": [(38, 85), (1, 65), (98, 18), (136, 37)],
    "right": [(212, 83), (254, 65), (254, 103), (239, 249), (194, 271)],
    "left": [(1, 65), (43, 83), (62, 271), (16, 249), (1, 103)],
}


def area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) / 2


def simplify(points, eps):
    if len(points) < 3:
        return points
    a, b = points[0], points[-1]
    dx = b[0] - a[0]
    dy = b[1] - a[1]
    length = math.hypot(dx, dy)
    ds = [
        (
            abs(dx * (a[1] - p[1]) - (a[0] - p[0]) * dy) / length
            if length
            else math.dist(a, p)
        )
        for p in points[1:-1]
    ]
    i = max(range(len(ds)), key=ds.__getitem__) + 1
    if ds[i - 1] <= eps:
        return [a, b]
    return simplify(points[: i + 1], eps)[:-1] + simplify(points[i:], eps)


def inside(p, poly):
    result = False
    x, y = p
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (
            b[1] - a[1]
        ) + a[0]:
            result = not result
    return result


def triangulate(outer, holes):
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    poly = list(outer)
    for hole in holes:
        candidates = []
        for i, o in enumerate(poly):
            for j, h in enumerate(hole):
                mid = ((o[0] + h[0]) / 2, (o[1] + h[1]) / 2)
                if not inside(mid, outer) or any(inside(mid, q) for q in holes):
                    continue
                intersects = False
                for ring in [poly] + [list(q) for q in holes]:
                    for a, b in zip(ring, ring[1:] + ring[:1]):
                        if a in (o, h) or b in (o, h):
                            continue
                        if (
                            cross(o, h, a) * cross(o, h, b) < -1e-10
                            and cross(a, b, o) * cross(a, b, h) < -1e-10
                        ):
                            intersects = True
                            break
                    if intersects:
                        break
                if not intersects:
                    candidates.append((math.dist(o, h), i, j))
        if not candidates:
            raise ValueError("No valid membrane hole bridge")
        _, i, j = min(candidates)
        chain = list(hole[j:]) + list(hole[:j]) + [hole[j]]
        poly = poly[: i + 1] + chain + [poly[i]] + poly[i + 1 :]
    active = list(range(len(poly)))
    result = []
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
                if poly[q] not in (poly[a], poly[b], poly[c])
            ):
                continue
            result.append((a, b, c))
            del active[j]
            break
        else:
            for j, b in enumerate(active):
                if (
                    abs(
                        cross(
                            poly[active[j - 1]],
                            poly[b],
                            poly[active[(j + 1) % len(active)]],
                        )
                    )
                    < 1e-9
                ):
                    del active[j]
                    break
            else:
                raise ValueError("Cannot triangulate source membrane")
    if len(active) == 3 and abs(cross(*(poly[i] for i in active))) > 1e-9:
        result.append(tuple(active))
    expected = area(list(outer)) + sum(area(list(h)) for h in holes)
    actual = sum(cross(poly[a], poly[b], poly[c]) / 2 for a, b, c in result)
    assert abs(expected - actual) < 1e-5, (expected, actual)
    return poly, result


def source_canvas(art, face):
    canvas = Image.new("RGBA", (256, 320))
    for n in GROUPS[face]:
        v, im = art[n]
        i = int(n.rsplit("_", 1)[1])
        gx, gy = (0, 0) if i in (80, 83) else ((1, 0) if i == 81 else (0, 1))
        canvas.alpha_composite(im, (64 + v[4] + 64 * (gx - gy), v[5] + 32 * (gx + gy)))
    return canvas


def orient_point(p, face):
    x, y, z = p
    return (x, y, z) if face == "S" else (y - 0.025, 0.975 - x, z)


def project(p, face):
    x, y, z = orient_point(p, face)
    return (128 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z)


def solid(images, label, rgb):
    key = PREFIX + label
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def finish(images, label, canvas, gain):
    key = PREFIX + label
    roi = ROIS[label]
    bounds = (
        math.floor(min(p[0] for p in roi)) - 9,
        math.floor(min(p[1] for p in roi)) - 9,
        math.ceil(max(p[0] for p in roi)) + 10,
        math.ceil(max(p[1] for p in roi)) + 10,
    )
    if key in images:
        return key, bounds
    mask = Image.new("L", canvas.size)
    draw = ImageDraw.Draw(mask)
    draw.polygon(roi, fill=255)
    # The cap's lifting handle is geometry, so it cannot be copied into the underlying paint.
    if label == "S_top":
        draw.rectangle((173, 43, 191, 57), fill=0)
    if label == "E_top":
        draw.rectangle((63, 43, 81, 57), fill=0)
    x0, y0, x1, y1 = bounds
    field = Image.new("RGBA", (x1 - x0, y1 - y0))
    seeds = []
    for y in range(y0, y1):
        for x in range(x0, x1):
            if (
                0 <= x < canvas.width
                and 0 <= y < canvas.height
                and mask.getpixel((x, y))
                and canvas.getpixel((x, y))[3] > 245
            ):
                field.putpixel((x - x0, y - y0), canvas.getpixel((x, y)))
                seeds.append((x - x0, y - y0))
    if not seeds:
        raise ValueError("No physical surface finish seeds: " + label)
    todo = deque(seeds)
    seen = set(seeds)
    while todo:
        x, y = todo.popleft()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < field.width and 0 <= q[1] < field.height and q not in seen:
                field.putpixel(q, field.getpixel((x, y)))
                seen.add(q)
                todo.append(q)
    field = field.point(lambda v: min(255, round(v * gain)))
    field.putalpha(255)
    images[key] = field
    return key, bounds


def assets(images, art, face):
    canvases = {f: source_canvas(art, f) for f in ("S", "E")}
    result = {}
    for label, source, gain in (
        (
            face + "_front",
            face,
            1
            / (
                0.65
                + 0.35
                * ((0.4 if face == "S" else 0.3) + 0.8660254 * SLOPE)
                / math.sqrt(1 + SLOPE * SLOPE)
            ),
        ),
        (face + "_base", face, 1 / (0.79 if face == "S" else 0.755)),
        (face + "_top", face, 1 / (0.65 + 0.35 * 0.8660254)),
        ("right", "S", 1 / 0.755),
        ("left", "E", 1 / 0.79),
    ):
        result[label] = finish(images, label, canvases[source], gain)
    # Hidden rear metal uses clean side paint; the handle uses its own visible hardware pixel.
    if PREFIX + "rear" not in images:
        paint = [
            canvases["S"].getpixel((x, y))
            for y in range(178, 188)
            for x in range(218, 225)
        ]
        assert all(p[3] > 245 for p in paint)
        rgb = tuple(sorted(p[j] for p in paint)[len(paint) // 2] for j in range(3))
        solid(images, "rear", rgb)
    if PREFIX + "metal" not in images:
        p = canvases["S"].getpixel((180, 49))
        assert p[3] > 245
        solid(images, "metal", tuple(min(255, round(v * 1.25)) for v in p[:3]))
    p = canvases["S"].getpixel((95, 164))
    assert p[3] > 245
    solid(images, "pinkedge", tuple(min(255, round(v * 1.20)) for v in p[:3]))
    solid(images, "dark", (22, 24, 27))
    return result


def uv_projection(points, label, fields):
    key, b = fields[label]
    face = "S" if label in ("right",) or label.startswith("S") else "E"
    x0, y0, x1, y1 = b
    return key, [
        (
            (project(p, face)[0] - x0 - 0.5) / (x1 - x0 - 1),
            (project(p, face)[1] - y0 - 0.5) / (y1 - y0 - 1),
        )
        for p in points
    ]


def finish_face(mesh, points, label, fields):
    key, uv = uv_projection(points, label, fields)
    mesh.face(points, key, uv)


def extrusion(mesh, profile, x0, x1, side_left, side_right, fields, face):
    if area(profile) < 0:
        profile = profile[::-1]
    poly, tris = triangulate(profile, [])
    for ids in tris:
        for x, label, reverse in ((x0, side_left, True), (x1, side_right, False)):
            order = ids[::-1] if reverse else ids
            points = [(x, *poly[i]) for i in order]
            finish_face(mesh, points, label, fields)
    for i in range(len(profile)):
        j = (i + 1) % len(profile)
        y, z = profile[i]
        yy, zz = profile[j]
        points = [(x0, y, z), (x0, yy, zz), (x1, yy, zz), (x1, y, z)]
        if z == 0 and zz == 0:
            mesh.face(points, PREFIX + "dark")
        elif z > 2.2 and zz > 2.2:
            finish_face(mesh, points, face + "_top", fields)
        elif y > -0.15 and yy > -0.15:
            if max(z, zz) < 0.71:
                finish_face(mesh, points, face + "_base", fields)
            else:
                mesh.face(points, PREFIX + "pinkedge")
        else:
            mesh.face(points, PREFIX + "rear")


def body(mesh, fields, face):
    profile = [
        (0.19, 0),
        (0.19, 0.50),
        (0.2295, 0.70),
        (-0.06785, 2.265),
        (-0.13, 2.23),
        (-0.70, 2.23),
        (-0.48, 0),
    ]
    extrusion(mesh, profile, -0.25, 1.24, "left", "right", fields, face)
    # The two known side plates rise diagonally below the black upper housing.
    panel = [
        (0.19, 0.012),
        (0.243, 0.70),
        (-0.035, 2.20),
        (-0.70, 1.76),
        (-0.48, 0.012),
    ]
    for side in ("left", "right"):
        x0, x1 = (-0.27, -0.245) if side == "left" else (1.235, 1.26)
        if area(panel) < 0:
            panel = panel[::-1]
        poly, tris = triangulate(panel, [])
        for ids in tris:
            for x, reverse in ((x0, True), (x1, False)):
                order = ids[::-1] if reverse else ids
                finish_face(mesh, [(x, *poly[i]) for i in order], side, fields)
        for i in range(len(panel)):
            j = (i + 1) % len(panel)
            y, z = panel[i]
            yy, zz = panel[j]
            points = [(x0, y, z), (x0, yy, zz), (x1, yy, zz), (x1, y, z)]
            mesh.face(points, PREFIX + "pinkedge")


def panel_offset(x, z):
    outer = min(x + 0.28, 1.265 - x, z - 0.70, 2.265 - z)
    rim = 0.011 * max(0, 1 - outer / 0.04)

    def band(value, a, b, width):
        return max(0, min(1, (value - a) / width, (b - value) / width))

    screen = band(x, -0.19, 1.19, 0.035) * band(z, 1.23, 1.98, 0.035)
    payment = band(x, 0.91, 1.21, 0.025) * band(z, 0.84, 1.12, 0.025)
    header = max(0, 1 - ((z - 2.12) / 0.16) ** 2) * 0.008
    return rim + header - 0.030 * screen - 0.018 * payment


def front_panel(mesh, fields, face):
    xs = [-0.28, -0.22, -0.19, -0.155, 0.875, 0.91, 0.935, 1.155, 1.19, 1.22, 1.265]
    zs = [
        0.70,
        0.707,
        0.725,
        0.76,
        0.84,
        0.865,
        1.095,
        1.12,
        1.20,
        1.23,
        1.265,
        1.945,
        1.98,
        2.00,
        2.12,
        2.24,
        2.258,
        2.265,
    ]
    rows = []
    back = []
    for z in zs:
        edge = min(z - 0.70, 2.265 - z)
        dx = (
            0.025 - math.sqrt(max(0, 0.025**2 - (0.025 - edge) ** 2))
            if edge < 0.025
            else 0
        )
        row = []
        rear = []
        for i, x in enumerate(xs):
            x = x + dx if i == 0 else x - dx if i == len(xs) - 1 else x
            y = FRONT - SLOPE * z
            row.append((x, y + panel_offset(x, z), z))
            rear.append((x, y - 0.045, z))
        rows.append(row)
        back.append(rear)
    front_indices = []
    for k in range(len(zs) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = rows[k][i], rows[k][i + 1], rows[k + 1][i + 1], rows[k + 1][i]
            aa, bb, cc, dd = (
                back[k][i],
                back[k][i + 1],
                back[k + 1][i + 1],
                back[k + 1][i],
            )
            for points in ((a, c, b), (a, d, c)):
                front_indices.append(len(mesh.faces))
                finish_face(mesh, points, face + "_front", fields)
            mesh.face((aa, bb, cc), PREFIX + "pinkedge")
            mesh.face((aa, cc, dd), PREFIX + "pinkedge")
    boundary = (
        [(0, i) for i in range(len(xs))]
        + [(k, len(xs) - 1) for k in range(1, len(zs))]
        + [(len(zs) - 1, i) for i in range(len(xs) - 2, -1, -1)]
        + [(k, 0) for k in range(len(zs) - 2, 0, -1)]
    )
    for (k, i), (kk, ii) in zip(boundary, boundary[1:] + boundary[:1]):
        finish_face(
            mesh,
            [rows[k][i], rows[kk][ii], back[kk][ii], back[k][i]],
            face + "_front",
            fields,
        )
    # Smooth only front metal/glass transitions; the edge and reverse retain their own normals.
    normals = {}
    for fi in front_indices:
        points, mat, uv = mesh.faces[fi]
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        n = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        length = math.sqrt(sum(t * t for t in n))
        n = [t / length for t in n]
        for p in points:
            total = normals.setdefault(p, [0.0, 0.0, 0.0])
            for j in range(3):
                total[j] += n[j]
    for fi in front_indices:
        mesh.face_normals[fi] = [
            tuple(t / math.sqrt(sum(q * q for q in normals[p])) for t in normals[p])
            for p in mesh.faces[fi][0]
        ]


def hardware(mesh, images, fields, face):
    metal = PREFIX + "metal"
    dark = PREFIX + "dark"
    # The observed folded rectangular lifting loop is seated on two short hinges.
    for x in (0.425, 0.575):
        mesh.segment((x, -0.405, 2.225), (x, -0.405, 2.251), 0.008, metal, 8)
    loop = [
        (0.425, -0.405, 2.251),
        (0.575, -0.405, 2.251),
        (0.575, -0.315, 2.251),
        (0.425, -0.315, 2.251),
    ]
    for a, b in zip(loop, loop[1:] + loop[:1]):
        mesh.segment(a, b, 0.007, metal, 8)
    # Register the eleven staggered perforations to the original base-panel holes.
    x0, x1 = 0.40, 0.64
    z0, z1 = 0.21, 0.36
    y = 0.197
    thick = 0.009
    r = 0.0085
    outside = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    holes = []
    for z, xs in (
        (0.316, (0.4478, 0.4947, 0.5416, 0.5884)),
        (0.286, (0.4634, 0.5103, 0.5572)),
        (0.255, (0.4478, 0.4947, 0.5416, 0.5884)),
    ):
        for x in xs:
            holes.append(
                [
                    (
                        x + 0.007 + r * math.cos(-i * math.tau / 8),
                        z + 0.448 / 78.383666 + r * math.sin(-i * math.tau / 8),
                    )
                    for i in range(8)
                ]
            )
    poly, tris = triangulate(outside, holes)
    for ids in tris:
        finish_face(
            mesh,
            [(poly[i][0], y, poly[i][1]) for i in ids[::-1]],
            face + "_base",
            fields,
        )
        mesh.face([(poly[i][0], y - thick, poly[i][1]) for i in ids], metal)
    for ring, key in [(outside, metal)] + [(h, dark) for h in holes]:
        for p, q in zip(ring, ring[1:] + ring[:1]):
            points = [
                (p[0], y, p[1]),
                (q[0], y, q[1]),
                (q[0], y - thick, q[1]),
                (p[0], y - thick, p[1]),
            ]
            if ring is outside:
                finish_face(mesh, points, face + "_base", fields)
            else:
                mesh.face(points, key)


def partition_source(mesh, name, face):
    # Source ownership changes slope across the cap, leaning face and vertical base.
    lines = (
        (
            (-1.1778656126482214, 232.16600790513831),
            (-0.1434519678794488, 170.55882158553914),
            (0.0, 142.0),
        )
        if face == "S"
        else (
            (1.3558441558441559, 18.236363636363635),
            (0.11749439435141454, 88.4899766232527),
            (0.0, 112.0),
        )
    )
    breaks = [
        (lines[i + 1][1] - lines[i][1]) / (lines[i][0] - lines[i + 1][0])
        for i in range(2)
    ]
    bounds = [-10000, *breaks, 10000]
    low = name in ("shisan_bar_80", "shisan_bar_82")
    direction = 1 if low else -1
    gx, gy = (
        (0, 0) if name.endswith(("80", "83")) else ((1, 0) if face == "S" else (0, 1))
    )
    result = Mesh()

    def pixel(p):
        return (128 + 64 * (p[0] - p[1]), 224 + 32 * (p[0] + p[1]) - 78.383666 * p[2])

    def clip(vertices, distance):
        if not vertices:
            return []
        out = []
        previous = vertices[-1]
        before = distance(previous[0])
        for current in vertices:
            now = distance(current[0])
            if (before <= 0) != (now <= 0):
                t = before / (before - now)
                out.append(
                    (
                        tuple(
                            previous[0][j] + t * (current[0][j] - previous[0][j])
                            for j in range(3)
                        ),
                        tuple(
                            previous[1][j] + t * (current[1][j] - previous[1][j])
                            for j in range(len(current[1]))
                        ),
                    )
                )
            if now <= 0:
                out.append(current)
            previous, before = current, now
        return out

    for fi, (points, material, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(fi)
        original = [
            (p, tuple(t) + (tuple(normals[i]) if normals else ()))
            for i, (p, t) in enumerate(zip(points, uv))
        ]
        for band, (m, c) in enumerate(lines):
            out = clip(original, lambda p: bounds[band] - pixel(p)[1])
            out = clip(out, lambda p: pixel(p)[1] - bounds[band + 1])
            out = clip(out, lambda p: direction * (pixel(p)[0] - m * pixel(p)[1] - c))
            out = clean_polygon(out)
            for i in range(1, len(out) - 1):
                ids = (0, i, i + 1)
                ps = [(out[j][0][0] - gx, out[j][0][1] - gy, out[j][0][2]) for j in ids]
                tex = [out[j][1][:2] for j in ids]
                ns = None
                if normals:
                    ns = []
                    for j in ids:
                        n = out[j][1][2:]
                        length = math.sqrt(sum(t * t for t in n))
                        ns.append(tuple(t / length for t in n))
                result.face(ps, material, tex, ns)
    return result


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Jukebox requires its complete original source facings")
    face = props["Facing"]
    fields = assets(images, source_art, face)
    m = Mesh()
    body(m, fields, face)
    front_panel(m, fields, face)
    hardware(m, images, fields, face)
    if face == "E":
        m = m.transformed(270, dx=-0.025, dy=0.975)
    return (
        partition_source(m, name, face),
        "Worn magenta leaning electronic jukebox cabinet with curved/beveled front rim, original album display and controls, known opposite warning/sticker sides, top lifting handle, source-registered staggered perforated base vent and grounded plinth; exclusive original source section",
    )
