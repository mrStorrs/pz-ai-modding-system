"""Measured three-board folding timber barricade with one supported warning lamp."""

import math
from PIL import Image
from model_geometry import Mesh

NAMES = {"shisan_otherfurniture_22", "shisan_otherfurniture_23"}
P = "obstacle_prohibit_"


def projection(q):
    x, y, z = q
    return 64 + 64 * (x - y), 224 + 32 * (x + y) - 78.383666 * z


def textures(images, art):
    if P + "white" in images:
        return
    originals = {}
    for n in (22, 23):
        v, im = art["shisan_otherfurniture_" + str(n)]
        c = Image.new("RGBA", (128, 256))
        c.alpha_composite(im, (v[4], v[5]))
        originals[n] = c
    for key, rect, predicate in [
        (
            "white",
            (22, 178, 29, 187),
            lambda v: min(v[:3]) > 90 and max(v[:3]) - min(v[:3]) < 35,
        ),
        (
            "gray",
            (46, 180, 59, 187),
            lambda v: 50 < v[0] < 130 and max(v[:3]) - min(v[:3]) < 30,
        ),
        ("dark", (88, 187, 94, 192), lambda v: max(v[:3]) < 95),
        (
            "leg",
            (100, 214, 107, 227),
            lambda v: min(v[:3]) > 80 and max(v[:3]) - min(v[:3]) < 45,
        ),
        ("lens", (89, 179, 94, 187), lambda v: min(v[:3]) > 140),
    ]:
        vals = [
            v for v in originals[22].crop(rect).getdata() if v[3] > 220 and predicate(v)
        ]
        if not vals:
            raise ValueError("Missing opaque original finish " + key)
        if key == "lens":
            vals = sorted(vals, key=lambda v: sum(v[:3]), reverse=True)[
                : max(1, len(vals) // 2)
            ]
        images[P + key] = Image.new(
            "RGBA",
            (8, 8),
            tuple(round(sum(v[j] for v in vals) / len(vals)) for j in range(3))
            + (255,),
        )
    for n, c in originals.items():
        bg = Image.new("RGBA", (128, 256), images[P + "white"].getpixel((0, 0)))
        bg.alpha_composite(c)
        for y in range(256):
            for x in range(128):
                v = c.getpixel((x, y))
                if v[3] >= 64:
                    bg.putpixel((x, y), v[:3] + (255,))
        bg.putalpha(255)
        images[P + "source" + str(n)] = bg


def front_y(z):
    return 0.280 - 0.2923076923 * z


def paint(m, index, name, projected=None):
    ps, k, u = m.faces[index]
    angle = math.radians(270 if name.endswith("23") else 0)
    uv = []
    for x, y, z in ps:
        if projected:
            y = projected(z)
        sx, sy = projection(
            (
                x * math.cos(angle) - y * math.sin(angle),
                x * math.sin(angle) + y * math.cos(angle),
                z,
            )
        )
        uv.append((max(0, min(1, sx / 127)), max(0, min(1, sy / 255))))
    m.faces[index] = (ps, P + "source" + ("23" if name.endswith("23") else "22"), uv)


def prism(m, front, back, key="white"):
    start = len(m.faces)
    m.face(front, P + key)
    m.face(back[::-1], P + key)
    for i in range(len(front)):
        j = (i + 1) % len(front)
        m.face(
            [front[j], front[i], back[i], back[j]],
            P + key,
            [(0, 0), (1, 0), (1, 1), (0, 1)],
        )
    return start


def board(m, x0, x1, z0, z1, name):
    # Outward +Y front follows the actual sloping front legs.
    f = [
        (x0, front_y(z0), z0),
        (x0, front_y(z1), z1),
        (x1, front_y(z1), z1),
        (x1, front_y(z0), z0),
    ]
    b = [(x, y - 0.04, z) for x, y, z in f]
    i = prism(m, f, b)
    paint(m, i, name)
    # The board edge carries its original paint instead of a sprite-shaped alpha cutout.
    for j in range(2, 6):
        paint(m, i + j, name, front_y)
    return i


def leg(m, x, back=False):
    y0, y1 = (-0.21, 0.015) if back else (0.23, 0.040)
    z1 = 0.65
    w = 0.0275 if back else 0.035
    t = 0.020 if back else 0.025
    # A finite parallelepiped leg, capped at its true floor and hinge endpoints.
    a = (x - w, y0 - t, 0)
    b = (x + w, y0 - t, 0)
    c = (x + w, y0 + t, 0)
    d = (x - w, y0 + t, 0)
    e = (x - w, y1 - t, z1)
    f = (x + w, y1 - t, z1)
    g = (x + w, y1 + t, z1)
    h = (x - w, y1 + t, z1)
    for q in [
        (a, d, c, b),
        (e, f, g, h),
        (a, b, f, e),
        (d, h, g, c),
        (a, e, h, d),
        (b, c, g, f),
    ]:
        m.face(q, P + ("leg" if back else "white"), [(0, 1), (1, 1), (1, 0), (0, 0)])


def box(m, args, key="white"):
    i = len(m.faces)
    m.box(*args, P + key)
    for j in range(i, len(m.faces)):
        ps, k, u = m.faces[j]
        m.faces[j] = (ps, k, [(0, 1), (1, 1), (1, 0), (0, 0)])
    return i


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both original A-frame barricade facings required")
    textures(images, source_art)
    m = Mesh()
    for x in (-0.50, 0.45):
        leg(m, x + 0.020 if x < 0 else x)
        leg(m, x, True)
        # Short attached spreader braces connect each front/rear leg pair.
        box(m, (x - 0.022, x + 0.022, -0.13, 0.16, 0.235, 0.270), "gray")
    board(m, -0.50, 0.55, 0.51, 0.65, name)
    board(m, -0.52, 0.53, 0.28, 0.40, name)
    board(m, -0.54, 0.51, 0.08, 0.19, name)
    # Source-visible cool gray rear stretcher is seen through the upper front opening.
    box(m, (-0.50, 0.45, -0.123, -0.083, 0.29, 0.33), "gray")
    b = box(m, (-0.50, 0.52, 0.005, 0.060, 0.640, 0.670))
    paint(m, b + 1, name)
    box(m, (-0.47, -0.42, 0.008, 0.055, 0.653, 0.677), "dark")
    box(m, (0.415, 0.445, -0.050, 0.045, 0.650, 0.685), "dark")
    lamp_z = 0.690 if props["Facing"] == "S" else 0.710
    m.ellipsoid(0.43, -0.035, lamp_z, 0.040, 0.018, 0.050, P + "dark", 12, 6)
    m.ellipsoid(0.43, -0.010, lamp_z, 0.034, 0.018, 0.043, P + "lens", 12, 6)
    m.smooth([P + "dark", P + "lens"])
    return (
        m.transformed({"S": 0, "E": 270}[props["Facing"]]),
        "Three-board folding timber prohibition barricade with real upper/lower gaps, diagonal original red paint and central sign, four splayed closed legs/spreaders, hinge rail and single supported pale lamp",
    )
