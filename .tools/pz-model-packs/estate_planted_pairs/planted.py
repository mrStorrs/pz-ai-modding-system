"""Paired Estate 39 flower pots with curved leaves and branching stems."""

from collections import defaultdict
from math import cos, dist, pi, sin, sqrt
from statistics import median

from PIL import Image

from model_geometry import Mesh

SCALE = 78.383666
PAIR = {
    "robin_garden01_48": "dracaena",
    "robin_garden01_49": "dracaena",
    "robin_garden01_50": "olive",
    "robin_garden01_51": "olive",
    "robin_garden01_52": "white_berries",
    "robin_garden01_53": "white_berries",
    "robin_garden02_34": "red_berries",
    "robin_garden02_35": "red_berries",
    "robin_garden02_36": "woody",
    "robin_garden02_37": "woody",
    "robin_garden02_41": "lavender",
    "robin_garden02_42": "lavender",
}
LAYOUT = {
    "dracaena": (
        (76, 232, 0.205, 0.430, "white", "taper"),
        (48, 235, 0.133, 0.261, "white", "taper"),
        130,
        -5,
    ),
    "olive": (
        (84, 232, 0.224, 0.608, "ivory", "vase"),
        (46, 236, 0.126, 0.264, "white", "taper"),
        126,
        0,
    ),
    "white_berries": (
        (83, 233, 0.222, 0.603, "ivory", "vase"),
        (43, 239, 0.118, 0.293, "gray", "taper"),
        126,
        0,
    ),
    "red_berries": (
        (83, 233, 0.222, 0.603, "ivory", "vase"),
        (43, 239, 0.121, 0.293, "gray", "taper"),
        126,
        0,
    ),
    "woody": (
        (84, 232, 0.224, 0.608, "ivory", "vase"),
        (45, 236, 0.129, 0.267, "white", "taper"),
        126,
        0,
    ),
    "lavender": (
        (69, 225, 0.208, 0.500, "white", "taper"),
        (50, 235, 0.137, 0.313, "terracotta", "taper"),
        126,
        0,
    ),
}
PROFILES = {
    "vase": (
        (0.62, 0),
        (0.84, 0.09),
        (1, 0.27),
        (0.99, 0.49),
        (0.86, 0.69),
        (0.64, 0.88),
        (0.54, 1),
    ),
    "taper": ((0.75, 0), (0.84, 0.11), (0.93, 0.58), (1, 0.96), (0.982, 1)),
}
BASE = {
    "white": (211, 213, 200),
    "ivory": (220, 222, 214),
    "gray": (126, 120, 103),
    "terracotta": (151, 101, 62),
    "dirt": (74, 58, 38),
    "stem": (65, 72, 43),
}
FOLIAGE = {
    "dracaena": ((94, 129, 50), (122, 153, 59), (224, 203, 175), (75, 94, 44)),
    "olive": ((90, 101, 53), (121, 48, 104), (215, 187, 222), (125, 67, 94)),
    "white_berries": ((66, 99, 58), (193, 153, 151), (205, 203, 135), (88, 111, 55)),
    "red_berries": ((67, 102, 54), (176, 47, 54), (108, 92, 183), (97, 122, 47)),
    "woody": ((117, 86, 68), (81, 59, 147), (227, 186, 40), (64, 93, 120)),
    "lavender": ((83, 112, 61), (130, 56, 149), (155, 57, 64), (76, 107, 52)),
}


def shade(rgb, gain):
    return tuple(min(255, round(c * gain)) for c in rgb)


def tile(images, name, tag, rgb, patterned=False):
    key = f"estate_plant_pair_{name}_{tag}"
    if patterned:
        im = Image.new("RGBA", (8, 8))
        im.putdata(
            [
                (
                    *shade(
                        rgb,
                        (0.80, 0.92, 1.08, 1.20, 1.02)[(x * 7 + y * 23 + x * y) % 5],
                    ),
                    255,
                )
                for y in range(8)
                for x in range(8)
            ]
        )
    else:
        im = Image.new("RGBA", (1, 1), (*rgb, 255))
    images[key] = im
    return key


def point_at(u, v, z):
    d = (u - 64) / 64
    s = (v - 224 + SCALE * z) / 32
    return ((s + d) / 2, (s - d) / 2, z)


def glaze(images, name, label, canvas, ceramic, u, v, radius, height):
    fallback = BASE[ceramic]
    key = f"estate_plant_pair_{name}_{label}_glaze"
    span = radius * 72
    top = v - height * SCALE - radius * 22
    bounds = (
        max(0, round(u - span)),
        max(0, round(top)),
        min(128, round(u + span)),
        min(256, round(v + radius * 22)),
    )
    samples = []
    for r, g, b, alpha in canvas.crop(bounds).getdata():
        if ceramic == "terracotta":
            valid = r > g * 1.17 and g > b * 1.05 and 57 < r < 200
        else:
            valid = max(r, g, b) - min(r, g, b) < 47 and min(r, g, b) > (
                62 if ceramic == "gray" else 134
            )
        if alpha >= 175 and valid:
            samples.append((r, g, b))
    base = (
        tuple(
            round(fallback[c] * 0.60 + median(p[c] for p in samples) * 0.44)
            for c in range(3)
        )
        if samples
        else fallback
    )
    texture = Image.new("RGBA", (48, 64))
    for y in range(64):
        for x in range(48):
            angle = x * 2 * pi / 47
            gain = (
                1 + 0.032 * sin(angle * 4 + y * 0.26) + 0.023 * sin(y / 8 + angle * 6)
            )
            if y < 2 and ceramic != "gray":
                gain += 0.045
            if y > 58:
                gain -= 0.045
            texture.putpixel((x, y), (*shade(base, gain), 255))
    images[key] = texture
    return key


def vessel(mesh, x, y, radius, h, profile, outer, inside, dirt, finish):
    sides = 12 if profile == "vase" else 10
    outline = [(r * radius, z * h) for r, z in PROFILES[profile]]
    rim = outline[-1][0]
    wall = min(0.018, rim * 0.15)
    outline += [
        (rim - wall, h),
        (rim - wall * 1.22, h - 0.058),
        (min(rim - wall * 1.35, radius * 0.68), 0.022),
    ]
    rings = [
        [
            (x + r * cos(i * 2 * pi / sides), y + r * sin(i * 2 * pi / sides), z)
            for i in range(sides)
        ]
        for r, z in outline
    ]
    part = Mesh()
    part.face(list(reversed(rings[0])), outer)
    for step, (low, high) in enumerate(zip(rings, rings[1:])):
        mat = inside if step >= len(PROFILES[profile]) else finish
        low_v, high_v = (1 - ring[0][2] / h for ring in (low, high))
        for i in range(sides):
            j = (i + 1) % sides
            u0, u1 = i / sides, (i + 1) / sides
            part.face(
                [low[i], low[j], high[j], high[i]],
                mat,
                [(u0, low_v), (u1, low_v), (u1, high_v), (u0, high_v)],
            )
    part.face(rings[-1], inside)
    part.smooth({finish, inside})
    mesh.add(part)
    soil_z = h - 0.049
    mesh.frustum(
        x,
        y,
        0.019,
        min(rim - wall * 1.38, radius * 0.66),
        rim - wall * 0.66,
        soil_z - 0.019,
        dirt,
        sides,
    )
    return soil_z


def norm(v):
    length = sqrt(sum(x * x for x in v))
    return tuple(x / length for x in v)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def lerp(a, b, fraction):
    return tuple(x + (y - x) * fraction for x, y in zip(a, b))


def leaf(mesh, a, b, width, mat):
    unit = norm(tuple(y - x for x, y in zip(a, b)))
    edge = norm(cross((0, 0, 1) if abs(unit[2]) < 0.96 else (1, 0, 0), unit))
    normal = cross(unit, edge)
    center = lerp(a, b, 0.38)
    lo = tuple(p - u * width for p, u in zip(center, edge))
    hi = tuple(p + u * width for p, u in zip(center, edge))
    top = tuple(p + u * 0.008 for p, u in zip(center, normal))
    bottom = tuple(p - u * 0.007 for p, u in zip(center, normal))
    ring = (a, lo, b, hi)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([ring[i], ring[j], top], mat)
        mesh.face([ring[j], ring[i], bottom], mat)


def shoot(mesh, a, b, radius, mat, sides=4):
    mesh.segment(a, lerp(a, b, 1 + 0.019 / dist(a, b)), radius, mat, sides)


def color_distance(rgb, target):
    return sum((a - b) ** 2 for a, b in zip(rgb, target))


def plant_sites(canvas, center, other, target, flower_colors, small):
    cu, cv, radius, _, _, _ = center
    su, sv, _, _, _, _ = other
    group = defaultdict(list)
    if small:
        width = 18 if target in ((125, 67, 94), (64, 93, 120), (75, 94, 44)) else 28
        top = cv - (112 if width == 18 else 67)
    else:
        width = 34 if target != (83, 112, 61) else 31
        top = 44
    bottom = cv - 17
    for v in range(top, bottom):
        for u in range(max(0, cu - width), min(128, cu + width + 1)):
            r, g, b, a = canvas.getpixel((u, v))
            if a < 140 or max(r, g, b) < 40:
                continue
            if not small and v > sv - 65 and abs(u - su) < 15 and abs(u - cu) > 19:
                continue
            rgb = (r, g, b)
            limit = 66 if target in ((90, 101, 53), (117, 86, 68)) else 60
            d = color_distance(rgb, target)
            bloom = min(color_distance(rgb, c) for c in flower_colors)
            if bloom < min(d * 0.75, 67**2):
                tag = True
            elif d < limit**2:
                tag = False
            else:
                continue
            group[(u // (8 if small else 10), v // (8 if small else 10), tag)].append(
                (u, v, r, g, b)
            )
    sites = []
    for (_, _, bloom), pixels in group.items():
        if len(pixels) < (3 if bloom else 4):
            continue
        u, v, *rgb = (median(p[i] for p in pixels) for i in range(5))
        sites.append(
            (len(pixels), u + 0.5, v + 0.5, tuple(round(c) for c in rgb), bloom)
        )
    return sites


def occupy(sites, max_leaves, max_blooms):
    # Keep sparse upper tips before selecting the densest areas farther down.
    leaves = sorted((s for s in sites if not s[-1]), reverse=True)
    blooms = sorted((s for s in sites if s[-1]), reverse=True)

    def sample(group, count):
        if len(group) <= count:
            return group
        tips = sorted(group, key=lambda s: s[2])[: count // 3]
        return tips + [r for r in group if r not in tips][: count - len(tips)]

    return sample(leaves, max_leaves) + sample(blooms, max_blooms)


def grow(mesh, images, name, tag, x, y, z, seeds, wood, leafy, dense):
    bark = tile(images, name, tag + "_stalk", wood)
    if dense:
        color = tile(images, name, tag + "_crown", shade(leafy, 1.12), True)
        for i in range(4 if tag == "small" else 7):
            angle = i * 2.399963 + 0.32
            radius = (0.097 + 0.031 * sin(i * 1.92)) if tag == "large" else 0.068
            height = (0.28 + 0.105 * i) if tag == "large" else (0.12 + 0.073 * i)
            center = (x + radius * cos(angle), y + radius * sin(angle), z + height)
            shoot(mesh, (x, y, z - 0.020 + i * 0.001), center, 0.007, bark, 3)
            scale = (1.03 - 0.052 * i) if tag == "large" else 0.79
            if PAIR[name] in ("white_berries", "red_berries"):
                scale *= 0.64
            mesh.ellipsoid(
                *center, 0.153 * scale, 0.132 * scale, 0.160 * scale, color, 6, 2
            )
    for i, (density, u, v, rgb, flower) in enumerate(seeds):
        d = (u - 64) / 64
        diagonal = x + y + (0.246 if tag == "large" else 0.158) * sin(i * 2.399)
        point = (
            (diagonal + d) / 2,
            (diagonal - d) / 2,
            (224 + 32 * diagonal - v) / SCALE,
        )
        if point[2] < z + 0.016:
            continue
        angle = i * 2.399963
        root = (x + 0.033 * cos(angle), y + 0.033 * sin(angle), z - 0.026)
        shoot(mesh, root, point, 0.0055 if flower else 0.007, bark, 3)
        material = tile(images, name, tag + f"_leaf_{i}", shade(rgb, 1.21), True)
        length = (
            (0.063 + 0.007 * sqrt(density))
            if flower
            else (0.088 + 0.006 * sqrt(density))
        )
        shoot_base = lerp(root, point, 0.76)
        if flower:
            mesh.ellipsoid(
                *point, length * 0.42, length * 0.39, length * 0.30, material, 5, 2
            )
            if i % 2:
                petal = tile(images, name, tag + f"_core_{i}", shade(rgb, 0.82))
                mesh.ellipsoid(
                    point[0],
                    point[1],
                    point[2] + length * 0.21,
                    length * 0.18,
                    length * 0.17,
                    length * 0.18,
                    petal,
                    4,
                    2,
                )
        else:
            for j in range(2):
                theta = angle + j * 2.4
                tip = (
                    point[0] + length * cos(theta),
                    point[1] + length * sin(theta),
                    point[2] + 0.024 + j * 0.041,
                )
                leaf(
                    mesh,
                    lerp(shoot_base, point, 0.93 - j * 0.13),
                    tip,
                    length * 0.30,
                    material,
                )


def strap(mesh, a, b, c, d, width, material):
    path = (a, b, c, d)
    widths = (0.48, 1, 0.76, 0.14)
    side = norm(cross((0, 0, 1), tuple(q - p for p, q in zip(a, b))))
    rings = []
    for i, center in enumerate(path):
        unit = norm(
            tuple(q - p for p, q in zip(path[max(0, i - 1)], path[min(3, i + 1)]))
        )
        dorsal = cross(unit, side)
        rings.append(
            [
                tuple(p + ac * s + bc * t for p, s, t in zip(center, side, dorsal))
                for ac, bc in (
                    (width * widths[i], 0),
                    (0, 0.013),
                    (-width * widths[i], 0),
                    (0, -0.008),
                )
            ]
        )
    mesh.face(list(reversed(rings[0])), material)
    for row,(first, second) in enumerate(zip(rings, rings[1:])):
        for i in range(4):
            j = (i + 1) % 4
            u = (0,0.5,1,0.5)
            v0,v1 = row/3,(row+1)/3
            mesh.face([first[i], first[j], second[j]], material,[(u[i],v0),(u[j],v0),(u[j],v1)])
            mesh.face([first[i], second[j], second[i]], material,[(u[i],v0),(u[j],v1),(u[i],v1)])
    mesh.face(rings[-1], material)


def dracaena(mesh, images, name, x, y, z, canvas):
    stem = tile(images, name, "dracaena_stem", (74, 105, 45))
    green = tile(images, name, "dracaena_green", (119, 151, 61), True)
    dark = tile(images, name, "dracaena_shadow", (64, 97, 36), True)
    blade_colors = sorted([p for p in canvas.getdata() if p[3]==255 and p[1]>p[0]*1.1
                           and p[1]>p[2]*1.7 and 40<p[1]<170],key=lambda p:p[1])
    for key,start in ((green,0.30),(dark,0.10)):
        texture = Image.new("RGBA",(12,24))
        for v in range(24):
            for u in range(12):
                vein = max(0,1-abs(u-5.5)/5.5)
                percentile = start+0.43*vein+0.035*((v+2*u)%4)
                texture.putpixel((u,v),blade_colors[int(percentile*(len(blade_colors)-1))])
        images[key] = texture
    for j, (dx, dy, h) in enumerate(
        (
            (-0.101, 0.046, 1.14),
            (0.065, -0.045, 1.28),
            (0.096, 0.050, 0.58),
            (-0.029, -0.088, 0.77),
        )
    ):
        a = (x + dx * 0.4, y + dy * 0.4, z - 0.029)
        end = (x + dx, y + dy, z + h)
        shoot(mesh, a, end, 0.012 if j < 2 else 0.009, stem)
        for i in range(7 if j < 2 else 6):
            angle = i * 2.399963 + j * 0.82
            height = 0.019 + i % 3 * 0.079
            anchor = lerp(a, end, 1 - height / h)
            side = 0.226 + i % 3 * 0.037 if j < 2 else 0.174 + i % 3 * 0.029
            ridge = (
                anchor[0] + side * 0.47 * cos(angle),
                anchor[1] + side * 0.47 * sin(angle),
                anchor[2] + 0.092,
            )
            middle = (
                anchor[0] + side * 0.93 * cos(angle),
                anchor[1] + side * 0.93 * sin(angle),
                anchor[2] - 0.010,
            )
            tip = (
                anchor[0] + side * 0.78 * cos(angle + 0.14),
                anchor[1] + side * 0.78 * sin(angle + 0.14),
                anchor[2] - 0.387 - i % 2 * 0.072,
            )
            strap(
                mesh,
                anchor,
                ridge,
                middle,
                tip,
                0.044 if j < 2 else 0.034,
                green if i % 3 else dark,
            )


def add_clustered_flowers(mesh, images, name, family, label, root, bloom, leafy):
    berry = family in ("white_berries", "red_berries")
    lavender = family == "lavender" and label == "large"
    if not berry and not lavender:
        return
    x, y, z = root
    stalk = tile(images, name, label + "_flower_stalk", shade(leafy, 0.90))
    bright = tile(images, name, label + "_flower_tips", shade(bloom, 1.18), True)
    count = (25 if label == "large" else 17) if berry else (11 if label == "large" else 9)
    for index in range(count):
        angle = index * 2.399963
        radius = (
            0.10 + 0.07 * (index % 3) / 2
            if label == "large"
            else 0.070 + 0.027 * (index % 2)
        )
        height = (
            0.31 + 0.49 * index / (count - 1) if label == "large" else 0.11 + 0.22 * index / (count - 1)
        )
        if berry:
            radius *= 1.2
        if lavender:
            height += 0.09
        tip = (x + radius * cos(angle), y + radius * sin(angle), z + height)
        shoot(mesh, root, tip, 0.0048, stalk, 4)
        for knot in range(3 if lavender else 2):
            lift = -0.058 * knot if lavender else 0.031 * knot
            dx = 0.021 * cos(angle + knot * pi)
            dy = 0.021 * sin(angle + knot * pi)
            if berry:
                base = lerp(root, tip, 0.91)
                fruit = (tip[0] + dx, tip[1] + dy, tip[2] + lift)
                shoot(mesh, base, fruit, 0.004, stalk, 3)
                angle_leaf = angle + knot * pi + 0.7
                leaf_tip = (base[0] + 0.065*cos(angle_leaf), base[1] + 0.065*sin(angle_leaf), base[2] + 0.025)
                blade = tile(images, name, label + "_fruit_leaf", leafy, True)
                if knot == 0:
                    leaf(mesh, base, leaf_tip, 0.019, blade)
            mesh.ellipsoid(
                tip[0] + dx,
                tip[1] + dy,
                tip[2] + lift,
                0.027 if lavender else 0.022,
                0.022 if lavender else 0.021,
                0.035 if lavender else 0.020,
                bright,
                4 if berry else 5,
                2,
            )


def woody_pair(mesh, images, name, label, x, y, z):
    large = label == "large"
    bark = tile(images, name, label + "_branch", (84, 52, 44) if large else (86, 76, 44), True)
    foliage = tile(images, name, label + "_blade", (109, 72, 62) if large else (66, 93, 115), True)
    flower = tile(images, name, label + "_blossom", (66, 48, 117) if large else (203, 166, 45), True)
    for index in range(5 if large else 2):
        angle = index * 2.399
        reach = 0.095 * index if large else 0.048 * index
        height = (1.16 if large else 0.96) - index * 0.12
        root = (x, y, z - 0.018)
        tip = (x + reach*cos(angle), y + reach*sin(angle), z + height)
        shoot(mesh, root, tip, 0.013 if large else 0.008, bark, 5)
        for level in range(8):
            base = lerp(root, tip, 0.18 + 0.095 * level)
            theta = level * 2.399 + angle
            spread = 0.20 if large else 0.125
            end = (base[0]+spread*cos(theta), base[1]+spread*sin(theta), base[2]+0.10)
            shoot(mesh, base, end, 0.005, bark, 3)
            leaf(mesh, lerp(base,end,0.25), end, 0.035 if large else 0.028, foliage)
            if level >= 6:
                mesh.ellipsoid(*end, 0.036, 0.031, 0.037, flower, 5, 2)
        mesh.ellipsoid(*tip, 0.033, 0.027, 0.024, flower, 5, 2)


def lavender_pair(mesh, images, name, label, x, y, z):
    tall = label == "large"
    stem = tile(images, name, label + "_sprigs", (73, 84, 49), True)
    green = tile(images, name, label + "_green", (110, 129, 77) if tall else (72, 91, 52), True)
    blossoms = [tile(images, name, label + "_floret_" + str(i), rgb, True)
                for i, rgb in enumerate(((76, 43, 99), (123, 64, 127)) if tall
                                        else ((140, 77, 96), (170, 97, 113)))]
    for i in range(10 if tall else 26):
        angle = i * 2.399963
        reach = (0.045 + 0.03*(i%8)) if tall else (0.06 + 0.013*(i%12))
        h = (1.03 - 0.058*(i%8)) if tall else (0.30 - 0.013*(i%12))
        root = (x+0.035*cos(angle), y+0.035*sin(angle), z-0.012)
        tip = (x+reach*cos(angle), y+reach*sin(angle), z+h)
        shoot(mesh,root,tip,0.008 if tall else 0.005,stem,4)
        for j in range(6):
            base = lerp(root,tip,0.17+j*0.115)
            theta = angle + j*2.399963
            width = 0.105 if tall else 0.074
            end = (base[0]+width*cos(theta), base[1]+width*sin(theta), base[2]+width*0.85)
            leaf(mesh,base,end,0.025 if tall else 0.020,green)
        for j in range(4 if tall else 2):
            pos = lerp(root,tip,1-j*(0.078 if tall else 0.10))
            size = 0.030 if tall else 0.016
            mesh.ellipsoid(*pos,size,size*0.85,size,blossoms[(i+j)%2],5,2)


def make(owner, name, props, values, image, images, source_art=None):
    family = PAIR[name]
    large, small, mirror, raise_v = LAYOUT[family]
    if props["Facing"] in ("S", "N"):
        large = (mirror - large[0], large[1] + raise_v, *large[2:])
        companion_spacing = 2 if family == "dracaena" else 0
        small = (mirror - small[0] + companion_spacing, small[1] + raise_v, *small[2:])
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    mesh = Mesh()
    dirt = tile(images, name, "soil", BASE["dirt"], True)
    main_color, main_bloom, small_bloom, small_color = FOLIAGE[family]
    for label, data, other, color, bloom in (
        ("large", large, small, main_color, main_bloom),
        ("small", small, large, small_color, small_bloom),
    ):
        u, v, radius, h, ceramic, profile = data
        x, y, _ = point_at(u, v, 0)
        if family == "lavender" and label == "small":
            ox, oy, _ = point_at(other[0], other[1], 0)
            distance = dist((x,y),(ox,oy))
            x += 0.058*(x-ox)/distance
            y += 0.058*(y-oy)/distance
        color_key = tile(images, name, label + "_ceramic", BASE[ceramic])
        recess = tile(images, name, label + "_inside", shade(BASE[ceramic], 0.56))
        finish = glaze(images, name, label, canvas, ceramic, u, v, radius, h)
        z = vessel(mesh, x, y, radius, h, profile, color_key, recess, dirt, finish)
        if family == "lavender":
            lavender_pair(mesh, images, name, label, x, y, z)
        elif family == "woody":
            woody_pair(mesh, images, name, label, x, y, z)
        elif family == "dracaena" and label == "large":
            dracaena(mesh, images, name, x, y, z, canvas)
        else:
            sites = plant_sites(canvas, data, other, color, (bloom,), label == "small")
            seeds = occupy(
                sites, 26 if label == "large" else 13, 15 if label == "large" else 8
            )
            bark = (
                (91, 64, 45)
                if label == "large" and family == "woody"
                else shade(color, 0.76)
            )
            dense = family in ("white_berries", "red_berries", "lavender") and (
                label == "small" or family != "lavender"
            )
            if family == "olive":
                stalk = tile(images,name,label+"_central_stem",shade(color,0.68))
                for index in range(2 if label=="large" else 1):
                    height = 0.99-index*0.24 if label=="large" else 0.69
                    root = (x+index*0.018,y,z-0.015)
                    tip = (x+index*0.068,y-index*0.048,z+height)
                    shoot(mesh,root,tip,0.013,stalk,5)
                    for n in range(12):
                        t = 0.13+0.066*n
                        anchor = lerp(root,tip,t)
                        angle = n*2.399+index
                        reach = (0.14 if label=="large" else 0.095)*(1-0.40*t)
                        end = (anchor[0]+reach*cos(angle),anchor[1]+reach*sin(angle),anchor[2]+0.065)
                        foliage = tile(images,name,label+"_lanceolate",color,True)
                        leaf(mesh,anchor,end,0.025 if label=="large" else 0.021,foliage)
            grow(mesh, images, name, label, x, y, z, seeds, bark, color, dense)
            add_clustered_flowers(
                mesh, images, name, family, label, (x, y, z), bloom, color
            )
    return (
        mesh,
        f"Paired planted {family.replace('_', ' ')} display with open ceramic vessels and rooted foliage",
    )
