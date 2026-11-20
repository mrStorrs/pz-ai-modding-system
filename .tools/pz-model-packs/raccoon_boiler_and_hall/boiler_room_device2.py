"""Source-fitted one-piece boiler-room pipe manifold and control-bank assembly."""

import math

from PIL import Image
from model_geometry import Mesh


NAMES = {f"shisan_rpd5_{i}" for i in range(3, 7)}
PREFIX = "boiler_room_device2_"
SCREEN_X0 = 220.0
SCREEN_Z = 78.383666


def _rgba(rgb):
    return tuple(max(0, min(255, round(c))) for c in rgb) + (255,)


def _put(images, key, image):
    name = PREFIX + key
    if name not in images:
        images[name] = image.convert("RGBA")
    return name


def _sample(image, bounds, predicate, fallback, size=32):
    roi = image.crop(bounds).convert("RGBA")
    source = roi.load()
    seeds = []
    for y in range(roi.height):
        for x in range(roi.width):
            r, g, b, a = source[x, y]
            if a >= 220 and predicate((r, g, b)):
                seeds.append((x, y))
    if not seeds:
        return Image.new("RGBA", (size, size), _rgba(fallback))
    # Fill transparent or non-surface crop pixels from the nearest sampled point on this finish.
    filled = Image.new("RGBA", roi.size)
    target = filled.load()
    for y in range(roi.height):
        for x in range(roi.width):
            r, g, b, a = source[x, y]
            if a >= 220 and predicate((r, g, b)):
                target[x, y] = (r, g, b, 255)
            else:
                sx, sy = min(seeds, key=lambda p: (p[0] - x) ** 2 + (p[1] - y) ** 2)
                rr, gg, bb, _ = source[sx, sy]
                target[x, y] = (rr, gg, bb, 255)
    return filled.resize((size, size), Image.Resampling.BICUBIC)


def _flat_sample(image, bounds, predicate, fallback, size=8):
    patch = _sample(image, bounds, predicate, fallback, size)
    pixels = list(patch.getdata())
    color = tuple(sorted(px[i] for px in pixels)[len(pixels) // 2] for i in range(3))
    return Image.new("RGBA", (size, size), color + (255,))


def _materials(images, art):
    keys = (
        "cabinet", "cabinet_dark", "cabinet_edge", "screen", "control", "label_a", "label_b",
        "pipe", "pipe_joint", "pipe_inner", "red", "red_dark", "handle", "paper", "paper_edge", "shadow",
    )
    if all(PREFIX + key in images for key in keys):
        return {key: PREFIX + key for key in keys}
    source = Image.new("RGBA", (430, 380))
    for name in sorted(NAMES, key=lambda n: int(n.rsplit("_", 1)[1]), reverse=True):
        values, image = art[name]
        gy = 6 - int(name.rsplit("_", 1)[1])
        source.alpha_composite(image.convert("RGBA"), (values[4] + 220 - 64 * gy, values[5] + 32 * gy))
    cabinet = _sample(
        source,
        (205, 256, 222, 269),
        lambda c: c[1] > 43 and c[1] > c[0] * 1.08 and c[1] > c[2] * 0.85 and max(c) < 154,
        (75, 78, 52),
    )
    pipe = _sample(
        source,
        (150, 114, 166, 125),
        lambda c: c[0] > 62 and c[0] > c[1] * 0.82 and abs(c[0] - c[2]) < 50 and max(c) < 205,
        (121, 102, 79),
        32,
    )
    pipe = pipe.point(lambda value: min(255, round(value * 1.22)))
    pipe_joint = _sample(
        source,
        (144, 113, 163, 128),
        lambda c: c[0] > 80 and max(c) > 135 and min(c) > 45 and max(c) < 220,
        (139, 119, 94),
        24,
    )
    pipe_inner = _flat_sample(
        source,
        (290, 39, 302, 50),
        lambda c: max(c) < 105 and min(c) > 8,
        (49, 43, 34),
    )
    red = _sample(
        source,
        (181, 261, 190, 289),
        lambda c: c[0] > c[1] * 1.6 and c[0] > c[2] * 1.5 and c[0] > 85,
        (177, 23, 20),
        24,
    )
    paper = _sample(
        source,
        (149, 285, 178, 299),
        lambda c: min(c) > 174 and max(c) - min(c) < 60,
        (199, 197, 182),
    )
    values = {
        "cabinet": cabinet,
        "cabinet_dark": _flat_sample(source, (213, 227, 244, 253), lambda c: max(c) < 80, (40, 43, 31)),
        "cabinet_edge": _flat_sample(source, (205, 245, 224, 267), lambda c: 45 < c[1] < 130 and c[1] > c[0] and c[2] < c[1], (68, 70, 48)),
        "screen": _flat_sample(source, (218, 183, 235, 205), lambda c: max(c) < 90, (25, 25, 20)),
        "control": _flat_sample(source, (210, 192, 231, 214), lambda c: max(c) < 74, (22, 24, 19)),
        "label_a": source.crop((247, 254, 265, 266)),
        "label_b": source.crop((211, 271, 229, 284)),
        "pipe": pipe,
        "pipe_joint": pipe_joint,
        "pipe_inner": pipe_inner,
        "red": red,
        "red_dark": _flat_sample(source, (182, 274, 191, 290), lambda c: c[0] > c[1] * 1.5 and c[0] < 150, (102, 18, 16)),
        "handle": _flat_sample(source, (178, 254, 191, 267), lambda c: min(c) > 155 and max(c) - min(c) < 85, (204, 207, 195)),
        "paper": paper,
        "paper_edge": _flat_sample(source, (149, 285, 178, 299), lambda c: 125 < min(c) < 194 and max(c) - min(c) < 70, (160, 157, 143)),
        "shadow": _flat_sample(source, (183, 276, 192, 286), lambda c: max(c) < 75, (32, 34, 33)),
    }
    return {key: _put(images, key, image) for key, image in values.items()}


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _unit(a):
    length = math.sqrt(sum(v * v for v in a))
    if length < 1e-10:
        raise ValueError("zero-length model direction")
    return tuple(v / length for v in a)


def _add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def _mul(a, value):
    return tuple(x * value for x in a)


def _frames(path):
    out = []
    old_u = None
    for i, point in enumerate(path):
        tangent = _unit(tuple(path[min(i + 1, len(path) - 1)][k] - path[max(0, i - 1)][k] for k in range(3)))
        ref = (0, 0, 1) if abs(tangent[2]) < 0.91 else (0, 1, 0)
        u = _unit(_cross(tangent, ref))
        if old_u is not None and sum(u[k] * old_u[k] for k in range(3)) < 0:
            u = _mul(u, -1)
        v = _unit(_cross(tangent, u))
        old_u = u
        out.append((point, tangent, u, v))
    return out


def _tube(mesh, points, outer, inner, outside, inside, sides=6,
          open_start=True, open_end=True):
    frames = _frames(points)
    outer_rows, inner_rows = [], []
    for center, _, u, v in frames:
        offsets = [
            _add(_mul(u, math.cos(i * math.tau / sides)), _mul(v, math.sin(i * math.tau / sides)))
            for i in range(sides)
        ]
        outer_rows.append([_add(center, _mul(offset, outer)) for offset in offsets])
        inner_rows.append([_add(center, _mul(offset, inner)) for offset in offsets])

    for lower, upper in zip(outer_rows, outer_rows[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], lower[j], upper[j], upper[i]], outside)

    inner_start = 0 if open_start else 1
    inner_end = len(inner_rows) if open_end else len(inner_rows) - 1
    bore = inner_rows[inner_start:inner_end] if open_start or open_end else []
    for lower, upper in zip(bore, bore[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([lower[i], upper[i], upper[j], lower[j]], inside)

    for index, edge_open, reverse in ((0, open_start, True), (-1, open_end, False)):
        if edge_open:
            rim, hole = outer_rows[index], inner_rows[index]
            for i in range(sides):
                j = (i + 1) % sides
                face = [rim[i], rim[j], hole[j], hole[i]]
                mesh.face(face[::-1] if reverse else face, outside)
        else:
            ring = outer_rows[index]
            mesh.face(ring[::-1] if reverse else ring, outside)
            if len(bore) >= 2:
                interior = bore[index]
                mesh.face(interior if reverse else interior[::-1], inside)


def _collars(mesh, points, radius, material, spacing=0.30):
    distance = 0.0
    target = spacing * 0.65
    for start, end in zip(points, points[1:]):
        length = math.dist(start, end)
        if length <= 1e-6:
            continue
        axis = tuple((b - a) / length for a, b in zip(start, end))
        while target < distance + length:
            offset = target - distance
            center = _add(start, _mul(axis, offset))
            left = _add(center, _mul(axis, -0.017))
            right = _add(center, _mul(axis, 0.017))
            mesh.segment(left, right, radius * 1.075, material, 6)
            target += spacing
        distance += length


def _projected(point):
    sx, sy, x = point
    u = sx - SCREEN_X0
    xx_minus_y = (u - 64) / 64
    y = x - xx_minus_y
    z = (224 + 32 * (x + y) - sy) / SCREEN_Z
    return (x, y, z)


def _source_path(points):
    return [_projected(p) for p in points]


def _box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for pts in ((a, d, c, b), (e, f, g, h), (a, b, f, e), (d, h, g, c), (a, e, h, d), (b, c, g, f)):
        mesh.face(pts, material, [(0, 0), (1, 0), (1, 1), (0, 1)])


def _cylinder_x(mesh, x0, x1, y, z, radius, material, sides=8):
    left = [(x0, y + radius * math.cos(i * math.tau / sides), z + radius * math.sin(i * math.tau / sides)) for i in range(sides)]
    right = [(x1, y + radius * math.cos(i * math.tau / sides), z + radius * math.sin(i * math.tau / sides)) for i in range(sides)]
    mesh.face(left[::-1], material)
    mesh.face(right, material)
    for i in range(sides):
        j = (i + 1) % sides
        mesh.face([left[i], left[j], right[j], right[i]], material)


def _cabinet(mesh, mat, y0, y1):
    xback, xfront = 0.203125, 0.359375
    ztop = 1.19
    _box(mesh, (xback, xfront, y0, y1, 0, ztop), mat["cabinet"])
    # A near-black plinth and a source-toned lower label rail stay attached to the shell.
    label_y = (y0 + y1) / 2
    label_key = "label_a" if y0 < 0.9 else "label_b"
    _box(mesh, (xfront - 0.005, xfront + 0.005, label_y - 0.09, label_y + 0.09, 0.075, 0.205), mat[label_key])
    vent_y = label_y - 0.155
    _box(mesh, (xfront - 0.004, xfront + 0.009, vent_y - 0.038, vent_y + 0.038, 0.08, 0.19), mat["cabinet_dark"])
    for a, b in ((y0 + 0.022, label_y - 0.009), (label_y + 0.009, y1 - 0.022)):
        _box(mesh, (xfront - 0.014, xfront + 0.006, a, b, 0.29, 0.68), mat["cabinet_dark"])
        for row in range(5):
            z = 0.33 + row * 0.066
            _box(mesh, (xfront + 0.003, xfront + 0.018, a + 0.011, b - 0.011, z, z + 0.024), mat["cabinet_edge"])
        for edge in (a, b):
            _box(mesh, (xfront - 0.004, xfront + 0.013, edge - 0.006, edge + 0.006, 0.31, 0.66), mat["cabinet_edge"])

    for offset in (-0.17, 0, 0.17):
        yi = label_y + offset
        _cylinder_x(mesh, xfront - 0.005, xfront + 0.010, yi, 0.91, 0.053, mat["cabinet_edge"], 6)
        _cylinder_x(mesh, xfront + 0.007, xfront + 0.014, yi, 0.91, 0.039, mat["screen"], 6)
    for yi in (y0 + 0.115, y1 - 0.115):
        _cylinder_x(mesh, xfront - 0.005, xfront + 0.014, yi, 0.78, 0.040, mat["control"], 6)
    _box(mesh, (xfront - 0.004, xfront + 0.011, y0 + 0.015, y1 - 0.015, 0.70, 0.724), mat["cabinet_edge"])


def _sheets(mesh, mat):
    # Loose overlapping sheets from the pale shapes at the two cabinet feet.
    shapes = [
        [(124, 285), (132, 276), (145, 281), (142, 292), (132, 295)],
        [(143, 275), (153, 270), (164, 276), (159, 286), (146, 284)],
        [(146, 293), (155, 282), (176, 283), (182, 290), (171, 299), (153, 300)],
        [(160, 287), (168, 279), (180, 282), (177, 291), (168, 294)],
        [(181, 275), (189, 271), (196, 276), (190, 284), (183, 282)],
    ]
    for shape in shapes:
        ground = [((sx - 220) / 128, (sy - 290) / 96) for sx, sy in shape]
        pts = [(0.52 + x + y, 2.18 - x + y, 0.007) for x, y in ground]
        if sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
            pts.reverse()
        mesh.face(pts, mat["paper"], [(i / (len(pts) - 1), 0.5) for i in range(len(pts))])
        low = [(x, y, 0) for x, y, _ in pts]
        mesh.face(low[::-1], mat["paper_edge"])
        for i in range(len(pts)):
            j = (i + 1) % len(pts)
            mesh.face([pts[j], pts[i], low[i], low[j]], mat["paper_edge"])


def _extinguisher(mesh, mat):
    x, y = 0.33, 1.875
    sides = 10
    profile = [(0.0, 0.057), (0.035, 0.065), (0.39, 0.065), (0.44, 0.058), (0.465, 0.037), (0.485, 0.018)]
    rows = [[(x + r * math.cos(i * math.tau / sides), y + r * math.sin(i * math.tau / sides), z) for i in range(sides)] for z, r in profile]
    mesh.face(rows[0][::-1], mat["red_dark"])
    for j, (a, b) in enumerate(zip(rows, rows[1:])):
        key = mat["red_dark"] if j == 0 else mat["red"]
        for i in range(sides):
            k = (i + 1) % sides
            mesh.face([a[i], a[k], b[k], b[i]], key, [(i / sides, 0), ((i + 1) / sides, 0), ((i + 1) / sides, 1), (i / sides, 1)])
    mesh.face(rows[-1], mat["red"])
    _box(mesh, (x - 0.025, x + 0.065, y - 0.025, y + 0.025, 0.473, 0.493), mat["cabinet_edge"])
    _box(mesh, (x + 0.018, x + 0.079, y - 0.018, y + 0.025, 0.488, 0.515), mat["handle"])
    _box(mesh, (x - 0.045, x + 0.024, y - 0.012, y + 0.012, 0.503, 0.516), mat["handle"])
    _tube(mesh, [(x + 0.029, y - 0.018, 0.486), (x + 0.072, y - 0.06, 0.42), (x + 0.092, y - 0.06, 0.36)],
          0.008, 0.003, mat["shadow"], mat["cabinet_dark"], 5, open_start=False)


def _assembly(mat):
    mesh = Mesh()
    _cabinet(mesh, mat, 0.53125, 1.0703125)
    _cabinet(mesh, mat, 1.0859375, 1.625)

    long_a = _source_path([(77, 167, 0.20), (111, 150, 0.20), (122, 145, 0.20), (145, 133, 0.20), (180, 116, 0.20), (217, 98, 0.20), (251, 80, 0.20), (277, 67, 0.20), (289, 56, 0.20), (294, 44, 0.20)])
    long_b = _source_path([(118, 153, 0.465), (135, 136, 0.465), (145, 124, 0.465), (180, 107, 0.465), (217, 88, 0.465), (254, 68, 0.465), (289, 47, 0.465), (303, 31, 0.465), (310, 19, 0.465)])
    _tube(mesh, long_a, 0.055, 0.037, mat["pipe"], mat["pipe_inner"], 6)
    _collars(mesh, long_a, 0.055, mat["pipe_joint"], 0.30)
    _tube(mesh, long_b, 0.051, 0.035, mat["pipe"], mat["pipe_inner"], 6, open_start=False)
    _collars(mesh, long_b, 0.051, mat["pipe_joint"], 0.30)

    # Floor trunk and its low return loop, fitted against the lower-left silhouette.
    trunk = _source_path([(135, 309, 0.164), (136, 291, 0.164), (135, 273, 0.164), (136, 254, 0.164), (139, 241, 0.164), (147, 230, 0.164), (160, 222, 0.164), (172, 218, 0.164)])
    trunk[0] = (trunk[0][0], trunk[0][1], 0.071)
    trunk[-1] = _projected((171, 218, 0.17))
    _tube(mesh, trunk, 0.071, 0.047, mat["pipe"], mat["pipe_inner"], 6)
    _collars(mesh, trunk, 0.071, mat["pipe_joint"], 0.36)
    loop_a = _source_path([(171, 218, 0.17), (185, 211, 0.17), (194, 201, 0.17), (197, 190, 0.17), (191, 180, 0.17), (181, 176, 0.17), (171, 181, 0.17), (166, 190, 0.17)])
    _tube(mesh, loop_a, 0.049, 0.031, mat["pipe"], mat["pipe_inner"], 6)
    _collars(mesh, loop_a, 0.049, mat["pipe_joint"], 0.30)

    branch_a = _source_path([(122, 145, 0.20), (118, 165, 0.20), (124, 184, 0.19), (137, 201, 0.18), (154, 212, 0.17), (171, 218, 0.17)])
    _tube(mesh, branch_a, 0.044, 0.029, mat["pipe"], mat["pipe_inner"], 6, open_start=False, open_end=False)
    _collars(mesh, branch_a, 0.044, mat["pipe_joint"], 0.31)
    branch_b = _source_path([(118, 153, 0.465), (119, 169, 0.40), (127, 188, 0.30), (141, 204, 0.22), (160, 212, 0.17), (185, 211, 0.17)])
    _tube(mesh, branch_b, 0.042, 0.028, mat["pipe"], mat["pipe_inner"], 6, open_start=False, open_end=False)
    _collars(mesh, branch_b, 0.042, mat["pipe_joint"], 0.31)

    # Upper branch circuit includes the source-visible right-facing open tap and return bend.
    upper_tap = _source_path([(257, 162, 0.245), (253, 149, 0.22), (252, 136, 0.22), (260, 126, 0.22), (270, 128, 0.22), (276, 132, 0.22)])
    _tube(mesh, upper_tap, 0.031, 0.019, mat["pipe"], mat["pipe_inner"], 6, open_start=False)
    _collars(mesh, upper_tap, 0.031, mat["pipe_joint"], 0.42)
    upper_return = _source_path([(241, 169, 0.245), (236, 153, 0.22), (229, 139, 0.22), (220, 128, 0.22), (209, 127, 0.22), (198, 133, 0.22), (191, 140, 0.22), (186, 134, 0.22)])
    _tube(mesh, upper_return, 0.029, 0.017, mat["pipe"], mat["pipe_inner"], 6, open_start=False)
    _collars(mesh, upper_return, 0.029, mat["pipe_joint"], 0.42)

    # Four risers enter the cabinet crowns and connect to a small manifold with open side taps.
    for y in (0.67, 0.92, 1.22, 1.48):
        points = [(0.245, y, 1.16), (0.18, y, 1.25), (0.12, y, 1.42), (0.12, y, 1.59)]
        _tube(mesh, points, 0.043, 0.028, mat["pipe"], mat["pipe_inner"], 6)
        _collars(mesh, points, 0.043, mat["pipe_joint"], 0.32)
    manifold = [(0.12, 0.62, 1.59), (0.12, 0.87, 1.59), (0.12, 1.17, 1.59), (0.12, 1.52, 1.59), (0.12, 1.68, 1.56)]
    _tube(mesh, manifold, 0.043, 0.028, mat["pipe"], mat["pipe_inner"], 6)
    for y in (0.78, 1.35, 1.61):
        stub = [(0.12, y, 1.59), (0.02, y, 1.59), (-0.09, y, 1.59)]
        _tube(mesh, stub, 0.035, 0.023, mat["pipe"], mat["pipe_inner"], 6)
    x, y, _ = trunk[0]
    _box(mesh, (x - .055, x + .055, y - .052, y + .052, 0, .072), mat["pipe_joint"])
    _extinguisher(mesh, mat)
    _sheets(mesh, mat)
    return mesh


def _clip_y(face, limit, keep_less):
    if not face:
        return []
    out = []
    previous = face[-1]
    prev_p, prev_uv, prev_normal = previous
    prev_d = (prev_p[1] - limit) * (1 if keep_less else -1)
    for current in face:
        p, uv, normal = current
        d = (p[1] - limit) * (1 if keep_less else -1)
        if (prev_d <= 0) != (d <= 0):
            t = prev_d / (prev_d - d)
            point = tuple(prev_p[k] + t * (p[k] - prev_p[k]) for k in range(3))
            tex = tuple(prev_uv[k] + t * (uv[k] - prev_uv[k]) for k in range(2))
            interpolated = None
            if prev_normal is not None and normal is not None:
                interpolated = _unit(tuple(prev_normal[k] + t * (normal[k] - prev_normal[k]) for k in range(3)))
            out.append((point, tex, interpolated))
        if d <= 0:
            out.append(current)
        prev_p, prev_uv, prev_normal, prev_d = p, uv, normal, d
    cleaned = []
    for p, uv, normal in out:
        if not cleaned or math.dist(p, cleaned[-1][0]) > 1e-8:
            cleaned.append((p, uv, normal))
    if len(cleaned) > 1 and math.dist(cleaned[0][0], cleaned[-1][0]) <= 1e-8:
        cleaned.pop()
    return cleaned


def _section(mesh, gy):
    lo, hi = gy - 0.5, gy + 0.5
    out = Mesh()
    for index, (points, material, uv) in enumerate(mesh.faces):
        normals = mesh.face_normals.get(index)
        for i in range(1, len(points) - 1):
            if max(0, i, i + 1) >= min(len(points), len(uv), len(normals) if normals is not None else len(points)):
                raise ValueError(f"unaligned face {index}: {len(points)} points, {len(uv)} UVs, {len(normals) if normals is not None else 'no'} normals")
            face = [(points[j], uv[j], None if normals is None else normals[j]) for j in (0, i, i + 1)]
            if all(abs(p[1] - lo) < 1e-8 for p, _, _ in face) and gy > 0:
                continue
            face = _clip_y(face, lo, False)
            face = _clip_y(face, hi, True)
            if len(face) >= 3:
                for corner in range(1, len(face) - 1):
                    triangle = [face[0], face[corner], face[corner + 1]]
                    triangle_points = [(round(p[0], 6), round(p[1] - gy, 6), round(p[2], 6)) for p, _, _ in triangle]
                    triangle_normals = None if normals is None else [n for _, _, n in triangle]
                    if triangle_normals is not None:
                        a = tuple(triangle_points[1][i] - triangle_points[0][i] for i in range(3))
                        b = tuple(triangle_points[2][i] - triangle_points[0][i] for i in range(3))
                        geometric = _unit(_cross(a, b))
                        triangle_normals = [
                            geometric if sum(n[i] * geometric[i] for i in range(3)) <= 1e-6 else n
                            for n in triangle_normals
                        ]
                    out.face(triangle_points, material, [u for _, u, _ in triangle], triangle_normals)
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None or any(n not in source_art for n in NAMES):
        raise ValueError("Device2 model requires all four original source sprites")
    mat = _materials(images, source_art)
    whole = _assembly(mat)
    gy = int(props["SpriteGridPos"].split(",")[1])
    mesh = _section(whole, gy)
    if mesh.triangles() > 5000:
        raise ValueError(f"{name} exceeds 5000 triangles: {mesh.triangles()}")
    return mesh, "Single E-facing four-cell boiler-room assembly: two finite green control cabinets, recessed vent bays and separate circular controls, two elevated hollow open-ended pipe runs with collars, lower loop and floor-grounded return riser, four cabinet connections, red extinguisher with handle and hose and loose paper sheets. Per-sprite section is clipped from one shared source-fitted assembly with one owner per original Y cell. Hidden cabinet backs and manifold interior beyond the visible openings are inferred."
