"""Narrow freestanding column aquarium with actual fish, plants and gravel."""

import math, random
from PIL import Image
from model_geometry import Mesh

NAME = "shisan_furniture_4_31"
NAMES = {NAME}


def mat(images, name, rgb, alpha=255):
    key = "fish_tank5_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (alpha,))
    return key


def ring(m, r0, r1, inner0, inner1, z0, z1, key, n=8):
    rows = [
        [
            (r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), z)
            for i in range(n)
        ]
        for r, z in ((r0, z0), (r1, z1), (inner0, z0), (inner1, z1))
    ]
    a, b, c, d = rows
    for i in range(n):
        j = (i + 1) % n
        for ps in (
            [a[i], a[j], b[j], b[i]],
            [c[j], c[i], d[i], d[j]],
            [b[i], b[j], d[j], d[i]],
            [a[j], a[i], c[i], c[j]],
        ):
            m.face(ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def leaf(m, root, angle, height, bend, width, key):
    x, y, z = root
    ca, sa = math.cos(angle), math.sin(angle)
    rows = []
    for i in range(5):
        t = i / 4
        cx = x + ca * bend * t * t
        cy = y + sa * bend * t * t
        cz = z + height * t
        w = width * math.sin(math.pi * (0.05 + 0.90 * t))
        w = max(0.0008, w)
        thick = 0.0015
        rows.append(
            [
                (
                    cx + sx * (-sa) * w + sy * (-ca) * thick,
                    cy + sx * ca * w + sy * (-sa) * thick,
                    cz,
                )
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]
        )
    m.face(rows[0][::-1], key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.face(rows[-1], key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            m.face([a[i], a[j], b[j], b[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def fish(m, x, y, z, angle, c):
    p = Mesh()
    p.ellipsoid(0, 0, 0, 0.033, 0.013, 0.021, c["fish_white"], 8, 4)
    p.ellipsoid(-0.002, 0, 0.001, 0.017, 0.0135, 0.018, c["fish_orange"], 8, 4)
    # Thin finite tail fan, kept in fish coordinates before its world turn.
    a = [(-0.026, -0.002, 0), (-0.061, -0.002, -0.022), (-0.061, -0.002, 0.022)]
    b = [(xx, 0.002, zz) for xx, yy, zz in a]
    p.face(a[::-1], c["fish_orange"])
    p.face(b, c["fish_orange"])
    for i in range(3):
        j = (i + 1) % 3
        p.face([a[i], a[j], b[j], b[i]], c["fish_orange"])
    for sign in (-1, 1):
        yy = sign * 0.010
        ps = [
            (0.020, yy, -0.003),
            (0.027, yy, -0.003),
            (0.027, yy, 0.004),
            (0.020, yy, 0.004),
        ]
        if sign > 0:
            ps.reverse()
        p.face(ps, c["eye"], [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.add(p.transformed(angle, dx=x, dy=y, dz=z))


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name != NAME:
        return None
    if source_art is None:
        raise ValueError("Column aquarium requires source gravel art")
    gravel = "fish_tank5_source_gravel"
    if gravel not in images:
        v, im = source_art[NAME]
        canvas = Image.new("RGBA", (128, 256))
        canvas.alpha_composite(im, (v[4], v[5]))
        p = canvas.crop((59, 217, 73, 224))
        if min(p.getchannel("A").getdata()) < 200:
            raise ValueError("Aquarium gravel source includes transparency")
        p = p.point(lambda q: min(255, round(q * 1.10 + 9)))
        p.putalpha(255)
        images[gravel] = p.resize((56, 28), Image.Resampling.BICUBIC)
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "hood": (52, 50, 44),
            "hood_top": (76, 78, 84),
            "rim": (65, 67, 68),
            "rim_dark": (34, 39, 39),
            "rock": (166, 169, 136),
            "pebble": (172, 174, 150),
            "green": (59, 95, 26),
            "green_light": (94, 129, 42),
            "stem": (72, 91, 35),
            "fish_white": (226, 223, 184),
            "fish_orange": (201, 121, 40),
            "eye": (24, 26, 21),
        }.items()
    }
    glass = mat(images, "glass", (193, 211, 191), 35)
    water = mat(images, "water", (195, 205, 156), 70)
    # Light source reflections live on the actual glazing, leaving contents volumetric.
    if images[glass].size == (8, 8):
        v, im = source_art[NAME]
        bright = []
        for yy in range(25, 110):
            for xx in range(8, im.width - 8):
                r, g, b, a = im.getpixel((xx, yy))
                if a >= 240 and min(r, g) > 145 and g >= r * 0.92 and b < g * 0.98:
                    bright.append((r, g, b))
        if not bright:
            raise ValueError("Aquarium source has no clear bright glazing field")
        rng = random.Random(531)
        reflections = Image.new("RGBA", (32, 128))
        for yy in range(128):
            for xx in range(32):
                color = bright[rng.randrange(len(bright))]
                strength = max(0, math.sin(xx * 0.82 + math.sin(yy * 0.14) * 0.7))
                reflections.putpixel((xx, yy), color + (round(22 + 150 * strength**5),))
        images[glass] = reflections
    m = Mesh()
    m.frustum(0, 0, 0, 0.252, 0.252, 0.022, c["rim_dark"], 8)
    ring(m, 0.252, 0.242, 0.184, 0.174, 0.022, 0.068, c["rim"], 8)
    m.frustum(0, 0, 0.022, 0.164, 0.164, 0.150, gravel, 16)
    # Real hollow cylindrical glazing surrounding a closed translucent water volume.
    ring(m, 0.169, 0.169, 0.162, 0.162, 0.025, 1.682, glass, 16)
    for index, (ps, key, uv) in enumerate(m.faces):
        if key != glass or max(p[2] for p in ps) - min(p[2] for p in ps) < 0.1:
            continue
        us = [math.atan2(y, x) / math.tau % 1 for x, y, z in ps]
        if max(us) - min(us) > 0.5:
            us = [u + 1 if u < 0.5 else u for u in us]
        m.faces[index] = (
            ps,
            key,
            [(u, 1 - (p[2] - 0.025) / 1.657) for u, p in zip(us, ps)],
        )
    m.frustum(0, 0, 0.172, 0.159, 0.159, 1.500, water, 16)
    # Octagonal heavy hood, with a separately shaded upper face.
    hood = Mesh()
    hood.frustum(0, 0, 1.650, 0.245, 0.245, 0.430, c["hood"], 8)
    ps, k, uv = hood.faces[1]
    hood.faces[1] = (ps, c["hood_top"], uv)
    m.add(hood)
    m.ellipsoid(-0.018, 0.030, 0.275, 0.110, 0.090, 0.120, c["rock"], 8, 4)
    m.ellipsoid(0.050, -0.045, 0.192, 0.048, 0.040, 0.028, c["rock"], 8, 4)
    rng = random.Random(31)
    for i in range(12):
        a = rng.random() * math.tau
        r = math.sqrt(rng.random()) * 0.140
        rr = 0.009 + rng.random() * 0.006
        m.ellipsoid(
            math.cos(a) * r,
            math.sin(a) * r,
            0.172 + rr * 0.55,
            rr,
            rr,
            rr * 0.55,
            c["pebble"],
            6,
            3,
        )
    # Sparse tall foliage matches the source's rooted ribbon plants.
    for j, (x, y, h, n) in enumerate(
        (
            (-0.060, -0.020, 1.35, 7),
            (0.060, -0.040, 1.10, 6),
            (0.012, 0.058, 1.45, 7),
            (-0.045, 0.055, 0.82, 5),
            (0.055, 0.045, 0.65, 5),
        )
    ):
        for i in range(n):
            a = (i / n + j * 0.23) * math.tau
            leaf(
                m,
                (x, y, 0.172),
                a,
                h * (0.70 + 0.30 * rng.random()),
                0.030 + 0.015 * rng.random(),
                0.012 + 0.007 * rng.random(),
                c["green" if i % 2 else "green_light"],
            )
    for x, y, z, a in (
        (-0.015, 0.025, 1.565, 20),
        (0.020, -0.025, 1.300, 155),
        (-0.055, 0.005, 0.960, -25),
        (0.045, 0.020, 0.835, 140),
        (0.020, -0.035, 0.570, 40),
        (-0.045, 0.035, 0.425, 185),
    ):
        fish(m, x, y, z, a, c)
    return (
        m.transformed(dx=0.0234375, dy=-0.0234375),
        "Freestanding narrow column aquarium with octagonal charcoal hood/base, cylindrical glass, water, pale gravel/rocks, dense rooted ribbon plants and six orange-white fish",
    )
