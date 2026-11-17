"""Two-sided timber produce rack with distinct stocked faces and open bracing."""

import math, random
from PIL import Image
from model_geometry import Mesh
from mesh_clip import partition

NAMES = {f"shisan_furniture_3_{i}" for i in range(8)}


def mat(images, name, rgb):
    key = "vegetable_rack1_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        ps, k, uv = m.faces[i]
        m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def timber(images, art):
    key = "vegetable_rack1_source_timber"
    if key not in images:
        v, im = art["shisan_furniture_3_1"]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        p = c.crop((54, 217, 70, 225))
        if min(p.getchannel("A").getdata()) < 200:
            raise ValueError("Produce rack wood sample crosses source transparency")
        p = p.point(lambda q: min(255, round(q * 1.25 + 12)))
        p.putalpha(255)
        images[key] = p.resize((64, 32), Image.Resampling.BICUBIC)
    return key


def beam(m, a, b, width, depth, key):
    # Rectangular timber cross-sections remain in object space on both slopes.
    ax, ay, az = a
    bx, by, bz = b
    dx, dz = bx - ax, bz - az
    l = math.hypot(dx, dz)
    nx, nz = dz / l * width / 2, -dx / l * width / 2
    if az == 0:
        a = (ax, ay, abs(nz))
    rings = [
        [
            (x - nx, y - depth / 2, z - nz),
            (x + nx, y - depth / 2, z + nz),
            (x + nx, y + depth / 2, z + nz),
            (x - nx, y + depth / 2, z - nz),
        ]
        for x, y, z in (a, b)
    ]
    m.face(rings[0][::-1], key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    m.face(rings[1], key, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(4):
        j = (i + 1) % 4
        m.face(
            [rings[0][i], rings[0][j], rings[1][j], rings[1][i]],
            key,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def tray(m, x0, x1, z, slope, wood, black=None):
    p = Mesh()
    for i in range(5):
        y = -0.425 + i * 0.17
        box(p, x0, x1, y, y + 0.155, 0, 0.025, wood)
    for y in (-0.435, 0.415):
        for lo, hi in ((0.025, 0.078), (0.089, 0.151)):
            box(p, x0, x1, y, y + 0.032, lo, hi, wood)
    for x in (x0, x1 - 0.036):
        for lo, hi in ((0.025, 0.078), (0.089, 0.151)):
            box(p, x, x + 0.036, -0.435, 0.435, lo, hi, wood)
    box(p, x0, x1, -0.012, 0.012, 0.025, 0.135, wood)
    if black:
        box(p, x0 + 0.035, x1 - 0.035, 0.025, 0.391, 0.026, 0.044, black)
        box(p, x0 + 0.035, x1 - 0.035, 0.388, 0.410, 0.044, 0.155, black)
        for x in (x0 + 0.035, x1 - 0.055):
            box(p, x, x + 0.020, 0.025, 0.410, 0.044, 0.155, black)
    for ps, k, uv in p.faces:
        m.face([(x, y, zz + z - slope * (x - x0)) for x, y, zz in ps], k, uv)


def eggplant(m, x, y, z, c, angle):
    p = Mesh()
    p.ellipsoid(0, 0, 0.042, 0.115, 0.036, 0.042, c["purple"], 6, 3)
    p.frustum(-0.105, 0, 0.041, 0.022, 0.008, 0.024, c["lime"], 5)
    m.add(p.transformed(angle, dx=x, dy=y, dz=z))


def broccoli(m, x, y, z, c):
    m.frustum(x, y, z, 0.020, 0.025, 0.060, c["stem"], 5)
    for dx, dy, dz, r, k in (
        (0, 0, 0.075, 0.065, "green"),
        (-0.043, 0.012, 0.088, 0.043, "green_light"),
        (0.035, 0.027, 0.092, 0.047, "green"),
        (0.012, -0.040, 0.090, 0.045, "green_light"),
    ):
        m.ellipsoid(x + dx, y + dy, z + dz, r, r, 0.047, c[k], 6, 3)


def pumpkin(m, x, y, z, r, c):
    for i in range(6):
        a = i * math.tau / 6
        m.ellipsoid(
            x + math.cos(a) * r * 0.45,
            y + math.sin(a) * r * 0.45,
            z + r * 0.82,
            r * 0.59,
            r * 0.59,
            r * 0.80,
            c["orange" if i % 2 else "pumpkin"],
            6,
            3,
        )
    m.segment((x, y, z + r * 1.55), (x + 0.008, y, z + r * 1.9), 0.012, c["brown"], 5)


def stock(m, kind, x0, x1, y0, y1, z, slope, c, seed):
    rng = random.Random(seed)

    def surface(x):
        return (
            z
            - slope * (x - (x0 - 0.035))
            + (0.045 if kind in ("green_fruit", "pink_onion") else 0.026)
        )

    if kind == "broccoli":
        for i in range(3):
            for j in range(2):
                x = x0 + 0.10 + i * (x1 - x0 - 0.20) / 2
                y = y0 + 0.105 + j * (y1 - y0 - 0.21)
                broccoli(m, x, y, surface(x), c)
    elif kind == "pumpkin":
        for x, y, r in (
            (x0 + 0.16, y0 + 0.13, 0.092),
            (x1 - 0.17, y1 - 0.13, 0.105),
            (x0 + 0.18, y1 - 0.11, 0.072),
        ):
            pumpkin(m, x, y, surface(x), r, c)
    elif kind == "eggplant":
        for i in range(3):
            for j in range(2):
                x = x0 + 0.14 + i * (x1 - x0 - 0.28) / 2
                y = y0 + 0.105 + j * (y1 - y0 - 0.21)
                eggplant(m, x, y, surface(x), c, rng.uniform(-12, 12))
    elif kind == "zucchini":
        for i in range(4):
            x = (x0 + x1) / 2 + rng.uniform(-0.025, 0.025)
            y = y0 + 0.07 + i * (y1 - y0 - 0.14) / 3
            p = Mesh()
            p.ellipsoid(
                0,
                0,
                0.039,
                0.215,
                0.032,
                0.039,
                c["zucchini" if i % 2 else "lime"],
                6,
                3,
            )
            p.frustum(0.202, 0, 0.036, 0.012, 0.008, 0.018, c["stem"], 5)
            m.add(p.transformed(rng.uniform(-9, 9), dx=x, dy=y, dz=surface(x)))
    else:
        for i in range(5 if kind == "green_fruit" else 4):
            for j in range(4 if kind == "green_fruit" else 3):
                x = (
                    x0
                    + 0.09
                    + i * (x1 - x0 - 0.18) / (4 if kind == "green_fruit" else 3)
                    + rng.uniform(-0.025, 0.025)
                )
                y = (
                    y0
                    + 0.065
                    + j * (y1 - y0 - 0.13) / (3 if kind == "green_fruit" else 2)
                    + rng.uniform(-0.020, 0.020)
                )
                zz = surface(x) + rng.uniform(0, 0.018)
                r = (
                    {"green_fruit": 0.046, "pepper": 0.056}.get(kind, 0.063)
                ) + rng.uniform(-0.004, 0.005)
                key = {
                    "roots": "roots",
                    "potato": "potato",
                    "tomato": "tomato",
                    "onion": "onion",
                    "pink_onion": "pink",
                    "green_fruit": "lime",
                    "pepper": "pepper",
                }[kind]
                m.ellipsoid(
                    x,
                    y,
                    zz + r,
                    r * (1.35 if kind in ("potato", "roots") else 1),
                    r,
                    r,
                    c[key],
                    8,
                    4,
                )
                if kind in ("onion", "pink_onion"):
                    m.frustum(x, y, zz + r * 1.8, 0.012, 0, 0.025, c["skin"], 5)
                elif kind in ("tomato", "pepper"):
                    m.frustum(x, y, zz + r * 1.8, 0.017, 0.006, 0.016, c["stem"], 5)


def whole(images, art):
    m = Mesh()
    wood = timber(images, art)
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "black": (33, 43, 42),
            "purple": (47, 13, 60),
            "lime": (131, 176, 28),
            "green": (60, 100, 25),
            "green_light": (79, 125, 34),
            "stem": (84, 111, 35),
            "orange": (229, 121, 7),
            "pumpkin": (222, 147, 5),
            "brown": (83, 53, 21),
            "zucchini": (48, 146, 26),
            "roots": (136, 63, 22),
            "potato": (163, 122, 46),
            "tomato": (177, 34, 26),
            "onion": (212, 155, 65),
            "pink": (177, 58, 137),
            "skin": (191, 175, 103),
            "pepper": (81, 141, 17),
        }.items()
    }
    for y in (-0.465, 0.465):
        beam(m, (-0.39, y, 0), (0.485, y, 1.63), 0.075, 0.070, wood)
        beam(m, (1.39, y, 0), (0.515, y, 1.63), 0.075, 0.070, wood)
        box(m, 0.46, 0.54, y - 0.030, y + 0.030, 0, 1.64, wood)
        for z, x0, x1 in ((0.23, -0.43, 1.43), (0.86, -0.20, 1.20), (1.43, 0.04, 0.96)):
            box(m, x0, x1, y - 0.025, y + 0.025, z, z + 0.045, wood)
    box(m, 0.46, 0.54, -0.49, 0.49, 1.61, 1.66, wood)
    # Each face has three physically stocked trays; back stock differs from front.
    for back in (False, True):
        p = Mesh()
        for tier, (x0, x1, z, slope) in enumerate(
            (
                (0.60, 1.40, 0.30, 0.04),
                (0.56, 1.22, 1.02, 0.20),
                (0.52, 1.10, 1.62, 0.34),
            )
        ):
            tray(p, x0, x1, z, slope, wood, c["black"] if tier == 1 else None)
            kinds = (
                (
                    ("roots", "potato"),
                    ("green_fruit", "pepper"),
                    ("eggplant", "broccoli"),
                )
                if not back
                else (
                    ("zucchini", "tomato"),
                    ("pink_onion", "onion"),
                    ("broccoli", "pumpkin"),
                )
            )
            # Positive-Y bin is the near bin in the source S view.
            stock(
                p,
                kinds[tier][0],
                x0 + 0.035,
                x1 - 0.035,
                0.020,
                0.405,
                z,
                slope,
                c,
                100 + tier + int(back) * 20,
            )
            stock(
                p,
                kinds[tier][1],
                x0 + 0.035,
                x1 - 0.035,
                -0.405,
                -0.020,
                z,
                slope,
                c,
                200 + tier + int(back) * 20,
            )
        if back:
            for ps, k, uv in p.faces:
                m.face([(1 - x, y, z) for x, y, z in reversed(ps)], k, uv[::-1])
        else:
            m.add(p)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Produce rack requires original timber finish")
    m = whole(images, source_art)
    index = int(name.rsplit("_", 1)[1])
    gx, gy = map(int, props["SpriteGridPos"].split(","))
    if index in (0, 1):
        m = m.transformed(dx=-gx)
        cells = [(0, 0), (1, 0)]
    elif index in (2, 3):
        m = m.transformed(90).transformed(dy=-gy)
        cells = [(0, 0), (0, 1)]
    elif index in (4, 5):
        m = m.transformed(180, dx=1).transformed(dx=-gx)
        cells = [(0, 0), (1, 0)]
    else:
        m = m.transformed(270, dy=1).transformed(dy=-gy)
        cells = [(0, 0), (0, 1)]
    return (
        partition(m, dict(props, _GridCells=cells)),
        "Double-sided open timber produce rack with three divided trays per face and distinct modeled vegetables, fruit, onions and pumpkins",
    )
