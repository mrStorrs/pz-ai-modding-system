"""Continuous three-bay empty bookstore case with an end display panel."""

from PIL import Image, ImageEnhance
from model_geometry import Mesh
from begonia_furniture import orient

NAMES = {f"shisan_furniture_3_{i}" for i in (24, 25, 26, 32, 33, 34)}


def box(m, x0, x1, y0, y1, z0, z1, k):
    a = len(m.faces)
    m.box(x0, x1, y0, y1, z0, z1, k)
    for i in range(a, len(m.faces)):
        ps, key, uv = m.faces[i]
        m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])


def panel(m, x0, x1, ring, k):
    # Ring is clockwise in the Y/Z view; preserve outward X caps explicitly.
    m.face([(x0, y, z) for y, z in ring], k, [(0, 1), (1, 1), (1, 0), (0, 0)])
    m.face([(x1, y, z) for y, z in reversed(ring)], k, [(0, 1), (1, 1), (1, 0), (0, 0)])
    for i, (y, z) in enumerate(ring):
        yy, zz = ring[(i + 1) % len(ring)]
        m.face(
            [(x0, y, z), (x1, y, z), (x1, yy, zz), (x0, yy, zz)],
            k,
            [(0, 1), (1, 1), (1, 0), (0, 0)],
        )


def textures(images, art):
    prefix = "bookstore_bookshelf_"
    colors = {
        "edge": (186, 162, 105),
        "shadow": (147, 121, 75),
        "slat": (174, 150, 96),
        "white": (224, 224, 213),
        "header": (194, 174, 122),
    }
    for k, rgb in colors.items():
        if prefix + k not in images:
            images[prefix + k] = Image.new("RGBA", (8, 8), rgb + (255,))
    if prefix + "wood" not in images:
        s = art["shisan_furniture_3_25"][1]
        im = s.crop((88, 50, 100, 90))
        if im.getchannel("A").getextrema()[0] < 240:
            raise ValueError("Bookstore grain crop intersects source margin")
        im = ImageEnhance.Brightness(im).enhance(1.15).resize((64, 160))
        im.putalpha(255)
        images[prefix + "wood"] = im
    return {k: prefix + k for k in [*colors, "wood"]}


def whole(images, art, swap_endcaps=False):
    t = textures(images, art)
    m = Mesh()

    def front(z):
        return 0.45 - 0.13 * z / 1.9

    ring = [(-0.39, 0.0), (-0.39, 1.93), (0.32, 1.78), (0.45, 0)]
    # Shared dividers belong to the whole assembly, rather than duplicated per bay.
    for x in (-0.49, 0.5, 1.5, 2.49):
        panel(m, x - 0.012, x + 0.012, ring, t["wood"])
    box(m, -0.49, 2.49, -0.39, -0.36, 0.03, 1.93, t["wood"])
    for z in (0.06, 0.365, 0.67, 0.975, 1.28, 1.585):
        box(m, -0.478, 2.478, -0.36, front(z), z, z + 0.026, t["wood"])
        del m.faces[-3]
        box(m, -0.478, 2.478, front(z), front(z) + 0.008, z, z + 0.026, t["edge"])
        del m.faces[-4]
    for c in (0, 1, 2):
        box(m, c - 0.478, c + 0.478, 0.27, 0.296, 1.64, 1.80, t["header"])
        box(m, c - 0.43, c + 0.43, 0.296, 0.301, 1.674, 1.772, t["edge"])
        box(m, c - 0.415, c + 0.415, 0.301, 0.303, 1.685, 1.76, t["wood"])
    # Outer end slat-wall slots and projecting white merchandising ledges.
    for x, sign in [(-0.503, -1), (2.503, 1)]:
        for i in range(11):
            z = 0.13 + 0.145 * i
            box(
                m,
                x - 0.004,
                x + 0.004,
                -0.38,
                front(z) - 0.015,
                z,
                z + 0.012,
                t["slat"],
            )
        specs = (
            [(0.35, -0.06), (0.70, 0.12), (1.04, -0.04), (1.40, 0.10)]
            if (sign == 1) != swap_endcaps
            else [(0.91, 0.14), (1.5, 0.14)]
        )
        for z, y in specs:
            a, b = sorted((x, x + sign * 0.22))
            box(m, a, b, y - 0.13, y + 0.13, z, z + 0.016, t["white"])
            a, b = sorted((x, x + sign * 0.08))
            box(m, a, b, y - 0.03, y + 0.03, z - 0.034, z, t["shadow"])
    # Wood grain follows the physical panel or shelf axis across the whole run.
    for i, (points, key, uv) in enumerate(m.faces):
        if key != t["wood"]:
            continue
        a = [points[1][j] - points[0][j] for j in range(3)]
        b = [points[2][j] - points[0][j] for j in range(3)]
        normal = [
            a[(j + 1) % 3] * b[(j + 2) % 3] - a[(j + 2) % 3] * b[(j + 1) % 3]
            for j in range(3)
        ]
        axis = max(range(3), key=lambda j: abs(normal[j]))
        if axis == 0:
            uv = [((y + 0.39) / 0.84, 1 - z / 1.93) for x, y, z in points]
        elif axis == 2:
            uv = [((y + 0.39) / 0.84, (x + 0.502) / 3.004) for x, y, z in points]
        else:
            uv = [((x + 0.502) / 3.004, 1 - z / 1.93) for x, y, z in points]
        m.faces[i] = (points, key, uv)
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    if source_art is None:
        raise ValueError("Bookstore case requires original source artwork")
    p = dict(props)
    p["_GridCells"] = (
        ((0, 0), (1, 0), (2, 0)) if props["Facing"] == "S" else ((0, 0), (0, 1), (0, 2))
    )
    return (
        orient(whole(images, source_art, props["Facing"] == "E"), p),
        "Three-bay empty light-wood bookstore shelves with five levels per bay, blank upper headers and white end display ledges",
    )
