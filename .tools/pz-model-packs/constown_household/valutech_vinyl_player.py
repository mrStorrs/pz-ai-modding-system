"""Build a finite ValuTech vinyl player with a hinged clear dust cover."""

import math
import statistics

from PIL import Image
from model_geometry import Mesh
from havenfall_storage01_furniture.paint import paint_observed_faces

OWNER = "Constown42"
NAMES = {f"pineville_table_tiles_01_{i}" for i in range(1, 5)}
ROTATION = {"S": 0, "E": 270, "W": 90, "N": 180}
TABLE_SUPPORT_Z = 0.87
CAMERA = (0.519615, 0.69282, 0.5)


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _unit(v):
    n = math.sqrt(_dot(v, v))
    if n < 1e-10:
        raise ValueError("zero-length normal")
    return tuple(x / n for x in v)


def _rotate(p, facing):
    a = math.radians(ROTATION[facing])
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


def _project(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def _sample_art_uv(values, facing, point, xy_scale=1.0):
    x, y = _project(
        _rotate((point[0] * xy_scale, point[1] * xy_scale, point[2]), facing)
    )
    ox, oy, w, h = values[4], values[5], values[2], values[3]
    return (
        max(0.0, min(1.0, (x - ox - 0.5) / max(1, w - 1))),
        max(0.0, min(1.0, (y - oy - 0.5) / max(1, h - 1))),
    )


def _facing_for_normal(normal, top_facing):
    x, y, z = normal
    if z > max(abs(x), abs(y)):
        return top_facing
    if abs(x) >= abs(y):
        return "E" if x > 0 else "W"
    return "S" if y > 0 else "N"


def _face(mesh, points, normal, art, material, top_facing, two_sided_art=False):
    normal = _unit(normal)
    points = list(points)
    actual = _unit(
        _cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
    )
    if _dot(actual, normal) < 0:
        points.reverse()
    facing = _facing_for_normal(normal, top_facing)
    if material in art:
        key = material
        values = art[material][0]
        uv = [
            _sample_art_uv(values, facing if two_sided_art else top_facing, p)
            for p in points
        ]
    else:
        key = material
        uv = [(0.5, 0.5)] * len(points)
    mesh.face(points, key, uv)


def _source_face(
    mesh, points, normal, art, top_facing, glass=False, fallback="constown_vinyl_case"
):
    key = "constown_vinyl_glass" if glass else fallback
    actual = _unit(
        _cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
    )
    points = list(points)
    if _dot(actual, normal) < 0:
        points.reverse()
    actual = _unit(
        _cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
    )
    mesh.face(points, key, [(0.5, 0.5)] * len(points), [actual] * len(points))


def _finish_face(mesh, points, normal, material):
    points = list(points)
    actual = _unit(
        _cross(
            tuple(points[1][i] - points[0][i] for i in range(3)),
            tuple(points[2][i] - points[0][i] for i in range(3)),
        )
    )
    if _dot(actual, normal) < 0:
        points.reverse()
    mesh.face(points, material, [(0.5, 0.5)] * len(points))


def _scale_xy(mesh, scale):
    out = Mesh()
    for points, material, uv in mesh.faces:
        scaled = [(x * scale, y * scale, z) for x, y, z in points]
        normal = _unit(
            _cross(
                tuple(scaled[1][i] - scaled[0][i] for i in range(3)),
                tuple(scaled[2][i] - scaled[0][i] for i in range(3)),
            )
        )
        out.face(scaled, material, uv, [normal] * len(scaled))
    return out


def _box(mesh, cx, cy, z0, w, d, h, art, top_facing, material=None, bevel=0.0):
    x0, x1, y0, y1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2
    b = min(bevel, w * 0.2, d * 0.2, h * 0.2)
    if b <= 0:
        rows = [
            [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)],
            [(x0, y0, z0 + h), (x1, y0, z0 + h), (x1, y1, z0 + h), (x0, y1, z0 + h)],
        ]
    else:
        lower = [
            (x0 + b, y0, z0),
            (x1 - b, y0, z0),
            (x1, y0 + b, z0),
            (x1, y1 - b, z0),
            (x1 - b, y1, z0),
            (x0 + b, y1, z0),
            (x0, y1 - b, z0),
            (x0, y0 + b, z0),
        ]
        middle = [(x, y, z0 + b) for x, y, _ in lower]
        upper = [
            (x0 + 2 * b, y0 + b, z0 + h),
            (x1 - 2 * b, y0 + b, z0 + h),
            (x1 - b, y0 + 2 * b, z0 + h),
            (x1 - b, y1 - 2 * b, z0 + h),
            (x1 - 2 * b, y1 - b, z0 + h),
            (x0 + 2 * b, y1 - b, z0 + h),
            (x0 + b, y1 - 2 * b, z0 + h),
            (x0 + b, y0 + 2 * b, z0 + h),
        ]
        rows = [lower, middle, upper]
    bottom_normal, top_normal = (0, 0, -1), (0, 0, 1)
    fallback = material or "constown_vinyl_case"
    emit = lambda pts, n: _source_face(mesh, pts, n, art, top_facing, fallback=fallback)
    emit(list(reversed(rows[0])), bottom_normal)
    emit(rows[-1], top_normal)
    for row0, row1 in zip(rows, rows[1:]):
        count = len(row0)
        for i in range(count):
            j = (i + 1) % count
            p = [row0[i], row0[j], row1[j], row1[i]]
            midx = sum(q[0] for q in p) / 4 - cx
            midy = sum(q[1] for q in p) / 4 - cy
            n = (midx, midy, 0)
            emit(p, n)


def _cylinder(
    mesh,
    a,
    b,
    radius,
    art,
    top_facing,
    sides=16,
    material=None,
    inner_radius=0,
    fallback="constown_vinyl_case",
):
    axis = _unit(tuple(b[i] - a[i] for i in range(3)))
    ref = (0, 0, 1) if abs(axis[2]) < 0.92 else (1, 0, 0)
    u = _unit(_cross(axis, ref))
    v = _cross(axis, u)

    def row(c, r):
        return [
            tuple(
                c[k]
                + r
                * (
                    u[k] * math.cos(i * math.tau / sides)
                    + v[k] * math.sin(i * math.tau / sides)
                )
                for k in range(3)
            )
            for i in range(sides)
        ]

    low, high = row(a, radius), row(b, radius)
    for i in range(sides):
        j = (i + 1) % sides
        p = [low[i], low[j], high[j], high[i]]
        center = tuple(sum(q[k] for q in p) / 4 for k in range(3))
        _source_face(
            mesh,
            p,
            (
                center[0] - (a[0] + b[0]) / 2,
                center[1] - (a[1] + b[1]) / 2,
                center[2] - (a[2] + b[2]) / 2,
            ),
            art,
            top_facing,
            fallback=fallback,
        )
    if inner_radius:
        ilow, ihigh = row(a, inner_radius), row(b, inner_radius)
        for i in range(sides):
            j = (i + 1) % sides
            _source_face(
                mesh,
                [ilow[j], ilow[i], ihigh[i], ihigh[j]],
                (
                    -u[0] * math.cos((i + 0.5) * math.tau / sides)
                    - v[0] * math.sin((i + 0.5) * math.tau / sides),
                    -u[1] * math.cos((i + 0.5) * math.tau / sides)
                    - v[1] * math.sin((i + 0.5) * math.tau / sides),
                    0,
                ),
                art,
                top_facing,
                fallback=fallback,
            )
            _source_face(
                mesh,
                [low[i], low[j], ilow[j], ilow[i]],
                (0, 0, -1),
                art,
                top_facing,
                fallback=fallback,
            )
            _source_face(
                mesh,
                [high[j], high[i], ihigh[i], ihigh[j]],
                (0, 0, 1),
                art,
                top_facing,
                fallback=fallback,
            )
    else:
        _source_face(
            mesh,
            list(reversed(low)),
            tuple(-x for x in axis),
            art,
            top_facing,
            fallback=fallback,
        )
        _source_face(mesh, high, axis, art, top_facing, fallback=fallback)


def _rod(mesh, a, b, radius, art, top_facing, sides=8, fallback="constown_vinyl_dark"):
    _cylinder(mesh, a, b, radius, art, top_facing, sides, fallback=fallback)


def _dust_panel(mesh, art, top_facing):
    # Slight rearward rake leaves the cover mechanically joined to the hinges.
    x0, x1 = -0.265, 0.265
    y0, y1 = -0.185, -0.245
    z0 = TABLE_SUPPORT_Z + 0.157
    z1 = z0 + (0.465 if top_facing in ("S", "E") else 0.408)
    rail = 0.026

    def depth(z):
        return y0 + (y1 - y0) * (z - z0) / (z1 - z0)

    def panel_bar(xa, xb, za, zb):
        half = 0.027
        f = [
            (xa, depth(za) + half, za),
            (xb, depth(za) + half, za),
            (xb, depth(zb) + half, zb),
            (xa, depth(zb) + half, zb),
        ]
        b = [(x, y - 2 * half, z) for x, y, z in f]
        (
            sum(x for x, y, z in f + b) / 8,
            sum(y for x, y, z in f + b) / 8,
            sum(z for x, y, z in f + b) / 8,
        )
        faces = [
            (f, (0, 1, 0)),
            (list(reversed(b)), (0, -1, 0)),
            ([f[0], b[0], b[1], f[1]], (0, 0, -1)),
            ([f[3], f[2], b[2], b[3]], (0, 0, 1)),
            ([f[0], f[3], b[3], b[0]], (-1, 0, 0)),
            ([f[1], b[1], b[2], f[2]], (1, 0, 0)),
        ]
        for points, n in faces:
            _source_face(
                mesh, points, n, art, top_facing, fallback="constown_vinyl_frame"
            )

    joint = 0.006
    gx0, gx1 = x0 + rail - joint, x1 - rail + joint
    gz0, gz1 = z0 + rail - joint, z1 - rail + joint
    half = 0.006
    front = [
        (gx0, depth(gz0) + half, gz0),
        (gx1, depth(gz0) + half, gz0),
        (gx1, depth(gz1) + half, gz1),
        (gx0, depth(gz1) + half, gz1),
    ]
    back = [(x, y - 2 * half, z) for x, y, z in front]
    _source_face(
        mesh,
        front,
        (0, 1, 0),
        art,
        top_facing,
        glass=True,
        fallback="constown_vinyl_glass",
    )
    _source_face(
        mesh,
        list(reversed(back)),
        (0, -1, 0),
        art,
        top_facing,
        glass=True,
        fallback="constown_vinyl_glass",
    )
    for i in range(4):
        j = (i + 1) % 4
        _source_face(
            mesh,
            [front[i], back[i], back[j], front[j]],
            (0, 0, 1)
            if i == 2
            else (0, 0, -1)
            if i == 0
            else (1 if i == 1 else -1, 0, 0),
            art,
            top_facing,
            fallback="constown_vinyl_glass",
        )
    # The rails follow the panel rake and overlap at all four corners.
    panel_bar(x0, x0 + rail, z0, z1)
    panel_bar(x1 - rail, x1, z0, z1)
    panel_bar(x0 + rail * 0.65, x1 - rail * 0.65, z0, z0 + rail)
    panel_bar(x0 + rail * 0.65, x1 - rail * 0.65, z1 - rail, z1)


def _toroid(
    mesh,
    cx,
    cy,
    cz,
    major,
    tube,
    art,
    top_facing,
    sides=20,
    rings=6,
    fallback="constown_vinyl_dark",
):
    for i in range(sides):
        for j in range(rings):
            pts = []
            for ii, jj in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                a = ii * math.tau / sides
                b = jj * math.tau / rings
                r = major + tube * math.cos(b)
                pts.append(
                    (
                        cx + r * math.cos(a),
                        cy + r * math.sin(a),
                        cz + tube * math.sin(b),
                    )
                )
            a = (i + 0.5) * math.tau / sides
            b = (j + 0.5) * math.tau / rings
            r = major + tube * math.cos(b)
            n = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))
            _source_face(mesh, pts, n, art, top_facing, fallback=fallback)


def _sphere(
    mesh,
    center,
    radius,
    art,
    top_facing,
    segments=10,
    rings=6,
    fallback="constown_vinyl_dark",
):
    cx, cy, cz = center
    levels = []
    for j in range(1, rings):
        phi = math.pi * j / rings
        levels.append(
            [
                (
                    cx + radius * math.sin(phi) * math.cos(i * math.tau / segments),
                    cy + radius * math.sin(phi) * math.sin(i * math.tau / segments),
                    cz + radius * math.cos(phi),
                )
                for i in range(segments)
            ]
        )
    north = (cx, cy, cz + radius)
    south = (cx, cy, cz - radius)
    for i in range(segments):
        k = (i + 1) % segments
        _source_face(
            mesh,
            [north, levels[0][i], levels[0][k]],
            (
                math.cos((i + 0.5) * math.tau / segments),
                math.sin((i + 0.5) * math.tau / segments),
                1,
            ),
            art,
            top_facing,
            fallback=fallback,
        )
        _source_face(
            mesh,
            [south, levels[-1][k], levels[-1][i]],
            (
                math.cos((i + 0.5) * math.tau / segments),
                math.sin((i + 0.5) * math.tau / segments),
                -1,
            ),
            art,
            top_facing,
            fallback=fallback,
        )
    for j in range(len(levels) - 1):
        for i in range(segments):
            k = (i + 1) % segments
            p = [levels[j][i], levels[j][k], levels[j + 1][k], levels[j + 1][i]]
            c = (
                sum(q[0] for q in p) / 4 - cx,
                sum(q[1] for q in p) / 4 - cy,
                sum(q[2] for q in p) / 4 - cz,
            )
            _source_face(mesh, p, c, art, top_facing, fallback=fallback)


def _color_median(images, mode):
    samples = []
    for image in images:
        px = image.convert("RGBA").load()
        w, h = image.size
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if mode == "glass":
                    if 45 < a < 225 and y < h * 0.67 and b > r * 1.12:
                        samples.append((r, g, b))
                    continue
                if a < 210:
                    continue
                lum = (r + g + b) / 3
                if mode == "case" and y >= h * 0.48 and lum > 45 and r >= g * 0.8:
                    samples.append((r, g, b))
                elif mode == "dark" and lum < 48 and x < w * 0.72 and y > h * 0.16:
                    samples.append((r, g, b))
                elif (
                    mode == "label"
                    and r > g * 1.35
                    and r > b * 1.25
                    and x < w * 0.7
                    and y < h * 0.75
                ):
                    samples.append((r, g, b))
                elif mode == "frame" and y < h * 0.46 and b > r * 1.12 and lum > 55:
                    samples.append((r, g, b))
    if not samples:
        return {
            "case": (123, 117, 91),
            "dark": (22, 24, 23),
            "label": (157, 54, 46),
            "frame": (133, 160, 168),
            "glass": (125, 154, 163),
        }[mode]
    return tuple(round(statistics.median(c[i] for c in samples)) for i in range(3))


def _mat(images, key, rgb):
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), tuple(rgb) + (255,))
    return key


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if source_art is None:
        source_art = {name: (values, image)}
    names = [f"pineville_table_tiles_01_{i}" for i in range(1, 5)]
    if any(n not in source_art for n in names):
        raise ValueError(
            "all four named facing sources are required for finish reconstruction"
        )
    original_art = {
        n: (source_art[n][0], source_art[n][1].convert("RGBA").copy()) for n in names
    }
    facing = props.get("Facing", "S")
    rotation = ROTATION[facing]
    mats = {
        mode: _mat(
            images,
            "constown_vinyl_" + mode,
            _color_median([original_art[n][1] for n in names], mode),
        )
        for mode in ("case", "dark", "label", "frame", "glass")
    }
    glass_rgb = images[mats["glass"]].getpixel((0, 0))[:3]
    images[mats["glass"]] = Image.new("RGBA", (8, 8), tuple(glass_rgb) + (187,))
    art = {}
    mesh = Mesh()
    # Rubber feet are four independent, short, closed pads touching the support plane.
    for x in (-0.255, 0.255):
        for y in (-0.195, 0.195):
            _box(
                mesh,
                x,
                y,
                TABLE_SUPPORT_Z,
                0.050,
                0.050,
                0.032,
                art,
                facing,
                mats["dark"],
                bevel=0.007,
            )
    # Beveled wood case: one closed shell with a raised rim formed by the outer bevel.
    _box(
        mesh, 0, 0, TABLE_SUPPORT_Z + 0.030, 0.62, 0.49, 0.145, art, facing, bevel=0.036
    )
    deck_z = TABLE_SUPPORT_Z + 0.175
    # Platter lip, metal platter, vinyl annulus, center label and spindle.
    _toroid(
        mesh,
        -0.105,
        0.025,
        deck_z + 0.009,
        0.158,
        0.008,
        art,
        facing,
        16,
        4,
        fallback=mats["frame"],
    )
    _cylinder(
        mesh,
        (-0.105, 0.025, deck_z),
        (-0.105, 0.025, deck_z + 0.016),
        0.158,
        art,
        facing,
        20,
        fallback=mats["frame"],
    )
    _cylinder(
        mesh,
        (-0.105, 0.025, deck_z + 0.016),
        (-0.105, 0.025, deck_z + 0.024),
        0.143,
        art,
        facing,
        24,
        inner_radius=0.006,
        fallback=mats["dark"],
    )
    _cylinder(
        mesh,
        (-0.105, 0.025, deck_z + 0.024),
        (-0.105, 0.025, deck_z + 0.027),
        0.047,
        art,
        facing,
        16,
        inner_radius=0.006,
        fallback=mats["label"],
    )
    _cylinder(
        mesh,
        (-0.105, 0.025, deck_z + 0.020),
        (-0.105, 0.025, deck_z + 0.033),
        0.006,
        art,
        facing,
        8,
        fallback=mats["dark"],
    )
    # Tonearm pivot, bent arm, cartridge and lift lever on the right rear deck.
    pivot = (0.205, -0.145, deck_z + 0.020)
    _cylinder(
        mesh,
        (pivot[0], pivot[1], deck_z),
        (pivot[0], pivot[1], deck_z + 0.038),
        0.026,
        art,
        facing,
        12,
        fallback=mats["dark"],
    )
    _rod(mesh, pivot, (0.145, -0.035, deck_z + 0.034), 0.007, art, facing)
    _rod(
        mesh,
        (0.145, -0.035, deck_z + 0.034),
        (0.027, -0.070, deck_z + 0.034),
        0.0055,
        art,
        facing,
    )
    _sphere(mesh, (0.145, -0.035, deck_z + 0.034), 0.009, art, facing)
    _box(
        mesh,
        0.020,
        -0.073,
        deck_z + 0.027,
        0.030,
        0.020,
        0.014,
        art,
        facing,
        mats["dark"],
        bevel=0.004,
    )
    _cylinder(
        mesh,
        (0.178, -0.112, deck_z),
        (0.178, -0.112, deck_z + 0.026),
        0.012,
        art,
        facing,
        10,
        fallback=mats["frame"],
    )
    # Actual control inset and raised selector/speed buttons.
    _box(
        mesh,
        0.205,
        0.075,
        deck_z,
        0.185,
        0.135,
        0.010,
        art,
        facing,
        mats["dark"],
        bevel=0.012,
    )
    for x in (0.150, 0.187, 0.224, 0.261):
        _cylinder(
            mesh,
            (x, 0.075, deck_z + 0.008),
            (x, 0.075, deck_z + 0.022),
            0.010,
            art,
            facing,
            8,
            fallback=mats["frame"],
        )
    _box(
        mesh,
        0.195,
        0.126,
        deck_z + 0.008,
        0.080,
        0.012,
        0.014,
        art,
        facing,
        mats["frame"],
        bevel=0.003,
    )
    # Clear-tinted raised cover, frame and two knuckle hinges joined to the rear case.
    _dust_panel(mesh, source_art, facing)
    for x in (-0.215, 0.215):
        _cylinder(
            mesh,
            (x - 0.022, -0.205, deck_z - 0.004),
            (x + 0.022, -0.205, deck_z - 0.004),
            0.014,
            art,
            facing,
            10,
            fallback=mats["frame"],
        )
        _box(
            mesh,
            x,
            -0.190,
            deck_z - 0.007,
            0.045,
            0.050,
            0.018,
            art,
            facing,
            mats["frame"],
            bevel=0.004,
        )
    mesh = _scale_xy(mesh, 1.07).transformed(rotation)
    sx, sy, sz, dx, dy, wx, wy = {
        "S": (0.93, 1.03, 0.79, 0.112, 0.107, 0.015, 0),
        "E": (1.23, 0.79, 0.79, 0.041, 0.112, 0.047, 0),
        "W": (0.95, 0.86, 0.83, 0.105, 0.105, 0.052, 0.063),
        "N": (0.93, 0.97, 0.78, 0.105, 0.107, 0.052, 0.037),
    }[facing]
    mesh.faces = [
        (
            [
                (
                    x * sx + dx + (z - TABLE_SUPPORT_Z) * wx,
                    y * sy + dy + (z - TABLE_SUPPORT_Z) * wy,
                    TABLE_SUPPORT_Z + (z - TABLE_SUPPORT_Z) * sz,
                )
                for x, y, z in points
            ],
            key,
            uv,
        )
        for points, key, uv in mesh.faces
    ]
    mesh.face_normals.clear()
    paint_observed_faces(
        mesh, name, values, image, images, {mats["case"], mats["frame"], mats["label"]}
    )
    return (
        mesh,
        "ValuTech hinged-lid vinyl player: beveled tabletop case on four rubber feet, raised clear finite dust cover with joined frame and hinges, platter, annular record with label/spindle, bent tonearm/cartridge and raised controls; source view orientation and visible side finishes recovered from all four facings",
    )
