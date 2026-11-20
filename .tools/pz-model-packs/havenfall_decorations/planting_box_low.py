"""Source-derived raised cabbage planter, split across its three owned cells."""

import math
import random

from PIL import Image

from model_geometry import Mesh

PREFIX = "hf_farm_box02_"
NAMES = tuple(f"HavenFall-decorate-01_{i}" for i in (51, 52, 53))
CELLS = {NAMES[0]: (0, 2), NAMES[1]: (0, 1), NAMES[2]: (0, 0)}
GREEN = ((23, 72, 32), (35, 88, 40), (48, 103, 47), (64, 117, 54), (79, 126, 59))
WOOD = ((48, 30, 19), (72, 45, 26), (94, 61, 35), (112, 76, 44))
TAN = ((112, 76, 40), (137, 99, 56), (157, 119, 72), (174, 137, 86))
CREAM = ((187, 174, 118), (205, 191, 138), (221, 209, 159))
CAMERA = (0.6123724357, 0.6123724357, 0.5)


def _project(point):
    x, y, z = point
    return (
        max(0.0, min(1.0, (64 + 64 * (x - y)) / 128)),
        max(0.0, min(1.0, (224 + 32 * (x + y) - 78.383666 * z) / 256)),
    )


def _face(mesh, points, base, projected):
    a, b, c = points[:3]
    ab = tuple(b[i] - a[i] for i in range(3))
    ac = tuple(c[i] - a[i] for i in range(3))
    normal = (
        ab[1] * ac[2] - ab[2] * ac[1],
        ab[2] * ac[0] - ab[0] * ac[2],
        ab[0] * ac[1] - ab[1] * ac[0],
    )
    use_projection = sum(normal[i] * CAMERA[i] for i in range(3)) > 1e-8
    mesh.face(
        points,
        projected if use_projection else base,
        [_project(p) for p in points] if use_projection else None,
    )


def _source_canvas(image, values):
    canvas = Image.new("RGBA", (128, 256), (0, 0, 0, 0))
    canvas.alpha_composite(image.convert("RGBA"), (int(values[4]), int(values[5])))
    return canvas


def _source_texture(images, name, canvas, label):
    key = PREFIX + name + "_" + label + "_projection"
    if key in images:
        return key
    backgrounds = {"wood": (70, 46, 28), "rim": (140, 101, 58), "leaf": (42, 39, 22)}
    texture = Image.new("RGBA", (128, 256), backgrounds[label] + (255,))
    source, target = canvas.load(), texture.load()
    for y in range(256):
        for x in range(128):
            r, g, b, a = source[x, y]
            if a < 96:
                continue
            if label == "leaf":
                belongs = (g > r * 1.03 and g > b * 0.94) or (
                    r > 155 and g > 140 and b > 90
                )
            elif label == "rim":
                belongs = r > g * 1.04 and g > b * 1.03 and r > 90
            else:
                belongs = r > g * 1.07 and g > b * 1.03 and g < 145
            if belongs:
                target[x, y] = (r, g, b, 255)
    images[key] = texture
    return key


def _material(images, key, palette, sources=()):
    key = PREFIX + key
    if key in images:
        return key
    pixels = []
    for image in sources:
        rgba = image.convert("RGBA")
        for r, g, b, a in rgba.getdata():
            if a < 96:
                continue
            if palette is GREEN and g > r * 1.06 and g > b * 1.02:
                pixels.append((r, g, b))
            elif palette is WOOD and r > g * 1.08 and g > b * 1.08 and g < 145:
                pixels.append((r, g, b))
            elif palette is TAN and r > g * 1.04 and g > b * 1.05 and r > 95:
                pixels.append((r, g, b))
            elif palette is CREAM and r > 140 and g > 125 and b > 85 and r - b < 115:
                pixels.append((r, g, b))
    rng = random.Random(17011 + sum(key.encode("utf-8")))
    if pixels:
        pixels.sort(key=lambda color: (sum(color), color))
        if key.rsplit("leaf", 1)[-1].isdigit():
            quantiles = (0.12, 0.30, 0.48, 0.68, 0.86)
            color = pixels[
                min(len(pixels) - 1, int(quantiles[int(key[-1])] * len(pixels)))
            ]
        else:
            color = pixels[len(pixels) // 2]
        if key.endswith("rim"):
            color = tuple(min(255, round(channel * 1.12)) for channel in color)
        sampled = [color] * 64
    else:
        sampled = list(palette)
    image = Image.new("RGBA", (8, 8))
    for y in range(8):
        for x in range(8):
            image.putpixel((x, y), sampled[(y * 8 + x) % len(sampled)] + (255,))
    images[key] = image
    return key


def _leaf(mesh, center, length, width, angle, z, thickness, material, projected=None):
    c, s = math.cos(angle), math.sin(angle)
    shape = [
        (-1, 0),
        (-0.72, 0.52),
        (-0.18, 0.75),
        (0.55, 0.58),
        (1, 0),
        (0.55, -0.58),
        (-0.18, -0.75),
        (-0.72, -0.52),
    ]
    outline = []
    for u, v in shape:
        outline.append(
            (
                center[0] + c * u * length / 2 - s * v * width / 2,
                center[1] + s * u * length / 2 + c * v * width / 2,
            )
        )
    area = sum(
        outline[i][0] * outline[(i + 1) % len(outline)][1]
        - outline[(i + 1) % len(outline)][0] * outline[i][1]
        for i in range(len(outline))
    )
    if area < 0:
        outline.reverse()
    top = [(x, y, z + thickness * 0.20) for x, y in outline]
    bottom = [(x, y, z - thickness * 0.42) for x, y in outline]
    high = (center[0], center[1], z + thickness)
    low = (center[0], center[1], z - thickness * 0.58)
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        if projected:
            _face(mesh, [high, top[i], top[j]], material, projected)
        else:
            mesh.face([high, top[i], top[j]], material)
        mesh.face([low, bottom[j], bottom[i]], material)
        mesh.face([bottom[i], bottom[j], top[j], top[i]], material)


def _beam(mesh, a, b, radius, material, sides=12, projected=None):
    axis = tuple(b[i] - a[i] for i in range(3))
    length = math.sqrt(sum(v * v for v in axis))
    axis = tuple(v / length for v in axis)
    ref = (1, 0, 0) if abs(axis[0]) < 0.8 else (0, 0, 1)
    u = (
        axis[1] * ref[2] - axis[2] * ref[1],
        axis[2] * ref[0] - axis[0] * ref[2],
        axis[0] * ref[1] - axis[1] * ref[0],
    )
    norm = math.sqrt(sum(v * v for v in u))
    u = tuple(v / norm for v in u)
    v = (
        axis[1] * u[2] - axis[2] * u[1],
        axis[2] * u[0] - axis[0] * u[2],
        axis[0] * u[1] - axis[1] * u[0],
    )
    rings = []
    for t in (0.0, 0.18, 0.5, 0.82, 1.0):
        p = tuple(a[i] + axis[i] * length * t for i in range(3))
        wobble = 1 + 0.09 * math.sin(t * math.pi * 6 + a[0] * 13 + a[1] * 7)
        rings.append(
            [
                tuple(
                    p[k]
                    + radius
                    * wobble
                    * (
                        u[k] * math.cos(j * math.tau / sides)
                        + 0.88 * v[k] * math.sin(j * math.tau / sides)
                    )
                    for k in range(3)
                )
                for j in range(sides)
            ]
        )
    if projected:
        _face(mesh, list(reversed(rings[0])), material, projected)
        _face(mesh, rings[-1], material, projected)
    else:
        mesh.face(list(reversed(rings[0])), material)
        mesh.face(rings[-1], material)
    for row0, row1 in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            points = [row0[i], row0[j], row1[j], row1[i]]
            if projected:
                _face(mesh, points, material, projected)
            else:
                mesh.face(points, material)


def _box(mesh, bounds, material, projected):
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
        _face(mesh, points, material, projected)


def _ellipsoid(mesh, center, radii, material, projected=None, sides=10, rings=4):
    temporary = Mesh()
    temporary.ellipsoid(*center, *radii, material, sides=sides, rings=rings)
    for points, base, uv in temporary.faces:
        if projected:
            _face(mesh, points, base, projected)
        else:
            mesh.face(points, base, uv)


def _planter(mesh, cell, projected):
    wood, tan = PREFIX + "wood", PREFIX + "rim"
    dark, soil = PREFIX + "hardware", PREFIX + "soil"
    _box(mesh, (-0.46, 0.46, -0.505, 0.505, 0.0, 0.075), wood, projected["wood"])
    for z0, z1 in ((0.055, 0.22), (0.21, 0.365)):
        _box(mesh, (-0.49, -0.385, -0.515, 0.515, z0, z1), wood, projected["wood"])
        _box(mesh, (0.385, 0.49, -0.515, 0.515, z0, z1), wood, projected["wood"])
    for x in (-0.44, 0.44):
        for y in (-0.465, 0.465):
            _box(
                mesh,
                (x - 0.015, x + 0.015, y - 0.018, y + 0.018, 0.08, 0.34),
                dark,
                projected["wood"],
            )
    # A cross-board closes only the actual ends; neighboring section seams stay open.
    if cell == 0:
        _box(mesh, (-0.40, 0.40, -0.485, -0.395, 0.06, 0.37), wood, projected["wood"])
    if cell == 2:
        _box(mesh, (-0.40, 0.40, 0.395, 0.485, 0.06, 0.37), wood, projected["wood"])
    _box(mesh, (-0.385, 0.385, -0.465, 0.465, 0.075, 0.405), soil, projected["leaf"])
    _beam(
        mesh,
        (-0.41, -0.515, 0.39),
        (-0.41, 0.515, 0.39),
        0.082,
        tan,
        projected=projected["rim"],
    )
    _beam(
        mesh,
        (0.41, -0.515, 0.39),
        (0.41, 0.515, 0.39),
        0.082,
        tan,
        projected=projected["rim"],
    )
    for x in (-0.43, 0.43):
        for i in range(6):
            y = -0.425 + i * 0.17
            _ellipsoid(
                mesh,
                (x - (0.02 if x > 0 else -0.02), y, 0.39),
                (0.09, 0.115, 0.081),
                tan,
                projected["rim"],
            )
    if cell == 0:
        _beam(
            mesh,
            (-0.41, -0.43, 0.39),
            (0.41, -0.43, 0.39),
            0.082,
            tan,
            projected=projected["rim"],
        )
        for i in range(6):
            x = -0.425 + i * 0.17
            _ellipsoid(
                mesh, (x, -0.43, 0.39), (0.115, 0.09, 0.081), tan, projected["rim"]
            )
    if cell == 2:
        _beam(
            mesh,
            (-0.41, 0.43, 0.39),
            (0.41, 0.43, 0.39),
            0.082,
            tan,
            projected=projected["rim"],
        )
        for i in range(6):
            x = -0.425 + i * 0.17
            _ellipsoid(
                mesh, (x, 0.43, 0.39), (0.115, 0.09, 0.081), tan, projected["rim"]
            )


def _has_source_crown(source_canvas, x, y, z):
    u = round(64 + 64 * (x - y))
    v = round(224 + 32 * (x + y) - 78.383666 * z)
    count = 0
    for py in range(v - 3, v + 4):
        for px in range(u - 3, u + 4):
            if not (0 <= px < 128 and 0 <= py < 256):
                continue
            r, g, b, a = source_canvas.getpixel((px, py))
            if a >= 128 and g > r * 1.03 and g > b * 0.96:
                count += 1
    return count >= 8


def _crops(mesh, cell, projected, source_canvas):
    rng = random.Random(5143 + cell)
    greens = [PREFIX + f"leaf{i}" for i in range(len(GREEN))]
    pale = PREFIX + "vein"
    head_count = 0
    rows = (-0.29, 0.14, 0.57)
    for row_index, y in enumerate(rows):
        for col, base_x in enumerate((-0.24, 0.0, 0.24)):
            cx = (
                base_x
                + (0.045 if row_index % 2 else -0.02)
                + rng.uniform(-0.035, 0.035)
            )
            cy = y + rng.uniform(-0.055, 0.055)
            crown = 0.49 + rng.uniform(-0.012, 0.025)
            if not _has_source_crown(source_canvas, cx, cy, crown + 0.094):
                continue
            head_count += 1
            core = greens[rng.randrange(2)]
            # The actual source image is sampled onto camera-facing crown surfaces only;
            # the opaque core and folded leaf shells remain visible from other views.
            _beam(mesh, (cx, cy, 0.37), (cx, cy, crown - 0.072), 0.018, core, sides=8)
            _ellipsoid(
                mesh,
                (cx, cy, crown + 0.006),
                (0.145, 0.137, 0.09),
                core,
                projected["leaf"],
            )
            for leaf_index in range(8):
                angle = leaf_index * math.tau / 8 + rng.uniform(-0.24, 0.24)
                reach = rng.uniform(0.085, 0.145)
                leaf_center = (
                    cx + math.cos(angle) * reach,
                    cy + math.sin(angle) * reach,
                )
                _leaf(
                    mesh,
                    leaf_center,
                    rng.uniform(0.29, 0.37),
                    rng.uniform(0.24, 0.31),
                    angle,
                    crown + rng.uniform(0.008, 0.035),
                    rng.uniform(0.032, 0.044),
                    greens[rng.randrange(len(greens))],
                    projected["leaf"],
                )
            # Short pale folds at each crown center match the small source highlights.
            mesh.ellipsoid(
                cx - 0.014,
                cy + 0.006,
                crown + 0.078,
                0.024,
                0.010,
                0.012,
                pale,
                sides=6,
                rings=3,
            )
    return head_count


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "HavenFall" or name not in NAMES:
        return None
    source_images = [item[1] for item in (source_art or {}).values()]
    _material(images, "wood", WOOD, source_images)
    _material(images, "rim", TAN, source_images)
    _material(
        images, "hardware", ((25, 23, 17), (40, 34, 23), (55, 42, 27)), source_images
    )
    _material(images, "soil", ((38, 30, 18), (51, 40, 23), (70, 53, 30)), source_images)
    for i in range(len(GREEN)):
        _material(images, f"leaf{i}", GREEN, source_images)
    _material(images, "vein", CREAM, source_images)
    source_canvas = _source_canvas(image, values)
    projection = {
        category: _source_texture(images, name, source_canvas, category)
        for category in ("wood", "rim", "leaf")
    }
    gx, gy = CELLS[name]
    cell = gy
    mesh = Mesh()
    _planter(mesh, cell, projection)
    head_count = _crops(mesh, cell, projection, source_canvas)
    if mesh.triangles() > 5000:
        raise ValueError(f"Triangle budget exceeded for {name}: {mesh.triangles()}")
    return (
        mesh,
        f"Raised timber planter section {cell} with a soil bed, segmented rim, board seams, fasteners and {head_count} finite cabbage-leaf clusters",
    )
