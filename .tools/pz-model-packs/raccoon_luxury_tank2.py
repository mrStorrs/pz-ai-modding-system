"""Bow-front aquarium on a curved stand, with modeled sand and coral reef contents."""

import math, random
from model_geometry import Mesh
from PIL import Image, ImageFilter
from begonia_furniture import material
from raccoon_bedroom import planar_uv

NAMES = {"shisan_furniture_4_60", "shisan_furniture_4_61"}
PREFIX = "luxury_fish_tank2_"


def outline(radius, sides=24):
    return [
        (radius * math.cos(i * math.pi / sides), radius * math.sin(i * math.pi / sides))
        for i in range(sides + 1)
    ]


def dsolid(m, r, z0, z1, key):
    ring = outline(r)
    m.face([(x, y, z0) for x, y in ring[::-1]], key)
    m.face([(x, y, z1) for x, y in ring], key)
    for i, (x, y) in enumerate(ring):
        a, b = ring[(i + 1) % len(ring)]
        m.face([(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)], key)


def arcwall(m, r0, r1, z0, z1, key):
    a, b = outline(r0), outline(r1)
    for i in range(len(a) - 1):
        for points in (
            [(x, y, z0) for x, y in (a[i], a[i + 1], b[i + 1], b[i])],
            [(x, y, z1) for x, y in (a[i], b[i], b[i + 1], a[i + 1])],
            [
                (b[i][0], b[i][1], z0),
                (b[i + 1][0], b[i + 1][1], z0),
                (b[i + 1][0], b[i + 1][1], z1),
                (b[i][0], b[i][1], z1),
            ],
            [
                (a[i][0], a[i][1], z0),
                (a[i][0], a[i][1], z1),
                (a[i + 1][0], a[i + 1][1], z1),
                (a[i + 1][0], a[i + 1][1], z0),
            ],
        ):
            m.face(points, key)
    m.face(
        [(a[0][0], 0, z0), (b[0][0], 0, z0), (b[0][0], 0, z1), (a[0][0], 0, z1)], key
    )
    m.face(
        [(a[-1][0], 0, z0), (a[-1][0], 0, z1), (b[-1][0], 0, z1), (b[-1][0], 0, z0)],
        key,
    )


def reef_lobe(m, x, y, z, rx, ry, rz, key):
    start = len(m.faces)
    m.ellipsoid(x, y, z, rx, ry, rz, key, 10, 5)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        out = []
        for px, py, pz in ps:
            a, b, c = (px - x) / rx, (py - y) / ry, (pz - z) / rz
            scale = (
                1
                + 0.09 * math.sin(a * 13 + c * 5) * math.cos(b * 9 - c * 11)
                + 0.045 * math.cos(c * 17 + b * 3)
            )
            out.append(
                (x + (px - x) * scale, y + (py - y) * scale, z + (pz - z) * scale)
            )
        m.faces[i] = (out, k, uv)


def reef_finishes(images, source, rock, cream, white, sand):
    region = source.crop((15, 52, 61, 90))
    pixels = [p[:3] for p in region.getdata() if p[3] >= 240]
    pale = [p for p in pixels if min(p) > 145 and max(p) - min(p) < 55]
    stone = [p for p in pixels if 85 < sum(p) / 3 < 175 and max(p) - min(p) < 55]
    if not pale or not stone:
        raise ValueError("Reef source has no verified pale/stone palette")
    rng = random.Random(6204)
    for key, palette in ((cream, pale), (white, pale), (rock, stone), (sand, pale)):
        im = Image.new("RGBA", (64, 64))
        data = []
        for _ in range(64 * 64):
            rgb = palette[rng.randrange(len(palette))]
            if key in (cream, white) and rng.random() < 0.035:
                rgb = stone[rng.randrange(len(stone))]
            data.append(
                tuple(min(255, round(v * (1.08 if key != rock else 1.05))) for v in rgb)
                + (255,)
            )
        im.putdata(data)
        images[key] = im.filter(ImageFilter.GaussianBlur(1.15))


def fit_reference(mesh, values, image):
    bounds = image.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    x0, y0, x1, y1 = (bounds[i] + values[4 + i % 2] for i in range(4))

    def projected(m):
        points = [
            (64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z)
            for ps, k, u in m.faces
            for x, y, z in ps
        ]
        return (
            min(p[0] for p in points),
            min(p[1] for p in points),
            max(p[0] for p in points),
            max(p[1] for p in points),
        )

    a, b, c, d = projected(mesh)
    xy = (x1 - x0) / (c - a)
    mesh.faces = [
        ([(x * xy, y * xy, z) for x, y, z in ps], k, u) for ps, k, u in mesh.faces
    ]
    original = mesh
    lo, hi = 0.4, 1.4
    for _ in range(40):
        factor = (lo + hi) / 2
        trial = Mesh()
        trial.faces = [
            ([(x, y, z * factor) for x, y, z in ps], k, u)
            for ps, k, u in original.faces
        ]
        a, b, c, d = projected(trial)
        if d - b < y1 - y0:
            lo = factor
        else:
            hi = factor
    a, b, c, d = projected(trial)
    screen_x = ((x0 + x1 - a - c) / 2) / 64
    screen_y = ((y0 + y1 - b - d) / 2) / 32
    return trial.transformed(dx=(screen_x + screen_y) / 2, dy=(screen_y - screen_x) / 2)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Aquarium requires original complete source art")
    cabinet = material(images, PREFIX + "cabinet", (35, 36, 29))
    edge = material(images, PREFIX + "base_trim", (58, 59, 50))
    lid = material(images, PREFIX + "hood_top", (58, 65, 76))
    black = material(images, PREFIX + "hood", (29, 31, 29))
    sand = material(images, PREFIX + "pale_gravel", (197, 195, 177))
    rock = material(images, PREFIX + "reef_rock", (176, 173, 151))
    cream = material(images, PREFIX + "ivory_coral", (217, 214, 188))
    white = material(images, PREFIX + "white_coral", (229, 228, 210))
    teal = material(images, PREFIX + "turquoise_growth", (100, 151, 140))
    red = material(images, PREFIX + "red_growth", (136, 79, 77))
    orange = material(images, PREFIX + "orange_starfish", (170, 105, 57))
    seam = material(images, PREFIX + "door_seams", (21, 23, 19))
    glass = material(images, PREFIX + "glass", (162, 179, 161))
    images[glass].putalpha(32)
    back = material(images, PREFIX + "back_glass", (53, 64, 61))
    images[back].putalpha(110)
    water = material(images, PREFIX + "water", (125, 155, 150))
    images[water].putalpha(24)
    finish_key = PREFIX + "source_finish_loaded"
    if finish_key not in images:
        source = source_art["shisan_furniture_4_60"][1]
        top_crop = (22, 15, 40, 25)
        for key, bounds in ((cabinet, (20, 110, 45, 135)), (lid, top_crop)):
            patch = source.crop(bounds).convert("RGBA")
            if min(patch.getchannel("A").getdata()) < 240:
                raise ValueError("Tank finish crop crosses transparent margin")
            patch.putalpha(255)
            images[key] = patch
        reef_finishes(images, source, rock, cream, white, sand)
        images[finish_key] = images[cabinet].crop((0, 0, 1, 1))
    m = Mesh()
    dsolid(m, 0.53, 0, 0.065, black)
    dsolid(m, 0.53, 0.065, 0.735, cabinet)
    for z in (0.080, 0.145, 0.714):
        dsolid(m, 0.534, z, z + 0.009, edge)
    # Fine curved door seams are actual narrow dark strips attached to the stand.
    for theta in (math.pi / 3, 2 * math.pi / 3):
        a, b = theta - 0.004, theta + 0.004
        m.face(
            [
                (0.531 * math.cos(a), 0.531 * math.sin(a), 0.15),
                (0.531 * math.cos(b), 0.531 * math.sin(b), 0.15),
                (0.531 * math.cos(b), 0.531 * math.sin(b), 0.713),
                (0.531 * math.cos(a), 0.531 * math.sin(a), 0.713),
            ],
            seam,
        )
    dsolid(m, 0.535, 0.735, 0.790, black)
    dsolid(m, 0.520, 0.790, 0.812, sand)
    arcwall(m, 0.524, 0.530, 0.790, 1.462, glass)
    m.box(-0.53, 0.53, -0.006, 0, 0.79, 1.462, back)
    glint = material(images, PREFIX + "glass_edge", (171, 179, 163))
    images[glint].putalpha(110)
    for x in (-0.527, 0.527):
        m.box(x - 0.003, x + 0.003, -0.004, 0.004, 0.790, 1.462, glint)
    dsolid(m, 0.521, 1.435, 1.437, water)
    dsolid(m, 0.538, 1.462, 1.590, black)
    dsolid(m, 0.538, 1.590, 1.608, lid)
    # Low rock structure is embedded in gravel and supports the observed coral groups.
    for x, y, z, rx, ry, rz in (
        (-0.16, 0.17, 0.91, 0.13, 0.105, 0.11),
        (0.02, 0.15, 0.96, 0.15, 0.11, 0.15),
        (0.19, 0.16, 0.91, 0.10, 0.09, 0.11),
        (-0.05, 0.28, 0.865, 0.13, 0.08, 0.055),
    ):
        reef_lobe(m, x, y, z, rx, ry, rz, rock)
    rng = random.Random(6821)
    for cx, cy, cz, rad, key in (
        (-0.15, 0.15, 1.15, 0.09, cream),
        (-0.04, 0.12, 1.295, 0.08, white),
        (0.08, 0.15, 1.16, 0.10, cream),
        (0.21, 0.12, 1.11, 0.07, teal),
    ):
        m.segment((cx, cy, 0.87), (cx, cy, cz), 0.023, rock, 6)
        for i in range(7):
            angle = i * math.tau / 7
            scale = 0.55 + 0.15 * rng.random()
            x = cx + rad * 0.63 * math.cos(angle)
            y = cy + rad * 0.55 * math.sin(angle)
            z = cz + (0.5 if i % 2 else -0.1) * rad
            reef_lobe(m, x, y, z, rad * scale, rad * scale, rad * scale, key)
    for cx, cy, h, key in (
        (-0.23, 0.29, 0.21, red),
        (0.14, 0.24, 0.17, red),
        (0.28, 0.12, 0.22, teal),
    ):
        m.segment((cx, cy, 0.82), (cx, cy, 0.82 + h), 0.008, key, 6)
        for i in range(3):
            z = 0.89 + i * h * 0.22
            dx = (-1 if i % 2 else 1) * 0.035
            m.segment((cx, cy, z), (cx + dx, cy + 0.012, z + 0.045), 0.006, key, 5)
    for cx, cy, phase in ((-0.23, 0.39, 0.1), (0.24, 0.33, 0.4)):
        for i in range(5):
            a = phase + i * math.tau / 5
            m.segment(
                (cx, cy, 0.823),
                (cx + 0.035 * math.cos(a), cy + 0.035 * math.sin(a), 0.826),
                0.007,
                orange,
                5,
            )
    planar_uv(m, cabinet, 0.1)
    planar_uv(m, lid, 0.1)
    for key in (
        edge,
        black,
        sand,
        rock,
        cream,
        white,
        teal,
        red,
        orange,
        seam,
        glass,
        back,
        water,
    ):
        for i, (ps, mat, uv) in enumerate(m.faces):
            if mat == key:
                m.faces[i] = (ps, mat, [(0.5, 0.5)] * len(ps))
    for key in (rock, cream, white, sand):
        planar_uv(m, key, 0.1)
    rotation = 0 if props["Facing"] == "S" else 270
    dx, dy = (0.10, -0.37) if rotation == 0 else (-0.37, 0.10)
    return (
        fit_reference(m.transformed(rotation, dx=dx, dy=dy), values, image),
        "Bow-front glass aquarium on dark curved cabinet, pale gravel, coral-rock reef, red/turquoise growths and two starfish",
    )
