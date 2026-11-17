"""Black snare and separate boom cymbal, both on fully supported tripods."""

import math
from PIL import Image
from model_geometry import Mesh
from raccoon_bar_stool import metal_finish
from raccoon_black_ride_cymbal import source_center as bronze_center

PREFIX = "black_snare_drum_"
NAMES = {"shisan_furniture_5_66", "shisan_furniture_5_74"}
UV = [(0, 1), (1, 1), (1, 0), (0, 0)]


def material(images, name, rgb):
    key = PREFIX + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def assets(images, art):
    gold = PREFIX + "gold"
    head = PREFIX + "head"
    shell = PREFIX + "shell"
    printed = PREFIX + "cymbal_ink"
    if gold not in images:
        values, source = art["shisan_furniture_5_66"]
        colors = {}
        for key, bounds in (
            (gold, (44, 13, 50, 17)),
            (head, (43, 73, 49, 77)),
            (shell, (50, 86, 55, 91)),
        ):
            patch = source.crop(bounds)
            if min(p[3] for p in patch.getdata()) < 245:
                raise ValueError("Drum finish crop crosses alpha margin")
            rgb = tuple(
                sorted(p[j] for p in patch.getdata())[patch.width * patch.height // 2]
                for j in range(3)
            )
            colors[key] = rgb
            images[key] = Image.new("RGBA", (16, 16), rgb + (255,))
        # Source logo ink is deprojected onto the actual curved cymbal facets.
        canvas = Image.new("RGBA", (128, 256))
        canvas.paste(source, (values[4], values[5]))
        texture = Image.new("RGBA", (96, 96), colors[gold] + (255,))
        cx, cy = -0.25, -0.094
        radius = 0.365
        target = bronze_center(values, source, 38)
        offset_x = target[0] - (64 * (cx - cy) + 64)
        offset_y = target[1] - (224 + 32 * (cx + cy) - 78.383666 * 1.482)
        profile = [
            (0.012, 1.540),
            (0.050, 1.540),
            (0.095, 1.513),
            (0.25, 1.490),
            (0.365, 1.482),
        ]
        for v in range(96):
            for u in range(96):
                x = cx - radius + 2 * radius * u / 95
                y = cy - radius + 2 * radius * v / 95
                r = math.hypot(x - cx, y - cy)
                if not 0.09 < r <= radius:
                    continue
                z = 1.482
                for (a, za), (b, zb) in zip(profile, profile[1:]):
                    if a <= r <= b:
                        z = za + (zb - za) * (r - a) / (b - a)
                        break
                sx = round(64 * (x - y) + 64 + offset_x)
                sy = round(224 + 32 * (x + y) - 78.383666 * z + offset_y)
                if not (0 <= sx < 128 and 0 <= sy < 256):
                    continue
                red, green, blue, alpha = canvas.getpixel((sx, sy))
                bronze = red > 75 and green > 70 and blue < green * 0.98
                ink = (
                    r < 0.32
                    and 15 <= sx - values[4] <= 37
                    and 16 <= sy - values[5] <= 29
                    and max(red, green, blue) < 100
                )
                if (
                    alpha >= 240
                    and not (50 <= sx <= 58 and 80 <= sy <= 92)
                    and (bronze or ink)
                ):
                    texture.putpixel((u, v), (red, green, blue, 255))
        images[printed] = texture
    return gold, head, shell, printed


def box(m, x0, x1, y0, y1, z0, z1, key):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, key)
    for i in range(start, len(m.faces)):
        ps, mat, _ = m.faces[i]
        m.faces[i] = (ps, mat, [(0, 1), (1, 1), (1, 0), (0, 0)])


def tripod(m, x, y, height, metal, dark, phase):
    m.segment((x, y, 0.09), (x, y, height), 0.012, metal, 10)
    for z in (0.11, 0.28, height - 0.06):
        m.frustum(x, y, z, 0.022, 0.022, 0.035, metal, 10)
    for i in range(3):
        a = phase + i * math.tau / 3
        dx, dy = math.cos(a), math.sin(a)
        m.segment((x, y, 0.29), (x + 0.35 * dx, y + 0.35 * dy, 0.025), 0.010, metal, 8)
        m.segment((x, y, 0.11), (x + 0.21 * dx, y + 0.21 * dy, 0.131), 0.007, metal, 6)
        m.segment(
            (x + 0.33 * dx, y + 0.33 * dy, 0.018),
            (x + 0.39 * dx, y + 0.39 * dy, 0.018),
            0.018,
            dark,
            8,
        )
    for z in (0.31, height - 0.05):
        m.segment((x + 0.012, y, z), (x + 0.05, y, z), 0.008, metal, 8)
        m.segment((x + 0.05, y - 0.015, z), (x + 0.05, y + 0.015, z), 0.008, metal, 8)


def cymbal(m, images, gold, printed, metal, dark):
    cx, cy = -0.25, -0.094
    sides = 40
    profile = [
        (0.012, 1.540),
        (0.050, 1.540),
        (0.095, 1.513),
        (0.25, 1.490),
        (0.365, 1.482),
        (0.365, 1.477),
        (0.25, 1.484),
        (0.095, 1.505),
        (0.050, 1.532),
        (0.012, 1.532),
    ]
    # Profile winds clockwise in radius/Z so the upper annulus points outward.
    for k, (r, z) in enumerate(profile):
        rr, zz = profile[(k + 1) % len(profile)]
        key = printed if k < 5 else gold
        for i in range(sides):
            a = i * math.tau / sides
            b = (i + 1) * math.tau / sides
            points = [
                (cx + r * math.cos(a), cy + r * math.sin(a), z),
                (cx + rr * math.cos(a), cy + rr * math.sin(a), zz),
                (cx + rr * math.cos(b), cy + rr * math.sin(b), zz),
                (cx + r * math.cos(b), cy + r * math.sin(b), z),
            ]
            uv = [
                ((x - cx + 0.365) / 0.73, (y - cy + 0.365) / 0.73) for x, y, z in points
            ]
            m.face(points, key, uv)
    m.segment((cx, cy, 1.35), (cx, cy, 1.581), 0.007, metal, 10)
    m.frustum(cx, cy, 1.538, 0.022, 0.022, 0.016, dark, 16)
    m.segment((cx - 0.025, cy, 1.579), (cx + 0.025, cy, 1.579), 0.006, metal, 8)


def snare_body(m, x, y, shell, head, sides=32):
    rows = [
        [
            (
                x + r * math.cos(i * math.tau / sides),
                y + r * math.sin(i * math.tau / sides),
                z,
            )
            for i in range(sides)
        ]
        for r, z in ((0.226, 0.589), (0.229, 0.593), (0.229, 0.748), (0.226, 0.755))
    ]
    m.face(rows[0][::-1], head, [(0.5, 0.5)] * sides)
    m.face(rows[-1], head, [(0.5, 0.5)] * sides)
    for level, (a, b) in enumerate(zip(rows, rows[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            m.face([a[i], a[j], b[j], b[i]], shell if level == 1 else head, UV)


def model(images, art):
    gold, head, shell, printed = assets(images, art)
    m = Mesh()
    metal = material(images, "chrome", (157, 161, 151))
    dark = material(images, "rubber", (24, 26, 24))
    steel = material(images, "lug", (122, 129, 122))
    # Separate snare tripod and basket, with actual rubber contact at the shell.
    x, y = -0.109, -0.266
    tripod(m, x, y, 0.565, metal, dark, 0.4)
    for i in range(3):
        a = 0.4 + i * math.tau / 3
        dx, dy = math.cos(a), math.sin(a)
        m.segment((x, y, 0.49), (x + 0.21 * dx, y + 0.21 * dy, 0.595), 0.009, metal, 8)
        m.segment(
            (x + 0.19 * dx, y + 0.19 * dy, 0.595),
            (x + 0.23 * dx, y + 0.23 * dy, 0.595),
            0.011,
            dark,
            8,
        )
    snare_body(m, x, y, shell, head)
    for z in (0.595, 0.752):
        m.torus(x, y, z, 0.233, 0.009, metal, 32, 4)
    for i in range(8):
        a = i * math.tau / 8
        dx, dy = math.cos(a), math.sin(a)
        m.segment(
            (x + 0.234 * dx, y + 0.234 * dy, 0.616),
            (x + 0.234 * dx, y + 0.234 * dy, 0.733),
            0.008,
            metal,
            6,
        )
        for z in (0.62, 0.722):
            m.ellipsoid(
                x + 0.237 * dx, y + 0.237 * dy, z, 0.012, 0.012, 0.020, steel, 6, 4
            )
    box(m, x - 0.018, x + 0.018, y + 0.227, y + 0.253, 0.647, 0.699, steel)
    # Independent cymbal stand: a visible diagonal boom and its counterweight end.
    sx, sy = -0.065, 0.185
    tripod(m, sx, sy, 1.22, metal, dark, -0.8)
    m.ellipsoid(sx, sy, 1.22, 0.030, 0.025, 0.028, steel, 10, 4)
    m.segment((-0.25, -0.094, 1.35), (0.12, 0.53, 1.06), 0.010, metal, 10)
    m.segment((0.09, 0.48, 1.083), (0.145, 0.57, 1.041), 0.017, steel, 10)
    cymbal(m, images, gold, printed, metal, dark)
    m.smooth([printed, gold, shell, metal, steel])
    metal_finish(m, images, metal)
    metal_finish(m, images, steel)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("BlackSnare composite requires complete original source_art")
    m = model(images, source_art).transformed(0 if props["Facing"] == "S" else 270)
    points = [
        (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
        for ps, key, uv in m.faces
        if key == PREFIX + "cymbal_ink"
        for x, y, z in ps
    ]
    actual = (
        (min(x for x, y in points) + max(x for x, y in points)) / 2,
        (min(y for x, y in points) + max(y for x, y in points)) / 2,
    )
    target = bronze_center(values, image, 38)
    sx = (target[0] - actual[0]) / 64
    sy = (target[1] - actual[1]) / 32
    return (
        m.transformed(dx=(sx + sy) / 2, dy=(sy - sx) / 2),
        "Black snare on tripod basket plus separate formed source-bronze boom cymbal with original mark and both complete stands",
    )
