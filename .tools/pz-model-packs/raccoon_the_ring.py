"""Roofed masonry well with windlass and a long-haired figure bent over its rim."""

import math
from PIL import Image, ImageFilter
from model_geometry import Mesh

NAMES = {"shisan_furniture_4_82", "shisan_furniture_4_83"}


def mat(images, name, rgb):
    key = "the_ring_" + name
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def box(m, *args):
    start = len(m.faces)
    m.box(*args)
    for i in range(start, len(m.faces)):
        ps, k, u = m.faces[i]
        m.faces[i] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])


def textures(images, art):
    if "the_ring_cloth" in images:
        return
    v, im = art["shisan_furniture_4_82"]
    c = Image.new("RGBA", (128, 256))
    c.alpha_composite(im, (v[4], v[5]))
    for key, rect, gain, offset in (
        ("cloth", (58, 170, 71, 181), 1.10, 12),
        ("wood", (39, 123, 44, 132), 1.22, 12),
        ("stone", (72, 211, 84, 220), 1.08, 4),
    ):
        p = c.crop(rect)
        if min(p.getchannel("A").getdata()) < 200:
            raise ValueError("Well " + key + " source sample crosses transparency")
        p = (
            p.convert("RGB")
            .point(lambda q: min(255, round(q * gain + offset)))
            .convert("RGBA")
        )
        images["the_ring_" + key] = p.resize((48, 48), Image.Resampling.BICUBIC)
    cloth = c.crop((50, 165, 78, 192)).convert("RGB")
    for yy in range(cloth.height):
        for xx in range(cloth.width):
            rr, gg, bb = cloth.getpixel((xx, yy))
            fabric = max(rr, gg, bb) - min(rr, gg, bb) < 35 and (rr + gg + bb) / 3 > 100
            stain = rr > gg * 1.35 and rr > bb * 1.15 and bb > gg * 0.85
            if not (fabric or stain):
                cloth.putpixel((xx, yy), (168, 172, 165))
    images["the_ring_cloth"] = cloth.resize((48, 48), Image.Resampling.BICUBIC).convert(
        "RGBA"
    )
    plank = c.transform(
        (8, 40),
        Image.Transform.QUAD,
        (47, 120, 30, 139, 32, 140, 49, 121),
        Image.Resampling.BICUBIC,
    )
    if plank.getchannel("A").getextrema()[0] < 240:
        raise ValueError("Roof plank crosses source alpha")
    images["the_ring_wood"] = (
        plank.convert("RGB").point(lambda v: min(255, round(v * 1.05))).convert("RGBA")
    )
    images["the_ring_stone"] = (
        images["the_ring_stone"]
        .convert("RGB")
        .filter(ImageFilter.GaussianBlur(0.7))
        .point(lambda v: min(255, round(v * 1.25 + 5)))
        .convert("RGBA")
    )


def block(m, a0, a1, r0, r1, z0, z1, key):
    # Closed annular sector: actual inner wall preserves the open water cavity.
    a, b = math.cos(a0), math.sin(a0)
    c, d = math.cos(a1), math.sin(a1)
    p = [
        (r0 * a, r0 * b, z0),
        (r1 * a, r1 * b, z0),
        (r1 * c, r1 * d, z0),
        (r0 * c, r0 * d, z0),
    ]
    q = [(x, y, z1) for x, y, z in p]
    m.face(p[::-1], key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.face(q, key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i in range(4):
        j = (i + 1) % 4
        m.face([p[i], p[j], q[j], q[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def roof_plank(m, x0, x1, side, key):
    p = [
        (x0, 0),
        (x1, 0),
        (x1, 0.372),
        (x1 - 0.022, 0.402),
        (x0 + 0.022, 0.402),
        (x0, 0.372),
    ]
    top = [(x, side * y, 1.735 - 0.90 * y) for x, y in p]
    bot = [(x, y, z - 0.034) for x, y, z in top]
    if side < 0:
        top.reverse()
        bot.reverse()
    m.face(top, key, [((x - x0) / (x1 - x0), abs(y) / 0.402) for x, y, z in top])
    m.face(
        bot[::-1],
        key,
        [((x - x0) / (x1 - x0), abs(y) / 0.402) for x, y, z in bot[::-1]],
    )
    for i in range(len(top)):
        j = (i + 1) % len(top)
        if abs(top[i][1]) + abs(top[j][1]) < 1e-9:
            continue
        m.face([bot[i], bot[j], top[j], top[i]], key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def torso(m, sections, key):
    rows = []
    n = 10
    for y, z, rx, rz in sections:
        rows.append(
            [
                (
                    rx * math.cos(i * math.tau / n),
                    y,
                    z - rz * math.sin(i * math.tau / n),
                )
                for i in range(n)
            ]
        )
    m.face(rows[0][::-1], key)
    m.face(rows[-1], key)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face(
                [a[i], a[j], b[j], b[i]],
                key,
                [(i / n, 0), (j / n, 0), (j / n, 1), (i / n, 1)],
            )


def hair(m, colors):
    sections = [
        (0.030, 0.58, 0.055, 0.040),
        (0.10, 0.62, 0.110, 0.065),
        (0.35, 0.64, 0.160, 0.080),
        (0.64, 0.64, 0.160, 0.095),
        (0.88, 0.61, 0.130, 0.110),
        (1.01, 0.56, 0.100, 0.090),
    ]
    rows = []
    n = 12
    for z, y, rx, ry in sections:
        rows.append(
            [
                (
                    rx * math.cos(i * math.tau / n),
                    y + ry * math.sin(i * math.tau / n),
                    z,
                )
                for i in range(n)
            ]
        )
    m.face(rows[0][::-1], colors[0])
    m.face(rows[-1], colors[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            m.face(
                [a[i], a[j], b[j], b[i]],
                colors[i % len(colors)],
                [(0, 1), (1, 1), (1, 0), (0, 0)],
            )


def hand(m, center, left, skin):
    x, y, z = center
    m.ellipsoid(x, y, z, 0.037, 0.025, 0.048, skin, 8, 4)
    for i in range(4):
        xx = x + (i - 1.5) * 0.016
        end = (
            xx + (-0.012 if left else 0.008),
            y + 0.035,
            z - 0.067 + (abs(i - 1.5) * 0.008),
        )
        m.segment((xx, y + 0.008, z - 0.025), end, 0.008, skin, 5)
    m.segment(
        (x + (-0.027 if left else 0.027), y, z),
        (x + (-0.052 if left else 0.052), y + 0.017, z - 0.022),
        0.010,
        skin,
        5,
    )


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
        raise ValueError("The Ring needs original stone, roof and blood-marked cloth")
    textures(images, source_art)
    m = Mesh()
    stone = "the_ring_stone"
    wood = "the_ring_wood"
    cloth = "the_ring_cloth"
    c = {
        k: mat(images, k, rgb)
        for k, rgb in {
            "dark_wood": (79, 36, 18),
            "rope": (88, 68, 39),
            "iron": (54, 60, 55),
            "water": (23, 34, 28),
            "skin": (181, 145, 117),
            "hair": (8, 10, 8),
            "hair2": (12, 15, 11),
            "hair3": (17, 20, 14),
        }.items()
    }
    for course, (lo, hi, r) in enumerate(
        ((0.105, 0.265, 0.465), (0.272, 0.435, 0.472), (0.442, 0.600, 0.468))
    ):
        for i in range(12):
            a = (i + course * 0.5) * math.tau / 12
            block(m, a + 0.009, a + math.tau / 12 - 0.009, 0.335, r, lo, hi, stone)
    for i in range(12):
        a = i * math.tau / 12
        block(m, a + 0.007, a + math.tau / 12 - 0.007, 0.335, 0.555, 0, 0.100, stone)
        block(
            m, a + 0.006, a + math.tau / 12 - 0.006, 0.315, 0.500, 0.607, 0.690, stone
        )
    m.frustum(0, 0, 0.190, 0.330, 0.330, 0.012, c["water"], 16)
    # Timber supports, gable braces and actual individual roof boards.
    for x in (-0.43, 0.43):
        box(m, x - 0.028, x + 0.028, -0.030, 0.030, 0.665, 1.710, wood)
        for side in (-1, 1):
            m.segment((x, 0, 1.10), (x, side * 0.34, 1.405), 0.025, wood, 4)
    box(m, -0.52, 0.52, -0.030, 0.030, 1.295, 1.350, wood)
    for side in (-1, 1):
        for i in range(8):
            x0 = -0.62 + i * 0.155
            roof_plank(m, x0 + 0.003, x0 + 0.152, side, wood)
    for a, b in zip(
        ((-0.68, 0, 1.79), (-0.25, 0, 1.735), (0.25, 0, 1.735)),
        ((-0.25, 0, 1.735), (0.25, 0, 1.735), (0.68, 0, 1.79)),
    ):
        m.segment(a, b, 0.048, c["dark_wood"], 8)
    # Windlass along X, wrapped rope and the distinct side crank wheel.
    m.segment((-0.55, 0, 1.035), (0.53, 0, 1.035), 0.027, wood, 8)
    m.segment((-0.12, 0, 1.035), (0.12, 0, 1.035), 0.047, c["rope"], 10)
    m.segment((0, 0.044, 1.035), (0, 0.044, 0.26), 0.007, c["rope"], 5)
    w = Mesh()
    w.torus(0, 0, 0, 0.185, 0.013, wood, 12, 4)
    for i in range(8):
        a = i * math.tau / 8
        w.segment(
            (0.023 * math.cos(a), 0.023 * math.sin(a), 0),
            (0.177 * math.cos(a), 0.177 * math.sin(a), 0),
            0.008,
            wood,
            4,
        )
    w.frustum(0, 0, -0.025, 0.028, 0.028, 0.050, c["iron"], 8)
    for ps, k, uv in w.faces:
        m.face([(-0.555 + z, x, 1.035 + y) for x, y, z in ps], k, uv)
    m.segment((-0.555, 0.14, 0.91), (-0.615, 0.14, 0.91), 0.014, wood, 6)
    m.segment((0.505, 0, 1.035), (0.505, 0.075, 0.975), 0.013, c["iron"], 5)
    m.ellipsoid(0.505, 0.079, 0.970, 0.025, 0.023, 0.025, c["iron"], 8, 4)
    # Bent torso emerges from the cavity; hair hides all facial features.
    torso(
        m,
        [
            (-0.10, 0.72, 0.15, 0.10),
            (0.15, 0.94, 0.19, 0.13),
            (0.38, 1.00, 0.19, 0.13),
            (0.52, 0.90, 0.14, 0.13),
        ],
        cloth,
    )
    m.segment((0, 0.47, 0.92), (0, 0.57, 0.84), 0.055, c["skin"], 8)
    m.ellipsoid(0, 0.57, 0.865, 0.110, 0.100, 0.130, c["hair"], 10, 5)
    for shoulder, elbow, cuff, wrist, palm, left in (
        (
            (-0.17, 0.36, 0.98),
            (-0.31, 0.41, 0.79),
            (-0.38, 0.50, 0.71),
            (-0.40, 0.54, 0.59),
            (-0.41, 0.56, 0.55),
            True,
        ),
        (
            (0.17, 0.36, 0.98),
            (0.30, 0.49, 0.76),
            (0.34, 0.62, 0.67),
            (0.35, 0.68, 0.52),
            (0.35, 0.70, 0.48),
            False,
        ),
    ):
        m.segment(shoulder, elbow, 0.064, cloth, 8)
        m.segment(elbow, cuff, 0.058, cloth, 8)
        m.segment(cuff, wrist, 0.030, c["skin"], 8)
        m.segment(wrist, palm, 0.025, c["skin"], 6)
        hand(m, palm, left, c["skin"])
    hair(m, [c["hair"], c["hair2"], c["hair"], c["hair3"]])
    for i, (ps, k, uv) in enumerate(m.faces):
        if k == cloth:
            m.faces[i] = (
                ps,
                k,
                [
                    (
                        max(0, min(1, (x + 0.40) / 0.8)),
                        max(0, min(1, (y + 0.10) / 0.82)),
                    )
                    for x, y, z in ps
                ],
            )
    return (
        fit_reference(
            m.transformed({"S": 0, "E": 270}[props["Facing"]]), values, image
        ),
        "Roofed hollow stone well with windlass/crank wheel and bent blood-marked white-clothed figure, hanging arms and long face-obscuring black hair",
    )
