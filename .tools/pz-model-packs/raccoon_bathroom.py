"""Source-shaped Raccoon vanities, bath fixtures and distinct paper-roll mounts."""

import math
import random
from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient, handle
from rocco_bathroom import connect, superellipse


def marble(images):
    key = "raccoon_bath_marble"
    if key not in images:
        image = Image.new("RGBA", (128, 128))
        rng = random.Random(93)
        for y in range(128):
            for x in range(128):
                vein = abs(math.sin(x * 0.035 + y * 0.065 + math.sin(y * 0.09) * 0.35))
                shade = -27 if vein < 0.025 else -9 if vein < 0.065 else 0
                noise = rng.randrange(-3, 4)
                image.putpixel(
                    (x, y), tuple(c + shade + noise for c in (215, 215, 207)) + (255,)
                )
        images[key] = image
    return key


def sink(mesh, top, outer, inner, height, floor, bowl, drain, opening_power=0.18):
    start = len(mesh.faces)
    rim = superellipse(*outer, height, power=0.20)
    opening = superellipse(*inner, height, power=opening_power)
    bottom = superellipse(inner[0] * 0.68, inner[1] * 0.60, floor, power=opening_power)
    underside = superellipse(*outer, height - 0.05, power=0.20)
    connect(mesh, underside, rim, top)
    connect(mesh, rim, opening, top)
    connect(mesh, bottom, opening, bowl, False)
    mesh.face(bottom, bowl)
    under_bowl = [(x, y, z - 0.02) for x, y, z in bottom]
    connect(mesh, underside, under_bowl, top, False)
    mesh.face(under_bowl[::-1], top)
    mesh.frustum(0, -0.03, floor + 0.002, 0.022, 0.022, 0.004, drain, 12)
    for j in range(start, len(mesh.faces)):
        ps, mat, uv = mesh.faces[j]
        if mat == top:
            mesh.faces[j] = (
                ps,
                mat,
                [
                    (x / (2 * outer[0]) + 0.5, 0.5 - y / (2 * outer[1]))
                    for x, y, z in ps
                ],
            )


def faucet(mesh, x, y, z, metal):
    mesh.segment((x, y, z), (x, y, z + 0.23), 0.018, metal, 10)
    mesh.segment((x, y, z + 0.23), (x, y + 0.13, z + 0.23), 0.016, metal, 10)
    mesh.segment((x, y + 0.13, z + 0.23), (x, y + 0.13, z + 0.195), 0.015, metal, 8)
    mesh.segment((x - 0.055, y, z + 0.15), (x + 0.045, y, z + 0.15), 0.009, metal, 8)


def bottle(mesh, x, y, z, color, metal, height=0.12):
    mesh.frustum(x, y, z, 0.025, 0.024, height, color, 8)
    mesh.frustum(x, y, z + height, 0.012, 0.012, 0.025, metal, 8)


def cabinet_shell(mesh, width, depth, bottom, top, color):
    mesh.box(-width, width, -depth, depth, bottom, bottom + 0.02, color)
    for y in (-depth, depth):
        mesh.box(-width, width, y - 0.01, y + 0.01, bottom, top, color)
    for x in (-width, width):
        mesh.box(x - 0.01, x + 0.01, -depth, depth, bottom, top, color)


def vanity(index, props, images):
    mesh = Mesh()
    white = material(images, "raccoon_vanity_white", (198, 198, 188))
    bowl = material(images, "raccoon_sink_basin", (162, 173, 181))
    gold = material(images, "raccoon_vanity_brass", (171, 155, 115))
    dark = material(images, "raccoon_vanity_dark", (61, 59, 51))
    steel = material(images, "raccoon_chrome", (157, 164, 162))
    gap = material(images, "raccoon_drawer_gaps", (97, 98, 91))
    if index < 4:
        cabinet_shell(mesh, 0.45, 0.32, 0.30, 1.13, dark)
        for x in (-0.45, 0.45):
            for y in (-0.32, 0.32):
                mesh.box(x - 0.012, x + 0.012, y - 0.012, y + 0.012, 0, 0.33, gold)
        for y in (-0.32, 0.32):
            mesh.box(-0.46, 0.46, y - 0.012, y + 0.012, 0.11, 0.135, gold)
        for x in (-0.45, 0.45):
            mesh.box(x - 0.012, x + 0.012, -0.32, 0.32, 0.29, 0.315, gold)
        mesh.box(-0.012, 0.005, 0.321, 0.325, 0.32, 1.12, gap)
        mesh.box(0.005, 0.442, 0.321, 0.325, 0.70, 0.712, gap)
        mesh.box(-0.095, -0.075, 0.326, 0.352, 0.80, 0.97, gold)
        for z in (0.52, 0.91):
            mesh.box(0.13, 0.29, 0.326, 0.353, z, z + 0.025, gold)
        sink(mesh, marble(images), (0.50, 0.37), (0.32, 0.22), 1.20, 1.055, bowl, steel)
        faucet(mesh, 0.04, -0.28, 1.20, gold)
        mesh.frustum(-0.35, -0.25, 1.205, 0.037, 0.025, 0.055, white, 10)
        mesh.frustum(-0.35, -0.25, 1.20, 0.040, 0.040, 0.013, dark, 10)
        bottle(
            mesh,
            0.36,
            -0.21,
            1.20,
            material(images, "raccoon_soap_green", (40, 64, 54)),
            dark,
        )
    else:
        cabinet_shell(mesh, 0.43, 0.30, 0.48, 0.965, white)
        for z in (0.71,):
            mesh.box(-0.425, 0.425, 0.301, 0.304, z, z + 0.008, gap)
        mesh.box(-0.005, 0.005, 0.301, 0.304, 0.72, 0.962, gap)
        for x, z, width in ((-0.22, 0.86, 0.23), (0.22, 0.86, 0.23), (0, 0.60, 0.25)):
            handle(mesh, x - width / 2, x + width / 2, 0.325, z, steel)
        sink(mesh, white, (0.46, 0.33), (0.27, 0.18), 1.02, 0.875, white, steel, 1.0)
        faucet(mesh, 0, -0.245, 1.02, steel)
        mirror = material(images, "raccoon_mirror_dark", (71, 72, 66))
        mesh.box(-0.46, 0.46, -0.355, -0.285, 1.27, 2.20, white)
        for j in range(3):
            left = -0.435 + j * 0.29
            mesh.box(left, left + 0.28, -0.284, -0.278, 1.44, 2.175, mirror)
        mesh.box(-0.43, 0.43, -0.285, -0.22, 1.275, 1.29, white)
        for j, rgb in enumerate(((169, 138, 49), (147, 66, 173), (69, 168, 74))):
            bottle(
                mesh,
                -0.34 + j * 0.08,
                -0.22,
                1.025,
                material(images, "raccoon_bath_bottle_" + str(j), rgb),
                steel,
                0.07 + j * 0.025,
            )
        for j, rgb in enumerate(((156, 107, 149), (183, 153, 142), (180, 182, 170))):
            bottle(
                mesh,
                0.21 + j * 0.07,
                -0.25,
                1.29,
                material(images, "raccoon_mirror_bottle_" + str(j), rgb),
                steel,
                0.07,
            )
        for x in (-0.33, -0.23, -0.13):
            lower = superellipse(0.025, 0.025, 1.29, cx=x, cy=-0.25, power=1, count=12)
            upper = superellipse(0.028, 0.028, 1.36, cx=x, cy=-0.25, power=1, count=12)
            opening = superellipse(
                0.023, 0.023, 1.36, cx=x, cy=-0.25, power=1, count=12
            )
            floor = superellipse(0.021, 0.021, 1.30, cx=x, cy=-0.25, power=1, count=12)
            connect(mesh, lower, upper, steel)
            connect(mesh, upper, opening, white)
            connect(mesh, floor, opening, white, False)
            mesh.face(floor, white)
            mesh.face(lower[::-1], steel)
            for k in range(2):
                px = x + (k - 0.5) * 0.017
                mesh.segment(
                    (px, -0.25, 1.30),
                    (px + 0.008, -0.25, 1.45 - k * 0.015),
                    0.003,
                    white,
                    5,
                )
                mesh.box(
                    px + 0.004,
                    px + 0.013,
                    -0.257,
                    -0.243,
                    1.43 - k * 0.015,
                    1.46 - k * 0.015,
                    white,
                )
        vase = material(images, "raccoon_bath_vase", (148, 150, 139))
        mesh.frustum(0.33, 0.02, 1.025, 0.036, 0.045, 0.10, vase, 12)
        mesh.frustum(0.33, 0.02, 1.125, 0.045, 0.025, 0.055, vase, 12)
        petals = material(images, "raccoon_bath_flowers", (209, 210, 172))
        for j in range(9):
            a = j * 2.4
            mesh.ellipsoid(
                0.33 + 0.055 * math.cos(a),
                0.02 + 0.05 * math.sin(a),
                1.20 + (j % 3) * 0.012,
                0.027,
                0.025,
                0.018,
                petals,
                6,
                3,
            )
    return orient(mesh, props)


def bathtub(props, images):
    mesh = Mesh()
    black = material(images, "raccoon_black_bath", (46, 45, 40))
    gold = material(images, "raccoon_bath_gold", (129, 115, 65))
    chrome = material(images, "raccoon_chrome", (157, 164, 162))
    inside = material(images, "raccoon_tub_inner", (48, 46, 40))
    coating = "raccoon_bath_black_gold_coating"
    if coating not in images:
        texture = Image.new("RGBA", (256, 128))
        for py in range(128):
            t = py / 127
            for px in range(256):
                u = px / 255
                glint = math.exp(-(((u - 0.18 - 0.025 * math.sin(t * 3)) / 0.018) ** 2))
                glint += 0.6 * math.exp(-(((u - 0.63 + 0.04 * t) / 0.035) ** 2))
                blend = 0.85 * t**4
                rgb = tuple(
                    round(a * (1 - blend) + b * blend + glint * 55)
                    for a, b in zip((42, 43, 39), (151, 132, 67))
                )
                texture.putpixel((px, py), rgb + (255,))
        images[coating] = texture
    rings = [
        superellipse(rx, ry, z, cx=0.5, power=0.60)
        for rx, ry, z in (
            (0.64, 0.25, 0.015),
            (0.78, 0.32, 0.10),
            (0.91, 0.39, 0.40),
            (0.97, 0.42, 0.73),
        )
    ]
    for j, (lower, upper) in enumerate(zip(rings, rings[1:])):
        connect(mesh, lower, upper, coating)
    for j, (ps, mat, uv) in enumerate(mesh.faces):
        angles = [
            math.atan2(y / 0.42, (x - 0.5) / 0.97) / math.tau % 1 for x, y, z in ps
        ]
        if max(angles) - min(angles) > 0.5:
            angles = [u + 1 if u < 0.5 else u for u in angles]
        mesh.faces[j] = (
            ps,
            mat,
            [(min(1, u), 1 - z / 0.73) for u, (x, y, z) in zip(angles, ps)],
        )
    mesh.face(rings[0][::-1], gold)
    opening = superellipse(0.94, 0.39, 0.73, cx=0.5, power=0.60)
    floor = superellipse(0.66, 0.24, 0.18, cx=0.5, power=0.60)
    connect(mesh, rings[-1], opening, chrome)
    connect(mesh, floor, opening, inside, False)
    mesh.face(floor, inside)
    mesh.frustum(1.03, 0, 0.181, 0.025, 0.025, 0.004, chrome, 12)
    mesh.segment((1.16, -0.22, 0.06), (1.16, -0.22, 1.44), 0.015, chrome, 10)
    mesh.segment((1.16, -0.22, 1.44), (0.94, -0.22, 1.44), 0.014, chrome, 10)
    mesh.segment((0.94, -0.22, 1.44), (0.94, -0.22, 1.35), 0.014, chrome, 8)
    mesh.segment((1.16, -0.34, 0.89), (1.16, -0.10, 0.89), 0.015, chrome, 10)
    for y in (-0.34, -0.10):
        mesh.segment((1.12, y, 0.89), (1.21, y, 0.89), 0.008, chrome, 8)
    hose = (
        (1.15, -0.10, 0.86),
        (1.06, 0.02, 0.64),
        (1.02, 0.03, 0.35),
        (1.14, 0.02, 0.27),
        (1.25, 0.01, 0.40),
        (1.25, -0.03, 1.02),
    )
    for a, b in zip(hose, hose[1:]):
        mesh.segment(a, b, 0.008, black, 8)
    mesh.segment((1.25, -0.03, 1.02), (1.24, -0.03, 1.18), 0.018, chrome, 10)
    return orient(mesh, props)


def shower(props, images):
    mesh = Mesh()
    chrome = material(images, "raccoon_chrome", (157, 164, 162))
    hose = material(images, "raccoon_shower_hose", (97, 99, 84))
    post = material(images, "raccoon_shower_aged_post", (116, 111, 85))
    x, y = 0, -0.30
    mesh.segment((x, y, 0.43), (x, y, 2.24), 0.013, post, 10)
    for z in (0.50, 1.92):
        mesh.segment((x, y, z), (x, -0.43, z), 0.013, chrome, 8)
        mesh.segment((x, -0.43, z), (x, -0.455, z), 0.038, chrome, 12)
    neck = ((x, y, 2.24), (x, y + 0.10, 2.32), (x, y + 0.38, 2.32), (x, y + 0.43, 2.25))
    for a, b in zip(neck, neck[1:]):
        mesh.segment(a, b, 0.014, chrome, 8)
    mesh.frustum(x, y + 0.43, 2.22, 0.13, 0.13, 0.012, chrome, 20)
    mesh.segment((-0.17, y, 0.44), (0.17, y, 0.44), 0.022, chrome, 12)
    for side in (-1, 1):
        mesh.segment(
            (side * 0.15, y, 0.44), (side * 0.15, y + 0.065, 0.47), 0.011, chrome, 8
        )
    loop = (
        (0.07, y, 0.43),
        (0.14, y + 0.03, 0.16),
        (0.10, y + 0.05, 0.06),
        (-0.04, y + 0.05, 0.03),
        (-0.12, y + 0.03, 0.15),
        (-0.14, y + 0.02, 0.80),
        (-0.10, y, 0.96),
    )
    for a, b in zip(loop, loop[1:]):
        mesh.segment(a, b, 0.007, hose, 8)
    mesh.segment((-0.10, y, 0.94), (-0.10, y, 1.10), 0.018, chrome, 10)
    return orient(mesh, props)


def urinal(props, images):
    mesh = Mesh()
    white = material(images, "raccoon_porcelain", (216, 216, 205))
    inside = material(images, "raccoon_urinal_bowl", (192, 194, 181))
    chrome = material(images, "raccoon_chrome", (157, 164, 162))

    def ring(rx, rz, cy, cz, power):
        points = []
        for j in range(24):
            a = -j * math.tau / 24
            c, s = math.cos(a), math.sin(a)
            points.append(
                (
                    rx * math.copysign(abs(c) ** power, c),
                    cy,
                    cz + rz * math.copysign(abs(s) ** power, s),
                )
            )
        return points

    back = ring(0.23, 0.68, -0.30, 0.80, 0.42)
    front = ring(0.23, 0.68, 0.10, 0.80, 0.42)
    opening = ring(0.16, 0.52, 0.105, 0.88, 0.65)

    def cup(points):
        return [
            (x, y + 0.16 * math.exp(-(((z - 0.35) / 0.24) ** 2)), z)
            for x, y, z in points
        ]

    front, opening = cup(front), cup(opening)
    cavity = ring(0.10, 0.40, -0.19, 0.88, 0.70)
    connect(mesh, back, front, white)
    connect(mesh, front, opening, white)
    connect(mesh, opening, cavity, inside)
    mesh.face(back[::-1], white)
    mesh.face(cavity, inside)
    mesh.segment((0, -0.23, 1.48), (0, -0.23, 1.94), 0.016, chrome, 10)
    mesh.segment((-0.04, -0.23, 1.84), (0.06, -0.23, 1.84), 0.025, chrome, 10)
    mesh.box(-0.12, 0.12, -0.28, -0.22, 1.99, 2.16, chrome)
    mesh.box(-0.065, 0.065, -0.219, -0.215, 2.04, 2.11, "darkmetal")
    mesh.frustum(0, -0.01, 0.365, 0.022, 0.022, 0.004, chrome, 12)
    return orient(mesh, props)


def toilet(index, props, images):
    mesh = Mesh()
    white = material(images, "raccoon_porcelain", (216, 216, 205))
    rim = material(images, "raccoon_toilet_rim", (229, 229, 217))
    bowl = material(images, "raccoon_toilet_bowl", (177, 184, 171))
    chrome = material(images, "raccoon_chrome", (157, 164, 162))
    modern = index < 28
    rings = [
        superellipse(rx, ry, z, cy=0.05, power=0.65)
        for rx, ry, z in (
            ((0.19, 0.27, 0.015), (0.23, 0.33, 0.16), (0.25, 0.35, 0.41))
            if modern
            else ((0.19, 0.27, 0.015), (0.15, 0.22, 0.20), (0.25, 0.34, 0.42))
        )
    ]
    for a, b in zip(rings, rings[1:]):
        connect(mesh, a, b, white)
    mesh.face(rings[0][::-1], white)
    mesh.box(-0.21, 0.21, -0.40, -0.20, 0.38, 0.85 if modern else 0.91, white)
    if modern:
        cover = superellipse(0.255, 0.35, 0.445, cy=0.05, power=0.65)
        connect(mesh, rings[-1], cover, rim)
        mesh.face(cover, rim)
        mesh.box(-0.034, 0.034, -0.33, -0.285, 0.851, 0.856, "darkmetal")
    else:
        opening = superellipse(0.18, 0.25, 0.43, cy=0.06, power=0.65)
        bottom = superellipse(0.105, 0.16, 0.26, cy=0.06, power=0.65)
        connect(mesh, rings[-1], opening, rim)
        connect(mesh, bottom, opening, bowl, False)
        mesh.face(bottom, bowl)
        lid = Mesh()
        lid.ellipsoid(0, 0, 0, 0.25, 0.018, 0.29, rim, 24, 6)
        mesh.add(lid.transformed(dy=-0.175, dz=0.76))
        mesh.segment((-0.18, -0.19, 0.79), (-0.11, -0.17, 0.79), 0.014, chrome, 8)
        pipe = material(images, "raccoon_old_toilet_pipe", (117, 76, 59))
        route = (
            (0.08, -0.16, 0.24),
            (0.08, -0.24, 0.24),
            (0.08, -0.24, 0.14),
            (0.08, -0.20, 0.14),
            (0.08, -0.20, 0.07),
        )
        for a, b in zip(route, route[1:]):
            mesh.segment(a, b, 0.016, pipe, 8)
    return orient(mesh, props)


def partition(index, images):
    mesh = Mesh()
    wood = material(images, "raccoon_privacy_wood", (104, 58, 30))
    if images[wood].size == (16, 16):
        texture = Image.new("RGBA", (64, 128))
        for y in range(128):
            for x in range(64):
                grain = 6 * math.sin(x * 0.7 + math.sin(y * 0.035)) + 3 * math.sin(
                    x * 1.9 + y * 0.02
                )
                texture.putpixel(
                    (x, y), tuple(round(c + grain) for c in (104, 58, 30)) + (255,)
                )
        images[wood] = texture
    chrome = material(images, "raccoon_chrome", (157, 164, 162))
    outline = [(-0.27, 0.10), (0.57, 0.10), (0.57, 1.78), (0.45, 1.90), (-0.27, 1.90)]
    front = [(x, -0.155, z) for x, z in outline]
    back = [(x, -0.185, z) for x, z in outline]
    mesh.face(
        front[::-1],
        wood,
        [((x + 0.27) / 0.84, 1 - (z - 0.1) / 1.8) for x, y, z in front][::-1],
    )
    mesh.face(
        back, wood, [((x + 0.27) / 0.84, 1 - (z - 0.1) / 1.8) for x, y, z in back]
    )
    for j in range(len(outline)):
        k = (j + 1) % len(outline)
        mesh.face((front[j], front[k], back[k], back[j]), wood)
        x, z = outline[j]
        a, b = outline[k]
        mesh.segment((x, -0.15, z), (a, -0.15, b), 0.008, chrome, 6)
    mesh.segment((-0.17, -0.17, 0.03), (-0.17, -0.17, 0.23), 0.018, chrome, 10)
    mesh.frustum(-0.17, -0.17, 0.005, 0.055, 0.055, 0.025, chrome, 12)
    for z in (0.35, 0.96, 1.55):
        mesh.box(0.555, 0.59, -0.195, -0.145, z, z + 0.035, chrome)
    if index == 22:
        mesh.faces = [
            ([(y, x, z) for x, y, z in ps][::-1], mat, uv[::-1])
            for ps, mat, uv in mesh.faces
        ]
    return mesh


def paper_roll(index, props, images):
    mesh = Mesh()
    chrome = material(images, "raccoon_chrome", (157, 164, 162))
    paper = material(images, "raccoon_toilet_paper", (226, 226, 212))
    lowered = index >= 34
    shift = -30 / 78.383666 if lowered else 0
    x, y, z = 0.10, -0.24, 0.80 + shift
    mesh.segment((x, -0.46, 0.95 + shift), (x, -0.44, 0.95 + shift), 0.075, chrome, 16)
    mesh.segment((x, -0.44, 0.95 + shift), (x, -0.24, 0.95 + shift), 0.012, chrome, 8)
    mesh.segment((x, -0.24, 0.95 + shift), (x, -0.24, z), 0.012, chrome, 8)
    mesh.segment((x - 0.105, y, z), (x + 0.105, y, z), 0.090, paper, 24)
    for side in (-1, 1):
        mesh.segment(
            (x + side * 0.106, y, z), (x + side * 0.108, y, z), 0.027, "darkmetal", 12
        )
        coil = Mesh()
        coil.torus(0, 0, 0, 0.071, 0.004, paper, 16, 4)
        coil.faces = [
            ([(x + side * 0.109 + w, y + u, z + v) for u, v, w in ps], mat, uv)
            for ps, mat, uv in coil.faces
        ]
        mesh.add(coil)
    mesh.box(x - 0.075, x + 0.075, y + 0.079, y + 0.083, z - 0.13, z - 0.015, paper)
    facing = "E" if index in (33, 34) else "S"
    return orient(mesh, dict(props, Facing=facing))


def make(owner, name, props, values, image, images):
    if owner != "RaccoonCityB42" or not name.startswith("shisan_bathroom_"):
        return None
    index = int(name.rsplit("_", 1)[1])
    if index < 6:
        return (
            vanity(index, props, images),
            "Raccoon reference vanity with recessed basin and hardware",
        )
    if 8 <= index < 16:
        return bathtub(props, images), "Raccoon reference black and gold bath assembly"
    if 16 <= index < 20:
        return shower(props, images), "Raccoon reference rain shower and hose"
    if 20 <= index < 22:
        return (
            urinal(props, images),
            "Raccoon reference concave urinal and flush sensor",
        )
    if 22 <= index < 24:
        return partition(index, images), "Raccoon reference standing privacy divider"
    if 24 <= index < 32:
        return (
            toilet(index, props, images),
            "Raccoon reference closed or open-lid toilet",
        )
    if 32 <= index < 36:
        return (
            paper_roll(index, props, images),
            "Raccoon reference paper roll and mounting bracket",
        )
    return None
