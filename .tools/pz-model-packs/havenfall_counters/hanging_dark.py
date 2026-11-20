"""Reference-fitted hanging counter and corner counter for HavenFall."""

import math
import statistics

from PIL import Image
from model_geometry import Mesh


NAMES = tuple(f"HavenFall-conuters-01_{i}" for i in (32, 33, 34))
K = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
LIGHT = (0.3, 0.4, 0.8660254)
Z0 = 1.8318
Z_BODY_TOP = 2.3600
Z_TOP = 2.4495

RECT = [(-0.5, -0.5), (0.4804, -0.5), (0.4804, 0.1046), (-0.5, 0.1046)]
CORNER = [
    (-0.5, -0.5),
    (0.4804, -0.5),
    (0.4804, 0.1046),
    (0.0948, 0.1046),
    (0.0948, 0.4846),
    (-0.5, 0.4846),
]
CORNER_CAP = ((0, 1, 3), (1, 2, 3), (0, 3, 5), (3, 4, 5))
RECT_CAP = ((0, 1, 2), (0, 2, 3))
ROTATE_E = (-0.0051, -0.0194)
TRIANGLE_BUDGET = 5000


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _normal(points):
    a = tuple(points[1][i] - points[0][i] for i in range(3))
    b = tuple(points[2][i] - points[0][i] for i in range(3))
    n = _cross(a, b)
    length = math.sqrt(_dot(n, n))
    if length <= 1e-12:
        raise ValueError("Degenerate counter face")
    return tuple(v / length for v in n)


def _project(point):
    x, y, z = point
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _tone_source(values, crop):
    pixels = []
    for r, g, b, a in crop.convert("RGBA").getdata():
        if a >= 240 and r < 66 and g < 54 and b < 45:
            pixels.append((r, g, b))
    if not pixels:
        pixels = [(39, 31, 24)]
    return tuple(int(statistics.median(p[i] for p in pixels)) for i in range(3))


def _source_fields(name, values, crop, images):
    prefix = "hf32_" + name.rsplit("_", 1)[1]
    base = _tone_source(values, crop)
    full = Image.new("RGBA", (values[6], values[7]), base + (255,))
    full.alpha_composite(crop.convert("RGBA"), (values[4], values[5]))
    made = {}
    for axis, normal in (
        ("x", (1.0, 0.0, 0.0)),
        ("y", (0.0, 1.0, 0.0)),
        ("z", (0.0, 0.0, 1.0)),
    ):
        shade = 0.65 + 0.35 * max(0.0, _dot(normal, LIGHT))
        key = f"{prefix}_source_{axis}"
        if key not in images:
            corrected = Image.new("RGBA", full.size)
            src, dst = full.load(), corrected.load()
            for y in range(full.height):
                for x in range(full.width):
                    r, g, b, _ = src[x, y]
                    dst[x, y] = (
                        min(255, round(r / shade)),
                        min(255, round(g / shade)),
                        min(255, round(b / shade)),
                        255,
                    )
            images[key] = corrected
        made[axis] = key

    wood = f"{prefix}_sampled_wood"
    if wood not in images:
        alpha = Image.new("L", full.size, 0)
        alpha.paste(crop.getchannel("A"), (values[4], values[5]))
        rgba = full.load()
        mask = alpha.load()
        best = None
        best_variance = float("inf")
        for y0 in range(36, 82):
            for x0 in range(0, 112):
                patch = [rgba[x0 + x, y0 + y][:3] for y in range(16) for x in range(16)]
                if any(
                    mask[x0 + x, y0 + y] < 240 or r >= 66 or g >= 54 or b >= 45
                    for y in range(16)
                    for x in range(16)
                    for r, g, b in (patch[y * 16 + x],)
                ):
                    continue
                means = [sum(p[c] for p in patch) / len(patch) for c in range(3)]
                variance = sum(
                    sum((p[c] - means[c]) ** 2 for p in patch) for c in range(3)
                )
                if variance < best_variance:
                    best, best_variance = (x0, y0), variance
        if best is None:
            raise ValueError(f"No source wood patch in {name}")
        tile = full.crop((best[0], best[1], best[0] + 16, best[1] + 16))
        pix = tile.load()
        for y in range(tile.height):
            for x in range(tile.width):
                r, g, b, _ = pix[x, y]
                pix[x, y] = (
                    min(255, round(r / 0.65)),
                    min(255, round(g / 0.65)),
                    min(255, round(b / 0.65)),
                    255,
                )
        images[wood] = tile
    return made, wood


def _world(point, transform):
    x, y, z = point
    if transform == "E":
        return y + ROTATE_E[0], -x + ROTATE_E[1], z
    return x, y, z


def _local_uv(points, axis):
    coord = {0: (1, 2), 1: (0, 2), 2: (0, 1)}[axis]
    a, b = coord
    lo_a, hi_a = min(p[a] for p in points), max(p[a] for p in points)
    lo_b, hi_b = min(p[b] for p in points), max(p[b] for p in points)
    return [
        (
            0.5 if hi_a - lo_a < 1e-8 else (p[a] - lo_a) / (hi_a - lo_a),
            0.5 if hi_b - lo_b < 1e-8 else (p[b] - lo_b) / (hi_b - lo_b),
        )
        for p in points
    ]


def _face(mesh, local_points, transform, fields, wood):
    points = [_world(p, transform) for p in local_points]
    _world_face(mesh, points, fields, wood)


def _world_face(mesh, points, fields, wood):
    for start in range(len(points)):
        rotated = points[start:] + points[:start]
        try:
            normal = _normal(rotated)
            points = rotated
            break
        except ValueError:
            continue
    else:
        return
    if _dot(normal, CAMERA) > 0.02 and max(normal) > 0.7:
        axis = "xyz"[max(range(3), key=lambda i: normal[i])]
        material = fields[axis]
        uv = []
        for point in points:
            u, v = _project(point)
            uv.append((max(0.0, min(1.0, u / 127.0)), max(0.0, min(1.0, v / 255.0))))
    else:
        material = wood
        axis = max(range(3), key=lambda i: abs(normal[i]))
        uv = _local_uv(points, axis)
    mesh.face(points, material, uv)


def _target_face(mesh, local_points, target, transform, fields, wood):
    points = [_world(p, transform) for p in local_points]
    if transform == "E":
        target = (target[1], -target[0], target[2])
    if _dot(_normal(points), target) < 0:
        points.reverse()
    _world_face(mesh, points, fields, wood)


def _box(mesh, bounds, transform, fields, wood):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, points, transform, fields, wood)


def _cap(mesh, polygon, triangles, z, top, transform, fields, wood):
    for tri in triangles:
        ids = tri if top else tri[::-1]
        _face(
            mesh,
            [(polygon[i][0], polygon[i][1], z) for i in ids],
            transform,
            fields,
            wood,
        )


def _step_shell(mesh, outer, body, triangles, transform, fields, wood):
    def prism(polygon, low, high):
        _cap(mesh, polygon, triangles, low, False, transform, fields, wood)
        _cap(mesh, polygon, triangles, high, True, transform, fields, wood)
        for i in range(len(polygon)):
            j = (i + 1) % len(polygon)
            _face(
                mesh,
                [
                    (polygon[i][0], polygon[i][1], low),
                    (polygon[j][0], polygon[j][1], low),
                    (polygon[j][0], polygon[j][1], high),
                    (polygon[i][0], polygon[i][1], high),
                ],
                transform,
                fields,
                wood,
            )

    # Separate closed carcass and thick cap shells overlap by one centimeter;
    # this preserves the top overhang without duplicate coplanar interface faces.
    prism(body, Z0, Z_BODY_TOP)
    prism(outer, Z_BODY_TOP - 0.01, Z_TOP)


def _front_box(bounds, axis, plane, s0, s1, z0, z1, depth):
    if axis == "y":
        return (s0, s1, plane - depth, plane, z0, z1)
    return (plane - depth, plane, s0, s1, z0, z1)


def _door(mesh, axis, plane, s0, s1, z0, z1, transform, fields, wood):
    depth = 0.022
    rail = 0.018
    if axis == "y":
        nvec, svec = (0.0, 1.0, 0.0), (1.0, 0.0, 0.0)
        point = lambda s, n, z: (s, n, z)
    else:
        nvec, svec = (1.0, 0.0, 0.0), (0.0, 1.0, 0.0)
        point = lambda s, n, z: (n, s, z)
    back = plane - depth
    recess = plane - 0.003
    outer = ((s0, z0), (s1, z0), (s1, z1), (s0, z1))
    inset = (
        (s0 + rail, z0 + rail),
        (s1 - rail, z0 + rail),
        (s1 - rail, z1 - rail),
        (s0 + rail, z1 - rail),
    )
    ob = [point(s, back, z) for s, z in outer]
    of = [point(s, plane, z) for s, z in outer]
    inf = [point(s, plane, z) for s, z in inset]
    ir = [point(s, recess, z) for s, z in inset]
    _target_face(mesh, ob, tuple(-v for v in nvec), transform, fields, wood)
    sides = (
        (0.0, 0.0, -1.0),
        tuple(v for v in svec),
        (0.0, 0.0, 1.0),
        tuple(-v for v in svec),
    )
    for i in range(4):
        j = (i + 1) % 4
        _target_face(
            mesh, (ob[i], ob[j], of[j], of[i]), sides[i], transform, fields, wood
        )
        _target_face(
            mesh, (of[i], of[j], inf[j], inf[i]), nvec, transform, fields, wood
        )
        _target_face(
            mesh,
            (inf[i], inf[j], ir[j], ir[i]),
            tuple(-v for v in sides[i]),
            transform,
            fields,
            wood,
        )
    _target_face(mesh, ir, nvec, transform, fields, wood)


def _handle(mesh, axis, plane, center, z, transform, fields, wood, hardware):
    # Two short standoffs and a rounded horizontal pull; the studs overlap the
    # door leaf, and the bar overlaps both studs as a finite supported assembly.
    s0, s1 = center - 0.032, center + 0.032
    embed, stand = plane - 0.006, plane + 0.0025
    bar_back, bar_front = plane + 0.001, plane + 0.0035
    if axis == "y":
        _box(
            mesh,
            (center - 0.022, center - 0.014, embed, stand, z - 0.006, z + 0.006),
            transform,
            fields,
            hardware,
        )
        _box(
            mesh,
            (center + 0.014, center + 0.022, embed, stand, z - 0.006, z + 0.006),
            transform,
            fields,
            hardware,
        )
        _box(
            mesh,
            (center - 0.032, center + 0.032, bar_back, bar_front, z - 0.004, z + 0.004),
            transform,
            fields,
            hardware,
        )
    else:
        _box(
            mesh,
            (embed, stand, center - 0.022, center - 0.014, z - 0.006, z + 0.006),
            transform,
            fields,
            hardware,
        )
        _box(
            mesh,
            (embed, stand, center + 0.014, center + 0.022, z - 0.006, z + 0.006),
            transform,
            fields,
            hardware,
        )
        _box(
            mesh,
            (bar_back, bar_front, center - 0.032, center + 0.032, z - 0.004, z + 0.004),
            transform,
            fields,
            hardware,
        )


def _make_32(mesh, transform, fields, wood, hardware):
    # The wide door face is the +Y edge in the source's S-facing world basis.
    panels = ((-0.445, -0.014), (0.006, 0.437))
    for a, b in panels:
        _door(mesh, "y", 0.1010, a, b, 1.895, 2.342, transform, fields, wood)
    _handle(mesh, "y", 0.1010, -0.100, 2.188, transform, fields, wood, hardware)
    _handle(mesh, "y", 0.1010, 0.100, 2.188, transform, fields, wood, hardware)
    _box(mesh, (-0.475, 0.455, 0.088, 0.104, 1.835, 1.885), transform, fields, wood)


def _make_34(mesh, fields, wood, hardware):
    fronts = (("y", 0.1010, 0.110, 0.466), ("x", 0.0910, 0.120, 0.466))
    for axis, plane, a, b in fronts:
        _door(mesh, axis, plane, a, b, 1.895, 2.342, "S", fields, wood)
        _handle(mesh, axis, plane, (a + b) * 0.5, 2.188, "S", fields, wood, hardware)
        if axis == "y":
            toe = (-0.5, 0.0948, 0.088, 0.104, 1.835, 1.885)
        else:
            toe = (0.077, 0.0945, -0.5, 0.4846, 1.835, 1.885)
        _box(mesh, toe, "S", fields, wood)


def _wood_key(images, name, fields, image):
    key = "hf32_" + name.rsplit("_", 1)[1] + "_sampled_wood"
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    fields, wood = _source_fields(name, values, image, images)
    index = int(name.rsplit("_", 1)[1])
    transform = "E" if index == 33 else "S"
    hardware = "hf32_hardware"
    if hardware not in images:
        images[hardware] = Image.new("RGBA", (8, 8), (89, 78, 60, 255))
    mesh = Mesh()
    if index == 32:
        body = [(-0.5, -0.5), (0.4804, -0.5), (0.4684, 0.0926), (-0.488, 0.0926)]
        _step_shell(mesh, RECT, body, RECT_CAP, transform, fields, wood)
        _make_32(mesh, transform, fields, wood, hardware)
        description = "Raised rectangular wooden cabinet counter with source-textured top, two inset framed doors, paired small pulls, a bottom apron, and a full rear wall-contact face."
    elif index == 33:
        body = [(-0.5, -0.5), (0.4804, -0.5), (0.4684, 0.0926), (-0.488, 0.0926)]
        _step_shell(mesh, RECT, body, RECT_CAP, transform, fields, wood)
        _make_32(mesh, transform, fields, wood, hardware)
        description = "The same raised rectangular cabinet, rotated into the E-facing tile geometry, with actual double door relief and rear wall contact."
    else:
        body = [
            (-0.5, -0.5),
            (0.4804, -0.5),
            (0.4684, 0.0926),
            (0.0828, 0.0926),
            (0.0828, 0.4726),
            (-0.5, 0.4726),
        ]
        _step_shell(mesh, CORNER, body, CORNER_CAP, "S", fields, wood)
        _make_34(mesh, fields, wood, hardware)
        description = "Raised L-shaped corner counter with a continuous notched worktop, two inward-facing framed doors, paired pulls, and two rear wall-contact faces."
    if mesh.triangles() > TRIANGLE_BUDGET:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    if props.get("CustomName") != "Counter" or props.get("container") != "counter":
        raise ValueError(
            "The source identity/properties do not match this counter family"
        )
    return mesh, description
