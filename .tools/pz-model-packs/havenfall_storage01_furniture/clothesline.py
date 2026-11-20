"""Source-shaped geometry for the four-cell ESHF clothesline."""

import math

from PIL import Image

PREFIX = "havenfall_clothesline_"
from model_geometry import Mesh

GRID = {
    "HavenFall-Storage-01_58": (0, 0),
    "HavenFall-Storage-01_59": (1, 0),
    "HavenFall-Storage-01_60": (2, 0),
    "HavenFall-Storage-01_61": (3, 0),
}


def box(mesh, center, size, mat):
    x, y, z = center
    sx, sy, sz = size
    mesh.box(
        x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, z - sz / 2, z + sz / 2, mat
    )


def tube(mesh, points, radius, mat, sides=8):
    """Closed, outward tube along a sampled centerline."""
    if len(points) < 2:
        return
    rows = []
    for i, p in enumerate(points):
        if i == 0:
            tangent = [points[1][j] - p[j] for j in range(3)]
        elif i == len(points) - 1:
            tangent = [p[j] - points[i - 1][j] for j in range(3)]
        else:
            tangent = [points[i + 1][j] - points[i - 1][j] for j in range(3)]
        length = math.sqrt(sum(q * q for q in tangent))
        tangent = [q / length for q in tangent]
        ref = (0.0, 1.0, 0.0) if abs(tangent[2]) > 0.9 else (0.0, 0.0, 1.0)
        u = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        ul = math.sqrt(sum(q * q for q in u))
        u = [q / ul for q in u]
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        rows.append(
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
    mesh.face(list(reversed(rows[0])), mat)
    mesh.face(rows[-1], mat)
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            # Explicit triangles keep curved quads from reversing under the
            # loader's fixed fan diagonal.
            mesh.face([r0[j], r0[k], r1[k]], mat)
            mesh.face([r0[j], r1[k], r1[j]], mat)


def sampled_path(corners, step=0.10):
    points = [tuple(corners[0])]
    boundaries = [0]
    for a, b in zip(corners, corners[1:]):
        distance = math.sqrt(sum((b[k] - a[k]) ** 2 for k in range(3)))
        count = max(2, math.ceil(distance / step))
        for i in range(1, count + 1):
            t = i / count
            points.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(3)))
        boundaries.append(len(points) - 1)
    return points, boundaries


def tube_frames(points, radius, sides):
    rows, frames = [], []
    for i, p in enumerate(points):
        if i == 0:
            tangent = [points[1][j] - p[j] for j in range(3)]
        elif i == len(points) - 1:
            tangent = [p[j] - points[i - 1][j] for j in range(3)]
        else:
            tangent = [points[i + 1][j] - points[i - 1][j] for j in range(3)]
        length = math.sqrt(sum(q * q for q in tangent))
        tangent = [q / length for q in tangent]
        ref = (0.0, 1.0, 0.0) if abs(tangent[2]) > 0.9 else (0.0, 0.0, 1.0)
        u = (
            tangent[1] * ref[2] - tangent[2] * ref[1],
            tangent[2] * ref[0] - tangent[0] * ref[2],
            tangent[0] * ref[1] - tangent[1] * ref[0],
        )
        ul = math.sqrt(sum(q * q for q in u))
        u = tuple(q / ul for q in u)
        v = (
            tangent[1] * u[2] - tangent[2] * u[1],
            tangent[2] * u[0] - tangent[0] * u[2],
            tangent[0] * u[1] - tangent[1] * u[0],
        )
        frames.append((u, v))
        rows.append(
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
    return rows, frames


def tube_faces(mesh, rows, mat, cap_start=False, cap_end=False, u_values=None):
    if cap_start:
        mesh.face(list(reversed(rows[0])), mat)
    if cap_end:
        mesh.face(rows[-1], mat)
    for i, (r0, r1) in enumerate(zip(rows, rows[1:])):
        for j in range(len(r0)):
            k = (j + 1) % len(r0)
            u0, u1 = (
                (i / max(1, len(rows) - 1), (i + 1) / max(1, len(rows) - 1))
                if u_values is None
                else (u_values[i], u_values[i + 1])
            )
            v0, v1 = j / len(r0), (j + 1) / len(r0)
            mesh.face([r0[j], r0[k], r1[k]], mat, [(u0, v0), (u0, v1), (u1, v1)])
            mesh.face([r0[j], r1[k], r1[j]], mat, [(u0, v0), (u1, v1), (u1, v0)])


def pixel_world(u, v, z):
    difference = (u - 64) / 64
    total = (v - 224 + 78.383666 * z) / 32
    return ((total + difference) / 2, (total - difference) / 2, z)


def sampled_rope(image, name, key):
    spans = {
        "HavenFall-Storage-01_58": ((68, 72), (88, 80)),
        "HavenFall-Storage-01_59": ((24, 48), (92, 88)),
        "HavenFall-Storage-01_60": ((28, 56), (97, 89)),
        "HavenFall-Storage-01_61": ((33, 57), (64, 80)),
    }
    a, b = spans[name]
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dx, dy)
    px, py = -dy / length, dx / length
    tex = Image.new("RGBA", (64, 16))
    exposure = {"HavenFall-Storage-01_59": 1.32, "HavenFall-Storage-01_60": 1.80}.get(
        name, 1.25
    )
    last_color = (120, 105, 80, 255)
    for x in range(64):
        t = x / 63
        cx, cy = a[0] + t * dx, a[1] + t * dy
        center_x, center_y = round(cx), round(cy)
        nearby = [
            (ox * ox + oy * oy, image.getpixel((center_x + ox, center_y + oy)))
            for oy in range(-6, 7)
            for ox in range(-6, 7)
            if 0 <= center_x + ox < 128
            and 0 <= center_y + oy < 256
            and image.getpixel((center_x + ox, center_y + oy))[3] > 180
        ]
        if nearby:
            last_color = min(nearby, key=lambda item: item[0])[1]
        for y in range(16):
            offset = (y - 7.5) * 0.55
            sx, sy = round(cx + px * offset), round(cy + py * offset)
            sx, sy = max(0, min(127, sx)), max(0, min(255, sy))
            color = image.getpixel((sx, sy))
            if color[3] == 0:
                color = last_color
            tex.putpixel(
                (x, y), tuple(min(255, round(c * exposure)) for c in color[:3]) + (255,)
            )
    return key, tex


def beam(mesh, a, b, width, depth, mat):
    """Finite rectangular timber aligned between two center points."""
    axis = [b[i] - a[i] for i in range(3)]
    length = math.sqrt(sum(q * q for q in axis))
    axis = [q / length for q in axis]
    ref = (1.0, 0.0, 0.0) if abs(axis[0]) < 0.8 else (0.0, 1.0, 0.0)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    ul = math.sqrt(sum(q * q for q in u))
    u = [q / ul for q in u]
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    corners = []
    for p in (a, b):
        corners.append(
            [
                tuple(
                    p[k] + su * width / 2 * u[k] + sv * depth / 2 * v[k]
                    for k in range(3)
                )
                for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
        )
    lo, hi = corners
    mesh.face(list(reversed(lo)), mat)
    mesh.face(hi, mat)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([lo[i], lo[j], hi[j], hi[i]], mat)


def make_field(image, region, key, size=(16, 16)):
    """Create a small opaque sampled own-surface finish from source pixels."""
    x0, y0, x1, y1 = region
    pixels = [
        image.getpixel((x, y))[:3]
        for y in range(y0, y1)
        for x in range(x0, x1)
        if image.getpixel((x, y))[3] > 180
    ]
    if not pixels:
        pixels = [(87, 59, 40)]
    base = tuple(round(sum(p[c] for p in pixels) / len(pixels)) for c in range(3))
    tex = Image.new("RGBA", size)
    for y in range(size[1]):
        for x in range(size[0]):
            grain = ((x * 7 + y * 11) % 13) - 6
            tex.putpixel(
                (x, y), tuple(max(0, min(255, v + grain)) for v in base) + (255,)
            )
    return key, tex


def localize(mesh, gx, gy):
    out = Mesh()
    for i, (points, material, uv) in enumerate(mesh.faces):
        out.face(
            [(x - gx, y - gy, z) for x, y, z in points],
            material,
            uv,
            mesh.face_normals.get(i),
        )
    return out


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in GRID:
        return None
    gx, gy = GRID[name]
    if source_art and name in source_art:
        canvas = source_art[name][1]
        ox, oy = values[4:6]
        canvas = Image.new("RGBA", tuple(values[6:8]))
        canvas.alpha_composite(source_art[name][1], (ox, oy))
    else:
        canvas = image
    wood, wood_tex = make_field(canvas, (56, 100, 68, 168), PREFIX + name + "_wood")
    rope_region = (
        (24, 48, 93, 89)
        if gx == 1
        else (27, 52, 104, 94)
        if gx == 2
        else (54, 65, 90, 90)
    )
    rope, rope_tex = make_field(canvas, rope_region, PREFIX + name + "_rope")
    print_rope, print_rope_tex = sampled_rope(
        canvas, name, PREFIX + name + "_printrope"
    )
    metal, metal_tex = make_field(canvas, (70, 34, 89, 70), PREFIX + name + "_metal")
    bolt, bolt_tex = make_field(canvas, (57, 52, 64, 59), PREFIX + name + "_bolt")
    hub, hub_tex = make_field(canvas, (65, 53, 77, 68), PREFIX + name + "_hub")
    for key, tex in (
        (wood, wood_tex),
        (rope, rope_tex),
        (print_rope, print_rope_tex),
        (metal, metal_tex),
        (bolt, bolt_tex),
        (hub, hub_tex),
    ):
        images.setdefault(key, tex)

    m = Mesh()
    if gx in (0, 3):
        px = 0.25 if gx == 0 else 3.25
        py = 0.25
        # Ground beam lies across the post in the image's short diagonal direction.
        foot_x, foot_y = px - 0.19, py - 0.19
        box(m, (foot_x, foot_y, 0.075), (0.14, 0.94, 0.15), wood)
        # The post rises from the brace-supported shoe above the floor crossfoot.
        box(m, (px, py, 0.205), (0.14, 0.14, 0.17), wood)
        box(m, (px, py, (2.55 + 0.27) / 2), (0.095, 0.095, 2.55 - 0.27), wood)
        # Outward braces meet both the post and the transverse ground beam.
        for side in (-1, 1):
            beam(
                m,
                (px, py + side * 0.06, 0.82),
                (foot_x, foot_y + side * 0.36, 0.14),
                0.075,
                0.075,
                wood,
            )
        beam(
            m,
            (foot_x + 0.04, foot_y, 0.12),
            (px - 0.035, py - 0.035, 0.25),
            0.08,
            0.08,
            wood,
        )
        box(m, (px, py, 2.59), (0.105, 0.105, 0.12), wood)

        # Metal pulley/bracket sits just below the cap and points into the line.
        direction = 1 if gx == 0 else -1
        wheel_x = px + direction * 0.21
        beam(
            m,
            (px + direction * 0.02, py, 2.53),
            (wheel_x, py, 2.37),
            0.055,
            0.055,
            metal,
        )
        beam(
            m,
            (px + direction * 0.03, py, 2.37),
            (px + direction * 0.23, py, 2.37),
            0.055,
            0.055,
            metal,
        )
        # Wheel axis runs across the front/rear depth; its visible disk is finite and round.
        tube(
            m,
            [(wheel_x, py - 0.055, 2.37), (wheel_x, py + 0.055, 2.37)],
            0.115,
            metal,
            sides=12,
        )
        # The pale source washer sits on the post face; the opposite wheel shows
        # its dark central opening instead.
        if gx == 0:
            tube(
                m,
                [(px, py + 0.035, 2.40), (px, py + 0.075, 2.40)],
                0.050,
                bolt,
                sides=8,
            )
        else:
            tube(
                m,
                [(wheel_x, py + 0.054, 2.37), (wheel_x, py + 0.070, 2.37)],
                0.035,
                hub,
                sides=8,
            )

        # Four continuous turns of a thin cord wrap the post below the pulley.
        coil_points = []
        turns, steps = 4.0, 32
        for i in range(steps + 1):
            t = i / steps
            ang = t * turns * math.tau
            coil_points.append(
                (
                    px + 0.073 * math.cos(ang),
                    py + 0.073 * math.sin(ang),
                    2.03 - 0.28 * t,
                )
            )
        tube(m, coil_points, 0.028, rope, sides=6)

    # Infer each centerline from its source pixels at the physical rope height,
    # then share exact cross-section rings where adjacent world cells join.
    join_left = pixel_world(24, 48, 2.40)
    join_mid = pixel_world(92, 86.5, 2.40)
    join_right = pixel_world(97, 89, 2.40)
    left_exit = pixel_world(68, 72, 2.40)
    join_left = (join_left[0] + 1, join_left[1], join_left[2])
    join_mid = (join_mid[0] + 1, join_mid[1], join_mid[2])
    join_right = (join_right[0] + 2, join_right[1], join_right[2])
    left_tie = (0.25, 0.25, 2.05)
    right_tie = (3.25, 0.25, 2.05)
    corners = [left_tie, left_exit, join_left, join_mid, join_right, right_tie]
    path, boundaries = sampled_path(corners)
    rows, _ = tube_frames(path, 0.026, 8)
    section_spans = ((0, 2), (2, 3), (3, 4), (4, 5))
    span_start, span_end = section_spans[gx]
    rope_rows = rows[boundaries[span_start] : boundaries[span_end] + 1]
    rope_uv = [i / max(1, len(rope_rows) - 1) for i in range(len(rope_rows))]
    tube_faces(
        m,
        rope_rows,
        print_rope,
        cap_start=(gx == 0),
        cap_end=(gx == 3),
        u_values=rope_uv,
    )

    description = (
        f"HavenFall clothesline cell {gx}: "
        + ("braced end post, pulley, wraps, and rope" if gx in (0, 3) else "rope span")
        + "; source grid ownership retained"
    )
    return localize(m, gx, gy), description
