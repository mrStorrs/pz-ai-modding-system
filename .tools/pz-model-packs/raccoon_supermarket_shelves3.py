"""Narrow empty supermarket rack with wood cubbies, grid back and source sign."""

from PIL import Image
from model_geometry import Mesh
from begonia_furniture import material
from raccoon_bedroom import planar_uv

NAMES = {"shisan_furniture_2_6", "shisan_furniture_2_7"}


def textures(images, source_art, values, image):
    wood = "supermarket_shelves3_source_wood"
    sign = "supermarket_shelves3_source_sign"
    tag = "supermarket_shelves3_price_tag"
    if wood in images:
        return wood, sign, tag
    if source_art and "shisan_furniture_2_6" in source_art:
        values, image = source_art["shisan_furniture_2_6"]
    canvas = Image.new("RGBA", (128, 256))
    canvas.alpha_composite(image, (values[4], values[5]))

    def point(x, y, z):
        return 64 * (x - y) + 64, 224 + 32 * (x + y) - 78.383666 * z

    def rect(key, w, h, coords, fallback):
        tex = Image.new("RGBA", (w, h))
        for py in range(h):
            for px in range(w):
                sx, sy = coords(px / (w - 1), py / (h - 1))
                c = canvas.getpixel((round(sx), round(sy)))
                tex.putpixel((px, py), c if c[3] > 240 else fallback + (255,))
        images[key] = tex

    # Interior top plane avoids front price strips and surrounding alpha.
    rect(
        wood,
        96,
        48,
        lambda u, v: point(-0.255 + 0.55 * u, -0.415 + 0.17 * v, 0.982),
        (183, 163, 117),
    )
    # Rectify the original yellow Chinese lettering from its source sign plane.
    rect(
        sign,
        128,
        40,
        lambda u, v: point(-0.205 + 0.465 * u, -0.45, 1.425 - 0.123 * v),
        (149, 132, 92),
    )
    t = Image.new("RGBA", (16, 8), (194, 206, 209, 255))
    for x in range(3, 13):
        t.putpixel((x, 4), (122, 137, 142, 255))
    images[tag] = t
    return wood, sign, tag


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    m = Mesh()
    wood, sign, tag = textures(images, source_art, values, image)
    frame = material(images, "supermarket_shelves3_frame", (100, 106, 101))
    dark = material(images, "supermarket_shelves3_shadow", (98, 88, 63))
    underside = material(images, "supermarket_shelves3_wood_edge", (169, 148, 103))
    signback = material(images, "supermarket_shelves3_sign_back", (149, 132, 92))
    x0, x1 = -0.30, 0.35
    y0, y1 = -0.45, -0.20
    # Closed framing with ladder-like side rails and four posts.
    for x in (x0, x1):
        for y in (y0, y1):
            m.box(x - 0.012, x + 0.012, y - 0.012, y + 0.012, 0, 1.30, frame)
        for j in range(11):
            z = 0.02 + j * 0.124
            m.box(x - 0.008, x + 0.008, y0, y1, z, z + 0.014, frame)
    for z in (0.015, 1.278):
        m.box(x0, x1, y0 - 0.008, y0 + 0.008, z, z + 0.020, frame)
    # Thin welded wires match the original open rectangular rear mesh.
    nx, nz = 13, 18
    left, right = x0 + 0.018, x1 - 0.018
    bottom, top = 0.435, 1.277
    wire = material(images, "supermarket_shelves3_wire", (45, 49, 46))
    for i in range(nx + 1):
        xx = left + (right - left) * i / nx
        m.box(xx - 0.0025, xx + 0.0025, y0 - 0.003, y0 + 0.003, bottom, top, wire)
    for j in range(nz + 1):
        z = bottom + (top - bottom) * j / nz
        m.box(left, right, y0 - 0.003, y0 + 0.003, z - 0.0025, z + 0.0025, wire)
    # Low cabinet has two genuinely open front cubbies and a solid rear.
    m.box(x0 + 0.012, x1 - 0.012, y0 + 0.008, y0 + 0.022, 0.025, 0.425, underside)
    for x in (x0 + 0.012, x1 - 0.027):
        m.box(x, x + 0.015, y0 + 0.01, y1, 0.025, 0.425, wood)
    for z in (0.025, 0.215, 0.412):
        m.box(x0 + 0.012, x1 - 0.012, y0 + 0.012, y1, z, z + 0.018, wood)
    # Upper decks are pale source wood with restrained price labels on the face.
    for z in (0.695, 0.970):
        m.box(x0 + 0.012, x1 - 0.012, y0 + 0.012, y1, z, z + 0.018, wood)
    for z in (0.412, 0.695, 0.970):
        m.box(x0 + 0.012, x1 - 0.012, y1 - 0.005, y1 + 0.004, z, z + 0.016, underside)
        for i in range(4):
            cx = x0 + 0.09 + i * 0.155
            m.face(
                [
                    (cx - 0.019, y1 + 0.0045, z + 0.002),
                    (cx + 0.019, y1 + 0.0045, z + 0.002),
                    (cx + 0.019, y1 + 0.0045, z + 0.014),
                    (cx - 0.019, y1 + 0.0045, z + 0.014),
                ][::-1],
                tag,
                [(0, 1), (1, 1), (1, 0), (0, 0)][::-1],
            )
    m.box(-0.215, 0.270, y0 - 0.005, y0 + 0.010, 1.297, 1.435, signback)
    m.face(
        [
            (-0.215, y0 + 0.0105, 1.297),
            (-0.215, y0 + 0.0105, 1.435),
            (0.270, y0 + 0.0105, 1.435),
            (0.270, y0 + 0.0105, 1.297),
        ],
        sign,
        [(0, 1), (0, 0), (1, 0), (1, 1)],
    )
    for key in (wood, frame, dark, underside, signback):
        if any(mat == key for ps, mat, uv in m.faces):
            planar_uv(m, key, 0.2)
    rotation = {"S": 0, "E": 270}[props["Facing"]]
    return (
        m.transformed(rotation),
        "Empty narrow supermarket rack: source header, perforated back, ladder sides, display decks and two wood cubbies",
    )
