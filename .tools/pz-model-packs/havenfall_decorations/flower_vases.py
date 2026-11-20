"""Finite tabletop vase and rooted flower arrangements for HavenFall sprites 117/118."""

import math

from PIL import Image

from model_geometry import Mesh

OWNER = "HavenFall"
PREFIX = "hfvase117_"
NAMES = {"HavenFall-decorate-01_117", "HavenFall-decorate-01_118"}
K = 78.383666

# Source-facing crop measurements are in the 128x256 canvas, not the trimmed pack crop.
VASE117_CENTER = (-0.060, -0.030)
VASE118_CENTER = (-0.020, -0.020)
VASE117_OUTER = [
    (0.000, 0.082),
    (0.012, 0.096),
    (0.040, 0.119),
    (0.105, 0.171),
    (0.180, 0.180),
    (0.235, 0.164),
    (0.285, 0.134),
    (0.318, 0.108),
    (0.330, 0.112),
    (0.342, 0.137),
]
VASE117_INNER = [
    (0.342, 0.108),
    (0.326, 0.093),
    (0.286, 0.083),
    (0.235, 0.076),
    (0.220, 0.0),
]
VASE118_OUTER = [
    (0.000, 0.046),
    (0.012, 0.050),
    (0.050, 0.053),
    (0.130, 0.055),
    (0.220, 0.054),
    (0.276, 0.056),
    (0.294, 0.060),
]
VASE118_INNER = [(0.294, 0.043), (0.278, 0.038), (0.235, 0.034), (0.214, 0.0)]


def _full_canvas(image, values):
    canvas = Image.new("RGBA", (int(values[6]), int(values[7])))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return canvas


def _project(point):
    x, y, z = point
    return 64.0 + 64.0 * (x - y), 224.0 + 32.0 * (x + y) - K * z


def _from_pixel(u, v, sum_xy):
    difference = (u - 64.0) / 64.0
    x = (sum_xy + difference) / 2.0
    y = (sum_xy - difference) / 2.0
    z = (224.0 + 32.0 * sum_xy - v) / K
    return x, y, z


def _unit(vector):
    length = math.sqrt(sum(value * value for value in vector))
    if length <= 1e-10:
        raise ValueError("zero-length orientation vector")
    return tuple(value / length for value in vector)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _add_face(mesh, points, material, uv, normal):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    actual = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    if sum(actual[i] * normal[i] for i in range(3)) < 0:
        mesh.face(list(reversed(points)), material, list(reversed(uv)))
    else:
        mesh.face(points, material, uv)


def _vase_mask(name, x, y, pixel):
    r, g, b, a = pixel
    if a < 24:
        return False
    if name.endswith("_117"):
        return 194 <= y <= 230 and 39 <= x <= 84 and not (g > r * 1.18 and g > b * 0.90)
    return (
        197 <= y <= 227
        and 58 <= x <= 78
        and not (b > r * 1.10 and r > g * 1.03)
        and not (g > r * 1.24 and g > b * 0.90)
    )


def _vase_texture(name, image, center, height, profile):
    width, tex_height = 128, 48
    source = image.convert("RGBA")
    source_px = source.load()
    mask_colors = [
        source_px[x, y][:3]
        for y in range(source.height)
        for x in range(source.width)
        if _vase_mask(name, x, y, source_px[x, y])
    ]
    if not mask_colors:
        raise ValueError(f"No source vase pixels identified for {name}")
    base = tuple(
        sorted(color[c] for color in mask_colors)[len(mask_colors) // 2]
        for c in range(3)
    )
    rows = {}
    for y in range(source.height):
        colors = [
            source_px[x, y][:3]
            for x in range(source.width)
            if _vase_mask(name, x, y, source_px[x, y])
        ]
        if colors:
            rows[y] = tuple(
                sorted(color[c] for color in colors)[len(colors) // 2] for c in range(3)
            )
    row_keys = sorted(rows)

    def radius_at(z):
        for (za, ra), (zb, rb) in zip(profile, profile[1:]):
            if za <= z <= zb:
                t = (z - za) / (zb - za)
                return ra + (rb - ra) * t
        return profile[0][1] if z < profile[0][0] else profile[-1][1]

    texture = Image.new("RGBA", (width, tex_height), (0, 0, 0, 255))
    pixels = texture.load()
    cx, cy = center
    for row in range(tex_height):
        z = height * (1.0 - row / (tex_height - 1))
        radius = radius_at(z)
        for column in range(width):
            angle = math.tau * column / width
            point = (cx + radius * math.cos(angle), cy + radius * math.sin(angle), z)
            sx, sy = _project(point)
            ix, iy = math.floor(sx + 0.5), math.floor(sy + 0.5)
            sample = (
                source_px[ix, iy]
                if 0 <= ix < source.width and 0 <= iy < source.height
                else (0, 0, 0, 0)
            )
            if (
                0 <= ix < source.width
                and 0 <= iy < source.height
                and _vase_mask(name, ix, iy, sample)
            ):
                color = sample[:3]
            else:
                source_y = (
                    min(row_keys, key=lambda q: abs(q - iy))
                    if row_keys
                    else source.height // 2
                )
                color = rows.get(source_y, base)
            pixels[column, row] = (*color, 255)
    return texture


def _lathe(mesh, center, outer, inner, vase_material, cavity_material, sides=16):
    cx, cy = center
    ztop = outer[-1][0]
    outer_rings = [
        [
            (
                cx + radius * math.cos(math.tau * i / sides),
                cy + radius * math.sin(math.tau * i / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, radius in outer
        if radius > 1e-8
    ]
    inner_rings = [
        [
            (
                cx + radius * math.cos(math.tau * i / sides),
                cy + radius * math.sin(math.tau * i / sides),
                z,
            )
            for i in range(sides)
        ]
        for z, radius in inner
        if radius > 1e-8
    ]
    profile = [point for point in outer if point[1] > 1e-8] + [
        point for point in inner if point[1] > 1e-8
    ]
    rings = outer_rings + inner_rings
    lip_index = len(outer_rings) - 1
    for ring_index, ((za, _), (zb, _)) in enumerate(zip(profile, profile[1:])):
        low, high = rings[ring_index], rings[ring_index + 1]
        inner_wall = ring_index > lip_index
        material = cavity_material if inner_wall else vase_material
        for i in range(sides):
            j = (i + 1) % sides
            angle = math.tau * (i + 0.5) / sides
            if ring_index == lip_index:
                # The annular lip faces upward into the open mouth.
                p = [low[i], low[j], high[j], high[i]]
                normal = (0, 0, 1)
            else:
                p = [low[i], low[j], high[j], high[i]]
                normal = (
                    (-1 if inner_wall else 1) * math.cos(angle),
                    (-1 if inner_wall else 1) * math.sin(angle),
                    0,
                )
            uv = [
                (i / sides, 1.0 - za / ztop),
                ((i + 1) / sides, 1.0 - za / ztop),
                ((i + 1) / sides, 1.0 - zb / ztop),
                (i / sides, 1.0 - zb / ztop),
            ]
            _add_face(mesh, p, material, uv, normal)

    bottom_center = (cx, cy, outer[0][0])
    bottom_ring = outer_rings[0]
    for i in range(sides):
        j = (i + 1) % sides
        _add_face(
            mesh,
            [bottom_center, bottom_ring[j], bottom_ring[i]],
            vase_material,
            [(0.5, 0.5), (0, 0), (1, 0)],
            (0, 0, -1),
        )

    inner_bottom_ring = inner_rings[-1]
    inner_center = (cx, cy, inner[-1][0])
    for i in range(sides):
        j = (i + 1) % sides
        _add_face(
            mesh,
            [inner_center, inner_bottom_ring[i], inner_bottom_ring[j]],
            cavity_material,
            [(0.5, 0.5), (0, 0), (1, 0)],
            (0, 0, 1),
        )


def _add_ellipsoid(mesh, center, axes, radii, material, sides=5, rings=3):
    cx, cy, cz = center
    long_axis = _unit(axes[0])
    width_axis = _unit(axes[1])
    normal_axis = _unit(
        (
            long_axis[1] * width_axis[2] - long_axis[2] * width_axis[1],
            long_axis[2] * width_axis[0] - long_axis[0] * width_axis[2],
            long_axis[0] * width_axis[1] - long_axis[1] * width_axis[0],
        )
    )
    unit = Mesh()
    unit.ellipsoid(0, 0, 0, *radii, material, sides=sides, rings=rings)
    for points, key, uv in unit.faces:
        mapped = []
        for x, y, z in points:
            mapped.append(
                (
                    cx + x * long_axis[0] + y * width_axis[0] + z * normal_axis[0],
                    cy + x * long_axis[1] + y * width_axis[1] + z * normal_axis[1],
                    cz + x * long_axis[2] + y * width_axis[2] + z * normal_axis[2],
                )
            )
        mesh.face(mapped, key, uv)


def _material(images, name, key, color):
    material = f"{PREFIX}{name.rsplit('_', 1)[1]}_{key}"
    if material not in images:
        images[material] = Image.new(
            "RGBA", (8, 8), tuple(int(v) for v in color) + (255,)
        )
    return material


def _median(pixels, fallback):
    if not pixels:
        return fallback
    return tuple(int(sorted(p[c] for p in pixels)[len(pixels) // 2]) for c in range(3))


def _palette(image, kind):
    pixels = list(image.convert("RGBA").getdata())
    if kind == "117":
        green = [
            p[:3]
            for p in pixels
            if p[3] >= 64
            and p[1] > p[0] * 1.12
            and p[1] > p[2] * 0.90
            and sum(p[:3]) / 3 < 150
        ]
        pale = [
            p[:3]
            for p in pixels
            if p[3] >= 64 and sum(p[:3]) / 3 > 145 and max(p[:3]) - min(p[:3]) < 95
        ]
        pink = [
            p[:3]
            for p in pixels
            if p[3] >= 64 and p[0] > p[1] * 1.20 and p[0] > p[2] * 1.08 and p[1] > 55
        ]
        dark = [
            p[:3]
            for p in pixels
            if p[3] >= 64 and sum(p[:3]) / 3 < 68 and p[1] < p[0] * 1.15
        ]
        return {
            "leaf": _median(green, (60, 85, 35)),
            "pale": _median(pale, (218, 213, 190)),
            "pink": _median(pink, (194, 106, 108)),
            "center": _median(dark, (67, 52, 40)),
            "stem": _median([p for p in green if sum(p) / 3 < 100], (45, 63, 29)),
        }
    green = [
        p[:3]
        for p in pixels
        if p[3] >= 64
        and p[1] > p[0] * 1.10
        and p[1] > p[2] * 0.90
        and sum(p[:3]) / 3 < 150
    ]
    purple = [
        p[:3]
        for p in pixels
        if p[3] >= 64
        and p[2] > p[0] * 1.02
        and p[0] > p[1] * 1.02
        and sum(p[:3]) / 3 > 60
    ]
    pale = [
        p[:3]
        for p in pixels
        if p[3] >= 64 and sum(p[:3]) / 3 > 150 and max(p[:3]) - min(p[:3]) < 90
    ]
    dark = [p[:3] for p in pixels if p[3] >= 64 and sum(p[:3]) / 3 < 68]
    return {
        "leaf": _median(green, (63, 83, 40)),
        "purple": _median(purple, (117, 105, 172)),
        "pale": _median(pale, (204, 197, 203)),
        "center": _median(dark, (53, 48, 57)),
        "stem": _median([p for p in green if sum(p) / 3 < 100], (44, 60, 35)),
    }


def _offset(color, factor):
    return tuple(max(0, min(255, round(c * factor))) for c in color)


def _flower_materials(images, name, palette, kind):
    if kind == "117":
        return {
            "pale": _material(
                images, name, "rose_pale", _offset(palette["pale"], 1.10)
            ),
            "cream": _material(
                images, name, "rose_cream", _offset(palette["pale"], 0.98)
            ),
            "pink": _material(
                images, name, "rose_pink", _offset(palette["pink"], 1.12)
            ),
            "pink_light": _material(
                images, name, "rose_pink_light", _offset(palette["pink"], 1.28)
            ),
            "center": _material(images, name, "rose_center", palette["center"]),
        }
    return {
        "purple": _material(
            images, name, "lilac_purple", _offset(palette["purple"], 1.20)
        ),
        "purple_light": _material(
            images, name, "lilac_pale", _offset(palette["pale"], 1.28)
        ),
        "center": _material(images, name, "lilac_center", palette["center"]),
    }


def _petal_rose(mesh, center, color, materials, count=5, scale=1.0):
    cx, cy, cz = center
    camera = _unit((0.6123724, 0.6123724, 0.5))
    right = _unit((1, -1, 0))
    up = _unit(_cross(right, camera))
    lobe_r = 0.028 * scale
    ring_r = 0.024 * scale
    for i in range(count):
        angle = math.tau * i / count
        radial = _unit(
            tuple(
                math.cos(angle) * right[j] + math.sin(angle) * up[j] for j in range(3)
            )
        )
        tangent = _unit(_cross(camera, radial))
        petal_center = tuple(center[j] + ring_r * radial[j] for j in range(3))
        key = color if i % 3 else ("pink_light" if color == "pink" else "cream")
        _add_ellipsoid(
            mesh,
            petal_center,
            (radial, tangent),
            (lobe_r, 0.022 * scale, 0.009 * scale),
            materials[key],
        )
    _add_ellipsoid(
        mesh,
        tuple(center[j] + camera[j] * 0.008 * scale for j in range(3)),
        (right, tuple(-v for v in up)),
        (0.014 * scale, 0.014 * scale, 0.008 * scale),
        materials["center"],
    )


def _lilac_floret(mesh, center, materials, scale=1.0):
    cx, cy, cz = center
    camera = _unit((0.6123724, 0.6123724, 0.5))
    right = _unit((1, -1, 0))
    up = _unit(_cross(right, camera))
    _add_ellipsoid(
        mesh,
        (cx, cy, cz),
        (right, tuple(-v for v in up)),
        (0.015 * scale, 0.015 * scale, 0.013 * scale),
        materials["center"],
        sides=4,
    )
    for i in range(4):
        angle = math.tau * i / 4
        axis = _unit(
            tuple(
                math.cos(angle) * right[j] + math.sin(angle) * up[j] for j in range(3)
            )
        )
        tangent = _unit(_cross(camera, axis))
        p = tuple(
            center[j] + 0.008 * scale * axis[j] + 0.003 * scale * camera[j]
            for j in range(3)
        )
        color = "purple_light" if i == 0 else "purple"
        _add_ellipsoid(
            mesh,
            p,
            (axis, tangent),
            (0.012 * scale, 0.009 * scale, 0.008 * scale),
            materials[color],
            sides=4,
        )


def _leaf(mesh, center, direction, material, length=0.048, width=0.018):
    camera = _unit((0.6123724, 0.6123724, 0.5))
    screen_right = _unit((1, -1, 0))
    screen_up = _unit(_cross(screen_right, camera))
    source_axis = _unit(direction)
    right_amount = sum(source_axis[j] * screen_right[j] for j in range(3))
    up_amount = sum(source_axis[j] * screen_up[j] for j in range(3))
    leaf_axis = _unit(
        tuple(
            right_amount * screen_right[j] + up_amount * screen_up[j] for j in range(3)
        )
    )
    width_axis = _unit(_cross(camera, leaf_axis))
    _add_ellipsoid(
        mesh, center, (leaf_axis, width_axis), (length / 2, width, 0.007), material
    )
    return leaf_axis


def _stem(mesh, start, end, material, radius=0.0046):
    mesh.segment(start, end, radius, material, sides=5)


def _nearest_on_segments(point, segments):
    best = None
    best_distance = float("inf")
    for a, b in segments:
        direction = tuple(b[i] - a[i] for i in range(3))
        den = sum(v * v for v in direction)
        t = max(
            0.0, min(1.0, sum((point[i] - a[i]) * direction[i] for i in range(3)) / den)
        )
        q = tuple(a[i] + t * direction[i] for i in range(3))
        distance = sum((point[i] - q[i]) ** 2 for i in range(3))
        if distance < best_distance:
            best, best_distance = q, distance
    return best


def _make_117(mesh, name, image, values, images):
    palette = _palette(image, "117")
    cx, cy = VASE117_CENTER
    vase = _vase_texture(
        name,
        _full_canvas(image, values),
        VASE117_CENTER,
        VASE117_OUTER[-1][0],
        VASE117_OUTER,
    )
    vase_key = f"{PREFIX}117_vase"
    images.setdefault(vase_key, vase)
    cavity = _material(images, name, "cavity", (30, 27, 25))
    foliage = _material(images, name, "leaf", _offset(palette["leaf"], 1.40))
    foliage_light = _material(
        images, name, "leaf_light", _offset(palette["leaf"], 1.55)
    )
    stem_color = _material(images, name, "stem", palette["stem"])
    colors = _flower_materials(images, name, palette, "117")
    _lathe(
        mesh, VASE117_CENTER, VASE117_OUTER, VASE117_INNER, vase_key, cavity, sides=16
    )

    # Source flower centers in the original full canvas. The stalks begin inside
    # the vessel so the bouquet is supported by the cavity rather than floating.
    root = (cx, cy, 0.217)
    bloom_specs = [
        (61, 184, -0.085, "pink", 1.26),
        (72, 183, -0.075, "pale", 1.16),
        (81, 181, -0.105, "pale", 1.12),
        (73, 170, -0.090, "cream", 0.92),
        (84, 171, -0.075, "pale", 0.84),
    ]
    segments = []
    for u, v, depth, color, scale in bloom_specs:
        point = _from_pixel(u, v, depth)
        underside = (point[0], point[1], point[2] - 0.006 * scale)
        _stem(mesh, root, underside, stem_color)
        segments.append((root, underside))
        _petal_rose(mesh, point, color, colors, count=5, scale=scale)

    # One small pale bud on the high source stem and three unopen buds on lateral sprigs.
    bud_specs = [
        (60, 158, -0.095, 0.018),
        (53, 171, -0.130, 0.014),
        (48, 179, -0.050, 0.012),
        (42, 168, -0.075, 0.009),
        (46, 173, -0.120, 0.008),
    ]
    bud_material = colors["cream"]
    for u, v, depth, radius in bud_specs:
        bud = _from_pixel(u, v, depth)
        _stem(
            mesh,
            root,
            (bud[0], bud[1], bud[2] - radius * 0.25),
            stem_color,
            radius=0.0038,
        )
        segments.append((root, (bud[0], bud[1], bud[2] - radius * 0.25)))
        _add_ellipsoid(
            mesh,
            bud,
            ((1, 0, 0), (0, 1, 0)),
            (radius, radius * 0.8, radius * 0.72),
            bud_material,
        )

    leaves = [
        (41, 168, -0.11, (-0.9, 0.25, 0.18), 0.055),
        (45, 174, -0.06, (-0.8, 0.35, 0.25), 0.050),
        (48, 178, -0.04, (-0.8, -0.5, 0.2), 0.050),
        (52, 170, -0.14, (-0.8, -0.4, 0.3), 0.045),
        (56, 166, -0.04, (-0.4, -0.9, 0.3), 0.045),
        (64, 169, -0.13, (0.6, -0.8, 0.2), 0.046),
        (67, 175, -0.02, (0.9, 0.4, 0.1), 0.043),
        (55, 185, -0.01, (-0.8, 0.4, 0.1), 0.040),
        (69, 190, -0.10, (0.8, 0.5, 0.2), 0.042),
        (77, 188, -0.02, (0.8, -0.2, 0.1), 0.040),
        (80, 191, -0.14, (0.9, 0.4, 0.1), 0.036),
        (59, 176, -0.17, (-0.8, -0.1, 0.1), 0.038),
        (52, 190, 0.08, (-0.9, -0.1, 0.2), 0.036),
        (55, 194, 0.10, (-0.4, 0.9, 0.2), 0.035),
        (60, 193, 0.12, (0.2, 0.9, 0.2), 0.038),
        (65, 194, 0.10, (0.9, 0.3, 0.2), 0.036),
        (70, 191, 0.08, (0.9, -0.4, 0.1), 0.037),
        (75, 188, 0.04, (0.9, 0.1, 0.2), 0.033),
        (57, 186, 0.08, (-0.6, -0.7, 0.2), 0.033),
        (68, 185, 0.08, (0.6, -0.7, 0.2), 0.033),
        (45, 184, 0.02, (-0.8, 0.7, 0.1), 0.050),
        (51, 180, 0.02, (-0.8, -0.4, 0.4), 0.045),
        (56, 178, 0.04, (0.1, 0.1, 0.9), 0.040),
        (63, 177, 0.04, (0.7, -0.7, 0.1), 0.040),
        (68, 179, 0.04, (0.8, -0.4, 0.3), 0.048),
        (76, 178, 0.02, (0.8, -0.7, 0.1), 0.050),
        (82, 184, 0.02, (0.8, 0.1, 0.3), 0.040),
        (54, 187, 0.10, (-0.7, 0.6, 0.2), 0.040),
        (61, 187, 0.08, (0.2, 0.5, 0.7), 0.040),
        (70, 186, 0.08, (0.7, -0.5, 0.4), 0.040),
        (49, 181, -0.02, (-0.8, 0.7, 0.2), 0.040),
        (53, 184, 0.04, (-0.7, 0.6, 0.3), 0.038),
        (57, 182, 0.06, (-0.3, 0.2, 0.9), 0.036),
        (64, 181, 0.02, (0.7, -0.7, 0.2), 0.040),
        (69, 183, 0.04, (0.8, -0.4, 0.3), 0.038),
        (73, 186, 0.02, (0.8, 0.2, 0.3), 0.036),
        (60, 191, 0.12, (-0.5, 0.7, 0.3), 0.036),
        (67, 190, 0.08, (0.7, -0.5, 0.4), 0.036),
    ]
    for index, (u, v, depth, direction, length) in enumerate(leaves):
        center = _from_pixel(u, v, depth)
        effective_length = length * 1.12
        axis = _leaf(
            mesh,
            center,
            direction,
            foliage_light if index % 4 == 0 else foliage,
            length=effective_length,
            width=0.022,
        )
        petiole = tuple(center[i] - axis[i] * effective_length * 0.40 for i in range(3))
        attach = _nearest_on_segments(petiole, segments)
        endpoint = tuple(
            center[i] + axis[i] * effective_length * 0.55 for i in range(3)
        )
        _stem(mesh, attach, petiole, stem_color, radius=0.0030)
        _stem(mesh, petiole, endpoint, stem_color, radius=0.0030)
        segments.extend(((attach, petiole), (petiole, endpoint)))


def _make_118(mesh, name, image, values, images):
    palette = _palette(image, "118")
    cx, cy = VASE118_CENTER
    vase = _vase_texture(
        name,
        _full_canvas(image, values),
        VASE118_CENTER,
        VASE118_OUTER[-1][0],
        VASE118_OUTER,
    )
    vase_key = f"{PREFIX}118_vase"
    images.setdefault(vase_key, vase)
    cavity = _material(images, name, "cavity", (38, 31, 30))
    foliage = _material(images, name, "leaf", _offset(palette["leaf"], 1.10))
    foliage_light = _material(
        images, name, "leaf_light", _offset(palette["leaf"], 1.28)
    )
    stem_color = _material(images, name, "stem", palette["stem"])
    colors = _flower_materials(images, name, palette, "118")
    _lathe(
        mesh, VASE118_CENTER, VASE118_OUTER, VASE118_INNER, vase_key, cavity, sides=14
    )

    root = (cx, cy, 0.214)
    cluster_specs = [
        (52, 185, -0.05, 0.92),
        (62, 188, -0.01, 0.82),
        (53, 176, -0.13, 0.72),
    ]
    segments = []
    for cluster_index, (u, v, depth, scale) in enumerate(cluster_specs):
        center = _from_pixel(u, v, depth)
        stem_end = (center[0], center[1], center[2] - 0.04 * scale)
        _stem(mesh, root, stem_end, stem_color, radius=0.0038)
        segments.append((root, stem_end))
        offsets = [
            (-5, -4, -0.02),
            (-2, -6, 0.00),
            (2, -5, 0.02),
            (5, -2, -0.01),
            (-5, 0, 0.02),
            (-1, 0, -0.01),
            (3, 0, 0.01),
            (5, 3, -0.02),
            (-3, 5, 0.00),
            (1, 5, 0.02),
            (-6, -2, 0.01),
            (0, 3, -0.01),
            (-7, 2, 0.00),
            (2, 7, -0.01),
        ]
        for florets, (du, dv, dz) in enumerate(offsets):
            floret = _from_pixel(u + du * scale, v + dv * scale, depth + dz)
            branch = (floret[0], floret[1], floret[2] - 0.004 * scale)
            _stem(mesh, stem_end, branch, stem_color, radius=0.0026)
            segments.append((stem_end, branch))
            _lilac_floret(mesh, floret, colors, scale=1.50 * scale)

    side_floret = _from_pixel(70, 181, -0.08)
    side_branch = (side_floret[0], side_floret[1], side_floret[2] - 0.004)
    side_attach = _nearest_on_segments(side_floret, segments)
    _stem(mesh, side_attach, side_branch, stem_color, radius=0.0026)
    segments.append((side_attach, side_branch))
    _lilac_floret(mesh, side_floret, colors, scale=0.82)

    # The source's tallest, sparse tip has a dark bud and one small leaf pair.
    tip = _from_pixel(60, 161, -0.05)
    _stem(mesh, root, (tip[0], tip[1], tip[2] - 0.005), stem_color, radius=0.0033)
    segments.append((root, (tip[0], tip[1], tip[2] - 0.005)))
    _add_ellipsoid(
        mesh, tip, ((1, 0, 0), (0, 1, 0)), (0.013, 0.009, 0.018), colors["purple"]
    )

    leaves = [
        (69, 176, -0.08, (0.8, 0.3, 0.4), 0.050),
        (75, 181, -0.02, (0.9, 0.3, 0.2), 0.046),
        (60, 168, -0.16, (-0.5, -0.8, 0.3), 0.038),
        (50, 190, 0.08, (-0.8, -0.3, 0.2), 0.032),
        (57, 193, 0.10, (-0.5, 0.8, 0.2), 0.031),
        (63, 192, 0.12, (0.6, 0.7, 0.2), 0.032),
        (70, 189, 0.06, (0.9, 0.2, 0.2), 0.030),
    ]
    for index, (u, v, depth, direction, length) in enumerate(leaves):
        center = _from_pixel(u, v, depth)
        effective_length = length * 1.12
        axis = _leaf(
            mesh,
            center,
            direction,
            foliage_light if index == 0 else foliage,
            length=effective_length,
            width=0.022,
        )
        petiole = tuple(center[i] - axis[i] * effective_length * 0.40 for i in range(3))
        attach = _nearest_on_segments(petiole, segments)
        endpoint = tuple(
            center[i] + axis[i] * effective_length * 0.55 for i in range(3)
        )
        _stem(mesh, attach, petiole, stem_color, radius=0.0027)
        _stem(mesh, petiole, endpoint, stem_color, radius=0.0027)
        segments.extend(((attach, petiole), (petiole, endpoint)))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    if props.get("CustomName") != "ESHF_flower vase":
        raise ValueError(f"Unexpected flower-vase metadata: {name}")
    if "IsSurfaceOffset" not in props or "IsTableTop" not in props:
        raise ValueError(f"Expected tabletop surface-offset flags: {name}")
    if tuple(values[6:8]) != (128, 256):
        raise ValueError(f"Unexpected source canvas size: {name} / {values[6:8]}")

    mesh = Mesh()
    if name.endswith("_117"):
        _make_117(mesh, name, image, values, images)
        description = "Rounded mottled gray urn with open lip, inserted stems, five rose heads, one high bud, and supported foliage"
    else:
        _make_118(mesh, name, image, values, images)
        description = "Narrow open cylindrical vase with inserted stems, three purple lilac clusters, high tip bud, and supported leaves"
    return mesh, description
