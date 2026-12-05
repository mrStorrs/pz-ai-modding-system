"""Wooden trellis bench with two pots and separate climbing and upright plants."""

from collections import defaultdict
from math import cos, dist, pi, sin
from statistics import median

from PIL import Image

from model_geometry import Mesh

SCALE = 78.383666
DECK = 0.407
RIM = 0.708
SOIL = 0.679
PLANT = {
    "robin_garden01_8": ("pink", 1.29, 1.53),
    "robin_garden01_9": ("pink", 1.29, 1.53),
    "robin_garden01_10": ("yellow", 1.25, 1.45),
    "robin_garden01_11": ("yellow", 1.25, 1.45),
    "robin_garden01_22": ("green", 1.25, 1.45),
    "robin_garden01_23": ("green", 1.25, 1.45),
    "robin_garden02_48": ("brown", 1.21, 1.33),
    "robin_garden02_49": ("brown", 1.21, 1.33),
}
POT_Y = (-0.139, 0.242)
POT_X = -0.093
TRELLIS_X = -0.236


def raise_color(color, gain):
    return tuple(min(255, round(c * gain)) for c in color)


def rgb_median(pixels):
    return tuple(round(median(p[c] for p in pixels)) for c in range(3))


def swatch(images, name, suffix, rgb):
    key = f"estate_trellis_{name}_{suffix}"
    images[key] = Image.new("RGBA", (1, 1), (*rgb, 255))
    return key


def paint_wood(images, name, canvas, finish, pot):
    key = f"estate_trellis_{name}_{finish}"
    field = Image.new("RGBA", canvas.size)
    base = (
        (171, 135, 83)
        if finish == "wood"
        else (219, 197, 154)
        if pot == "cream"
        else (194, 155, 101)
    )
    pixels = []
    for i, (r, g, b, a) in enumerate(canvas.getdata()):
        y = i // canvas.width
        grain = a >= 180 and r > g * 1.08 and g > b * 1.18 and r > 91
        if finish == "wood" and grain:
            rgb = raise_color((r, g, b), 1.14)
        elif (
            finish == "planter"
            and a >= 180
            and r > 119
            and y > 168
            and r > g > b
            and r - b < 83
        ):
            rgb = raise_color((r, g, b), 1.15)
        else:
            gain = 1.022 if y % 5 in (0, 1) else 0.986
            rgb = raise_color(base, gain)
        pixels.append((*rgb, 255))
    field.putdata(pixels)
    images[key] = field
    return key


def project(p):
    x, y, z = p
    return ((63.5 + 64 * (x - y)) / 127, (223.5 + 32 * (x + y) - SCALE * z) / 255)


def front_paint(mesh, reflected, swatches):
    textured = Mesh()
    for points, material, uvs in mesh.faces:
        if reflected:
            points = [(y + 0.002, x - 0.014, z) for x, y, z in reversed(points)]
        else:
            points = [(x - 0.023, y + 0.023, z) for x, y, z in points]
        a, b, c = points[:3]
        nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1])
        ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2])
        nz = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if nx + ny + 0.81 * nz > 0 and material in swatches:
            uvs = [tuple(max(0, min(1, t)) for t in project(p)) for p in points]
            material = swatches[material]
        textured.face(points, material, uvs)
    return textured


def stand(wood, planter, soil, high):
    mesh = Mesh()
    mesh.box(-0.256, 0.056, -0.356, 0.597, DECK - 0.062, DECK, wood)
    mesh.box(-0.244, 0.044, -0.342, 0.583, DECK - 0.096, DECK - 0.057, wood)
    for x in (-0.219, 0.017):
        for y in (-0.312, 0.553):
            mesh.box(x - 0.027, x + 0.027, y - 0.028, y + 0.028, 0, DECK - 0.077, wood)
    for y in POT_Y:
        mesh.box(
            POT_X - 0.122,
            POT_X + 0.122,
            y - 0.163,
            y + 0.163,
            DECK - 0.005,
            DECK + 0.051,
            planter,
        )
        for x in (POT_X - 0.124, POT_X + 0.124):
            mesh.box(
                x - 0.012, x + 0.012, y - 0.168, y + 0.168, DECK + 0.043, RIM, planter
            )
        for sign in (-1, 1):
            edge = y + sign * 0.158
            mesh.box(
                POT_X - 0.117,
                POT_X + 0.117,
                edge - 0.013,
                edge + 0.013,
                DECK + 0.046,
                RIM - 0.002,
                planter,
            )
        mesh.box(
            POT_X - 0.113, POT_X + 0.113, y - 0.149, y + 0.149, DECK + 0.039, SOIL, soil
        )
        for x in (POT_X - 0.126, POT_X + 0.126):
            mesh.box(
                x - 0.016,
                x + 0.016,
                y - 0.171,
                y + 0.171,
                RIM - 0.023,
                RIM + 0.003,
                planter,
            )
        for edge in (y - 0.162, y + 0.162):
            mesh.box(
                POT_X - 0.112,
                POT_X + 0.112,
                edge - 0.012,
                edge + 0.012,
                RIM - 0.023,
                RIM + 0.003,
                planter,
            )
    for y, height in ((-0.300, high - 0.087), (0.521, high - 0.149)):
        mesh.box(
            TRELLIS_X - 0.016,
            TRELLIS_X + 0.016,
            y - 0.016,
            y + 0.016,
            DECK - 0.012,
            height,
            wood,
        )
    for z0 in (high - 0.20, high - 0.37):
        mesh.box(
            TRELLIS_X - 0.014, TRELLIS_X + 0.014, -0.312, 0.533, z0, z0 + 0.028, wood
        )
    for y in (-0.143, 0.040, 0.229, 0.402):
        mesh.box(
            TRELLIS_X - 0.012,
            TRELLIS_X + 0.012,
            y - 0.010,
            y + 0.010,
            0.698,
            high - 0.17,
            wood,
        )
    return mesh


def foliage_cells(canvas, family, low, high):
    bins = defaultdict(list)
    for v in range(75, 207):
        for u in range(128):
            r, g, b, a = canvas.getpixel((u, v))
            if a < 155 or max(r, g, b) < 35:
                continue
            green = g > r * 0.96 and g > b * 1.14
            pink = r > g * 1.14 and b > g * 1.03
            yellow = r > 90 and g > 85 and b < min(r, g) * 0.69 and g > r * 0.88
            brown = r > g * 1.20 and 36 < r < 133 and b > g * 0.68
            match = {"pink": pink, "yellow": yellow, "green": green, "brown": brown}
            if match[family]:
                bins[(u // 8, v // 8, True)].append((u, v, r, g, b))
            if pink if family == "green" else green:
                bins[(u // 8, v // 8, False)].append((u, v, r, g, b))
    plants, vines = [], []
    for (_, _, pot), pixels in bins.items():
        if len(pixels) < (7 if pot else 4):
            continue
        u, v = (median(p[k] for p in pixels) + 0.5 for k in range(2))
        d = (u - 64) / 64
        if pot:
            x0, x1 = POT_X - 0.155, POT_X + 0.168
            x0, x1 = max(x0, -0.365 + d), min(x1, 0.553 + d)
            x0 = max(x0, (d + (v - 224 + SCALE * (SOIL + 0.018)) / 32) / 2)
            x1 = min(x1, (d + (v - 224 + SCALE * low) / 32) / 2)
            if x1 <= x0:
                continue
            x = x0 + (x1 - x0) * (
                0.21 + 0.58 * ((round(u) * 37 + round(v) * 19) % 101) / 101
            )
        else:
            x = TRELLIS_X + 0.025 * cos(0.69 * v + u * 0.13)
        y = x - d
        z = (224 + 32 * (x + y) - v) / SCALE
        if not pot and not (DECK + 0.13 < z < high + 0.025 and -0.399 < y < 0.600):
            continue
        data = (len(pixels), (x, y, z), rgb_median([p[2:] for p in pixels]))
        (plants if pot else vines).append(data)
    # Spread out comparable leaf samples before retaining the densest regions.
    vines.sort(reverse=True)
    climb = [site for site in vines if site[1][2] < high - 0.29][:12]
    crown = [site for site in vines if site[1][2] >= high - 0.29][:10]
    return sorted(plants, reverse=True)[:19], climb + crown


def leaves(mesh, center, angle, length, width, rise, color):
    x, y, z = center
    dx, dy = cos(angle), sin(angle)
    rim = [
        (x - 0.011 * dx, y - 0.011 * dy, z),
        (
            x + dx * length * 0.42 + dy * width,
            y + dy * length * 0.42 - dx * width,
            z + rise * 0.57,
        ),
        (x + dx * length, y + dy * length, z + rise),
        (
            x + dx * length * 0.42 - dy * width,
            y + dy * length * 0.42 + dx * width,
            z + rise * 0.57,
        ),
    ]
    top = (x + dx * length * 0.42, y + dy * length * 0.42, z + rise * 0.57 + 0.009)
    underside = (top[0], top[1], top[2] - 0.014)
    for i in range(4):
        j = (i + 1) % 4
        mesh.face([rim[i], rim[j], top], color)
        mesh.face([rim[j], rim[i], underside], color)


def shoot(mesh, root, point, stem):
    extend = 0.023 / dist(root, point)
    tip = tuple(b + (b - a) * extend for a, b in zip(root, point))
    mesh.segment(root, tip, 0.009, stem, 3)


def mottled_leaf(images, name, label, rgb):
    key = f"estate_trellis_{name}_{label}"
    patch = Image.new("RGBA", (8, 8))
    patch.putdata(
        [
            (
                *raise_color(
                    rgb,
                    (0.78, 1.04, 1.15, 1.24, 0.94)[
                        (x * 13 + y * 17 + (x // 2) * (y // 2)) % 5
                    ],
                ),
                255,
            )
            for y in range(8)
            for x in range(8)
        ]
    )
    images[key] = patch
    return key


def plant(mesh, images, name, family, plants, vines, high):
    leaf_rgb = rgb_median([color for _, _, color in plants])
    climber_rgb = rgb_median([color for _, _, color in vines])
    leafy = mottled_leaf(images, name, "understory", raise_color(leaf_rgb, 1.07))
    stem = swatch(images, name, "stem", raise_color(climber_rgb, 0.67))
    for y in POT_Y:
        for offset, z in ((-0.069, SOIL + 0.115), (0.050, SOIL + 0.165)):
            if family in ("pink","yellow","green","brown"):
                root = (POT_X, y+offset, SOIL-0.012)
                for k in range(7):
                    angle = k*2.399
                    tip = (root[0]+0.082*cos(angle),root[1]+0.082*sin(angle),z+0.105)
                    shoot(mesh,root,tip,stem)
                    for side in (-1,1):
                        branch = (tip[0]+0.053*cos(angle+side),tip[1]+0.053*sin(angle+side),tip[2]-0.025)
                        junction = tuple(a+(b-a)*0.48 for a,b in zip(root,tip))
                        mesh.segment(junction,branch,0.005,stem,3)
                        leaves(mesh,branch,angle+side,0.073,0.029,0.056,leafy)
                        leaves(mesh,tip,angle+side*0.75,0.067,0.019,0.047,leafy)
                continue
            mesh.ellipsoid(
                POT_X + 0.024, y + offset, z, 0.140, 0.124, 0.182, leafy, 6, 3
            )
        for index in range(4):
            angle = index * 2.4
            leaves(
                mesh,
                (POT_X + 0.024, y + 0.025 * sin(angle), SOIL + 0.08 + 0.05 * index),
                angle,
                0.143,
                0.042,
                0.079,
                leafy,
            )
    for i, (_, point, rgb) in enumerate(plants):
        x, y, z = point
        root_y = min(POT_Y, key=lambda cy: abs(y - cy))
        root_y = min(root_y + 0.118, max(root_y - 0.118, y))
        root_x = min(POT_X + 0.080, max(POT_X - 0.090, x))
        shoot(mesh, (root_x, root_y, SOIL - 0.027), point, stem)
        color = swatch(images, name, f"bush_{i}", raise_color(rgb, 1.17))
        for j in range(2):
            angle = i * 2.399 + j * 2 * pi / 3
            leaves(
                mesh,
                point,
                angle,
                0.113 + 0.014 * (i % 3),
                0.041,
                0.068 + 0.009 * (j % 2),
                color,
            )
        if i % 2 == 0:
            mesh.ellipsoid(
                x,
                y,
                z + 0.027,
                0.024 if family == "pink" else 0.050,
                0.023 if family == "pink" else 0.044,
                0.045 if family == "pink" else 0.067,
                mottled_leaf(images, name, f"cluster_{i}", rgb),
                4,
                2,
            )
    for i, (_, point, rgb) in enumerate(vines):
        x, y, z = point
        if z > high - 0.35:
            root = (TRELLIS_X, min(0.52, max(y, -0.30)), high - 0.188)
        else:
            rail_y = min(
                (-0.30, -0.143, 0.04, 0.229, 0.402, 0.521), key=lambda t: abs(t - y)
            )
            root = (TRELLIS_X, rail_y, max(0.73, min(z - 0.019, high - 0.191)))
        shoot(mesh, root, point, stem)
        color = swatch(images, name, f"vine_{i}", raise_color(rgb, 1.14))
        if i % 3 == 0:
            mesh.ellipsoid(x, y, z, 0.040, 0.047, 0.060, color, 4, 2)
        for j in range(2):
            leaves(
                mesh,
                point,
                i * 2.399 + j * pi,
                0.130 + 0.01 * (i % 3),
                0.040,
                0.063 + 0.014 * j,
                color,
            )
    climber = mottled_leaf(
        images, name, "climbing_sprigs", raise_color(climber_rgb, 1.15)
    )
    for index, y in enumerate((-0.266, 0.098, 0.485)):
        roots = [
            (POT_X - 0.038, min(POT_Y, key=lambda pos: abs(pos - y)), SOIL - 0.022),
            (TRELLIS_X + 0.018, y, SOIL + 0.160),
        ]
        roots.extend(
            (
                TRELLIS_X + 0.021 + 0.026 * cos(level * 1.8),
                y + 0.046 * sin(level * 1.57),
                SOIL + 0.180 + (high - SOIL - 0.198) * level / 5,
            )
            for level in range(1, 6)
        )
        for level, (root, point) in enumerate(zip(roots, roots[1:])):
            shoot(mesh, root, point, stem)
            leaves(mesh, point, 2.1 * level + index, 0.112, 0.034, 0.064, climber)
            leaves(mesh, point, 2.1 * level + index + pi, 0.090, 0.031, -0.046, climber)


def source_patch(canvas, bounds, target):
    pixels = canvas.load()
    best = None
    for y in range(bounds[1], bounds[3]-3, 2):
        for x in range(bounds[0], bounds[2]-3, 2):
            patch = [pixels[x+i,y+j] for j in range(4) for i in range(4)]
            if min(p[3] for p in patch) < 245:
                continue
            error = sum((p[k]-target[k])**2 for p in patch for k in range(3))
            if best is None or error < best[0]:
                best = (error,x,y)
    _,x,y = best
    return canvas.crop((x,y,x+4,y+4)).convert("RGB").convert("RGBA")


def make(owner, name, props, values, image, images, source_art=None):
    family, low, high = PLANT[name]
    reflected = props["Facing"] == "S"
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, tuple(values[4:6]))
    source = canvas.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if reflected else canvas
    pot = "cream" if family in ("pink", "brown") else "ochre"
    wood = swatch(images, name, "wood_grain_base", (169, 132, 79))
    planter = swatch(
        images,
        name,
        "pot_grain_base",
        (210, 188, 148) if pot == "cream" else (185, 145, 92),
    )
    soil = swatch(images, name, "soil", (53, 45, 32))
    materials = {
        wood: paint_wood(images, name, canvas, "wood", pot),
        planter: paint_wood(images, name, canvas, "planter", pot),
    }
    mesh = stand(wood, planter, soil, high)
    plants, vines = foliage_cells(source, family, low, high)
    plant(mesh, images, name, family, plants, vines, high)
    if family in ("pink","yellow","green","brown"):
        images[wood] = source_patch(source,(10,180,94,230),(164,131,82))
        images[planter] = source_patch(source,(10,165,86,207),(210,187,151) if pot == "cream" else (190,151,94))
        for key in list(images):
            if key.startswith(f"estate_trellis_{name}_cluster_") or key == f"estate_trellis_{name}_understory":
                images[key] = source_patch(source,(15,128,90,181),rgb_median([color for _,_,color in plants]))
    return (
        front_paint(mesh, reflected, materials),
        f"Wooden two-pot trellis bench with {family} shrub foliage and separate climbing leaves",
    )
