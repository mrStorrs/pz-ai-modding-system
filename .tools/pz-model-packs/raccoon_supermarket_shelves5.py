"""Narrow empty retail display with four physical decks and source price graphics."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material, orient
from raccoon_bedroom import planar_uv

NAMES = {"shisan_furniture_2_28", "shisan_furniture_2_29"}
PREFIX = "supermarket_shelves5_"


def textures(images, values, image, source_art):
    if PREFIX + "header" in images:
        return
    if source_art and "shisan_furniture_2_28" in source_art:
        values, image = source_art["shisan_furniture_2_28"]
    canvas = Image.new("RGBA", (128, 256))
    canvas.paste(image, (values[4], values[5]))

    def sample(x, y, z):
        px, py = 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z
        return canvas.getpixel((round(px), round(py)))

    # The printed sign and fascia are intentionally alpha-preserving artwork.
    header = Image.new("RGBA", (96, 40))
    for v in range(40):
        for u in range(96):
            header.putpixel(
                (u, v), sample(-0.25 + 0.45 * u / 95, -0.5, 1.37 - 0.19 * v / 39)
            )
    images[PREFIX + "header"] = header
    steel = Image.new("RGBA", (48, 48))
    for v in range(48):
        for u in range(48):
            color = canvas.getpixel((80 + u * 7 // 47, 127 + v * 4 // 47))
            if color[3] < 240:
                raise ValueError("Steel sample intersects transparent source margin")
            steel.putpixel((u, v), color[:3] + (255,))
    images[PREFIX + "steel"] = steel


def print_strip(mesh, x0, x1, y, z0, z1, key):
    mesh.face(
        [(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)],
        key,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )


def brace(mesh, x0, x1, y0, y1, z, key):
    ring = [(y0, z - 0.048), (y1, z - 0.012), (y1, z), (y0, z)]
    mesh.face([(x0, y, zz) for y, zz in ring[::-1]], key)
    mesh.face([(x1, y, zz) for y, zz in ring], key)
    for i, (y, zz) in enumerate(ring):
        yy, zzz = ring[(i + 1) % 4]
        mesh.face([(x0, y, zz), (x0, yy, zzz), (x1, yy, zzz), (x1, y, zz)], key)


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    textures(images, values, image, source_art)
    steel = PREFIX + "steel"
    post = material(images, PREFIX + "frame", (112, 117, 112))
    dark = material(images, PREFIX + "backing", (39, 35, 31))
    bracket = material(images, PREFIX + "shelf_brackets", (177, 181, 167))
    white = material(images, PREFIX + "price_white", (205, 206, 191))
    amber = material(images, PREFIX + "price_amber", (187, 141, 65))
    red = material(images, PREFIX + "price_red", (165, 94, 80))
    m = Mesh()
    x0, x1 = -0.414, 0.414
    y0, y1 = -0.50, -0.17
    m.box(x0 + 0.019, x1 - 0.019, y0, y0 + 0.016, 0.035, 1.21, dark)
    m.box(x0, x1, y0, y1, 0, 0.075, post)
    for x in (x0, x1 - 0.025):
        for y in (y0, y1 - 0.025):
            m.box(x, x + 0.025, y, y + 0.025, 0.075, 1.235, post)
    # Top side guard rails join the four uprights, leaving the front open.
    for x in (x0, x1 - 0.025):
        m.box(x, x + 0.025, y0 + 0.025, y1 - 0.025, 1.21, 1.235, post)
    m.box(x0 + 0.025, x1 - 0.025, y0, y0 + 0.025, 1.21, 1.235, post)
    for z in (0.085, 0.415, 0.745, 1.075):
        m.box(x0 + 0.025, x1 - 0.025, y0 + 0.016, y1 - 0.006, z, z + 0.022, steel)
        m.box(
            x0 + 0.025, x1 - 0.025, y1 - 0.006, y1 + 0.008, z - 0.018, z + 0.009, post
        )
        for x in (x0 + 0.025, x1 - 0.043):
            brace(m, x, x + 0.018, y0 + 0.03, y1 - 0.015, z, bracket)
        # Printed tabs sit directly on the supporting shelf fascia.
        for a, b in ((-0.36, -0.31), (-0.13, -0.08), (0.10, 0.15), (0.29, 0.34)):
            print_strip(m, a, b, y1 + 0.0081, z - 0.011, z + 0.007, white)
        for a, b in ((-0.27, -0.24), (0.23, 0.26)):
            print_strip(m, a, b, y1 + 0.0081, z - 0.010, z + 0.005, red)
        print_strip(m, x0 + 0.027, x1 - 0.027, y1 + 0.0081, z + 0.006, z + 0.009, amber)
    m.box(-0.255, 0.205, y0 - 0.005, y0 + 0.009, 1.18, 1.375, dark)
    m.face(
        [
            (-0.25, y0 + 0.0091, 1.18),
            (-0.25, y0 + 0.0091, 1.37),
            (0.20, y0 + 0.0091, 1.37),
            (0.20, y0 + 0.0091, 1.18),
        ],
        PREFIX + "header",
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    planar_uv(m, steel, 0.1)
    for i, (ps, key, uv) in enumerate(m.faces):
        if key not in (steel, PREFIX + "header"):
            m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    return (
        orient(m, props),
        "Narrow gray retail rack, four empty decks, dark backing, price labels and source yellow Chinese header",
    )
