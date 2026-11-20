"""Source-fit Melos ceramic vessels with individually shaped stems and foliage."""

from math import cos, hypot, sin, tau
from statistics import median

from PIL import Image

from estate_tabletop.light_jukebox_m1t1 import project_front
from havenfall_windows.geometry import store
from model_geometry import Mesh


OWNER = "melos_tiles_for_miles_pack"
# The foliage class determines the actual growth structure and edge silhouette.
SPECIES = {
    5: (0.226, 0.350, "rounded", "tropical"),
    6: (0.268, 0.345, "round", "cactus"),
    7: (0.293, 0.365, "clay", "broad"),
    8: (0.226, 0.391, "dark", "rose"),
    10: (0.395, 0.337, "clay", "rosette"),
    11: (0.254, 0.364, "clay", "geranium"),
    12: (0.229, 0.353, "clay", "rose"),
    13: (0.255, 0.382, "urn", "grass"),
    14: (0.173, 0.226, "clay", "geranium"),
    15: (0.221, 0.321, "clay", "hydrangea"),
    26: (0.228, 0.326, "white", "fern"),
    27: (0.228, 0.326, "white", "fern"),
    28: (0.294, 0.434, "round", "daisy"),
    29: (0.294, 0.434, "round", "daisy"),
    30: (0.158, 0.237, "clay", "lily"),
    31: (0.158, 0.237, "clay", "lily"),
    32: (0.220, 0.430, "jug", "lavender"),
    33: (0.219, 0.431, "jug", "lavender"),
    34: (0.220, 0.430, "jug", "lavender"),
    35: (0.293, 0.371, "round", "columnar"),
    36: (0.264, 0.450, "round", "reeds"),
    37: (0.245, 0.434, "white", "cattail"),
    38: (0.215, 0.387, "urn", "tropical_bloom"),
    84: (0.218, 0.324, "clay", "sapling"),
    85: (0.218, 0.324, "clay", "sapling"),
    86: (0.218, 0.324, "clay", "sapling"),
    87: (0.218, 0.324, "clay", "sapling"),
}
FLOWERS = {
    6: (172, 64, 45),
    8: (180, 58, 41),
    11: (226, 126, 72),
    12: (214, 138, 147),
    14: (228, 130, 65),
    15: (103, 146, 170),
    28: (224, 123, 147),
    29: (148, 183, 210),
    30: (159, 186, 186),
    31: (211, 94, 70),
    32: (156, 102, 159),
    33: (195, 138, 88),
    34: (141, 152, 170),
    36: (206, 176, 126),
    37: (180, 175, 145),
    38: (216, 136, 85),
}
STEM_ROOT = {
    "clay": (0.71, 0.78, 0.96),
    "round": (0.53, 0.91, 1.0),
    "rounded": (0.58, 0.92, 0.94),
    "jug": (0.54, 0.81, 1.0),
    "dark": (0.79, 0.87, 0.96),
    "white": (0.76, 0.90, 0.97),
    "urn": (0.61, 0.76, 0.98),
}


def material(images, role, rgb):
    return store(
        images, "melos_planter_" + role, Image.new("RGBA", (1, 1), (*rgb, 255))
    )


def source_median(pixels, fallback):
    if not pixels:
        return fallback
    return tuple(round(median(pixel[c] for pixel in pixels)) for c in range(3))


def vase(mesh, cx, cy, radius, height, profile, outer, trim, soil, sides=14):
    foot, belly, neck = STEM_ROOT[profile]
    flare = 0.87 if profile in {"jug", "round", "rounded"} else 1.0
    rings = []
    for z, radius_factor in (
        (0, foot),
        (0.10, foot * 1.02),
        (0.60, belly),
        (0.88, neck),
        (0.93, flare),
        (1.0, flare),
        (1.0, flare - 0.12),
        (0.84, flare - 0.15),
        (0.18, foot - 0.14),
    ):
        r = radius * radius_factor
        rings.append(
            [
                (
                    cx + r * cos(tau * i / sides),
                    cy + r * sin(tau * i / sides),
                    z * height,
                )
                for i in range(sides)
            ]
        )
    mesh.face(rings[0][::-1], outer)
    for index, (a, b) in enumerate(zip(rings, rings[1:])):
        key = trim if 3 <= index < 6 else outer
        for i in range(sides):
            j = (i + 1) % sides
            mesh.face([a[i], a[j], b[j], b[i]], key)
    mesh.face(rings[-1], outer)
    mesh.frustum(
        cx,
        cy,
        height * 0.75,
        radius * (flare - 0.20),
        radius * (flare - 0.14),
        height * 0.13,
        soil,
        sides=12,
    )
    if profile == "jug":
        bottom = (cx + radius * 0.82, cy, height * 0.57)
        top = (cx + radius * 0.83, cy, height * 0.92)
        bends = [
            bottom,
            (cx + radius * 1.24, cy, height * 0.65),
            (cx + radius * 1.28, cy, height * 0.85),
            top,
        ]
        for a, b in zip(bends, bends[1:]):
            mesh.segment(a, b, 0.018, trim, 7)


def leaf(mesh, a, b, breadth, face, rear):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length = max(0.001, hypot(dx, dy))
    nx, ny = -dy / length, dx / length
    mid = tuple(p + (q - p) * 0.54 for p, q in zip(a, b))
    left = (mid[0] + breadth * nx, mid[1] + breadth * ny, mid[2])
    right = (mid[0] - breadth * nx, mid[1] - breadth * ny, mid[2])
    upper = (mid[0], mid[1], mid[2] + 0.30 * breadth)
    lower = (mid[0], mid[1], mid[2] - 0.15 * breadth)
    attach = tuple(p - (q - p) * 0.09 for p, q in zip(a, b))
    boundary = (attach, right, b, left)
    for i, point in enumerate(boundary):
        j = (i + 1) % 4
        mesh.face([point, boundary[j], upper], face)
        mesh.face([boundary[j], point, lower], rear)


def bloom(mesh, p, radius, petals, m):
    x, y, z = p
    mesh.ellipsoid(
        x, y, z, radius * 0.42, radius * 0.42, radius * 0.2, m["pollen"], 7, 2
    )
    for i in range(petals):
        angle = (i + 0.23) * tau / petals
        tip = (
            x + radius * cos(angle),
            y + radius * sin(angle),
            z + radius * (0.25 if i % 2 else 0.16),
        )
        leaf(mesh, (x, y, z), tip, radius * 0.32, m["flower"], m["flower_rim"])


def shrubs(mesh, root, height, spread, variant, m):
    x, y, z = root
    if variant == "hydrangea":
        upper = (x + spread * 0.10, y - 0.08, z + height * 0.92)
        mesh.segment(root, upper, 0.019, m["stem"], 8)
        for level in range(4):
            k = 0.31 + level * 0.125
            center = tuple(p + (q - p) * k for p, q in zip(root, upper))
            for side in (-1, 1):
                tip = (
                    center[0] + side * spread * (0.74 - 0.08 * level),
                    center[1] + side * 0.067,
                    center[2] + height * 0.093,
                )
                leaf(mesh, center, tip, spread * 0.23, m["leaf"], m["leaf_back"])
        mesh.ellipsoid(*upper, spread * 0.36, spread * 0.31, 0.118, m["flower"], 10, 5)
        for j in range(7):
            angle = tau * j / 7
            center = (
                upper[0] + spread * 0.285 * cos(angle),
                upper[1] + spread * 0.255 * sin(angle),
                upper[2] + 0.083 * (j % 3 - 1),
            )
            mesh.segment(
                (upper[0], upper[1], upper[2] - 0.047), center, 0.007, m["stem"], 5
            )
            bloom(mesh, center, spread * 0.157, 5, m)
        return
    if variant in {
        "broad",
        "tropical",
        "rosette",
        "grass",
        "reeds",
        "cattail",
        "tropical_bloom",
    }:
        count = {
            "broad": 7,
            "tropical": 12,
            "rosette": 19,
            "grass": 19,
            "reeds": 12,
            "cattail": 12,
            "tropical_bloom": 9,
        }[variant]
        for i in range(count):
            a = i * tau / count + 0.24 * (i % 4)
            f = (0.67, 0.90, 0.79, 1.0, 0.57)[i % 5]
            if variant == "rosette":
                f = (0.22, 0.47, 0.34, 0.76, 0.54)[i % 5]
            elif variant == "tropical":
                f = (0.38, 0.86, 0.49, 0.96, 0.67)[i % 5]
            elif variant == "tropical_bloom":
                f *= 0.69
            reach = spread * (0.72 + 0.22 * (i % 3))
            top = (x + reach * cos(a), y + reach * sin(a), z + height * f)
            bend = (
                x + reach * 0.42 * cos(a),
                y + reach * 0.42 * sin(a),
                z + height * f * 0.58,
            )
            extension = tuple(p + (q - p) * 0.13 for p, q in zip(bend, top))
            mesh.segment(root, extension, 0.013, m["stem"], 6)
            width = spread * (
                0.29 if variant in {"broad", "rosette", "tropical"} else 0.18
            )
            if variant in {"grass", "reeds", "cattail"}:
                width = spread * (0.066 if variant == "grass" else 0.10)
            leaf(mesh, bend, top, width, m["leaf"], m["leaf_back"])
            if variant in {"cattail", "reeds"}:
                rx = max(0.016, width * 0.63)
                position = tuple(p - (q - p) * 0.075 for p, q in zip(top, bend))
                mesh.segment(bend, top, 0.012, m["stem"], 6)
                mesh.ellipsoid(
                    *position, rx, rx * 0.91, height * 0.090, m["flower"], 7, 3
                )
                if variant == "reeds":
                    for step in (0.48, 0.60, 0.73):
                        center = tuple(p + (q - p) * step for p, q in zip(bend, top))
                        tip = (
                            center[0] + width * 2 * cos(a + step * 4),
                            center[1] + width * 2 * sin(a + step * 4),
                            center[2] + height * 0.124,
                        )
                        leaf(
                            mesh,
                            center,
                            tip,
                            width * 0.58,
                            m["flower"],
                            m["flower_rim"],
                        )
            if variant == "tropical" and i % 2 == 0:
                leaf(
                    mesh,
                    bend,
                    (
                        top[0] + reach * 0.21,
                        top[1] - reach * 0.11,
                        top[2] - height * 0.19,
                    ),
                    width * 0.85,
                    m["leaf"],
                    m["leaf_back"],
                )
        if variant == "tropical_bloom":
            for i in range(8):
                a = i * 2.4
                r = 0.075 + 0.009 * (i % 3)
                tip = (x + r * cos(a), y + r * sin(a), z + height * (0.68 + 0.034 * i))
                mesh.segment(root, tip, 0.009, m["stem"], 6)
                bloom(mesh, tip, spread * 0.109, 4, m)
        return
    if variant in {"cactus", "columnar"}:
        count = 7 if variant == "cactus" else 11
        mesh.frustum(x, y, z, spread * 0.19, spread * 0.17, height * 0.68, m["leaf"], 7)
        for i in range(count):
            a = i * 2.39996
            p = (
                x + spread * (0.24 + (i % 3) * 0.13) * cos(a),
                y + spread * (0.24 + (i % 3) * 0.13) * sin(a),
                z + height * (0.33 + 0.63 * i / max(1, count - 1)),
            )
            stem = (x, y, z + height * (0.21 + 0.35 * i / max(1, count - 1)))
            mesh.segment(stem, p, 0.015, m["stem"], 6)
            rx, ry = spread * 0.23, spread * 0.15
            mesh.ellipsoid(*p, rx, ry, height * 0.145, m["leaf"], 8, 4)
            for j in range(3):
                tick = (
                    p[0] + rx * cos(j * 2.1) * 0.91,
                    p[1] + ry * sin(j * 2.1) * 0.91,
                    p[2] + height * 0.035,
                )
                mesh.ellipsoid(*tick, 0.010, 0.010, 0.014, m["pollen"], 5, 2)
            if variant == "cactus" and i in (2, 4, 5):
                fruit = (p[0] + rx * 0.83, p[1] + ry * 0.19, p[2] + height * 0.069)
                mesh.ellipsoid(*fruit, 0.028, 0.026, 0.036, m["flower"], 7, 3)
        return
    if variant in {"sapling", "fern"}:
        fork = (
            x - spread * 0.11,
            y,
            z + height * (0.45 if variant == "sapling" else 0.29),
        )
        mesh.segment(root, fork, 0.017, m["stem"], 7)
        arms = 4 if variant == "sapling" else 8
        for k in range(arms):
            a = tau * k / arms + 0.15
            last = (
                fork[0] + spread * cos(a),
                fork[1] + spread * 0.76 * sin(a),
                z + height * (0.70 + 0.28 * (k % 3) / 2),
            )
            mesh.segment(fork, last, 0.010, m["stem"], 6)
            for i in range(2, 6):
                t = i / 6
                base = tuple(p + t * (q - p) for p, q in zip(fork, last))
                for turn in (-0.76, 0.83):
                    reach = spread * (0.25 if variant == "fern" else 0.34)
                    tip = (
                        base[0] + reach * cos(a + turn),
                        base[1] + reach * sin(a + turn),
                        base[2] + height * 0.032,
                    )
                    if variant == "sapling":
                        center = tuple(p + (q - p) * 0.60 for p, q in zip(base, tip))
                        mesh.segment(base, center, 0.007, m["stem"], 5)
                        mesh.ellipsoid(
                            *center,
                            spread * 0.185,
                            spread * 0.132,
                            spread * 0.056,
                            m["leaf"],
                            6,
                            2,
                        )
                    else:
                        leaf(mesh, base, tip, spread * 0.095, m["leaf"], m["leaf_back"])
        return

    count = {
        "geranium": 7,
        "small_geranium": 2,
        "rose": 7,
        "daisy": 7,
        "lily": 7,
        "lavender": 13,
    }[variant]
    for i in range(count):
        a = 2.39996 * i
        r = spread * (0.42 + 0.13 * (i % 4))
        f = (0.68, 0.90, 0.62, 0.92, 0.76)[i % 5]
        top = (x + r * cos(a), y + r * sin(a), z + height * f)
        mesh.segment(root, top, 0.010 if variant != "lavender" else 0.008, m["stem"], 6)
        for j in range(3 if variant != "lavender" else 1):
            t = 0.29 + 0.19 * j
            base = tuple(p + t * (q - p) for p, q in zip(root, top))
            b = a + (-0.77 if j else 0.86)
            reach = spread * (0.43 if variant in {"lily", "rose", "daisy"} else 0.34)
            leaf(
                mesh,
                base,
                (
                    base[0] + reach * cos(b),
                    base[1] + reach * sin(b),
                    base[2] + height * 0.097,
                ),
                spread * 0.18,
                m["leaf"],
                m["leaf_back"],
            )
        if variant == "lavender":
            spike = (
                top[0] + (top[0] - x) * 0.14,
                top[1] + (top[1] - y) * 0.14,
                top[2] + height * 0.139,
            )
            lower = tuple(p + (q - p) * 0.70 for p, q in zip(root, top))
            mesh.segment(lower, spike, 0.008, m["stem"], 5)
            leaf(mesh, lower, spike, spread * 0.092, m["flower"], m["flower_rim"])
            for j in range(3):
                center = tuple(
                    p + (q - p) * (0.13 + 0.21 * j) for p, q in zip(lower, spike)
                )
                angle = a + (-1) ** j * 0.67
                tip = (
                    center[0] + spread * 0.13 * cos(angle),
                    center[1] + spread * 0.13 * sin(angle),
                    center[2] + height * 0.14,
                )
                leaf(mesh, center, tip, spread * 0.062, m["flower"], m["flower_rim"])
        else:
            radius = (
                spread
                * {
                    "lily": 0.36,
                    "daisy": 0.29,
                    "rose": 0.18,
                    "geranium": 0.30,
                    "small_geranium": 0.43,
                }[variant]
            )
            bloom(mesh, top, radius, 6 if variant in {"lily", "daisy"} else 5, m)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != OWNER or not name.startswith("melos_tiles_gardencenter_plants_02_"):
        return None
    number = int(name.rsplit("_", 1)[1])
    radius, pot_height, shape, growth = SPECIES[number]
    if number == 14:
        growth = "small_geranium"
    sample = [
        (x + 0.5, y + 0.5, image.getpixel((x, y))[:3])
        for x in range(image.width)
        for y in range(image.height)
        if image.getpixel((x, y))[3] >= 176
    ]
    highest = min(y for x, y, rgb in sample)
    lowest = max(y for x, y, rgb in sample)
    tail = [x for x, y, color in sample if y > lowest - 4]
    u = median(tail) + values[4]
    v = lowest + values[5]
    total, across = (v - 224) / 32 - radius * 0.91, (u - 64) / 64
    x, y = (total + across) / 2, (total - across) / 2
    height = max(
        0.23, (224 + 32 * total - highest - values[5]) / 78.383666 - pot_height
    )
    leaf_candidates = [
        p
        for _, py, p in sample
        if py < lowest - 20 and p[1] >= p[0] * 1.05 and p[1] > p[2]
    ]
    high_leaves = [p for p in leaf_candidates if max(p) > 60]
    if number in {84, 86, 87, 27, 13}:
        high_leaves = [
            p for _, py, p in sample if py < lowest - 32 and max(p) - min(p) > 23
        ]
    lead = source_median(high_leaves, (76, 108, 63))
    leaf_color = tuple(min(255, round(c * 1.22)) for c in lead)
    if number == 10:
        leaf_color = (154, 153, 105)
    elif number in {36, 37}:
        leaf_color = (164, 154, 111)
    flower_color = FLOWERS.get(number, leaf_color)
    pot_color = source_median(
        [p for _, py, p in sample if py > lowest - 14], (138, 103, 72)
    )
    palette = {
        "vase": pot_color,
        "trim": tuple(min(255, round(c * 1.26)) for c in pot_color),
        "soil": (69, 49, 29),
        "leaf": leaf_color,
        "leaf_back": tuple(round(c * 0.68) for c in leaf_color),
        "stem": (80, 88, 52) if growth not in {"sapling", "fern"} else (111, 88, 55),
        "flower": flower_color,
        "flower_rim": tuple(round(c * 0.73) for c in flower_color),
        "pollen": (214, 181, 117)
        if growth not in {"cactus", "columnar"}
        else (157, 164, 108),
    }
    m = {k: material(images, k, color) for k, color in palette.items()}
    mesh = Mesh()
    vase(mesh, x, y, radius, pot_height, shape, m["vase"], m["trim"], m["soil"])
    field = Image.new("RGBA", (128, 256), (*pot_color, 255))
    field.alpha_composite(image, (values[4], values[5]))
    paint = store(images, "melos_original_ceramic", field)
    mesh = project_front(mesh, paint, {m["soil"]})
    spread = min(0.66, max(0.105, image.width / 181.0 * 1.02))
    if number in {8, 38}:
        spread *= 0.73
    if number in {11, 12, 14, 28, 29, 30, 31, 38}:
        height *= 0.89
    shrubs(mesh, (x, y, pot_height * 0.85), height, spread, growth, m)
    return (
        mesh,
        f"Melos {growth.replace('_', ' ')} with a hollow fitted vessel, seated soil and supported source-colored stems and foliage.",
    )
