"""Source-fitted garage door opener cabinet and overhead conduit pair."""

import math
from PIL import Image
from PIL import ImageDraw
from model_geometry import Mesh
from begonia_furniture import orient


KEY = "garage_opener_"
CAMERA = (0.612372, 0.612372, 0.5)


def source_canvas(values, image, key, images):
    if key not in images:
        w, h = values[6:8]
        canvas = Image.new("RGBA", (w, h), (157, 126, 31, 255))
        art = image.convert("RGBA")
        canvas.alpha_composite(art, (values[4], values[5]))
        # The original alpha is edge coverage. Keep the physical metal opaque.
        base = Image.new("RGBA", canvas.size, (155, 121, 25, 255))
        images[key] = Image.alpha_composite(base, canvas).convert("RGBA")
    return key


def uv_from_view(point):
    x, y, z = point
    sx = 64 + 64 * (x - y)
    sy = 224 + 32 * (x + y) - 78.383666 * z
    return (max(0, min(1, (sx - 0.5) / 127)), max(0, min(1, (sy - 0.5) / 255)))


def face_finish(key, source, polygon, sample, images):
    if key not in images:
        fill = Image.new("RGBA", source.size, sample + (255,))
        mask = Image.new("L", source.size, 0)
        ImageDraw.Draw(mask).polygon(polygon, fill=255)
        images[key] = Image.composite(source, fill, mask)
    return key


def add_face(mesh, points, material, reverse=False):
    points = list(points)
    if reverse:
        points.reverse()
    mesh.face(points, material, [uv_from_view(p) for p in points])


def rounded_ring(cx, cy, rx, ry, z, cut=0.18, count=12):
    # Superellipse points retain the rounded, stamped-cabinet corners.
    points = []
    for i in range(count):
        a = math.tau * i / count
        c, s = math.cos(a), math.sin(a)
        points.append(
            (
                cx + rx * math.copysign(abs(c) ** cut, c),
                cy + ry * math.copysign(abs(s) ** cut, s),
                z,
            )
        )
    return points


def cabinet(mesh, art, front, side, facing):
    cx, cy = (0.18, -0.27) if facing == "E" else (0.15, -0.27)
    rx = 0.38 if facing == "E" else 0.42
    layers = [
        rounded_ring(cx, cy, rx - 0.024, 0.204, 0.115, 0.45),
        rounded_ring(cx, cy, rx, 0.23, 0.145, 0.30),
        rounded_ring(cx, cy, rx, 0.23, 1.63, 0.30),
        rounded_ring(cx, cy, rx - 0.024, 0.204, 1.685, 0.45),
    ]
    # The camera-facing shell facets use the exact original 128x256 canvas.
    for lower, upper in zip(layers, layers[1:]):
        for i in range(len(lower)):
            j = (i + 1) % len(lower)
            points = [lower[i], lower[j], upper[j], upper[i]]
            a = (points[1][0] - points[0][0], points[1][1] - points[0][1], 0)
            b = (0, 0, points[3][2] - points[0][2])
            normal = (a[1] * b[2], -a[0] * b[2], 0)
            visible_x = normal[0] < -1e-7 if facing == "E" else normal[0] > 1e-7
            mat = front if normal[1] > 1e-7 else side if visible_x else KEY + "paint"
            add_face(mesh, points, mat)
    add_face(mesh, layers[0], KEY + "paint", reverse=True)
    add_face(mesh, layers[-1], art)


def tube(mesh, path, radius, material, sides=10):
    rings = []
    previous_u = None
    for i, p in enumerate(path):
        before = path[max(0, i - 1)]
        after = path[min(len(path) - 1, i + 1)]
        axis = [after[j] - before[j] for j in range(3)]
        length = math.sqrt(sum(v * v for v in axis))
        axis = [v / length for v in axis]
        if previous_u is None:
            ref = (1, 0, 0) if abs(axis[0]) < 0.85 else (0, 1, 0)
            u = [
                axis[1] * ref[2] - axis[2] * ref[1],
                axis[2] * ref[0] - axis[0] * ref[2],
                axis[0] * ref[1] - axis[1] * ref[0],
            ]
        else:
            projection = sum(previous_u[j] * axis[j] for j in range(3))
            u = [previous_u[j] - projection * axis[j] for j in range(3)]
        ul = math.sqrt(sum(v * v for v in u))
        u = [v / ul for v in u]
        v = [
            axis[1] * u[2] - axis[2] * u[1],
            axis[2] * u[0] - axis[0] * u[2],
            axis[0] * u[1] - axis[1] * u[0],
        ]
        previous_u = u
        rings.append(
            [
                tuple(
                    p[k]
                    + radius
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    add_face(mesh, rings[0][::-1], material)
    add_face(mesh, rings[-1], material)
    for a, b in zip(rings, rings[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            add_face(mesh, [a[j], a[k], b[k], b[j]], material)


def pipe_path(index, facing):
    x = (0.21, 0.28, 0.40)[index]
    if facing == "S":
        if index < 2:
            end_x = (-0.38, -0.15)[index]
            return [
                (x, -0.477, 1.60),
                (x, -0.477, 1.88),
                (x - 0.025, -0.477, 2.08),
                (x - 0.11, -0.477, 2.25),
                (end_x, -0.477, (2.45, 2.46)[index]),
            ]
        return [
            (x, -0.477, 1.60),
            (x, -0.477, 1.90),
            (0.35, -0.477, 2.10),
            (0.30, -0.477, 2.25),
            (0.27, -0.477, 2.36),
        ]
    if index == 0:
        return [
            (x, -0.477, 1.60),
            (x, -0.477, 1.88),
            (0.15, -0.477, 2.02),
            (-0.08, -0.477, 2.08),
            (-0.46, -0.477, 2.05),
        ]
    if index == 1:
        return [
            (x, -0.477, 1.60),
            (x, -0.477, 1.90),
            (x, -0.477, 2.18),
            (0.20, -0.477, 2.43),
            (0.35, -0.477, 2.72),
        ]
    return [
        (x, -0.477, 1.60),
        (x, -0.477, 2.0),
        (0.25, -0.477, 2.15),
        (0.05, -0.477, 2.27),
        (0, -0.477, 2.25),
    ]


def add_box(mesh, bounds, material):
    x0, x1, y0, y1, z0, z1 = bounds
    a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
    e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
    for pts in [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]:
        add_face(mesh, pts, material)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in ("shisan_rpd7_102", "shisan_rpd7_103"):
        return None
    art = source_canvas(values, image, KEY + name, images)
    source = images[art]
    facing = props.get("Facing", "S")
    if facing == "S":
        front_polygon = [(49, 205), (103, 232), (103, 109), (49, 82)]
        side_polygon = [(103, 232), (128, 239), (128, 85), (103, 100)]
        side_sample = (173, 137, 8)
    else:
        front_polygon = [(49, 207), (97, 196), (97, 73), (49, 84)]
        side_polygon = [(19, 205), (49, 220), (49, 97), (19, 82)]
        side_sample = (170, 135, 9)
    front = face_finish(
        KEY + name + "_front", source, front_polygon, (91, 97, 82), images
    )
    side = face_finish(KEY + name + "_side", source, side_polygon, side_sample, images)
    paint = KEY + "paint"
    if paint not in images:
        images[paint] = Image.new("RGBA", (8, 8), (166, 131, 13, 255))
    steel = KEY + "aged_conduit_" + name
    if steel not in images:
        patch = source.crop((106, 56, 114, 64) if facing == "S" else (43, 64, 51, 72))
        images[steel] = patch.resize((32, 32), Image.Resampling.NEAREST)
    m = Mesh()
    cabinet(m, art, front, side, facing)

    # A concealed backing sheet gives the wall-facing enclosure a finite contact face.
    cx, rx = (0.18, 0.38) if facing == "E" else (0.15, 0.42)
    add_box(m, (cx - rx + 0.07, cx + rx - 0.07, -0.5, -0.46, 0.18, 1.58), paint)

    # Feet are finite pressed-metal tabs which meet the floor at z=0.
    foot = "garage_opener_foot"
    if foot not in images:
        images[foot] = Image.new("RGBA", (8, 8), (84, 79, 67, 255))
    feet = (-0.10, 0.47) if facing == "E" else (-0.19, 0.50)
    for x in feet:
        for y in (-0.45, -0.085):
            add_box(m, (x - 0.026, x + 0.026, y - 0.024, y + 0.024, 0, 0.14), foot)
            add_box(m, (x - 0.036, x + 0.036, y - 0.032, y + 0.032, 0.006, 0.025), foot)

    # Paired steel conduits have continuous elbowed, capped shells and real roof joints.
    for index in range(3):
        path = pipe_path(index, facing)
        tube(m, path, 0.023, steel, 10)
        endx, endz = path[-1][0], path[-1][2]
        add_box(
            m,
            (endx - 0.042, endx + 0.042, -0.501, -0.454, endz - 0.018, endz + 0.018),
            steel,
        )

    # Preserve the unchanged world-facing origin and source rotation.
    m = orient(m, props)
    for i, (points, material, uv) in enumerate(m.faces):
        if material.startswith(KEY + "shisan_rpd7_"):
            m.faces[i] = (points, material, [uv_from_view(p) for p in points])
    return (
        m,
        "Rounded yellow garage door-opener cabinet, closed instrument door, three bent steel conduits, wall saddles and four floor feet; source-sampled front/side finishes.",
    )
