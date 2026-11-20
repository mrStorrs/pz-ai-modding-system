"""Measured physical builds for HavenFall's record decorations."""

import math
from PIL import Image

from model_geometry import Mesh


PREFIX = "havenfall_storage01_82_"
NAMES = {f"HavenFall-Storage-01_{i}" for i in range(82, 85)}
K = 78.383666
CAMERA = (0.6123724357, 0.6123724357, 0.5)
SOURCE_EXPOSURE = {"82": 1.10, "83": 1.16, "84": 1.16}


def _world_from_screen(px, py, z):
    dx = (px - 64.0) / 64.0
    dy = (py - 224.0 + K * z) / 32.0
    return ((dx + dy) * 0.5, (dy - dx) * 0.5, z)


def _screen(p):
    x, y, z = p
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - K * z


def _normal(points):
    a = [points[1][i] - points[0][i] for i in range(3)]
    b = [points[2][i] - points[0][i] for i in range(3)]
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _uv(p, values):
    px, py = _screen(p)
    return ((px - 0.5) / 127.0, (py - 0.5) / 255.0)


def _face(mesh, points, fallback, source_key, values, source, map_source=True):
    uv = [_uv(p, values) for p in points]
    projected = [_screen(p) for p in points]
    cx = round(sum(p[0] for p in projected) / len(projected))
    cy = round(sum(p[1] for p in projected) / len(projected))
    sx, sy = cx - values[4], cy - values[5]
    alpha = source.getchannel("A")
    visible = (
        0 <= sx < source.width
        and 0 <= sy < source.height
        and alpha.getpixel((sx, sy)) >= 128
    )
    inside = all(-1e-8 <= u <= 1 + 1e-8 and -1e-8 <= v <= 1 + 1e-8 for u, v in uv)
    if map_source and inside and visible and _dot(_normal(points), CAMERA) > 1e-8:
        mesh.face(points, source_key, uv)
    else:
        mesh.face(points, fallback)


def _solid(images, key, rgba):
    if key not in images:
        images[key] = Image.new("RGBA", (4, 4), rgba)
    return key


def _sample(images, key, source, values, canvas_x, canvas_y, fallback):
    if key in images:
        return key
    x = max(0, min(source.width - 1, round(canvas_x - values[4])))
    y = max(0, min(source.height - 1, round(canvas_y - values[5])))
    r, g, b, a = source.convert("RGBA").getpixel((x, y))
    if a < 128:
        r, g, b = fallback
    return _solid(images, key, (r, g, b, 255))


def _box(mesh, center, half, z0, z1, fallback, source_key, values, source):
    cx, cy = center
    hx, hy = half
    a, b, c, d = (
        (cx - hx, cy - hy, z0),
        (cx + hx, cy - hy, z0),
        (cx + hx, cy + hy, z0),
        (cx - hx, cy + hy, z0),
    )
    e, f, g, h = (a[0], a[1], z1), (b[0], b[1], z1), (c[0], c[1], z1), (d[0], d[1], z1)
    for points in (
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ):
        _face(mesh, list(points), fallback, source_key, values, source)


def _stack(mesh, center, half, height, bands, fallback, source_key, values, source):
    cx, cy = center
    hx, hy = half
    levels = [height * i / bands for i in range(bands + 1)]
    # Slight stepped sleeves expose their individual closed edges without internal caps.
    rings = []
    for i, z in enumerate(levels):
        inset = 0.0015 * min(i, bands - i)
        rings.append(
            [
                (cx - hx + inset, cy - hy + inset, z),
                (cx + hx - inset, cy - hy + inset, z),
                (cx + hx - inset, cy + hy - inset, z),
                (cx - hx + inset, cy + hy - inset, z),
            ]
        )
    mesh.face(rings[0][::-1], fallback)
    for lower, upper in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            _face(
                mesh,
                [lower[i], lower[j], upper[j], upper[i]],
                fallback,
                source_key,
                values,
                source,
            )
    _face(mesh, rings[-1], fallback, source_key, values, source)


def _cylinder_z(
    mesh, center, radius, z0, z1, fallback, source_key, values, source, sides=24
):
    x, y = center
    low = [
        (
            x + radius * math.cos(i * math.tau / sides),
            y + radius * math.sin(i * math.tau / sides),
            z0,
        )
        for i in range(sides)
    ]
    high = [(px, py, z1) for px, py, _ in low]
    mesh.face(low[::-1], fallback)
    _face(mesh, high, fallback, source_key, values, source)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh,
            [low[i], low[j], high[j], high[i]],
            fallback,
            source_key,
            values,
            source,
        )


def _cylinder_axis(
    mesh,
    center,
    axis,
    radius,
    thickness,
    fallback,
    source_key,
    values,
    source,
    sides=24,
):
    ax = axis
    ref = (0.0, 1.0, 0.0) if abs(ax[1]) < 0.9 else (1.0, 0.0, 0.0)
    u = (
        ax[1] * ref[2] - ax[2] * ref[1],
        ax[2] * ref[0] - ax[0] * ref[2],
        ax[0] * ref[1] - ax[1] * ref[0],
    )
    ul = math.sqrt(_dot(u, u))
    u = tuple(v / ul for v in u)
    v = (
        ax[1] * u[2] - ax[2] * u[1],
        ax[2] * u[0] - ax[0] * u[2],
        ax[0] * u[1] - ax[1] * u[0],
    )
    ends = [
        tuple(center[i] - ax[i] * thickness * 0.5 for i in range(3)),
        tuple(center[i] + ax[i] * thickness * 0.5 for i in range(3)),
    ]
    rings = []
    for c in ends:
        rings.append(
            [
                tuple(
                    c[j]
                    + radius
                    * (
                        u[j] * math.cos(i * math.tau / sides)
                        + v[j] * math.sin(i * math.tau / sides)
                    )
                    for j in range(3)
                )
                for i in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], fallback)
    _face(mesh, rings[1], fallback, source_key, values, source)
    for i in range(sides):
        j = (i + 1) % sides
        _face(
            mesh,
            [rings[0][i], rings[0][j], rings[1][j], rings[1][i]],
            fallback,
            source_key,
            values,
            source,
        )


def _body_82(mesh, images, name, values, source, src_key):
    pages = _sample(images, PREFIX + "82_pages", source, values, 28, 228, (74, 68, 59))
    case = _sample(images, PREFIX + "82_case", source, values, 72, 231, (48, 49, 51))
    deck = _sample(images, PREFIX + "82_deck", source, values, 74, 210, (54, 55, 57))
    black = _sample(images, PREFIX + "82_vinyl", source, values, 72, 201, (22, 23, 24))
    orange = _sample(
        images, PREFIX + "82_label", source, values, 69, 197, (158, 94, 54)
    )
    steel = _sample(
        images, PREFIX + "82_metal", source, values, 93, 204, (126, 128, 128)
    )

    _stack(
        mesh,
        (-0.2626, 0.1621),
        (0.2262, 0.2010),
        0.2708,
        5,
        pages,
        src_key,
        values,
        source,
    )

    # The rear case is a solid audio housing; a true vertical record and label are fixed to its front.
    _box(
        mesh,
        (-0.2473, -0.2047),
        (0.2108, 0.1640),
        0.0,
        0.3820,
        case,
        src_key,
        values,
        source,
    )
    _cylinder_axis(
        mesh,
        (-0.0365, -0.115, 0.28),
        (1.0, 0.0, 0.0),
        0.115,
        0.012,
        black,
        src_key,
        values,
        source,
        24,
    )
    _cylinder_axis(
        mesh,
        (-0.0295, -0.115, 0.28),
        (1.0, 0.0, 0.0),
        0.037,
        0.004,
        orange,
        src_key,
        values,
        source,
        16,
    )

    # A grounded plinth, deck plate, platter, spindle and joined tonearm form the foreground turntable.
    center = (0.2186, -0.0650)
    _box(mesh, center, (0.2548, 0.2339), 0.0, 0.13, case, src_key, values, source)
    _box(mesh, center, (0.247, 0.226), 0.13, 0.17, deck, src_key, values, source)
    platter_center = (center[0] - 0.018, center[1] + 0.015)
    _cylinder_z(
        mesh, platter_center, 0.225, 0.17, 0.177, black, src_key, values, source, 32
    )
    _cylinder_z(
        mesh, platter_center, 0.050, 0.177, 0.180, orange, src_key, values, source, 20
    )
    _cylinder_z(
        mesh, platter_center, 0.006, 0.180, 0.184, steel, src_key, values, source, 12
    )
    pivot = (0.424, -0.016, 0.178)
    tonearm_end = (0.315, -0.145, 0.181)
    mesh.segment(pivot, tonearm_end, 0.007, steel, 8)
    mesh.segment(tonearm_end, (0.292, -0.168, 0.178), 0.004, steel, 6)
    mesh.frustum(pivot[0], pivot[1], pivot[2] - 0.003, 0.013, 0.009, 0.010, steel, 10)
    for knob_x, knob_y in ((0.435, 0.142), (0.008, -0.045)):
        mesh.frustum(knob_x, knob_y, 0.17, 0.010, 0.010, 0.012, steel, 8)


def _book(mesh, center, width, depth, height, z0, key, source_key, values, source):
    _box(
        mesh,
        center,
        (width * 0.5, depth * 0.5),
        z0,
        z0 + height,
        key,
        source_key,
        values,
        source,
    )


def _arc_handle(mesh, cx, cy, zbase, rx, rz, material, segments=8):
    points = []
    for i in range(segments + 1):
        t = math.pi * i / segments
        points.append((cx + rx * math.cos(t), cy, zbase + rz * math.sin(t)))
    for a, b in zip(points, points[1:]):
        mesh.segment(a, b, 0.006, material, 6)


def _body_83(mesh, images, name, values, source, src_key):
    kettle_base = _sample(
        images, PREFIX + "83_kettle_base", source, values, 34, 219, (49, 49, 46)
    )
    bronze = _sample(
        images, PREFIX + "83_bronze", source, values, 32, 197, (120, 91, 62)
    )
    pages = _sample(images, PREFIX + "83_pages", source, values, 58, 236, (66, 61, 60))

    # The source shows a handled rounded vessel on a square base, not a generic book silhouette.
    c0 = (-0.2745, 0.0971)
    _box(mesh, c0, (0.1472, 0.1025), 0.0, 0.115, kettle_base, src_key, values, source)
    mesh.frustum(c0[0], c0[1], 0.115, 0.097, 0.112, 0.032, bronze, 12)
    mesh.ellipsoid(c0[0], c0[1], 0.226, 0.105, 0.083, 0.085, bronze, 16, 6)
    mesh.frustum(c0[0], c0[1], 0.290, 0.048, 0.042, 0.029, bronze, 12)
    mesh.frustum(c0[0], c0[1], 0.316, 0.019, 0.015, 0.019, bronze, 8)
    _arc_handle(mesh, c0[0], c0[1] - 0.015, 0.242, 0.075, 0.102, bronze, 8)
    mesh.segment(
        (c0[0] + 0.080, c0[1] + 0.006, 0.232),
        (c0[0] + 0.125, c0[1] + 0.006, 0.246),
        0.018,
        bronze,
        8,
    )

    # Five separate upright record jackets retain their different heights and sampled spine colours.
    row_x, row_y = -0.0915, -0.2619
    book_heights = (0.315, 0.3249, 0.258, 0.232, 0.265)
    colors = (
        (168, 154, 116),
        (50, 48, 43),
        (161, 128, 91),
        (70, 83, 78),
        (108, 68, 51),
    )
    widths = (0.11, 0.115, 0.104, 0.108, 0.112)
    total = sum(widths) + 4 * 0.010
    x = row_x - total * 0.5
    for i, (width, height, rgb) in enumerate(zip(widths, book_heights, colors)):
        key = _solid(images, PREFIX + f"83_spine_{i}", (*rgb, 255))
        _book(
            mesh,
            (x + width * 0.5, row_y),
            width,
            0.232,
            height,
            0.0,
            key,
            src_key,
            values,
            source,
        )
        # Narrow lighter page bands and raised cloth ridges are actual book edges.
        mesh.box(
            x + 0.005,
            x + width - 0.005,
            row_y + 0.114,
            row_y + 0.124,
            height - 0.045,
            height - 0.035,
            pages,
        )
        x += width + 0.010

    _stack(
        mesh,
        (0.0985, -0.0035),
        (0.1472, 0.1025),
        0.2251,
        4,
        pages,
        src_key,
        values,
        source,
    )
    _stack(
        mesh,
        (0.1055, 0.3304),
        (0.1347, 0.1025),
        0.1852,
        4,
        pages,
        src_key,
        values,
        source,
    )


def _open_carton(
    mesh,
    center,
    half,
    body_height,
    thickness,
    cardboard,
    interior,
    source_key,
    values,
    source,
):
    cx, cy = center
    hx, hy = half
    t = thickness
    x0, x1, y0, y1 = cx - hx, cx + hx, cy - hy, cy + hy
    # One watertight hollow shell: exterior, cavity floor/walls and a finite folded rim.
    outer_bottom = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
    inner_floor = [
        (x0 + t, y0 + t, t),
        (x1 - t, y0 + t, t),
        (x1 - t, y1 - t, t),
        (x0 + t, y1 - t, t),
    ]
    mesh.face(outer_bottom[::-1], cardboard)
    mesh.face(inner_floor, interior)
    outer_top = [
        (x0, y0, body_height),
        (x1, y0, body_height),
        (x1, y1, body_height),
        (x0, y1, body_height),
    ]
    inner_top = [
        (x0 + t, y0 + t, body_height),
        (x1 - t, y0 + t, body_height),
        (x1 - t, y1 - t, body_height),
        (x0 + t, y1 - t, body_height),
    ]
    for i in range(4):
        j = (i + 1) % 4
        _face(
            mesh,
            [outer_bottom[i], outer_bottom[j], outer_top[j], outer_top[i]],
            cardboard,
            source_key,
            values,
            source,
        )
        _face(
            mesh,
            [inner_floor[i], inner_top[i], inner_top[j], inner_floor[j]],
            interior,
            source_key,
            values,
            source,
        )
        _face(
            mesh,
            [outer_top[i], outer_top[j], inner_top[j], inner_top[i]],
            cardboard,
            source_key,
            values,
            source,
        )


def _panel(mesh, quad, thickness, material, source_key, values, source):
    n = _normal(quad)
    length = math.sqrt(_dot(n, n))
    n = tuple(v / length for v in n)
    offset = tuple(v * thickness * 0.5 for v in n)
    front = [tuple(p[j] + offset[j] for j in range(3)) for p in quad]
    back = [tuple(p[j] - offset[j] for j in range(3)) for p in quad]
    _face(mesh, front, material, source_key, values, source)
    _face(mesh, back[::-1], material, source_key, values, source, False)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([front[i], back[i], back[j], front[j]], material)


def _body_84(mesh, images, name, values, source, src_key):
    cardboard = _sample(
        images, PREFIX + "84_cardboard", source, values, 68, 200, (151, 112, 75)
    )
    inside = _sample(
        images, PREFIX + "84_inside", source, values, 66, 218, (91, 74, 58)
    )
    pages = _sample(images, PREFIX + "84_pages", source, values, 38, 223, (55, 54, 53))
    cx, cy = (-0.2047, -0.0803)
    hx, hy = (0.1536, 0.3031)
    _open_carton(
        mesh,
        (cx, cy),
        (hx, hy),
        0.214,
        0.008,
        cardboard,
        inside,
        src_key,
        values,
        source,
    )
    # The visible open box has two folded flaps; shorter extensions keep them within the original silhouette.
    z = 0.214
    reach = 0.085
    _panel(
        mesh,
        [
            (cx - hx + 0.01, cy - hy, z),
            (cx + hx - 0.01, cy - hy, z),
            (cx + hx - 0.01, cy - hy - reach, z - 0.055),
            (cx - hx + 0.01, cy - hy - reach, z - 0.055),
        ],
        0.008,
        cardboard,
        src_key,
        values,
        source,
    )
    _panel(
        mesh,
        [
            (cx + hx, cy - hy + 0.01, z),
            (cx + hx, cy + hy - 0.01, z),
            (cx + hx + reach, cy + hy - 0.01, z - 0.06),
            (cx + hx + reach, cy - hy + 0.01, z - 0.06),
        ],
        0.008,
        cardboard,
        src_key,
        values,
        source,
    )

    # Five varied upright sleeves stand on the cavity floor; the most visible back flap remains open.
    cover_colors = (
        (135, 103, 70),
        (72, 75, 75),
        (187, 166, 125),
        (88, 94, 91),
        (119, 82, 56),
    )
    widths = (0.05, 0.055, 0.048, 0.052, 0.05)
    heights = (0.31, 0.335, 0.3592, 0.325, 0.302)
    bx = cx - 0.171
    by = cy - 0.26
    for i, (w, h, rgb) in enumerate(zip(widths, heights, cover_colors)):
        key = _solid(images, PREFIX + f"84_cover_{i}", (*rgb, 255))
        _book(
            mesh, (bx + w * 0.5, by), w, 0.135, h, 0.008, key, src_key, values, source
        )
        bx += w + 0.014

    # The source's separate low stack rests in front of the carton contents.
    _stack(
        mesh,
        (cx - 0.06, cy + 0.13),
        (0.153, 0.118),
        0.115,
        4,
        pages,
        src_key,
        values,
        source,
    )

    # This authored depth polygon is the visible leaning record/carton panel; a finite shell joins its lower edge to the packed contents.
    polygon = [
        (-0.0273, 0.1367, 0.1499),
        (-0.0273, 0.4961, 0.1691),
        (-0.0273, 0.3867, 0.3158),
        (-0.0273, 0.0429, 0.3030),
    ]
    _panel(mesh, polygon, 0.008, cardboard, src_key, values, source)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    if props != {
        "CustomName": "ESHF_recordDEC01",
        "IsMoveAble": "",
        "IsSurfaceOffset": "",
        "IsTableTop": "",
        "PickUpWeight": "10",
    }:
        raise ValueError(f"Unexpected source properties for {name}: {props}")
    if values[6:] != [128, 256] or image.size != tuple(values[2:4]):
        raise ValueError(f"Unexpected source packing for {name}: {values} {image.size}")
    source = image.convert("RGBA")
    src_key = PREFIX + name + "_source_surface"
    if src_key not in images:
        canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
        canvas.alpha_composite(source, (values[4], values[5]))
        base = (
            (48, 47, 46)
            if name.endswith("_82")
            else (61, 57, 51)
            if name.endswith("_83")
            else (145, 110, 75)
        )
        opaque = Image.alpha_composite(
            Image.new("RGBA", canvas.size, (*base, 255)), canvas
        )
        exposure = SOURCE_EXPOSURE[name[-2:]]
        opaque = (
            opaque.point(lambda channel: channel)
            if exposure == 1
            else Image.merge(
                "RGBA",
                tuple(
                    opaque.getchannel(index).point(
                        lambda value, e=exposure: min(255, round(value * e))
                    )
                    for index in range(3)
                )
                + (opaque.getchannel("A"),),
            )
        )
        images[src_key] = opaque
    mesh = Mesh()
    if name.endswith("_82"):
        _body_82(mesh, images, name, values, source, src_key)
        description = "Tabletop turntable console with a second upright vinyl, five-sleeve record stack, platter, tonearm and controls"
    elif name.endswith("_83"):
        _body_83(mesh, images, name, values, source, src_key)
        description = "Five upright record jackets, two layered sleeve stacks, and a rounded handled vessel on a supported pedestal"
    else:
        _body_84(mesh, images, name, values, source, src_key)
        description = "Open cardboard record carton with cavity, joined folded flaps, standing jacket contents and a grounded sleeve stack"
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return mesh, description
