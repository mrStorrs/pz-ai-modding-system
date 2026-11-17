"""Open two-cell industrial book rack with separately modeled book volumes."""

import math
from PIL import Image, ImageDraw
from model_geometry import Mesh
from begonia_furniture import material, orient

NAMES = {"shisan_furniture_2_" + str(i) for i in range(124, 128)}
PREFIX = "raccoon_metal_bookshelf_"


def book_texture(images, color, toprow):
    key = PREFIX + color + ("_cream" if toprow else "_label")
    if key not in images:
        rgb = {
            "navy": (23, 29, 46),
            "wine": (70, 35, 26),
            "green": (109, 128, 112),
            "cream": (179, 174, 147),
        }[color]
        image = Image.new("RGBA", (16, 64), rgb + (255,))
        draw = ImageDraw.Draw(image)
        if toprow:
            draw.rectangle((2, 0, 13, 62), fill=(184, 180, 153, 255))
            draw.line((4, 1, 4, 62), fill=(160, 155, 128, 255))
        else:
            draw.rectangle((2, 0, 13, 40), fill=(177, 172, 143, 255))
            draw.line((4, 0, 4, 40), fill=(150, 146, 123, 255))
            draw.rectangle((4, 53, 11, 55), fill=(136, 123, 77, 255))
        images[key] = image
    return key


def whole(images, facing):
    m = Mesh()
    metal = material(images, PREFIX + "painted_gray_steel", (166, 166, 157))
    edges = material(images, PREFIX + "end_rails", (139, 142, 122))
    paper = material(images, PREFIX + "page_edges", (166, 163, 140))
    colors = {
        color: material(images, PREFIX + "cover_" + color, rgb)
        for color, rgb in {
            "navy": (23, 29, 46),
            "wine": (70, 35, 26),
            "green": (109, 128, 112),
            "cream": (179, 174, 147),
        }.items()
    }
    # The four structural uprights have real L sections, with joined flanges.
    for x, side in ((-0.465, 1), (1.465, -1)):
        for y, depthside in ((-0.435, 1), (0.435, -1)):
            m.box(x - 0.018, x + 0.018, y - 0.027, y + 0.027, 0, 2.31, edges)
            a, b = sorted((x, x + side * 0.073))
            c, d = sorted((y, y + depthside * 0.022))
            m.box(a, b, c, d, 0, 2.31, metal)
    levels = (0.10, 0.535, 0.97, 1.405, 1.84)
    for z in levels:
        m.box(-0.445, 1.445, -0.415, 0.415, z, z + 0.025, metal)
        for y in (-0.415, 0.397):
            m.box(-0.445, 1.445, y, y + 0.018, z - 0.026, z, edges)
    # Horizontal end braces connect the front and rear posts between shelves.
    for x in (-0.465, 1.465):
        for z in (0.32, 0.755, 1.19, 1.625):
            m.box(x - 0.018, x + 0.018, -0.415, 0.415, z, z + 0.045, edges)
    # Four continuous rows, with small height/depth variation and side-visible pages.
    for row, z in enumerate(levels[:-1]):
        count = 30
        start = -0.405
        step = 1.81 / count
        for i in range(count):
            color = "cream" if row == 3 else "navy"
            if (
                row == 0
                and 1 <= i <= 8
                or row == 1
                and 13 <= i <= 16
                or row == 2
                and 24 <= i <= 25
            ):
                color = "wine"
            if row == 0 and i == 0 and facing == "E":
                color = "green"
            cover = colors[color]
            spine = book_texture(images, color, row == 3)
            x0 = start + i * step
            x1 = x0 + step * 0.87
            height = 0.325 + 0.012 * ((i * 7 + row * 3) % 5)
            yfront = 0.354 - 0.009 * ((i * 3 + row) % 4)
            m.box(x0, x1, -0.275, yfront, z + 0.026, z + 0.026 + height, cover)
            ps, _, uv = m.faces[-3]
            m.faces[-3] = (ps, spine, [(0, 1), (0, 0), (1, 0), (1, 1)])
            # Top page edges remain real outward faces of the closed book volume.
            ps, _, uv = m.faces[-5]
            m.faces[-5] = (ps, paper, uv)
            theta = 0.016 if i % 7 in (1, 2, 3) else -0.016 if i % 7 in (5, 6) else 0
            center = (x0 + x1) / 2
            bottom = z + 0.026
            c, s = math.cos(theta), math.sin(theta)
            for j in range(len(m.faces) - 6, len(m.faces)):
                points, face_material, uv = m.faces[j]
                m.faces[j] = (
                    [
                        (
                            center + (x - center) * c + (zz - bottom) * s,
                            y,
                            bottom
                            - (x - center) * s
                            + (zz - bottom) * c
                            + abs((x1 - x0) / 2 * s),
                        )
                        for x, y, zz in points
                    ],
                    face_material,
                    uv,
                )

    for i, (ps, key, uv) in enumerate(m.faces):
        if not (key.endswith("_cream") or key.endswith("_label")):
            m.faces[i] = (ps, key, [(0, 1), (1, 1), (1, 0), (0, 0)])
    return m


def make(owner, name, props, values, image, images, source_art=None):
    if owner != "RaccoonCityB42" or name not in NAMES:
        return None
    p = dict(props)
    p["_GridCells"] = ((0, 0), (1, 0)) if p["Facing"] == "S" else ((0, 0), (0, 1))
    return (
        orient(whole(images, p["Facing"]), p),
        "Two-cell open metal library rack, four book rows, five decks and extended angle-section posts",
    )
