"""Corroded Raccoon City fuel pump, static source-shaped mesh generator."""

from PIL import Image
from model_geometry import Mesh

NAMES = ("shisan_furniture_2_100", "shisan_furniture_2_101")
P = "raccoon_fuel_old_"


def swatch(images, key, rgb):
    key = P + key
    if key not in images:
        images[key] = Image.new("RGBA", (8, 8), rgb + (255,))
    return key


def quad(im, points, size):
    return im.transform(
        size,
        Image.Transform.QUAD,
        tuple(v for p in points for v in p),
        Image.Resampling.BICUBIC,
    )


def textures(images, source_art):
    if P + "logo" in images:
        return
    v, im = source_art[NAMES[0]]
    c = Image.new("RGBA", (128, 256))
    c.paste(im, (v[4], v[5]))
    for k, ps, size in [
        ("logo", [(33, 100), (33, 106), (65, 123), (65, 117)], (160, 32)),
        ("display", [(40, 111), (40, 124), (70, 140), (70, 127)], (120, 52)),
        ("strip", [(40, 128), (40, 132), (70, 148), (70, 144)], (120, 18)),
        ("console", [(46, 143), (46, 174), (61, 182), (61, 151)], (72, 148)),
        ("warning", [(65, 153), (65, 177), (72, 181), (72, 157)], (32, 100)),
        ("lower", [(39, 179), (39, 209), (71, 226), (71, 196)], (160, 150)),
    ]:
        images[P + k] = quad(c, ps, size)
    images[P + "gray"] = quad(
        c, [(83, 126), (83, 219), (93, 214), (93, 121)], (64, 384)
    )
    images[P + "red"] = quad(c, [(53, 76), (25, 90), (77, 117), (104, 102)], (160, 96))
    for key, rgb in ((P + "red", (135, 45, 38)), (P + "gray", (111, 105, 88))):
        opaque = Image.new("RGBA", images[key].size, rgb + (255,))
        opaque.alpha_composite(images[key])
        images[key] = opaque


def box(m, x0, x1, y0, y1, z0, z1, mat):
    start = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, mat)
    for i in range(start, len(m.faces)):
        ps, c, uv = m.faces[i]
        ranges = [max(p[j] for p in ps) - min(p[j] for p in ps) for j in range(3)]
        axes = [j for j in range(3) if ranges[j] > 1e-8]
        a, b = axes
        m.faces[i] = (
            ps,
            c,
            [
                (
                    (p[a] - min(q[a] for q in ps)) / ranges[a],
                    1 - (p[b] - min(q[b] for q in ps)) / ranges[b],
                )
                for p in ps
            ],
        )


def front(m, x0, x1, y, z0, z1, mat):
    m.face(
        [(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)],
        mat,
        [(1, 1), (0, 1), (0, 0), (1, 0)],
    )


def bevel(m, x0, x1, y0, y1, z0, z1, r, mat):
    ring = [
        (x0 + r, y0),
        (x1 - r, y0),
        (x1, y0 + r),
        (x1, y1 - r),
        (x1 - r, y1),
        (x0 + r, y1),
        (x0, y1 - r),
        (x0, y0 + r),
    ]
    m.face(
        [(x, y, z0) for x, y in ring[::-1]],
        mat,
        [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in ring[::-1]],
    )
    m.face(
        [(x, y, z1) for x, y in ring],
        mat,
        [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in ring],
    )
    for i, (x, y) in enumerate(ring):
        a, b = ring[(i + 1) % 8]
        m.face(
            [(x, y, z0), (a, b, z0), (a, b, z1), (x, y, z1)],
            mat,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def cable(m, points, r, mat):
    for a, b in zip(points, points[1:]):
        m.segment(a, b, r, mat, 8)


def nozzle(m, x, y, z, col, metal, black):
    # Bent spout, colored grip, and trigger surround have real volume.
    cable(
        m,
        [(x, y, z + 0.10), (x, y + 0.012, z + 0.15), (x + 0.035, y + 0.012, z + 0.19)],
        0.012,
        metal,
    )
    cable(
        m,
        [
            (x, y, z + 0.09),
            (x - 0.02, y + 0.025, z - 0.015),
            (x - 0.012, y + 0.03, z - 0.06),
        ],
        0.023,
        col,
    )
    cable(
        m,
        [
            (x + 0.025, y + 0.015, z + 0.06),
            (x + 0.045, y + 0.02, z - 0.01),
            (x + 0.025, y + 0.03, z - 0.04),
            (x - 0.012, y + 0.03, z - 0.04),
        ],
        0.009,
        black,
    )


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Both verified fuel Old artworks required")
    textures(images, source_art)
    red = P + "red"
    gray = P + "gray"
    black = swatch(images, "black", (26, 27, 25))
    metal = swatch(images, "metal", (111, 105, 88))
    rib = swatch(images, "rib", (78, 69, 49))
    blue = swatch(images, "blue", (42, 92, 162))
    green = swatch(images, "green", (41, 121, 50))
    silver = swatch(images, "silver", (116, 114, 99))
    darkred = swatch(images, "darkred", (129, 17, 21))
    m = Mesh()
    bevel(m, -0.49, 0.49, -0.29, 0.29, 0, 0.075, 0.065, metal)
    box(m, -0.34, 0.34, -0.19, 0.19, 0.075, 0.69, red)
    front(m, -0.32, 0.32, 0.191, 0.10, 0.67, P + "lower")
    # Tall ribbed side cheeks flank a recessed black display/control center.
    for x in (-0.385, 0.385):
        bevel(m, x - 0.065, x + 0.065, -0.215, 0.215, 0.075, 1.59, 0.025, gray)
        for y in (-0.16, -0.05, 0.06, 0.17):
            box(m, x - 0.067, x - 0.062, y - 0.008, y + 0.008, 0.10, 1.57, rib)
        for y in (-0.16, -0.05, 0.06, 0.17):
            box(m, x + 0.062, x + 0.067, y - 0.008, y + 0.008, 0.10, 1.57, rib)
    box(m, -0.32, 0.32, -0.19, -0.14, 0.69, 1.59, black)
    box(m, -0.32, 0.32, -0.14, 0.15, 0.69, 1.16, black)
    front(m, -0.30, 0.30, 0.151, 0.72, 1.14, P + "console")
    box(m, -0.32, -0.28, -0.14, 0.19, 1.16, 1.59, gray)
    box(m, 0.28, 0.32, -0.14, 0.19, 1.16, 1.59, gray)
    box(m, -0.28, 0.28, -0.14, 0.18, 1.16, 1.20, black)
    box(m, -0.28, 0.28, -0.14, 0.18, 1.55, 1.59, black)
    front(m, -0.275, 0.275, -0.135, 1.25, 1.53, P + "display")
    front(m, -0.29, 0.29, 0.185, 1.17, 1.22, P + "strip")
    # Projecting console uses its own framed screen and payment hardware.
    box(m, -0.15, 0.14, 0.15, 0.205, 0.74, 1.13, black)
    front(m, -0.135, 0.125, 0.206, 0.76, 1.115, P + "console")
    box(m, -0.105, 0.08, 0.207, 0.212, 0.985, 1.055, rib)
    box(
        m,
        -0.085,
        0.060,
        0.213,
        0.216,
        0.996,
        1.041,
        swatch(images, "lcd", (78, 82, 99)),
    )
    box(m, -0.05, 0.06, 0.207, 0.22, 0.93, 0.948, metal)
    for x in (-0.05, -0.013, 0.024):
        for z in (0.83, 0.855, 0.88):
            box(m, x, x + 0.022, 0.21, 0.223, z, z + 0.014, metal)
    for x, col in [
        (-0.105, blue),
        (-0.045, swatch(images, "yellow", (191, 159, 36))),
        (0.015, green),
    ]:
        box(m, x, x + 0.045, 0.21, 0.23, 0.75, 0.79, col)
    front(m, 0.225, 0.305, 0.196, 0.91, 1.13, P + "warning")
    bevel(m, -0.46, 0.46, -0.265, 0.265, 1.59, 1.73, 0.055, red)
    front(m, -0.32, 0.32, 0.266, 1.61, 1.70, P + "logo")
    # Unseen rear is inferred as a corroded service panel rather than another display.
    box(m, -0.32, 0.32, -0.20, -0.19, 0.69, 1.56, gray)
    box(m, -0.285, 0.285, -0.215, -0.201, 0.78, 1.43, gray)
    for z in (0.88, 0.92, 0.96):
        box(m, -0.20, 0.20, -0.220, -0.216, z, z + 0.012, rib)
    for x in (-0.25, 0.25):
        for z in (0.82, 1.39):
            box(m, x - 0.012, x + 0.012, -0.220, -0.215, z, z + 0.018, metal)
    for x, z, col in [(-0.29, 0.81, blue), (-0.215, 0.79, green), (0.30, 0.75, silver)]:
        nozzle(m, x, 0.25, z, col, metal, black)
        cable(
            m,
            [
                (x, 0.25, z - 0.06),
                (x, 0.28, z - 0.23),
                (x, 0.30, 0.17),
                (x - 0.04, 0.29, 0.095),
                (x - 0.12, 0.23, 0.10),
                (x - 0.15, 0.12, 0.17),
                (x - 0.14, 0.02, 0.43),
                (x - 0.10, -0.02, 0.88),
                (x - 0.06, -0.02, 1.46),
            ],
            0.013,
            black,
        )
    # Opposite-side hanging hose is visible in both reference directions.
    cable(
        m,
        [
            (0.43, -0.17, 1.45),
            (0.48, -0.21, 1.05),
            (0.53, -0.23, 0.50),
            (0.55, -0.23, 0.19),
            (0.50, -0.22, 0.13),
            (0.43, -0.19, 0.17),
            (0.39, -0.14, 0.55),
        ],
        0.014,
        black,
    )
    if props.get("Facing") == "E":
        m = m.transformed(270)
    return (
        m.transformed(dx=0.08, dy=0.08),
        "Corroded red-canopy fuel pump with ribbed supports, recessed display, payment console, individual nozzles and hanging hoses",
    )
