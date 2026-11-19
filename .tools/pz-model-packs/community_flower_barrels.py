"""Finite source-fitted wooden flower barrels and their distinct contents."""

import math
import hashlib

from PIL import Image

from model_geometry import Mesh


OWNER = "UnofficialMappersCommunityTilePack"
NAMES = {f"DylansGardenStuff01_{i}" for i in range(38, 43)}
PREFIX = "community_flower_barrels_"
TAU = math.tau
N_SIDES = 16

# measured from the barrel wood and planted silhouettes in each original crop
SHAPES = {
    "DylansGardenStuff01_38": {
        "center": (23.0, 59),
        "rim_y": 3,
        "width": 42,
        "bottom": 53,
        "hoops": (24, 45),
        "kind": "empty",
    },
    "DylansGardenStuff01_39": {
        "center": (37.0, 80),
        "rim_y": 47,
        "width": 42,
        "bottom": 80,
        "hoops": (61, 76),
        "kind": "lobed",
    },
    "DylansGardenStuff01_40": {
        "center": (31.5, 70),
        "rim_y": 43,
        "width": 44,
        "bottom": 70,
        "hoops": (54, 68),
        "kind": "flower",
    },
    "DylansGardenStuff01_41": {
        "center": (39.0, 85),
        "rim_y": 47,
        "width": 47,
        "bottom": 85,
        "hoops": (61, 81),
        "kind": "dense",
    },
    "DylansGardenStuff01_42": {
        "center": (24.0, 59),
        "rim_y": 3,
        "width": 44,
        "bottom": 53,
        "hoops": (24, 45),
        "kind": "soil",
    },
}


def _unit(vector):
    length = math.sqrt(sum(value * value for value in vector))
    return tuple(value / length for value in vector)


def _cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _oriented_face(mesh, points, material, expected, uv=None):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = _cross(ab, ac)
    if sum(normal[i] * expected[i] for i in range(3)) < 0:
        points = list(reversed(points))
        if uv is not None:
            uv = list(reversed(uv))
    mesh.face(points, material, uv)


def _wood_mask(image, shape):
    xcenter, _ = shape["center"]
    xmin = max(0, int(xcenter - shape["width"] * 0.65))
    xmax = min(image.width, int(xcenter + shape["width"] * 0.65) + 1)
    ymin = max(0, int(shape["rim_y"] + 2))
    ymax = min(image.height, int(shape["bottom"] + 1))
    mask = []
    rows = {}
    for y in range(ymin, ymax):
        xs = []
        for x in range(xmin, xmax):
            r, g, b, a = image.getpixel((x, y))
            if a > 120 and r > g * 1.08 and g > b * 1.03 and r > 34:
                xs.append(x)
                mask.append((x, y, (r, g, b)))
        if xs:
            rows[y] = xs
    if not mask:
        raise ValueError("No source barrel wood pixels found")
    return mask, rows


def _wood_texture(image, values, shape, center, radius, height, profile, exposure=1.0):
    mask, rows = _wood_mask(image, shape)
    colors = [c for x, y, c in mask]
    texture = Image.new("RGBA", (64, 64))
    known = []
    for py in range(64):
        z = 0.14 + 0.14 * py / 63
        for px in range(64):
            phase = (px % 16) / 15
            theta = 0.25 + 0.65 * (0.5 - 0.5 * math.cos(phase * math.tau))
            r = profile(z)
            x = center[0] + r * math.cos(theta)
            y = center[1] + r * math.sin(theta)
            u = int(64 + 64 * (x - y) - values[4])
            v = int(224 + 32 * (x + y) - 78.383666 * z - values[5])
            if not (0 <= u < image.width and 0 <= v < image.height):
                continue
            rr, g, b, aa = image.getpixel((u, v))
            if aa >= 128 and rr > g * 1.15 and g > b * 1.08 and rr > 40:
                shade = 0.65 + 0.35 * max(
                    0, 0.3 * math.cos(theta) + 0.4 * math.sin(theta)
                )
                texture.putpixel(
                    (px, py),
                    tuple(min(255, round(c * 0.8 / shade)) for c in (rr, g, b))
                    + (255,),
                )
                known.append((px, py))
    if not known:
        raise ValueError("No clean band-free source wood strip")
    from nearest_pixels import nearest_pixels

    near = nearest_pixels(known, 64, 64)
    for py in range(64):
        for px in range(64):
            if texture.getpixel((px, py))[3] == 0:
                texture.putpixel((px, py), texture.getpixel(near[py * 64 + px]))
    return texture, colors


def _palette(image, predicate, fallback, count=3):
    pixels = [
        pixel[:3]
        for pixel in image.getdata()
        if pixel[3] > 120 and predicate(pixel[:3])
    ]
    if not pixels:
        return [fallback] * count
    pixels.sort(key=lambda color: sum(color))
    return [
        pixels[min(len(pixels) - 1, int((index + 0.5) * len(pixels) / count))]
        for index in range(count)
    ]


def _add_materials(name, image, values, shape, center, radius, height, profile, images):
    prefix = PREFIX + name.rsplit("_", 1)[-1] + "_"
    wood_key = prefix + "wood"
    if wood_key not in images:
        wood, pixels = _wood_texture(
            image,
            values,
            shape,
            center,
            radius,
            height,
            profile,
            1.15 if shape["kind"] != "empty" else 1.0,
        )
        images[wood_key] = wood
        luminance = sorted(pixels, key=lambda color: sum(color))
        percentile = lambda q: luminance[
            min(len(luminance) - 1, int(q * (len(luminance) - 1)))
        ]
        names = {
            "rim": percentile(0.82),
            "inside": percentile(0.20),
            "base": percentile(0.12),
        }
        hoop = []
        xcenter = shape["center"][0]
        for band_y in shape["hoops"]:
            for y in range(max(0, band_y - 2), min(image.height, band_y + 3)):
                for x in range(
                    max(0, int(xcenter - shape["width"] * 0.65)),
                    min(image.width, int(xcenter + shape["width"] * 0.65)),
                ):
                    r, g, b, a = image.getpixel((x, y))
                    if a > 120 and max(r, g, b) < 100 and r >= g >= b * 0.75:
                        hoop.append((r, g, b))
        if hoop:
            names["iron"] = tuple(
                sorted(channel)[len(hoop) // 2] for channel in zip(*hoop)
            )
        else:
            names["iron"] = (43, 35, 30)
        for key, rgb in names.items():
            images[prefix + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
        soil = _palette(
            image, lambda c: c[0] < 105 and c[1] < 90 and c[2] < 72, (45, 38, 28), 3
        )[0]
        images[prefix + "soil"] = Image.new("RGBA", (1, 1), (*soil, 255))
        brown = _palette(
            image, lambda c: c[0] > c[1] * 1.1 and c[1] > c[2] * 1.05, (86, 53, 34), 3
        )
        greens = _palette(
            image, lambda c: c[1] > c[0] * 1.12 and c[1] > c[2] * 1.02, (53, 96, 55), 4
        )
        pinks = _palette(
            image,
            lambda c: c[0] > c[1] * 1.15 and c[2] > c[1] * 1.08,
            (174, 79, 121),
            3,
        )
        for key, rgb in zip(
            ("branch", "leaf_dark", "leaf_mid"), (brown[0], greens[0], greens[1])
        ):
            images[prefix + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
        for key, rgb in zip(("leaf_bright", "leaf_high"), greens[2:]):
            images[prefix + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
        for key, rgb in zip(("flower_dark", "flower_mid", "flower_light"), pinks):
            images[prefix + key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    return prefix


def _ring(cx, cy, radius, z, sides=N_SIDES):
    return [
        (
            cx + radius * math.cos(TAU * i / sides),
            cy + radius * math.sin(TAU * i / sides),
            z,
        )
        for i in range(sides)
    ]


def _radius(z, r=0.232, h=0.39):
    profile = [
        (0, r * 0.84),
        (h * 0.12, r * 0.91),
        (h * 0.43, r),
        (h * 0.76, r * 0.98),
        (h, r * 0.98),
    ]
    for (za, ra), (zb, rb) in zip(profile, profile[1:]):
        if z <= zb:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return profile[-1][1]


def _inner_radius(z):
    profile = [
        (0.035, 0.232 * 0.75),
        (0.21, 0.232 * 0.85),
        (0.39, 0.232 * 0.88),
        (0.45, 0.232 * 0.80),
    ]
    for (za, ra), (zb, rb) in zip(profile, profile[1:]):
        if z <= zb:
            return ra + (rb - ra) * (z - za) / (zb - za)
    return profile[-1][1]


def _barrel(mesh, c, radius, height, planted, shape):
    levels = [0, height * 0.12, height * 0.43, height * 0.76, height]
    outer = [_ring(c[0], c[1], _radius(z), z) for z in levels]
    for lower, upper in zip(outer, outer[1:]):
        for i in range(N_SIDES):
            j = (i + 1) % N_SIDES
            a = (i + 0.5) * TAU / N_SIDES
            _oriented_face(
                mesh,
                [lower[i], lower[j], upper[j], upper[i]],
                c["wood"],
                (math.cos(a), math.sin(a), 0),
                [
                    (i / N_SIDES, lower[i][2] / height),
                    (j / N_SIDES, lower[j][2] / height),
                    (j / N_SIDES, upper[j][2] / height),
                    (i / N_SIDES, upper[i][2] / height),
                ],
            )
    _oriented_face(mesh, outer[0], c["base"], (0, 0, -1))
    rim = _ring(c[0], c[1], 0.25, 0.45)
    inside = [_ring(c[0], c[1], _inner_radius(z), z) for z in (0.035, 0.21, 0.39, 0.45)]
    for i in range(N_SIDES):
        j = (i + 1) % N_SIDES
        a = (i + 0.5) * TAU / N_SIDES
        normal = (math.cos(a), math.sin(a), 0)
        _oriented_face(
            mesh, [outer[-1][i], outer[-1][j], rim[j], rim[i]], c["rim"], normal
        )
        _oriented_face(
            mesh, [rim[i], rim[j], inside[-1][j], inside[-1][i]], c["rim"], (0, 0, 1)
        )
        for lower, upper in zip(inside, inside[1:]):
            _oriented_face(
                mesh,
                [lower[i], upper[i], upper[j], lower[j]],
                c["inside"],
                tuple(-v for v in normal),
            )
    _oriented_face(mesh, inside[0], c["inside"], (0, 0, 1))
    for z in (0.106, 0.330):
        _band(mesh, c[0], c[1], z, 0.030, 0.006, c["iron"])
    if shape["kind"] in ("empty", "soil"):
        for side in (-1, 1):
            _handle(mesh, c[0] + side * 0.239, c[1] - 0.025, height + 0.080, c["rim"])
    if planted:
        zs = (0.033, 0.21, 0.39, 0.42)
        soil = [_ring(c[0], c[1], _inner_radius(max(0.035, z)) + 0.001, z) for z in zs]
        _oriented_face(mesh, soil[0], c["soil"], (0, 0, -1))
        _oriented_face(mesh, soil[-1], c["soil"], (0, 0, 1))
        for lower, upper in zip(soil, soil[1:]):
            for i in range(N_SIDES):
                j = (i + 1) % N_SIDES
                a = (i + 0.5) * TAU / N_SIDES
                _oriented_face(
                    mesh,
                    [lower[i], lower[j], upper[j], upper[i]],
                    c["soil"],
                    (math.cos(a), math.sin(a), 0),
                )


def _band(mesh, cx, cy, z, width, thickness, material):
    z0, z1 = z - width / 2, z + width / 2
    inner0 = _ring(cx, cy, _radius(z0) - thickness * 0.35, z0)
    inner1 = _ring(cx, cy, _radius(z1) - thickness * 0.35, z1)
    outer0 = _ring(cx, cy, _radius(z0) + thickness * 0.65, z0)
    outer1 = _ring(cx, cy, _radius(z1) + thickness * 0.65, z1)
    for i in range(N_SIDES):
        j = (i + 1) % N_SIDES
        a = (i + 0.5) * TAU / N_SIDES
        radial = (math.cos(a), math.sin(a), 0)
        _oriented_face(
            mesh, [outer0[i], outer0[j], outer1[j], outer1[i]], material, radial
        )
        _oriented_face(
            mesh,
            [inner1[i], inner1[j], inner0[j], inner0[i]],
            material,
            tuple(-v for v in radial),
        )
        _oriented_face(
            mesh, [outer1[i], outer1[j], inner1[j], inner1[i]], material, (0, 0, 1)
        )
        _oriented_face(
            mesh, [inner0[i], inner0[j], outer0[j], outer0[i]], material, (0, 0, -1)
        )


def _handle(mesh, x, y, z, material):
    sides = 10
    rings = {}
    for side in (-1, 1):
        for kind, ry, rz in (("outer", 0.032, 0.065), ("inner", 0.014, 0.022)):
            rings[side, kind] = [
                (
                    x + side * 0.006,
                    y + ry * math.cos(TAU * i / sides),
                    z + rz * math.sin(TAU * i / sides),
                )
                for i in range(sides)
            ]
    for i in range(sides):
        j = (i + 1) % sides
        a = (i + 0.5) * TAU / sides
        n = (0, math.cos(a), math.sin(a))
        a0, a1 = rings[-1, "outer"], rings[1, "outer"]
        b0, b1 = rings[-1, "inner"], rings[1, "inner"]
        _oriented_face(mesh, [a0[i], a0[j], a1[j], a1[i]], material, n)
        _oriented_face(
            mesh, [b1[i], b1[j], b0[j], b0[i]], material, tuple(-v for v in n)
        )
        _oriented_face(mesh, [a1[i], a1[j], b1[j], b1[i]], material, (1, 0, 0))
        _oriented_face(mesh, [a0[i], b0[i], b0[j], a0[j]], material, (-1, 0, 0))


def _leaf(
    mesh,
    base,
    angle,
    length,
    width,
    tilt,
    material,
    vein=None,
    lobed=False,
    compact=False,
):
    direction = _unit(
        (
            math.cos(angle) * math.cos(tilt),
            math.sin(angle) * math.cos(tilt),
            math.sin(tilt),
        )
    )
    side = (-math.sin(angle), math.cos(angle), 0.0)
    normal = _unit(_cross(direction, side))
    ts = (
        (0.0, 0.5, 1.0)
        if compact
        else (0.0, 0.25, 0.5, 0.75, 1.0) if lobed else (0.0, 1 / 3, 2 / 3, 1.0)
    )
    widths = (
        (0.08, 0.92, 0.08)
        if compact
        else (0.04, 0.40, 0.23, 0.39, 0.04) if lobed else (0.04, 0.72, 0.68, 0.04)
    )
    centers, left, right, underside, back_left, back_right = [], [], [], [], [], []
    for t, frac in zip(ts, widths):
        center = tuple(
            base[k]
            + direction[k] * length * t
            + normal[k] * (0.018 * math.sin(math.pi * t))
            for k in range(3)
        )
        half = width * frac
        centers.append(center)
        left.append(
            tuple(center[k] + side[k] * half - normal[k] * 0.006 for k in range(3))
        )
        right.append(
            tuple(center[k] - side[k] * half - normal[k] * 0.006 for k in range(3))
        )
        underside.append(tuple(center[k] - normal[k] * 0.012 for k in range(3)))
        back_left.append(
            tuple(center[k] + side[k] * half - normal[k] * 0.012 for k in range(3))
        )
        back_right.append(
            tuple(center[k] - side[k] * half - normal[k] * 0.012 for k in range(3))
        )
    for i in range(len(ts) - 1):
        _oriented_face(mesh, [centers[i], left[i], left[i + 1]], material, normal)
        _oriented_face(
            mesh, [centers[i], left[i + 1], centers[i + 1]], material, normal
        )
        _oriented_face(
            mesh, [centers[i], centers[i + 1], right[i + 1]], material, normal
        )
        _oriented_face(mesh, [centers[i], right[i + 1], right[i]], material, normal)
        _oriented_face(
            mesh,
            [underside[i], underside[i + 1], back_left[i + 1]],
            material,
            tuple(-v for v in normal),
        )
        _oriented_face(
            mesh,
            [underside[i], back_left[i + 1], back_left[i]],
            material,
            tuple(-v for v in normal),
        )
        _oriented_face(
            mesh,
            [underside[i], back_right[i + 1], underside[i + 1]],
            material,
            tuple(-v for v in normal),
        )
        _oriented_face(
            mesh,
            [underside[i], back_right[i], back_right[i + 1]],
            material,
            tuple(-v for v in normal),
        )
    for i in range(len(ts) - 1):
        left_side = tuple(side[k] - normal[k] * 0.25 for k in range(3))
        right_side = tuple(-side[k] - normal[k] * 0.25 for k in range(3))
        _oriented_face(
            mesh, [left[i], back_left[i], back_left[i + 1]], material, left_side
        )
        _oriented_face(
            mesh, [left[i], back_left[i + 1], left[i + 1]], material, left_side
        )
        _oriented_face(
            mesh, [right[i], right[i + 1], back_right[i + 1]], material, right_side
        )
        _oriented_face(
            mesh, [right[i], back_right[i + 1], back_right[i]], material, right_side
        )
    root_cap = tuple(-direction[k] for k in range(3))
    tip_cap = tuple(direction[k] for k in range(3))
    _oriented_face(mesh, [centers[0], left[0], back_left[0]], material, root_cap)
    _oriented_face(mesh, [centers[0], back_left[0], underside[0]], material, root_cap)
    _oriented_face(mesh, [centers[0], underside[0], back_right[0]], material, root_cap)
    _oriented_face(mesh, [centers[0], back_right[0], right[0]], material, root_cap)
    _oriented_face(mesh, [centers[-1], back_left[-1], left[-1]], material, tip_cap)
    _oriented_face(mesh, [centers[-1], underside[-1], back_left[-1]], material, tip_cap)
    _oriented_face(
        mesh, [centers[-1], back_right[-1], underside[-1]], material, tip_cap
    )
    _oriented_face(mesh, [centers[-1], right[-1], back_right[-1]], material, tip_cap)


def _ear_triangles(poly):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
    ids = list(range(len(poly)))
    if area < 0:
        ids.reverse()

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    result = []
    while len(ids) > 3:
        for j in range(len(ids)):
            a, b, c = ids[j - 1], ids[j], ids[(j + 1) % len(ids)]
            if cross(poly[a], poly[b], poly[c]) <= 1e-9:
                continue
            if any(
                min(
                    cross(poly[a], poly[b], poly[k]),
                    cross(poly[b], poly[c], poly[k]),
                    cross(poly[c], poly[a], poly[k]),
                )
                >= -1e-9
                for k in ids
                if k not in (a, b, c)
            ):
                continue
            result.append((a, b, c))
            ids.pop(j)
            break
        else:
            raise ValueError("Non-simple source leaf outline")
    result.append(tuple(ids))
    return result


def _plant_lobed(mesh, c, radius, height, keys):
    import numpy as np

    outlines = [
        (
            [
                (40, 164),
                (39, 162),
                (40, 160),
                (41, 155),
                (44, 157),
                (46, 159),
                (48, 155),
                (50, 157),
                (50, 160),
                (53, 162),
                (50, 164),
                (45, 164),
            ],
            (50, 163),
        ),
        (
            [
                (55, 164),
                (55, 157),
                (58, 157),
                (60, 154),
                (61, 156),
                (61, 162),
                (64, 158),
                (66, 160),
                (64, 163),
                (67, 166),
                (65, 168),
                (60, 168),
                (57, 166),
            ],
            (65, 167),
        ),
        (
            [
                (74, 167),
                (74, 160),
                (78, 159),
                (80, 156),
                (81, 160),
                (80, 163),
                (83, 161),
                (83, 166),
                (87, 168),
                (84, 171),
                (79, 170),
            ],
            (82, 169),
        ),
        (
            [
                (38, 178),
                (36, 176),
                (39, 175),
                (40, 168),
                (44, 170),
                (47, 171),
                (50, 166),
                (51, 170),
                (50, 176),
                (46, 179),
                (41, 179),
            ],
            (48, 177),
        ),
        (
            [
                (56, 179),
                (54, 176),
                (56, 173),
                (59, 176),
                (61, 173),
                (62, 170),
                (65, 173),
                (67, 172),
                (68, 175),
                (66, 180),
                (64, 183),
                (60, 181),
            ],
            (63, 181),
        ),
        (
            [
                (76, 181),
                (74, 176),
                (78, 175),
                (79, 172),
                (82, 173),
                (86, 173),
                (89, 175),
                (85, 178),
                (87, 183),
                (84, 184),
                (82, 180),
                (79, 183),
            ],
            (81, 180),
        ),
        (
            [
                (29, 185),
                (27, 182),
                (29, 181),
                (36, 181),
                (38, 180),
                (40, 183),
                (42, 185),
                (39, 189),
                (38, 192),
                (35, 190),
                (35, 187),
                (30, 188),
            ],
            (40, 185),
        ),
        (
            [
                (43, 187),
                (42, 183),
                (47, 184),
                (50, 186),
                (53, 186),
                (51, 190),
                (47, 191),
            ],
            (50, 188),
        ),
        (
            [
                (90, 187),
                (89, 183),
                (91, 180),
                (97, 179),
                (98, 181),
                (95, 182),
                (97, 184),
                (100, 184),
                (98, 186),
                (94, 186),
                (92, 189),
            ],
            (91, 185),
        ),
        (
            [
                (39, 198),
                (40, 194),
                (44, 191),
                (49, 189),
                (53, 191),
                (58, 190),
                (58, 194),
                (56, 195),
                (52, 195),
                (53, 199),
                (49, 200),
                (48, 197),
                (45, 197),
                (40, 201),
            ],
            (50, 192),
        ),
        (
            [
                (60, 201),
                (59, 197),
                (61, 194),
                (60, 190),
                (64, 190),
                (65, 188),
                (67, 191),
                (68, 196),
                (70, 195),
                (70, 200),
                (68, 204),
                (64, 206),
                (63, 208),
            ],
            (65, 194),
        ),
        (
            [
                (78, 200),
                (74, 198),
                (76, 195),
                (78, 195),
                (80, 191),
                (82, 190),
                (83, 193),
                (88, 194),
                (87, 197),
                (84, 198),
                (83, 201),
            ],
            (82, 194),
        ),
        (
            [
                (90, 201),
                (90, 196),
                (94, 194),
                (94, 193),
                (98, 195),
                (99, 196),
                (97, 198),
                (96, 199),
                (96, 201),
                (94, 199),
            ],
            (91, 198),
        ),
    ]
    profile = [
        (0, 0),
        (0.15, -0.2),
        (0.2, -0.8),
        (0.5, -0.55),
        (0.8, -0.8),
        (0.72, -0.24),
        (1, 0),
        (0.72, 0.24),
        (0.8, 0.8),
        (0.5, 0.55),
        (0.2, 0.8),
        (0.15, 0.2),
    ]
    for ring in range(3):
        for j in range(8):
            angle = j * TAU / 8 + ring * 0.43
            tilt = (-0.20, 0.30, 0.65)[ring]
            length = 0.20 + ((j * 3) % 4) * 0.012
            width = 0.105
            direction = np.array(
                (
                    math.cos(angle) * math.cos(tilt),
                    math.sin(angle) * math.cos(tilt),
                    math.sin(tilt),
                )
            )
            side = np.array((-math.sin(angle), math.cos(angle), 0))
            normal = np.cross(direction, side)
            base = np.array((c[0] - 0.04, c[1] - 0.04, 0.48 + ring * 0.115))
            middle = np.array(
                [base + direction * x * length + side * y * width for x, y in profile]
            )
            front = middle + normal * 0.003
            back = middle - normal * 0.003
            for tri in _ear_triangles(profile):
                _oriented_face(
                    mesh, [tuple(front[k]) for k in tri], keys[(j + ring) % 2], normal
                )
                _oriented_face(
                    mesh, [tuple(back[k]) for k in tri], keys[(j + ring) % 2], -normal
                )
            signed = sum(
                float(np.cross(middle[k], middle[(k + 1) % len(profile)]) @ normal)
                for k in range(len(profile))
            )
            for k in range(len(profile)):
                l = (k + 1) % len(profile)
                expected = np.cross(middle[l] - middle[k], normal)
                if signed < 0:
                    expected = -expected
                _oriented_face(
                    mesh,
                    [tuple(front[k]), tuple(front[l]), tuple(back[l]), tuple(back[k])],
                    keys[(j + ring) % 2],
                    expected,
                )
            mesh.segment(
                (c[0], c[1], 0.40),
                tuple(base + direction * 0.015),
                0.003,
                c["branch"],
                6,
            )
    for i, (poly, base_uv) in enumerate(outlines):
        uv = np.mean(poly, axis=0)
        depth = (uv[1] - 180) / 180
        normal = np.array(
            _unit(
                (
                    0.61 + 0.28 * math.sin(i * 1.8),
                    0.61 + 0.28 * math.cos(i * 1.9),
                    0.5 + 0.24 * math.sin(i * 2.1),
                )
            )
        )
        x = c[0] + depth
        y = c[1] + depth
        z = (224 + 32 * (x + y) - uv[1]) / 78.383666
        reference = np.array((x, y, z))
        matrix = np.array(((64, -64, 0), (32, 32, -78.383666), normal))
        inverse = np.linalg.inv(matrix)

        def point(uv):
            return inverse @ np.array(
                (uv[0] - 64, uv[1] - 224, float(normal @ reference))
            )

        middle = np.array([point(q) for q in poly])
        front = middle + normal * 0.003
        back = middle - normal * 0.003
        material = keys[(i * 3 + i // 4) % len(keys)]
        for tri in _ear_triangles(poly):
            _oriented_face(mesh, [tuple(front[k]) for k in tri], material, normal)
            _oriented_face(mesh, [tuple(back[k]) for k in tri], material, -normal)
        signed = sum(
            float(np.cross(middle[j], middle[(j + 1) % len(poly)]) @ normal)
            for j in range(len(poly))
        )
        for j in range(len(poly)):
            k = (j + 1) % len(poly)
            edge = middle[k] - middle[j]
            expected = np.cross(edge, normal)
            if signed < 0:
                expected = -expected
            _oriented_face(
                mesh,
                [tuple(front[j]), tuple(front[k]), tuple(back[k]), tuple(back[j])],
                material,
                expected,
            )
        tip = point(base_uv)
        tip = tip + 0.04 * (middle.mean(0) - tip)
        root = (c[0], c[1], 0.40)
        mesh.segment(root, tuple(tip), 0.003, c["branch"], 6)


def _plant_dense(mesh, c, radius, top_z, keys):
    root = (c[0], c[1])
    soil_z = c["barrel_height"] - 0.035
    core_bottom = c["barrel_height"] - 0.05
    core_top = top_z - 0.015
    core_z = (core_bottom + core_top) * 0.5
    core_radius = radius * 0.74
    core_half_height = max(0.06, (core_top - core_bottom) * 0.54)
    mesh.ellipsoid(
        root[0],
        root[1],
        core_z,
        core_radius,
        core_radius,
        core_half_height,
        keys[0],
        12,
        6,
    )
    count = 120
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(count):
        fraction = (i + 0.5) / count
        vertical = 1 - 2 * fraction
        around = golden * i
        transverse = math.sqrt(max(0, 1 - vertical * vertical))
        nx = transverse * math.cos(around)
        ny = transverse * math.sin(around)
        bx = root[0] + nx * core_radius * 0.90
        by = root[1] + ny * core_radius * 0.90
        base = (bx, by, core_z + core_half_height * vertical * 0.91)
        length = radius * (0.27 + 0.04 * (i % 4))
        leaf_angle = math.atan2(ny, nx) + 0.10 * math.sin(i * 2.17)
        tilt = math.atan2(
            vertical * core_half_height,
            max(0.01, math.sqrt(nx * nx + ny * ny) * core_radius),
        )
        material = keys[(i * 3 + i // 7) % len(keys)]
        _leaf(
            mesh,
            base,
            leaf_angle,
            length,
            length * 0.52,
            tilt,
            material,
            None,
            False,
            True,
        )


def _bud(mesh, origin, normal, material, center_material, phase, scale=1.0):
    u = _unit(_cross(normal, (0, 0, 1) if abs(normal[2]) < 0.95 else (0, 1, 0)))
    v = _cross(normal, u)

    def world(x, y, z):
        return tuple(
            origin[k] + scale * (u[k] * x + v[k] * y + normal[k] * z) for k in range(3)
        )

    lower = [
        world(
            0.012 * math.cos(phase + i * TAU / 5),
            0.012 * math.sin(phase + i * TAU / 5),
            -0.035,
        )
        for i in range(5)
    ]
    upper = []
    for i in range(15):
        a = phase + i * TAU / 15
        r = 0.035 if i % 3 == 0 else 0.052
        z = -0.012 if i % 3 == 0 else 0.002
        upper.append(world(r * math.cos(a), r * math.sin(a), z))
    for i in range(5):
        j = (i + 1) % 5
        k = 3 * i
        expected = tuple(
            u[t] * math.cos(phase + (i + 0.5) * TAU / 5)
            + v[t] * math.sin(phase + (i + 0.5) * TAU / 5)
            for t in range(3)
        )
        faces = [
            [lower[i], upper[k], upper[(k + 1) % 15]],
            [lower[i], upper[(k + 1) % 15], lower[j]],
            [lower[j], upper[(k + 1) % 15], upper[(k + 2) % 15]],
            [lower[j], upper[(k + 2) % 15], upper[(k + 3) % 15]],
        ]
        for face in faces:
            _oriented_face(mesh, face, material, expected)
    for i in range(1, 4):
        _oriented_face(
            mesh,
            [lower[0], lower[i + 1], lower[i]],
            material,
            tuple(-n for n in normal),
        )
    middle = world(0, 0, 0.003)
    for i in range(15):
        _oriented_face(mesh, [middle, upper[i], upper[(i + 1) % 15]], material, normal)
    base = [
        world(
            0.006 * math.cos(phase + i * TAU / 3),
            0.006 * math.sin(phase + i * TAU / 3),
            -0.005,
        )
        for i in range(3)
    ]
    tip = world(0, 0, 0.009)
    _oriented_face(mesh, base, center_material, tuple(-n for n in normal))
    for i in range(3):
        angle = phase + (i + 0.5) * TAU / 3
        expected = tuple(
            u[t] * math.cos(angle) + v[t] * math.sin(angle) + normal[t] * 0.4
            for t in range(3)
        )
        _oriented_face(
            mesh, [base[i], base[(i + 1) % 3], tip], center_material, expected
        )


def _plant_flowers(mesh, c, radius, top_z, keys, green_keys):
    rx = radius * 0.88
    rz = 0.185
    cz = top_z - 0.276
    golden = math.pi * (3 - math.sqrt(5))
    mesh.ellipsoid(c[0], c[1], cz, rx, rx, rz, green_keys[0], 12, 6)
    for i in range(80):
        nz = 1 - 2 * (i + 0.5) / 80
        a = golden * i
        rr = math.sqrt(1 - nz * nz)
        nx = rr * math.cos(a)
        ny = rr * math.sin(a)
        normal = _unit((nx / rx, ny / rx, nz / rz))
        origin = tuple(
            (c[0] + rx * nx, c[1] + rx * ny, cz + rz * nz)[k] + normal[k] * 0.012
            for k in range(3)
        )
        _bud(
            mesh,
            origin,
            normal,
            keys[(i * 7 + i // 9) % len(keys)],
            keys[0].replace("flower_dark", "flower_center"),
            i * 0.73,
        )
    for i in range(8):
        a = TAU * i / 8 + 0.1
        base = (c[0] + 0.02 * math.cos(a), c[1] + 0.02 * math.sin(a), 0.43)
        _leaf(
            mesh,
            base,
            a,
            radius * 0.64,
            radius * 0.22,
            0.24,
            green_keys[i % len(green_keys)],
            None,
            False,
            True,
        )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or name not in NAMES:
        return None
    expected = SOURCE[name]
    original_props = {
        k: v
        for k, v in props.items()
        if k not in {"_GridCells", "_GridBounds", "_StandingPlaneFixed"}
    }
    if (
        original_props != expected["properties"]
        or list(values) != expected["values"]
        or image.mode != "RGBA"
        or hashlib.sha256(image.tobytes()).hexdigest() != expected["rgba_sha256"]
    ):
        raise ValueError(f"Unexpected original flower barrel: {name}")
    offsets = {38: (0, 0), 39: (1, 0), 40: (-6, 1), 41: (-2, 1), 42: (-3, -1)}
    du, dv = offsets[int(name.rsplit("_", 1)[1])]
    radius = 0.232
    barrel_height = 0.39
    cx, cy = 0.02734375 + (du / 64 + dv / 32) / 2, 0.06640625 + (dv / 32 - du / 64) / 2
    center = (cx, cy)
    sum_xy = cx + cy
    shape = dict(
        SHAPES[name],
        center=(61.5 + du - values[4], 236 + dv - values[5]),
        bottom=236 + dv - values[5],
        width=42,
        barrel_height=barrel_height,
        radius=radius,
        source_center=center,
    )

    def profile(z):
        return _radius(z, radius, barrel_height)

    prefix = _add_materials(
        name, image, values, shape, center, radius, barrel_height, profile, images
    )
    key = lambda part: prefix + part
    mesh = Mesh()
    c = {
        0: center[0],
        1: center[1],
        "barrel_height": barrel_height,
        "barrel_radius": radius,
        "wood": key("wood"),
        "rim": key("rim"),
        "inside": key("inside"),
        "base": key("base"),
        "iron": key("iron"),
        "soil": key("soil"),
        "branch": key("branch"),
    }
    planted = shape["kind"] != "empty"
    _barrel(mesh, c, radius, barrel_height, planted, shape)
    if shape["kind"] == "lobed":
        max_z = (
            224
            + 32 * (sum_xy - math.sqrt(2) * (shape["width"] / (128 * math.sqrt(2))))
            - values[5]
            - 0
        ) / 78.383666
        max_z += 0.05
        keys = [key(k) for k in ("leaf_dark", "leaf_mid", "leaf_bright", "leaf_high")]
        _plant_lobed(mesh, c, 0.39, max_z, keys)
    elif shape["kind"] == "dense":
        plant_radius = 0.30
        max_z = (
            224 + 32 * (sum_xy - math.sqrt(2) * plant_radius) - values[5]
        ) / 78.383666
        max_z += 0.05
        keys = [key(k) for k in ("leaf_dark", "leaf_mid", "leaf_bright", "leaf_high")]
        _plant_dense(mesh, c, plant_radius, max_z, keys)
    elif shape["kind"] == "flower":
        plant_radius = 45 / (128 * math.sqrt(2))
        max_z = (
            224 + 32 * (sum_xy - math.sqrt(2) * plant_radius) - values[5] - 1
        ) / 78.383666
        max_z += 0.143
        keys = [key(k) for k in ("flower_dark", "flower_mid", "flower_light")]
        gold = [
            p[:3]
            for y in range(min(43, image.height))
            for x in range(image.width)
            if (p := image.getpixel((x, y)))[3] >= 128
            and p[0] > 180
            and p[1] > 120
            and p[2] < p[1] * 0.98
        ]
        if not gold:
            raise ValueError("Missing original flower centre pixels")
        images[key("flower_center")] = Image.new(
            "RGBA",
            (1, 1),
            tuple(sorted(c)[len(gold) // 2] for c in zip(*gold)) + (255,),
        )
        green_keys = [
            key(k) for k in ("leaf_dark", "leaf_mid", "leaf_bright", "leaf_high")
        ]
        _plant_flowers(mesh, c, plant_radius, max_z, keys, green_keys)

    mesh.smooth({key("wood"), key("iron")})
    from projected_solid_finish import finish_source_surfaces

    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))
    observed = []
    camera = (0.6123724357, 0.6123724357, 0.5)
    for points, material, uv in mesh.faces:
        n = _cross(
            tuple(points[1][j] - points[0][j] for j in range(3)),
            tuple(points[2][j] - points[0][j] for j in range(3)),
        )
        role = material[len(prefix) :]
        if sum(n[j] * camera[j] for j in range(3)) > 0:
            alias = (
                "leaf_front"
                if role.startswith("leaf_")
                else (
                    "flower_front"
                    if role in {"flower_dark", "flower_mid", "flower_light"}
                    else None
                )
            )
            if alias:
                images[key(alias)] = images[
                    key("leaf_mid" if alias == "leaf_front" else "flower_mid")
                ]
                material = key(alias)
        observed.append((points, material, uv))
    mesh.faces = observed
    finish_source_surfaces(
        mesh,
        canvas,
        images,
        prefix + "finish_",
        accept_source_pixel=_own_finish,
        uniform_materials={key("iron")},
    )
    mesh.faces = [
        (
            ps,
            material,
            [(0.5, 0.5)] * len(ps) if images[material].size == (1, 1) else uv,
        )
        for ps, material, uv in mesh.faces
    ]
    return (
        mesh,
        f"Open source-shaped wooden barrel ({'empty' if not planted else shape['kind']+' planted'}) with stave body, inner cavity, two iron hoops, rim and supported contents",
    )


def _own_finish(key, pixel):
    key = key.replace(PREFIX, "")
    r, g, b, a = pixel
    if a < 128:
        return False
    if "iron" in key:
        return max(r, g, b) < 100 and max(r, g, b) - min(r, g, b) < 35
    if "flower_center" in key:
        return r > 170 and g > 110 and b < g * 0.98
    if any(
        v in key for v in ("flower_dark", "flower_mid", "flower_light", "flower_front")
    ):
        return r > g * 1.08 and b > g * 1.02
    if "leaf" in key:
        return g > r * 0.98 and g > b * 0.98
    if "soil" in key:
        return r > g * 1.02 and g > b * 1.03
    return r > g * 1.12 and g > b * 1.05 and r > 35


SOURCE = {
    "DylansGardenStuff01_38": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Flower Barrel",
            "IsLow": "",
            "IsMoveAble": "",
            "Material": "Wood",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [970, 250, 47, 60, 39, 177, 128, 256],
        "rgba_sha256": "a17480e7aaa2376a00c9f3bb8c1dfec34b6e6b7a1b4207cde5b2e7ee4932b107",
    },
    "DylansGardenStuff01_39": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Flower Barrel",
            "IsLow": "",
            "IsMoveAble": "",
            "Material": "Wood",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [706, 701, 74, 83, 26, 154, 128, 256],
        "rgba_sha256": "dda3e0cfa0998213d8ee378d5decce786a78b6b16f64a2805191d40d7fcab720",
    },
    "DylansGardenStuff01_40": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Flower Barrel",
            "IsLow": "",
            "IsMoveAble": "",
            "Material": "Wood",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [519, 843, 75, 73, 25, 165, 128, 256],
        "rgba_sha256": "832fcca47ccd0c0cba7dc83ca563dd932104ae59ea1060e6fd9f5a0720a84125",
    },
    "DylansGardenStuff01_41": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Flower Barrel",
            "IsLow": "",
            "IsMoveAble": "",
            "Material": "Wood",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [533, 753, 78, 88, 10, 150, 128, 256],
        "rgba_sha256": "8cabed1fea683ea249882051fc206fb957cac05973d590969136d7db6d58d3ee",
    },
    "DylansGardenStuff01_42": {
        "properties": {
            "BlocksPlacement": "",
            "CanScrap": "",
            "CustomName": "Flower Barrel",
            "IsLow": "",
            "IsMoveAble": "",
            "Material": "Wood",
            "PickUpWeight": "40",
            "solidtrans": "",
        },
        "values": [970, 188, 49, 60, 35, 176, 128, 256],
        "rgba_sha256": "dfd033faf9698aa1a9322e9581e0d2ef9f5a43ce1cdbe6db727c30faad58f43e",
    },
}
