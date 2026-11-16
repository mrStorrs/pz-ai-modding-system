"""Reference-shaped containers and source-leaf canopies for Rocco planters."""

import math
import random
from PIL import Image, ImageDraw
from model_geometry import Mesh
from begonia_furniture import material, orient
from rocco_bathroom import connect, superellipse
from source_foliage import make as foliage


def wood_texture(images, key):
    if images[key].size == (96, 128):
        return
    texture = Image.new("RGBA", (96, 128))
    rng = random.Random(974)
    for y in range(128):
        for x in range(96):
            stave = x // 8
            grain = 8 * math.sin(x * 2.4 + math.sin(y * 0.045) * 0.8) + rng.uniform(
                -3, 3
            )
            seam = -35 if x % 8 == 0 else 0
            brightness = grain + seam + (stave % 3 - 1) * 7
            texture.putpixel(
                (x, y),
                tuple(max(0, min(255, round(c + brightness))) for c in (132, 94, 49))
                + (255,),
            )
    images[key] = texture


def pot(body, radius, height, style="wood", rim=None):
    m = Mesh()
    n = 12
    rim = rim or body
    r0 = radius * (0.83 if style == "wood" else 0.70)
    rm = radius * (1.03 if style == "wood" else 0.98)
    rt = radius * 0.96
    rings = []
    for r, z in ((r0, 0.01), (rm, height * 0.55), (rt, height)):
        rings.append(
            [
                (r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z)
                for i in range(n)
            ]
        )
    for lower, upper in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face(
                [lower[i], lower[j], upper[j], upper[i]],
                body,
                [
                    (i / n, 1 - lower[i][2] / height),
                    ((i + 1) / n, 1 - lower[j][2] / height),
                    ((i + 1) / n, 1 - upper[j][2] / height),
                    (i / n, 1 - upper[i][2] / height),
                ],
            )
    m.face(rings[0][::-1], body)
    inner = [(x * 0.86, y * 0.86, z) for x, y, z in rings[-1]]
    floor = [(x, y, z - 0.045) for x, y, z in inner]
    connect(m, rings[-1], inner, rim)
    connect(m, floor, inner, body, False)
    m.face(floor, "soil")
    if style == "wood":
        for z, r in ((0.05, r0 * 1.05), (height - 0.035, rt)):
            m.torus(0, 0, z, r, 0.006, "darkmetal", 12, 4)
    return m


def wooden_box(wood, edge, broken=False, lining=None):
    m = Mesh()
    h = 0.80
    m.box(-0.42, 0.42, -0.42, 0.42, 0.015, 0.065, wood)
    for axis in (0, 1):
        for sign in (-1, 1):
            for i in range(7):
                if broken and sign == 1 and i in (2, 3, 5):
                    continue
                x = -0.39 + i * 0.112
                a = (x, -0.42, 0.065)
                b = (x + 0.104, -0.38, h - 0.04)
                part = Mesh()
                part.box(a[0], b[0], a[1], b[1], a[2], b[2], wood)
                m.add(part.transformed(axis * 90 + (180 if sign == 1 else 0)))
    for x in (-0.40, 0.40):
        for y in (-0.40, 0.40):
            m.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 0.045, h, edge)
    for z in (0.04, h - 0.045):
        for y in (-0.42, 0.42):
            m.box(-0.45, 0.45, y - 0.025, y + 0.025, z, z + 0.045, edge)
        for x in (-0.42, 0.42):
            m.box(x - 0.025, x + 0.025, -0.395, 0.395, z, z + 0.045, edge)
    if lining:
        for y in (-0.385, 0.385):
            m.box(-0.38, 0.38, y - 0.008, y + 0.008, 0.07, h - 0.015, lining)
        for x in (-0.385, 0.385):
            m.box(x - 0.008, x + 0.008, -0.38, 0.38, 0.07, h - 0.015, lining)
        m.box(-0.38, 0.38, -0.38, 0.38, 0.066, 0.071, lining)
    elif not broken:
        m.box(-0.38, 0.38, -0.38, 0.38, 0.755, 0.765, "soil")
    if broken:
        for x in (-0.25, 0.12, 0.29):
            m.segment((x, 0.45, 0.02), (x - 0.10, 0.36, 0.53), 0.028, wood, 4)
    for i, (ps, mat, uv) in enumerate(m.faces):
        if mat == wood:
            axis = (
                0
                if max(p[0] for p in ps) - min(p[0] for p in ps)
                > max(p[1] for p in ps) - min(p[1] for p in ps)
                else 1
            )
            a = min(p[axis] for p in ps)
            b = max(p[axis] for p in ps)
            if b > a:
                m.faces[i] = (
                    ps,
                    mat,
                    [
                        ((i % 12 + (p[axis] - a) / (b - a)) / 12, 1 - p[2] / h)
                        for p in ps
                    ],
                )
    return m


def cloth(mesh, z=0.86, partial=False):
    color = "white"
    rng = random.Random(321)
    if not partial:
        mesh.face(
            [(-0.46, -0.46, z), (0.46, -0.46, z), (0.46, 0.46, z), (-0.46, 0.46, z)],
            color,
        )
    for side in (0, 1, 2, 3) if not partial else (0, 1):
        part = Mesh()
        for i in range(8):
            a = -0.46 + i * 0.115
            b = a + 0.115
            bottom = z - 0.18 - rng.random() * 0.12
            nextbottom = z - 0.18 - rng.random() * 0.12
            points = [
                (a, 0.46, z),
                (a, 0.47, bottom),
                (b, 0.47, nextbottom),
                (b, 0.46, z),
            ]
            for tri in (
                (points[0], points[1], points[2]),
                (points[0], points[2], points[3]),
            ):
                part.face(tri, color)
                part.face(tri[::-1], color)
        mesh.add(part.transformed(side * 90))


def metal_tub(steel):
    m = Mesh()
    bottom = superellipse(0.43, 0.25, 0.02, power=0.36)
    top = superellipse(0.50, 0.29, 0.62, power=0.36)
    inner = superellipse(0.47, 0.26, 0.62, power=0.36)
    floor = superellipse(0.43, 0.23, 0.10, power=0.36)
    connect(m, bottom, top, steel)
    connect(m, top, inner, steel)
    connect(m, floor, inner, steel, False)
    m.face(bottom[::-1], steel)
    m.face(floor, "soil")
    for x in (-0.16, 0.16):
        m.box(x - 0.11, x + 0.11, 0.286, 0.294, 0.14, 0.48, steel)
        for z in (0.19, 0.25, 0.31, 0.37, 0.43):
            m.box(x - 0.095, x + 0.095, 0.295, 0.299, z, z + 0.009, "darkmetal")
    return m


def garden_glaze(images, key, base, ink, net=False):
    image = Image.new("RGBA", (128, 64), base + (255,))
    draw = ImageDraw.Draw(image)
    if net:
        for x in range(-64, 192, 16):
            draw.line([(x, 0), (x + 64, 64)], fill=ink + (255,), width=2)
            draw.line([(x, 0), (x - 64, 64)], fill=ink + (255,), width=2)
    else:
        for y in (14, 34, 52):
            draw.line(
                [(x, y + (5 if x // 8 % 2 else 0)) for x in range(0, 129, 8)],
                fill=ink + (255,),
                width=2,
            )
            for x in range(4, 128, 16):
                draw.ellipse((x - 1, y + 8, x + 1, y + 10), fill=ink + (255,))
    images[key] = image
    return key


def trough(mesh, props, metal=False):
    mesh.faces = [
        (
            [
                (x * (1.88 if metal else 2.1) + 0.5, y * (1 if metal else 0.82), z)
                for x, y, z in ps
            ],
            mat,
            uv,
        )
        for ps, mat, uv in mesh.faces
    ]
    return orient(mesh, props)


def make(owner, name, props, values, image, images):
    if owner != "Roccos_Tiles" or not name.startswith(
        ("Roccos_Tiles_Plants_01_", "Roccos_Tiles_Plants_02_")
    ):
        return None
    index = int(name.rsplit("_", 1)[1])
    group = props.get("GroupName", "")
    custom = props.get("CustomName", "")
    m = Mesh()
    wood = material(images, "planter_staves", (111, 78, 40))
    edge = material(images, "planter_frame", (145, 106, 60))
    steel = material(images, "planter_steel", (140, 146, 139))
    terra = material(images, "planter_terracotta", (121, 66, 39))
    ceramic = material(images, "planter_white", (190, 191, 176))
    dark = material(images, "planter_liner", (42, 68, 43))
    wood_texture(images, wood)
    if "_Plants_01_" in name:
        metal = group == "Metal Planter"
        m = (
            metal_tub(steel)
            if metal
            else wooden_box(
                wood,
                edge,
                custom == "Broken",
                (
                    dark
                    if custom in ("Tainted Water", "Empty Container", "Water Container")
                    else None
                ),
            )
        )
        base = 0.57 if metal else 0.80
        if custom == "Broken":
            return trough(m, props), "Rocco reference broken planter"
        if custom == "Coffin" and not metal:
            cloth(m)
            m.box(-0.37, -0.345, -0.12, -0.085, 0.84, 1.45, wood)
            m.box(-0.43, -0.28, -0.125, -0.08, 1.22, 1.28, wood)
            rng = random.Random(69)
            for i in range(12):
                x, y = rng.uniform(-0.25, 0.25), rng.uniform(-0.24, 0.24)
                m.ellipsoid(x, y, 0.90, 0.025, 0.045, 0.025, "leaf", 6, 2)
                for petal in range(5):
                    a = petal * math.tau / 5
                    m.ellipsoid(
                        x + 0.023 * math.cos(a),
                        y + 0.023 * math.sin(a),
                        0.93,
                        0.018,
                        0.018,
                        0.012,
                        "white",
                        6,
                        2,
                    )
            return trough(m, props), "Rocco reference flower-covered wooden coffin"
        if custom in ("Empty", "Empty Container"):
            return trough(m, props), "Rocco reference empty " + (
                "metal tub" if metal else "wood planter"
            )
        if custom in ("Water Container", "Tainted Water") and not metal:
            water = material(
                images,
                "planter_dirty_water" if custom == "Tainted Water" else "planter_water",
                (116, 110, 76) if custom == "Tainted Water" else (97, 134, 134),
            )
            m.box(-0.37, 0.37, -0.37, 0.37, 0.68, 0.686, water)
            if custom == "Tainted Water":
                for x, y in ((-0.16, -0.12), (0.18, 0.08), (0, 0.20)):
                    m.ellipsoid(x, y, 0.70, 0.07, 0.045, 0.025, "paper", 8, 3)
            return trough(m, props), "Rocco reference lined water container"
        if custom == "Straw" or metal and custom == "Coffin":
            rng = random.Random(71)
            (
                m.face(superellipse(0.43, 0.23, 0.53, power=0.36), "soil")
                if metal
                else None
            )
            for i in range(55):
                x, y = rng.uniform(-0.34, 0.34), rng.uniform(-0.25, 0.25)
                m.segment(
                    (x, y, base - 0.05),
                    (
                        x + rng.uniform(-0.13, 0.13),
                        y + rng.uniform(-0.13, 0.13),
                        base + rng.uniform(0.08, 0.32),
                    ),
                    0.004,
                    "lightwood",
                    4,
                )
            if metal:
                for x, y, z in ((-0.34, -0.12, 0.28), (-0.20, -0.15, 0.20)):
                    bottle = Mesh()
                    bottle.frustum(x, y, base, 0.025, 0.025, z, "white", 8)
                    bottle.frustum(x, y, base + z, 0.012, 0.012, 0.04, "white", 8)
                    m.add(bottle)
                for x in (-0.24, 0.10, 0.32):
                    m.box(x - 0.04, x + 0.04, 0.04, 0.10, base, base + 0.025, "rust")
            return trough(m, props, metal), "Rocco reference dry planted " + (
                "wash tub" if metal else "straw box"
            )
        if metal:
            m.face(superellipse(0.45, 0.24, 0.56, power=0.36), "soil")
        if metal and custom == "Tainted Water":
            cloth(m, 0.67, True)
        flower = any(
            word in custom.lower() for word in ("flower", "rose", "avender", "comfrey")
        )
        world = trough(m, props, metal)
        world.add(
            foliage(
                name,
                values,
                image,
                images,
                base,
                roots=() if metal and custom == "Tainted Water" else ((0, 0),),
                flowers=flower,
                dry="dying" in custom.lower() or custom == "weed",
                plant_axis="y" if props.get("Facing") in ("S", "N") else "x",
            )
        )
        if custom == "Trash":
            for x, y in ((-0.2, 0.12), (0.17, -0.12)):
                world.frustum(x, y, 0.78, 0.035, 0.035, 0.08, "metal", 10)
        return world, "Rocco reference " + group + " " + custom
    if index < 5:
        if index == 2:
            stone = material(images, "square_planter_stone", (161, 152, 123))
            carving = material(images, "square_planter_carving", (130, 120, 92))
            m.box(-0.21, 0.21, -0.21, 0.21, 0, 0.035, stone)
            for y in (-0.20, 0.20):
                m.box(-0.21, 0.21, y - 0.02, y + 0.02, 0.035, 0.41, stone)
            for x in (-0.20, 0.20):
                m.box(x - 0.02, x + 0.02, -0.18, 0.18, 0.035, 0.41, stone)
            m.box(-0.18, 0.18, -0.18, 0.18, 0.33, 0.335, "soil")
            for angle in (0, 90, 180, 270):
                part = Mesh()
                part.torus(0, 0, 0, 0.065, 0.003, carving, 12, 4)
                part.faces = [
                    ([(x, 0.222 + z, 0.22 + y) for x, y, z in ps][::-1], mat, uv[::-1])
                    for ps, mat, uv in part.faces
                ]
                m.add(part.transformed(angle))
            return m, "Rocco reference carved square garden pot"
        if index == 4:
            m = pot(steel, 0.22, 0.28, "metal")
            for sign in (-1, 1):
                for y in (-0.055, 0.055):
                    m.segment(
                        (sign * 0.21, y, 0.24), (sign * 0.31, y, 0.30), 0.009, steel, 6
                    )
                m.segment(
                    (sign * 0.31, -0.055, 0.30),
                    (sign * 0.31, 0.055, 0.30),
                    0.009,
                    steel,
                    6,
                )
            return m, "Rocco reference cooking-pot planter"
        rgb, ink, h, r = (
            ((48, 85, 88), (182, 185, 165), 0.42, 0.22)
            if index == 0
            else (
                ((103, 78, 42), (192, 179, 135), 0.42, 0.22)
                if index == 1
                else ((157, 84, 38), (60, 91, 118), 0.42, 0.28)
            )
        )
        glaze = garden_glaze(images, name + "_glaze", rgb, ink, index == 3)
        m = pot(
            glaze, r, h, "ceramic", material(images, "garden_rim_" + str(index), rgb)
        )
        return m, "Rocco reference decorated empty garden pot " + str(index)
    if 9 <= index <= 38:
        body, h, r, style = wood, 0.28, 0.16, "wood"
        if index in (20, 26, 29, 31):
            body, h, r, style = (
                material(images, "planter_charcoal", (83, 88, 75)),
                0.30,
                0.18,
                "ceramic",
            )
        if index == 21:
            body, h, r, style = terra, 0.40, 0.20, "ceramic"
        if index in (22, 24, 27):
            body, h, r, style = (
                ceramic,
                0.38 if index == 22 else 0.34,
                0.20 if index == 22 else 0.17,
                "ceramic",
            )
        if index == 25:
            h, r = 0.38, 0.13
        if index in (32, 34, 35, 36, 37):
            body, h, r, style = steel, 0.28, 0.22, "metal"
        if index in (30, 33, 38):
            colors = (
                ((157, 84, 38), (60, 91, 118))
                if index == 30
                else (
                    ((48, 85, 88), (182, 185, 165))
                    if index == 33
                    else ((83, 82, 70), (192, 190, 168))
                )
            )
            body = garden_glaze(images, name + "_glaze", *colors, net=index == 30)
            style = "ceramic"
            h = 0.42
            r = 0.24 if index == 30 else 0.20
        if index == 28:
            m, _ = make(owner, "Roccos_Tiles_Plants_02_2", {}, values, image, images)
            h = 0.41
        else:
            m = pot(body, r, h, style)
        if style == "metal":
            for sign in (-1, 1):
                m.segment(
                    (sign * 0.20, -0.06, h - 0.07),
                    (sign * 0.26, -0.06, h - 0.02),
                    0.008,
                    steel,
                    6,
                )
                m.segment(
                    (sign * 0.26, -0.06, h - 0.02),
                    (sign * 0.26, 0.06, h - 0.02),
                    0.008,
                    steel,
                    6,
                )
                m.segment(
                    (sign * 0.26, 0.06, h - 0.02),
                    (sign * 0.20, 0.06, h - 0.07),
                    0.008,
                    steel,
                    6,
                )
        if index in (36, 37):
            cap = material(
                images,
                "mushroom_brown" if index == 36 else "mushroom_ivory",
                (130, 99, 69) if index == 36 else (179, 177, 145),
            )
            for j, (x, y, z, radius) in enumerate(
                (
                    (-0.11, 0.04, 0.13, 0.062),
                    (0.04, -0.08, 0.26, 0.075),
                    (0.11, 0.07, 0.16, 0.060),
                    (-0.04, 0.11, 0.08, 0.052),
                    (-0.08, -0.10, 0.07, 0.050),
                    (0.09, -0.02, 0.07, 0.045),
                )
            ):
                m.frustum(x, y, h - 0.04, 0.012, 0.012, z, "paper", 8)
                m.ellipsoid(x, y, h + z - 0.04, radius, radius, 0.035, cap, 12, 4)
                if index == 37:
                    for dx, dy in ((0, 0), (0.025, 0.01), (-0.02, 0.02), (0, -0.02)):
                        m.ellipsoid(
                            x + dx,
                            y + dy,
                            h + z - 0.008,
                            0.008,
                            0.008,
                            0.004,
                            "darkwood",
                            6,
                            2,
                        )
        else:
            m.add(
                foliage(
                    name,
                    values,
                    image,
                    images,
                    h,
                    stem="darkwood" if index in (17, 18, 23, 35) else "green",
                    roots=() if index in (24, 32, 34) else ((0, 0),),
                    dry=index in (14, 16, 17, 18, 23, 35),
                    white_flowers=index == 38,
                    spacing=20,
                )
            )
        return m, "Rocco reference potted source plant " + str(index)
    if 104 <= index <= 114:
        if index == 114:
            layout = [(0, 0, 0.20, 0.43, "white")]
        elif index == 112:
            layout = [
                (-0.12, 0.12, 0.20, 0.42, "white"),
                (0.28, -0.10, 0.12, 0.25, "wood"),
            ]
        elif index == 107:
            layout = [
                (-0.12, 0.18, 0.15, 0.35, "wood"),
                (0.28, -0.12, 0.13, 0.27, "wood"),
            ]
        elif index in (104, 106, 111):
            layout = [
                (-0.12, -0.12, 0.19, 0.40, "white"),
                (-0.12, 0.30, 0.12, 0.28, "wood"),
                (0.30, -0.12, 0.15, 0.35, "terra" if index in (106, 111) else "wood"),
            ]
        else:
            layout = [
                (-0.20, -0.20, 0.135, 0.55 if index == 105 else 0.30, "wood"),
                (-0.20, 0.20, 0.14, 0.40 if index == 105 else 0.30, "wood"),
                (
                    0.20,
                    -0.20,
                    0.14,
                    0.40 if index == 105 else 0.30,
                    "white" if index == 110 else "wood",
                ),
                (0.20, 0.20, 0.13, 0.30, "wood"),
            ]
        grey = material(images, "planter_grey_staves", (125, 126, 109))
        for x, y, r, h, style in layout:
            m.add(
                pot(
                    (
                        ceramic
                        if style == "white"
                        else (
                            terra
                            if style == "terra"
                            else grey if index in (110, 113) else wood
                        )
                    ),
                    r,
                    h,
                    "ceramic" if style != "wood" else "wood",
                ).transformed(dx=x, dy=y)
            )
        if index != 105:
            m.add(
                foliage(
                    name,
                    values,
                    image,
                    images,
                    min(h for x, y, r, h, style in layout),
                    roots=tuple((x, y) for x, y, r, h, style in layout),
                    stem="darkwood",
                    flowers=index in (104, 107, 108, 110, 113),
                    white_flowers=False,
                    spacing=16,
                )
            )
        return m, "Rocco reference source pot arrangement " + str(index)
    return None
