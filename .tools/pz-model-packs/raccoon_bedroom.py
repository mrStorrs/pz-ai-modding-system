"""Distinct bedroom cabinets, a marble bridge console and the complete glazed wardrobe."""

import math
import random
from PIL import Image, ImageDraw
from model_geometry import Mesh
from begonia_furniture import material, orient
from rocco_bathroom import superellipse, connect


def soft_box(mesh, x, y, width, depth, bottom, height, color, power=0.30):
    bevel = min(0.035, height / 3)
    rings = [
        superellipse(width * f / 2, depth * f / 2, z, cx=x, cy=y, power=power)
        for f, z in (
            (0.91, bottom),
            (1, bottom + bevel),
            (1, bottom + height - bevel),
            (0.91, bottom + height),
        )
    ]
    for a, b in zip(rings, rings[1:]):
        connect(mesh, a, b, color)
    mesh.face(rings[0][::-1], color)
    mesh.face(rings[-1], color)


def stone(images, key, dark=False):
    if key in images:
        return key
    image = Image.new("RGBA", (128, 128))
    rng = random.Random(63 if dark else 64)
    layers = []
    for size in (8, 24, 64):
        layer = Image.new("L", (size, size))
        layer.putdata([rng.randrange(70, 186) for j in range(size * size)])
        layers.append(layer.resize((128, 128), Image.Resampling.BICUBIC))
    for y in range(128):
        for x in range(128):
            cloud = sum(
                (layer.getpixel((x, y)) - 128) * weight
                for layer, weight in zip(layers, (0.55, 0.30, 0.15))
            )
            wave = (
                x * 0.17
                + y * 0.11
                + 1.5 * math.sin(x * 0.04 - y * 0.08)
                + 0.5 * math.sin(y * 0.31)
            )
            vein = min(
                abs(math.sin(wave)),
                1.8 * abs(math.sin(x * 0.07 - y * 0.12 + math.sin(x * 0.12))),
            )
            if dark:
                shade = (
                    115 if vein < 0.025 else 42 if vein < 0.07 else 0
                ) + cloud * 0.18
                base = (69, 75, 84)
            else:
                shade = cloud * 0.75
                base = (157, 159, 148)
            n = rng.randrange(-4, 5)
            image.putpixel((x, y), tuple(round(c + shade + n) for c in base) + (255,))
    images[key] = image
    return key


def planar_uv(mesh, key, scale=1):
    vertices = [p for ps, mat, uv in mesh.faces if mat == key for p in ps]
    lower = [min(p[i] for p in vertices) for i in range(3)]
    sizes = [max(scale, max(p[i] for p in vertices) - lower[i]) for i in range(3)]
    for j, (ps, mat, uv) in enumerate(mesh.faces):
        if mat != key:
            continue
        a = [ps[1][i] - ps[0][i] for i in range(3)]
        b = [ps[2][i] - ps[0][i] for i in range(3)]
        n = (
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0],
        )
        axis = max(range(3), key=lambda i: abs(n[i]))
        axes = [i for i in range(3) if i != axis]
        mesh.faces[j] = (
            ps,
            mat,
            [
                (
                    (p[axes[0]] - lower[axes[0]]) / sizes[axes[0]],
                    (p[axes[1]] - lower[axes[1]]) / sizes[axes[1]],
                )
                for p in ps
            ],
        )


def bedside(index, props, images):
    mesh = Mesh()
    white = material(images, "raccoon_bedside_ivory", (216, 215, 205))
    gold = material(images, "raccoon_bedside_gold", (166, 150, 105))
    gap = material(images, "raccoon_bedside_gaps", (123, 120, 103))
    if index < 2:
        pull = material(images, "raccoon_bedside_dark_brass", (132, 119, 86))
        for z in (0, 0.36):
            soft_box(mesh, 0, 0, 0.90, 0.72, z, 0.34, white, 0.27)
            mesh.box(-0.12, 0.12, 0.352, 0.359, z + 0.19, z + 0.213, gap)
            mesh.box(-0.095, 0.095, 0.36, 0.374, z + 0.19, z + 0.209, pull)
    elif index < 4:
        side = material(images, "raccoon_bedside_cream_side", (184, 174, 132))
        mesh.box(-0.40, 0.40, -0.34, 0.34, 0.16, 0.82, side)
        mesh.box(-0.414, 0.414, -0.354, 0.354, 0.815, 0.83, gold)
        mesh.box(-0.408, 0.408, -0.348, 0.348, 0.831, 0.852, white)
        for j in range(4):
            z = 0.18 + j * 0.155
            mesh.box(-0.392, 0.392, 0.341, 0.347, z, z + 0.149, white)
            if j:
                mesh.box(-0.39, 0.39, 0.341, 0.344, z - 0.004, z + 0.004, gap)
            mesh.box(-0.27, 0.27, 0.345, 0.355, z + 0.105, z + 0.116, gold)
        for x in (-0.39, 0.39):
            for y in (-0.33, 0.33):
                mesh.box(x - 0.009, x + 0.009, y - 0.009, y + 0.009, 0, 0.17, gold)
    else:
        wicker = "raccoon_bedside_woven_rattan"
        if wicker not in images:
            texture = Image.new("RGBA", (128, 128))
            for y in range(128):
                for x in range(128):
                    line = (12, -5, -10, 6)[y % 4] + 3 * math.sin(
                        x * 0.8 + int(y / 4) % 2
                    )
                    texture.putpixel(
                        (x, y), tuple(round(c + line) for c in (137, 105, 64)) + (255,)
                    )
            images[wicker] = texture
        soft_box(mesh, 0, 0, 0.82, 0.70, 0.15, 0.82, wicker, 0.30)
        for j, (ps, mat, uv) in enumerate(mesh.faces):
            angles = [math.atan2(y / 0.35, x / 0.41) / math.tau % 1 for x, y, z in ps]
            if max(angles) - min(angles) > 0.5:
                angles = [u + 1 if u < 0.5 else u for u in angles]
            mesh.faces[j] = (
                ps,
                mat,
                [
                    (min(1, u), max(0, min(1, (0.97 - z) / 0.82)))
                    for u, (x, y, z) in zip(angles, ps)
                ],
            )
        for bottom, top in ((0.18, 0.565), (0.575, 0.955)):
            mesh.box(-0.30, 0.30, 0.346, 0.358, bottom, top, white)
        mesh.box(-0.12, 0.12, 0.359, 0.378, 0.58, 0.611, gold)
        top = stone(images, "raccoon_bedside_stone")
        soft_box(mesh, 0, 0, 0.86, 0.74, 0.97, 0.085, top, 0.35)
        planar_uv(mesh, top)
        for x in (-0.34, 0.34):
            for y in (-0.28, 0.28):
                mesh.box(x - 0.01, x + 0.01, y - 0.01, y + 0.01, 0, 0.17, gold)
        for y in (-0.28, 0.28):
            mesh.box(-0.35, 0.35, y - 0.01, y + 0.01, 0.045, 0.065, gold)
        for x in (-0.34, 0.34):
            mesh.box(x - 0.01, x + 0.01, -0.28, 0.28, 0.045, 0.065, gold)
    return orient(mesh, props)


def console(props, images):
    mesh = Mesh()
    marble = stone(images, "raccoon_console_black_marble", True)
    mesh.box(-0.48, 1.48, -0.36, 0.36, 0.86, 0.96, marble)
    for x in (-0.48, 1.34):
        mesh.box(x, x + 0.14, -0.36, 0.36, 0, 0.86, marble)
    planar_uv(mesh, marble, 2)
    return orient(mesh, props)


def cloth(images, key, base, pattern=None):
    if key in images:
        return key
    texture = Image.new("RGBA", (64, 128), base + (255,))
    draw = ImageDraw.Draw(texture)
    if pattern == "dots":
        for y in range(2, 128, 5):
            for x in range(2 + (y // 5 % 2) * 2, 64, 5):
                draw.point((x, y), fill=(95, 97, 86, 255))
    elif pattern == "plaid":
        for y in range(0, 128, 8):
            draw.line((0, y, 63, y), fill=(119, 110, 75, 255))
        for x in range(0, 64, 7):
            draw.line((x, 0, x, 127), fill=(137, 126, 83, 255))
    images[key] = texture
    return key


def coat(mesh, images, x, y, key, base, pattern=None, long=True):
    fabric = cloth(images, key, base, pattern)
    bottom = 0.85 if long else 1.07
    rings = [
        superellipse(rx, ry, z, cx=x, cy=y, power=0.65, count=12)
        for rx, ry, z in (
            (0.15, 0.065, bottom),
            (0.13, 0.060, 1.38),
            (0.16, 0.065, 1.70),
            (0.12, 0.055, 1.77),
        )
    ]
    start = len(mesh.faces)
    for a, b in zip(rings, rings[1:]):
        connect(mesh, a, b, fabric)
    mesh.face(rings[0][::-1], fabric)
    mesh.face(rings[-1], fabric)
    for side in (-1, 1):
        mesh.segment(
            (x + side * 0.145, y, 1.68),
            (x + side * 0.205, y, 1.28 if long else 1.39),
            0.045,
            fabric,
            8,
        )
    for j in range(start, len(mesh.faces)):
        ps, mat, uv = mesh.faces[j]
        mesh.faces[j] = (
            ps,
            mat,
            [
                (
                    max(0, min(1, (px - x) / 0.45 + 0.5)),
                    max(0, min(1, (1.8 - pz) / (1.8 - bottom))),
                )
                for px, py, pz in ps
            ],
        )
    collar = material(images, key + "_collar", tuple(min(255, c + 12) for c in base))
    for side in (-1, 1):
        points = [
            (x + side * 0.025, y + 0.063, 1.77),
            (x + side * 0.12, y + 0.075, 1.69),
            (x + side * 0.065, y + 0.085, 1.51),
        ]
        mesh.face(points, collar)
        mesh.face(points[::-1], collar)
    hook = material(images, "raccoon_wardrobe_hangers", (131, 133, 122))
    for a, b in (
        ((x - 0.17, y, 1.76), (x, y, 1.87)),
        ((x, y, 1.87), (x + 0.17, y, 1.76)),
        ((x + 0.17, y, 1.76), (x - 0.17, y, 1.76)),
        ((x, y, 1.87), (x, y, 1.94)),
        ((x, y, 1.94), (x + 0.025, y, 1.955)),
        ((x + 0.025, y, 1.955), (x + 0.04, y, 1.93)),
    ):
        mesh.segment(a, b, 0.004, hook, 5)


def storage_box(mesh, x, y, z, width, depth, height, color, white):
    mesh.box(
        x - width / 2, x + width / 2, y - depth / 2, y + depth / 2, z, z + height, color
    )
    mesh.box(
        x - width / 2 - 0.005,
        x + width / 2 + 0.005,
        y - depth / 2 - 0.005,
        y + depth / 2 + 0.005,
        z + height - 0.025,
        z + height + 0.005,
        color,
    )
    mesh.box(
        x - 0.038,
        x + 0.038,
        y + depth / 2 + 0.001,
        y + depth / 2 + 0.003,
        z + height * 0.42,
        z + height * 0.42 + 0.018,
        white,
    )


def handbag(mesh, x, y, z, color, metal):
    soft_box(mesh, x, y, 0.21, 0.12, z, 0.25, color, 0.40)
    for side in (-1, 1):
        mesh.segment(
            (x + side * 0.06, y, z + 0.23),
            (x + side * 0.055, y, z + 0.34),
            0.010,
            metal,
            6,
        )
    mesh.segment((x - 0.055, y, z + 0.34), (x + 0.055, y, z + 0.34), 0.010, metal, 6)


def shoe(mesh, x, y, z, color):
    mesh.ellipsoid(x, y + 0.035, z + 0.045, 0.047, 0.12, 0.040, color, 10, 4)
    mesh.ellipsoid(x, y - 0.045, z + 0.09, 0.042, 0.05, 0.065, color, 8, 4)
    mesh.box(x - 0.017, x + 0.017, y - 0.082, y - 0.052, z, z + 0.05, color)


def wardrobe(props, images):
    mesh = Mesh()
    white = material(images, "raccoon_wardrobe_ivory", (213, 213, 202))
    pale = material(images, "raccoon_wardrobe_linen", (222, 220, 207))
    black = material(images, "raccoon_wardrobe_black_frames", (39, 42, 37))
    beige = material(images, "raccoon_wardrobe_boxes", (175, 164, 130))
    steel = material(images, "raccoon_wardrobe_rail", (142, 146, 132))
    left, right, back, front = -0.38, 2.38, -0.31, 0.31
    mesh.box(left + 0.05, right - 0.05, back + 0.08, front - 0.16, 0, 0.10, white)
    for x in (left, right - 0.04):
        mesh.box(x, x + 0.04, back, front, 0.08, 2.50, white)
    mesh.box(left, right, back, back + 0.025, 0.08, 2.50, white)
    for z in (0.08, 0.43, 0.72, 2.02, 2.46):
        mesh.box(left, right, back, front, z, z + 0.04, white)
    bay = (right - left - 0.08) / 3
    for j in (1, 2):
        x = left + 0.04 + j * bay
        mesh.box(x - 0.015, x + 0.015, back, front, 0.12, 2.46, white)
    for j in range(3):
        cx = left + 0.04 + (j + 0.5) * bay
        mesh.box(
            cx - bay / 2 + 0.025,
            cx + bay / 2 - 0.025,
            back + 0.03,
            front - 0.015,
            0.47,
            0.70,
            white,
        )
        mesh.box(
            cx - bay / 2 + 0.065,
            cx + bay / 2 - 0.065,
            front - 0.012,
            front - 0.006,
            0.59,
            0.602,
            steel,
        )
        mesh.segment(
            (cx - bay / 2 + 0.035, -0.05, 1.94),
            (cx + bay / 2 - 0.035, -0.05, 1.94),
            0.009,
            steel,
            8,
        )
    clothes = (
        (-0.06, (211, 210, 194), "dots", True),
        (0.27, (161, 146, 99), "plaid", True),
        (0.83, (140, 143, 119), None, False),
        (1.17, (219, 216, 198), None, False),
        (1.73, (196, 181, 138), None, True),
        (2.06, (224, 222, 205), None, True),
    )
    for j, (x, rgb, pattern, long) in enumerate(clothes):
        coat(
            mesh,
            images,
            x,
            -0.045,
            "raccoon_wardrobe_garment_" + str(j),
            rgb,
            pattern,
            long,
        )
    for j in range(6):
        cx = left + 0.04 + (j + 0.5) * bay / 2
        if j in (1, 5):
            storage_box(mesh, cx, 0, 2.06, 0.31, 0.38, 0.28, beige, pale)
        if j < 2:
            storage_box(
                mesh, cx, 0, 0.12, 0.30, 0.39, 0.24, beige if j else pale, white
            )
        else:
            leather = material(
                images,
                "raccoon_wardrobe_shoes_" + str(j),
                (112, 69, 39) if j in (2, 5) else (47, 45, 39),
            )
            for side in (-1, 1):
                shoe(mesh, cx + side * 0.065, 0.07, 0.12, leather)
    soft_box(mesh, 1.0, 0, 0.35, 0.20, 2.06, 0.24, pale, 0.40)
    for side in (-1, 1):
        mesh.segment(
            (1.0 + side * 0.12, 0, 2.28), (1.0 + side * 0.10, 0, 2.42), 0.008, pale, 6
        )
    mesh.segment((0.90, 0, 2.42), (1.10, 0, 2.42), 0.008, pale, 6)
    tan = material(images, "raccoon_wardrobe_hatbox", (166, 112, 59))
    mesh.frustum(0.33, 0.16, 0.76, 0.14, 0.14, 0.18, tan, 16)
    mesh.torus(0.33, 0.16, 0.90, 0.142, 0.007, pale, 16, 4)
    handbag(mesh, 2.15, 0.20, 0.76, pale, steel)
    for j in range(7):
        x = left + 0.025 + j * (right - left - 0.05) / 6
        mesh.box(x - 0.006, x + 0.006, front + 0.004, front + 0.018, 0.10, 2.47, black)
    for z in (0.44, 0.73, 2.03, 2.47):
        mesh.box(
            left + 0.02, right - 0.02, front + 0.004, front + 0.018, z, z + 0.012, black
        )
    for j in (2, 4):
        x = left + 0.025 + j * (right - left - 0.05) / 6
        mesh.box(x - 0.014, x + 0.014, front + 0.018, front + 0.045, 1.10, 1.25, black)
    return orient(mesh, props)


def make(owner, name, props, values, image, images):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_bedroom_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    if index in (0, 1, 2, 3, 6, 7):
        return (
            bedside(index, props, images),
            "Raccoon reference distinct bedside cabinet",
        )
    if 18 <= index <= 21:
        return console(props, images), "Raccoon reference whole marble bridge console"
    if 48 <= index <= 53:
        return (
            wardrobe(props, images),
            "Raccoon reference three-cell wardrobe with clothing and contents",
        )
    return None
